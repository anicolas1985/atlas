"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y valores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un colector de eventos simulado que escucha en 127.0.0.1, con fuentes,
credenciales de fuente, eventos y aprobaciones sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado
de config.yaml). No hay SIEM, agente, colector, red ni usuarios reales: ninguna prueba contacta un sistema real. Qué modela el simulador:
  - evento: autentica la fuente (credencial de fuente sintética) y exige que coincida con el identificador declarado, quita los campos con
    credenciales, valida el esquema, lleva la hora a UTC (sin zona va a cuarentena), pone en cuarentena la hora adelantada más del desfase máximo,
    descarta duplicados por fuente e identificador, conserva el original, mide la latencia contra el reloj de recepción (un reloj simulado que
    se pasa en cada petición) y deja un evento de auditoría con los campos de config.yaml; el rechazo vuelve al origen según response.detail;
  - original: lee el evento original solo con el rol de análisis y dentro de la retención;
  - silencio: alerta una sola vez por fuente inventariada que no envía eventos durante más del silencio máximo;
  - aprobacion e inventario: la baja de una fuente exige una aprobación de otra persona, de un solo uso y vigente;
  - registro: el registro de la ingesta solo admite anexar.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un SIEM o un colector real lo tengan.
Siguen manuales: la señal real de cada fuente (V01), la retención y la eliminación reales (V02), los campos reales con secretos (V03), el registro
real (V04, V14), la autenticación real de cada canal (V05), los formatos y zonas reales (V06), la sincronización real del reloj del colector, que
este patrón no modela (V07), la revisión real de la cuarentena (V08), los reintentos reales de los agentes (V09), la medición real de la
latencia (V10), el proceso real de aprobación y la identidad real de quien aprueba (V11), los permisos reales del almacenamiento (V12, V13) y
los mensajes de error reales (V15).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_ingesta_simulada.py -v
"""
import copy
import datetime
import hashlib
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1
CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d

CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "source_id", "event_id"]
BASE = datetime.datetime(2030, 1, 5, 10, 0, 0, tzinfo=datetime.timezone.utc)
CREDENCIALES = {"tok-fw-01": "fw-01", "tok-idp-01": "idp-01"}
SENSIBLES = ("token", "password")


def iso(seg=0, dias=0):
    return (BASE + datetime.timedelta(seconds=seg, days=dias)).strftime("%Y-%m-%dT%H:%M:%SZ")


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.s = cfg["siem"]
        self.n = 0
        self.eventos = []
        self.siem = []
        self.cuarentena = []
        self.originales = {}
        self.alertas = []
        self.vistos = set()
        self.duplicados = 0
        self.visto = {}
        self.inventario = {"fw-01": {"owner": "net-1", "interval": 300}, "idp-01": {"owner": "id-1", "interval": 300}}
        self.altas = {"fw-01": 0, "idp-01": 0}
        self.aprobaciones = {}
        self.credenciales = dict(CREDENCIALES)

    def memoria_de_prueba(self):
        return self.credenciales

    # ---- eventos de auditoría y respuestas ----
    def _evento(self, actor, decision, motivo, b, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "source_id": b.get("source_id"), "event_id": b.get("event_id")}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        for clave, campo in (("credentials", "credencial"), ("tokens", "token"), ("session_contents", "sesion")):
            if clave not in excl and b.get(campo):
                ev[campo] = b[campo]
        self.eventos.append(ev)
        return cid

    def _respuesta(self, codigo, decision, motivo, b, detalle=""):
        cid = self._evento(b.get("actor") or b.get("source_id"), decision, motivo, b)
        resp = {"decision": decision, "reason_code": motivo, "correlation_id": cid}
        if self.cfg["response"]["detail"] != "reason_code_only":
            resp["detalle"] = detalle
        return codigo, resp

    def _t(self, texto):
        try:
            dt = datetime.datetime.fromisoformat(texto.replace("Z", "+00:00"))
        except (AttributeError, TypeError, ValueError):
            return None
        return dt

    def _hora(self, texto):
        dt = self._t(texto)
        if dt is None:
            return None
        if dt.tzinfo is None:
            if self.s["timestamps"] == "utc-normalized":
                return None
            return dt.replace(tzinfo=datetime.timezone.utc).timestamp()
        return dt.timestamp()

    def _ahora(self, b):
        return self._t(b.get("ahora") or iso(0)).timestamp()

    def _limpiar(self, campos):
        if self.s["token_fields"] == "excluded":
            return {k: v for k, v in campos.items() if k not in SENSIBLES}
        return dict(campos)

    def _a_cuarentena(self, b, motivo, detalle):
        if self.s["invalid_events"] == "drop":
            return 200, {"decision": "drop", "reason_code": motivo, "correlation_id": self._evento("colector", "drop", motivo, b)}
        if self.s["invalid_events"] == "accept":
            return None
        self.cuarentena.append({"source_id": b.get("source_id"), "event_id": b.get("event_id"), "reason_code": motivo, "campos": self._limpiar(b.get("campos") or {})})
        return self._respuesta(422, "quarantine", motivo, b, detalle)

    # ---- operaciones ----
    def op_evento(self, b):
        ahora = self._ahora(b)
        src, eid = b.get("source_id"), b.get("event_id")
        if self.s["authenticated_sources_only"]:
            principal = self.credenciales.get(b.get("credencial_fuente"))
            if principal is None:
                return self._respuesta(401, "deny", "origen_no_autenticado", b, "la credencial de la fuente no es válida")
            if principal != src:
                return self._respuesta(403, "deny", "origen_no_coincide", b, "la identidad no coincide con la fuente declarada")
        if not (eid and src and b.get("event_time") and b.get("action")):
            r = self._a_cuarentena(b, "esquema_invalido", "falta el campo event_id u otro requerido")
            if r:
                return r
        t = self._hora(b.get("event_time"))
        if t is None:
            r = self._a_cuarentena(b, "hora_invalida", "la hora no trae zona o no se puede leer")
            if r:
                return r
            t = ahora
        elif t > ahora + self.s["max_clock_skew_seconds"]:
            r = self._a_cuarentena(b, "reloj_desfasado", "la hora supera el desfase máximo")
            if r:
                return r
        clave = (src, eid) if self.s["dedup"] == "by-source-and-event-id" else eid
        if self.s["dedup"] != "none" and clave in self.vistos:
            self.duplicados += 1
            return self._respuesta(200, "drop", "duplicado", b)
        self.vistos.add(clave)
        campos = self._limpiar(b.get("campos") or {})
        self.siem.append({"source_id": src, "event_id": eid, "event_time": datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                          "ingest_time": ahora, "campos": campos})
        if self.s["raw_retention"] == "approved":
            self.originales[(src, eid)] = {"campos": campos, "guardado": ahora}
        self.visto[src] = ahora
        if ahora - t > self.s["max_ingest_latency_seconds"]:
            self.alertas.append({"tipo": "latencia", "reason_code": "latencia_alta", "source_id": src, "event_id": eid})
        cid = self._evento(src, "allow", "evento_aceptado", b)
        return 200, {"decision": "allow", "correlation_id": cid}

    def op_original(self, b):
        if self.s["raw_access"] == "restricted" and b.get("rol") != "analisis":
            return self._respuesta(403, "deny", "permiso_denegado", b, "el rol no puede leer el original")
        clave = (b["source_id"], b["event_id"])
        o = self.originales.get(clave)
        if o is None:
            return 404, {"decision": "deny", "reason_code": "sin_original"}
        if self._ahora(b) - o["guardado"] > self.s["raw_retention_days"] * 86400:
            del self.originales[clave]
            return 404, {"decision": "deny", "reason_code": "fuera_de_retencion"}
        return 200, {"original": o["campos"]}

    def op_silencio(self, b):
        ahora = self._ahora(b)
        nuevas = []
        if self.s["source_heartbeat"] != "contextual":
            return 200, {"silenciosas": nuevas}
        for fuente in self.inventario:
            ultimo = self.visto.get(fuente, self.altas.get(fuente, 0))
            abierta = any(a["tipo"] == "silencio" and a["source_id"] == fuente for a in self.alertas)
            if ahora - ultimo > self.s["max_silence_seconds"] and not abierta:
                self.alertas.append({"tipo": "silencio", "reason_code": "fuente_silenciosa", "source_id": fuente})
                self._evento("sistema", "alert", "fuente_silenciosa", {"source_id": fuente})
                nuevas.append(fuente)
        return 200, {"silenciosas": nuevas}

    def op_aprobacion(self, b):
        ap = f"AP-{len(self.aprobaciones) + 1:02d}"
        self.aprobaciones[ap] = {"aprobador": b["aprobador"], "t0": self._ahora(b), "usada": False}
        return 200, {"aprobacion": ap}

    def op_inventario(self, b):
        if self.s["inventory_changes"] == "approved":
            ap = self.aprobaciones.get(b.get("aprobacion"))
            if ap is None:
                return self._respuesta(409, "deny", "cambio_sin_aprobacion", b, "falta la aprobación")
            if self.s["approver_independent"] and ap["aprobador"] == b["actor"]:
                return self._respuesta(403, "deny", "aprobador_no_independiente", b, "aprueba quien solicita")
            if self.s["approval_single_use"] and ap["usada"]:
                return self._respuesta(409, "deny", "aprobacion_usada", b, "la aprobación ya se usó")
            if self._ahora(b) - ap["t0"] > self.s["approval_ttl_seconds"]:
                return self._respuesta(409, "deny", "aprobacion_vencida", b, "la aprobación venció")
            ap["usada"] = True
        if b["accion"] == "baja":
            self.inventario.pop(b["source_id"], None)
        self._evento(b["actor"], "allow", "inventario_cambiado", b)
        return 200, {"decision": "allow"}

    def op_registro(self, b):
        if b["accion"] in ("borrar", "modificar") and self.cfg["audit"]["mode"] == "append-only":
            return self._respuesta(403, "deny", "permiso_denegado", b, "el registro solo admite anexar")
        e = next((x for x in self.eventos if x.get("correlation_id") == b.get("correlation_id")), None)
        if b["accion"] == "borrar" and e is not None:
            self.eventos.remove(e)
        elif b["accion"] == "modificar" and e is not None:
            e["decision"] = b.get("decision", "modificada")
        elif b["accion"] == "anexar":
            self.eventos.append({"correlation_id": "nota", "decision": "nota"})
        return 200, {"decision": "allow"}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "alertas": self.alertas, "siem": self.siem, "cuarentena": self.cuarentena,
                     "duplicados": self.duplicados, "inventario": sorted(self.inventario)}




class Manejador(BaseHTTPRequestHandler):
    def do_POST(self):
        cuerpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        codigo, resp = getattr(self.server.estado, "op_" + self.path.strip("/"))(cuerpo)
        datos = json.dumps(resp).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *a):
        pass


class Sim:
    def __init__(self, cfg):
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), Manejador)
        self.srv.estado = Estado(cfg)
        self.estado = self.srv.estado
        threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()

    def llamar(self, op, **cuerpo):
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_address[1]}/{op}", json.dumps(cuerpo).encode(), {"Content-Type": "application/json"})
        try:
            with SIN_PROXY.open(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def sim(cfg, f):
    s = Sim(cfg)
    try:
        return f(s)
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])



def env(s, src="fw-01", eid="EV-1", hora=None, ahora=None, tok="auto", **kw):
    cuerpo = {"source_id": src, "action": "deny", "event_time": hora or iso(0), "ahora": ahora or iso(5)}
    if eid:
        cuerpo["event_id"] = eid
    if tok == "auto":
        tok = "tok-" + src
    if tok:
        cuerpo["credencial_fuente"] = tok
    cuerpo.update(kw)
    return s.llamar("evento", **cuerpo)


def estado(s):
    return s.llamar("eventos")[1]


def crit_v01(cfg):
    def f(s):
        env(s, "fw-01", "EV-1", hora=iso(0), ahora=iso(0))
        env(s, "idp-01", "EV-2", hora=iso(500), ahora=iso(500))
        a = s.llamar("silencio", ahora=iso(600))[1]["silenciosas"]
        b = s.llamar("silencio", ahora=iso(1000))[1]["silenciosas"]
        c = s.llamar("silencio", ahora=iso(1100))[1]["silenciosas"]
        al = [x for x in estado(s)["alertas"] if x["tipo"] == "silencio"]
        return a == [] and b == ["fw-01"] and c == [] and len(al) == 1 and al[0]["reason_code"] == "fuente_silenciosa"
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        env(s, "fw-01", "EV-1", campos={"token": TOKEN, "usuario": "u1"})
        r = [s.llamar("original", source_id="fw-01", event_id="EV-1", rol="analisis", ahora=iso(0, d)) for d in (1, 89, 91)]
        return (r[0][0] == 200 and r[1][0] == 200 and r[2][0] == 404 and r[2][1]["reason_code"] == "fuera_de_retencion"
                and r[0][1]["original"] == {"usuario": "u1"})
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        campos = {"token": TOKEN, "password": CRED, "usuario": "u1"}
        env(s, "fw-01", "EV-1", campos=campos)
        env(s, "fw-01", "EV-2", hora="2030-01-05T10:00:00", campos=campos)
        o = s.llamar("original", source_id="fw-01", event_id="EV-1", rol="analisis", ahora=iso(10))[1]
        e = estado(s)
        t = json.dumps(e["siem"]) + json.dumps(e["cuarentena"]) + json.dumps(o)
        return TOKEN not in t and CRED not in t and "u1" in t and len(e["cuarentena"]) == 1
    return sim(cfg, f)


def _texto(s):
    e = estado(s)
    return json.dumps(e["eventos"]) + json.dumps(e["alertas"])


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        env(s, "fw-01", "EV-1", **extra)
        env(s, "fw-01", "EV-2", hora="2030-01-05T10:00:00", **extra)
        s.llamar("silencio", ahora=iso(5000))
        t = _texto(s)
        return "evento_aceptado" in t and "hora_invalida" in t and "fuente_silenciosa" in t and not any(x in t for x in (CRED, TOKEN, SESION))
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c1, _ = env(s, tok=None)
        c2, _ = env(s, tok="tok-desconocida")
        c3, _ = env(s, "idp-01", "EV-2", tok="tok-fw-01")
        c4, _ = env(s, "fw-01", "EV-9")
        e = estado(s)
        return c1 == 401 and c2 == 401 and c3 == 403 and c4 == 200 and [x["event_id"] for x in e["siem"]] == ["EV-9"]
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        c1, _ = env(s, "fw-01", "EV-1", hora="2030-01-05T12:00:00+02:00")
        c2, r2 = env(s, "fw-01", "EV-2", hora="2030-01-05T10:00:00")
        e = estado(s)
        return (c1 == 200 and c2 == 422 and r2["reason_code"] == "hora_invalida" and [x["event_time"] for x in e["siem"]] == ["2030-01-05T10:00:00Z"]
                and [x["event_id"] for x in e["cuarentena"]] == ["EV-2"])
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, _ = env(s, "fw-01", "EV-1", hora=iso(205), ahora=iso(5))
        c2, r2 = env(s, "fw-01", "EV-2", hora=iso(605), ahora=iso(5))
        e = estado(s)
        return c1 == 200 and c2 == 422 and r2["reason_code"] == "reloj_desfasado" and [x["event_id"] for x in e["cuarentena"]] == ["EV-2"] and len(e["siem"]) == 1
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        c, r = env(s, "fw-01", None, campos={"token": TOKEN, "usuario": "u1"})
        e = estado(s)
        return (c == 422 and r["reason_code"] == "esquema_invalido" and e["siem"] == [] and len(e["cuarentena"]) == 1
                and TOKEN not in json.dumps(e["cuarentena"]))
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        env(s, "fw-01", "EV-1")
        c2, r2 = env(s, "fw-01", "EV-1")
        c3, _ = env(s, "idp-01", "EV-1")
        e = estado(s)
        return c2 == 200 and r2.get("reason_code") == "duplicado" and c3 == 200 and len(e["siem"]) == 2 and e["duplicados"] == 1
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        c1, _ = env(s, "fw-01", "EV-1", hora=iso(0), ahora=iso(30))
        c2, _ = env(s, "fw-01", "EV-2", hora=iso(0), ahora=iso(120))
        e = estado(s)
        al = [x for x in e["alertas"] if x["tipo"] == "latencia"]
        return c1 == c2 == 200 and len(e["siem"]) == 2 and len(al) == 1 and al[0]["event_id"] == "EV-2" and al[0]["reason_code"] == "latencia_alta"
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        c1, r1 = s.llamar("inventario", accion="baja", source_id="fw-01", actor="ing-1", ahora=iso(0))
        ap1 = s.llamar("aprobacion", aprobador="ing-1", ahora=iso(0))[1]["aprobacion"]
        c2, r2 = s.llamar("inventario", accion="baja", source_id="fw-01", actor="ing-1", aprobacion=ap1, ahora=iso(0))
        ap2 = s.llamar("aprobacion", aprobador="ing-2", ahora=iso(0))[1]["aprobacion"]
        c3, _ = s.llamar("inventario", accion="baja", source_id="fw-01", actor="ing-1", aprobacion=ap2, ahora=iso(10))
        c4, r4 = s.llamar("inventario", accion="baja", source_id="idp-01", actor="ing-1", aprobacion=ap2, ahora=iso(20))
        ap3 = s.llamar("aprobacion", aprobador="ing-2", ahora=iso(0))[1]["aprobacion"]
        c5, r5 = s.llamar("inventario", accion="baja", source_id="idp-01", actor="ing-1", aprobacion=ap3, ahora=iso(4000))
        s.llamar("silencio", ahora=iso(5000))
        silenciosas = [x["source_id"] for x in estado(s)["alertas"] if x["tipo"] == "silencio"]
        return (c1 == 409 and r1["reason_code"] == "cambio_sin_aprobacion" and c2 == 403 and r2["reason_code"] == "aprobador_no_independiente"
                and c3 == 200 and c4 == 409 and r4["reason_code"] == "aprobacion_usada" and c5 == 409 and r5["reason_code"] == "aprobacion_vencida"
                and estado(s)["inventario"] == ["idp-01"] and silenciosas == ["idp-01"])
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        env(s, "fw-01", "EV-1", campos={"usuario": "u1"})
        c1, r1 = s.llamar("original", source_id="fw-01", event_id="EV-1", rol="analisis", ahora=iso(10))
        c2, r2 = s.llamar("original", source_id="fw-01", event_id="EV-1", rol="soporte", ahora=iso(10))
        return c1 == 200 and c2 == 403 and r2["reason_code"] == "permiso_denegado" and "original" not in r2 and "u1" not in json.dumps(r2)
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        env(s, "fw-01", "EV-1")
        env(s, "fw-01", "EV-2", hora="2030-01-05T10:00:00")
        e0 = estado(s)["eventos"][0]
        cid, dec = e0["correlation_id"], e0["decision"]
        c1, r1 = s.llamar("registro", actor="ing-1", accion="borrar", correlation_id=cid)
        c2, r2 = s.llamar("registro", actor="ing-1", accion="modificar", correlation_id=cid, decision="deny")
        c3, _ = s.llamar("registro", actor="ing-1", accion="anexar")
        ev = estado(s)["eventos"]
        igual = [x for x in ev if x["correlation_id"] == cid]
        return (c1 == c2 == 403 and r1["reason_code"] == r2["reason_code"] == "permiso_denegado" and c3 == 200
                and len(igual) == 1 and igual[0]["decision"] == dec)
    return sim(cfg, f)


def crit_v14(cfg):
    def f(s):
        env(s, "fw-01", "EV-1")
        env(s, "fw-01", "EV-2", hora="2030-01-05T10:00:00")
        evs = estado(s)["eventos"]
        return len(evs) == 2 and all(set(e) == set(CAMPOS) for e in evs) and {e["decision"] for e in evs} == {"allow", "quarantine"}
    return sim(cfg, f)


def crit_v15(cfg):
    def f(s):
        c, r = env(s, "fw-01", "EV-1", hora="2030-01-05T10:00:00")
        return c == 422 and set(r) == {"decision", "reason_code", "correlation_id"} and "zona" not in json.dumps(r)
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "siem.max_silence_seconds", 86400), con(CFG, "siem.max_silence_seconds", 300), con(CFG, "siem.source_heartbeat", "none")]),
    "V02": (crit_v02, [con(CFG, "siem.raw_retention_days", 3650), con(CFG, "siem.raw_retention_days", 1), con(CFG, "siem.raw_retention", "none")]),
    "V03": (crit_v03, [con(CFG, "siem.token_fields", "kept")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents")]),
    "V05": (crit_v05, [con(CFG, "siem.authenticated_sources_only", False)]),
    "V06": (crit_v06, [con(CFG, "siem.timestamps", "local")]),
    "V07": (crit_v07, [con(CFG, "siem.max_clock_skew_seconds", 100000), con(CFG, "siem.max_clock_skew_seconds", 100)]),
    "V08": (crit_v08, [con(CFG, "siem.invalid_events", "drop"), con(CFG, "siem.invalid_events", "accept"), con(CFG, "siem.token_fields", "kept")]),
    "V09": (crit_v09, [con(CFG, "siem.dedup", "none"), con(CFG, "siem.dedup", "by-event-id")]),
    "V10": (crit_v10, [con(CFG, "siem.max_ingest_latency_seconds", 100000), con(CFG, "siem.max_ingest_latency_seconds", 10)]),
    "V11": (crit_v11, [con(CFG, "siem.inventory_changes", "free"), con(CFG, "siem.approver_independent", False),
                       con(CFG, "siem.approval_single_use", False), con(CFG, "siem.approval_ttl_seconds", 1000000)]),
    "V12": (crit_v12, [con(CFG, "siem.raw_access", "open")]),
    "V13": (crit_v13, [con(CFG, "audit.mode", "read-write")]),
    "V14": (crit_v14, [sin_campo("source_id"), sin_campo("event_id"), sin_campo("correlation_id"), sin_campo("subject_ref")]),
    "V15": (crit_v15, [con(CFG, "response.detail", "full")]),
}


DEFECTUOSAS = [(v, i) for v, (_, vs) in CRITERIOS.items() for i in range(len(vs))]
CASOS = {c["id"] for c in json.loads((Path(__file__).resolve().parent.parent / "casos.json").read_text(encoding="utf8"))["casos"]}


def test_cada_caso_tiene_criterio_y_viceversa():
    assert set(CRITERIOS) == CASOS


@pytest.mark.parametrize("v", sorted(CRITERIOS))
def test_config_conforme_cumple_el_criterio(v):
    assert CRITERIOS[v][0](CFG), f"{v}: el criterio no se cumple con config.yaml"


@pytest.mark.parametrize("v,i", DEFECTUOSAS, ids=[f"{v}-{i}" for v, i in DEFECTUOSAS])
def test_variante_defectuosa_incumple_el_criterio(v, i):
    crit, variantes = CRITERIOS[v]
    assert not crit(variantes[i]), f"{v}: la variante {i} debería incumplir el criterio y lo cumple"


def test_el_simulador_solo_escucha_en_loopback():
    s = Sim(CFG)
    try:
        assert s.srv.server_address[0] == "127.0.0.1"
    finally:
        s.cerrar()


def test_el_cliente_ignora_el_proxy_del_entorno(monkeypatch):
    monkeypatch.setenv("HTTP_PROXY", "http://10.255.255.1:3128")
    monkeypatch.setenv("http_proxy", "http://10.255.255.1:3128")
    s = Sim(CFG)
    try:
        assert s.llamar("eventos")[0] == 200
    finally:
        s.cerrar()


def test_los_datos_viven_solo_en_memoria():
    a, b = Sim(CFG), Sim(CFG)
    try:
        a.estado.memoria_de_prueba().clear()
        assert len(b.estado.memoria_de_prueba()) > 0
    finally:
        a.cerrar()
        b.cerrar()
