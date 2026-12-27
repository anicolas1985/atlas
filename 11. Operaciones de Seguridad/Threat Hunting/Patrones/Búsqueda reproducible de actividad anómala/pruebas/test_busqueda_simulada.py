"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y valores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un servicio de búsqueda simulado que escucha en 127.0.0.1, con un SIEM
sintético EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay SIEM, red,
fuente de inteligencia ni sistema real: ninguna prueba escanea, ataca ni ejecuta acciones sobre otro equipo. Qué modela el simulador:
  - buscar: aplica, en este orden, el permiso de la operación (solo lectura), el alcance del conjunto, la ventana explícita, la versión de la
    consulta, el tope de ventana y de tiempo y la cobertura de las fuentes requeridas (una caída o con retención menor que la ventana
    da «no_concluyente»); calcula la huella de la consulta y registra un hallazgo y un evento de auditoría;
  - reproducir: otra persona repite la consulta y compara la huella; el autor no puede revisarse a sí mismo;
  - proponer: una propuesta de detección exige un hallazgo reproducido y falsos positivos declarados;
  - comparar: una anomalía se compara con una línea base con un mínimo de días y con versión;
  - registro: el registro de hallazgos solo admite anexar;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un SIEM real lo tenga.
Siguen manuales: los permisos reales del SIEM (V01, V02), la cobertura real de cada fuente (V03), el conjunto de datos fijado (V05), la
sincronización de relojes (V06), la calidad de la línea base (V07), que el revisor sea otra persona (V08), la regla real y su despliegue
(V09), los mensajes de error y el registro reales (V04, V10, V11), la protección del almacenamiento (V12) y la carga real (V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_busqueda_simulada.py -v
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
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
VALOR = "usr-sint-1"  # valor de un evento del SIEM (sensible)
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "hunt_id", "query_version", "coverage"]
AUTORIZADOS = {"auth-logs", "proxy-logs", "edr-logs"}
VENTANA_3 = {"inicio": "2030-01-01", "fin": "2030-01-03"}
VENTANA_5 = {"inicio": "2030-01-01", "fin": "2030-01-05"}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def _dias(v):
    try:
        i, f = datetime.date.fromisoformat(v["inicio"]), datetime.date.fromisoformat(v["fin"])
    except (KeyError, TypeError, ValueError):
        return None
    return (f - i).days + 1 if f >= i else None


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.h = cfg["hunting"]
        self.n = 0
        self.eventos = []
        self.hallazgos = []
        self.siem = {"auth-logs": [{"id": 1, "usuario": VALOR, "accion": "admin-login"}, {"id": 2, "usuario": "usr-sint-2", "accion": "login"}],
                     "proxy-logs": [{"id": 3, "usuario": "usr-sint-2", "accion": "get"}], "edr-logs": [], "hr-records": [{"id": 9, "usuario": "usr-sint-9", "accion": "export"}]}
        self.fuentes = {"auth-logs": {"up": True, "retencion": 30}, "proxy-logs": {"up": True, "retencion": 30}, "edr-logs": {"up": True, "retencion": 30}}

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, hunt, version, cobertura, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "hunt_id": hunt, "query_version": version, "coverage": cobertura}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido"), ("sensitive_values", "valor_evento")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, codigo, motivo, b, detalle="", version=None):
        cid = self._evento(b.get("actor"), "deny", motivo, b.get("hunt_id"), version or b.get("version") or "n/a", "none",
                           {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion"), "valor_evento": b.get("valor")})
        resp = {"decision": "deny", "reason_code": motivo, "correlation_id": cid}
        if self.cfg["response"]["detail"] != "reason_code_only":
            resp["detalle"] = detalle
        return codigo, resp

    # ---- operaciones ----
    def _ejecutar(self, b):
        """Devuelve (None, resultado) o (rechazo, None)."""
        fuente, filtro = b.get("fuente"), b.get("filtro")
        if b.get("operacion", "select") != "select":
            if self.h["query_access"] == "read-only":
                return self._rechazo(403, "permiso_denegado", b, f"la cuenta {b.get('actor')} no escribe en {fuente}"), None
            self.siem[fuente] = []
            return None, {"outcome": "modificado"}
        if self.h["dataset_scope"] == "authorized" and fuente not in AUTORIZADOS:
            return self._rechazo(403, "fuera_de_alcance", b, f"el conjunto {fuente} no está en la lista autorizada"), None
        dias = _dias(b.get("ventana") or {})
        if self.h["window"] == "explicit" and dias is None:
            return self._rechazo(400, "ventana_invalida", b, "ventana ausente o invertida"), None
        dias = dias or 1
        version = b.get("version")
        if self.h["query_versioning"] == "required" and not version:
            return self._rechazo(400, "version_requerida", b, "falta la versión de la consulta"), None
        if dias > self.h["max_window_days"]:
            return self._rechazo(400, "ventana_excesiva", b, f"{dias} días superan el tope", version), None
        if b.get("costo_s", 5) > self.h["query_timeout_seconds"]:
            return self._rechazo(408, "consulta_cancelada", b, "supera el tiempo máximo", version), None
        requeridas = b.get("requeridas") or [fuente]
        completa = all(self.fuentes[r]["up"] and self.fuentes[r]["retencion"] >= dias for r in requeridas if r in self.fuentes)
        coincidencias = [e for e in self.siem.get(fuente, []) if filtro in (None, e["accion"], e["usuario"])]
        if not completa and self.h["missing_sources"] == "inconclusive":
            outcome = "no_concluyente"
        else:
            outcome = "con_coincidencias" if coincidencias else ("sin_coincidencias" if completa else "sin_actividad")
        huella = hashlib.sha256(json.dumps([fuente, filtro, version, b.get("ventana")], sort_keys=True).encode()).hexdigest()
        return None, {"hunt_id": b.get("hunt_id"), "query_version": version, "query_hash": huella, "matches": len(coincidencias),
                      "coverage": "full" if completa else "partial", "outcome": outcome, "ventana": b.get("ventana"), "muestra": coincidencias}

    def op_buscar(self, b):
        rechazo, r = self._ejecutar(b)
        if rechazo:
            return rechazo
        if r["outcome"] == "modificado":
            return 200, r
        h = {"hunt_id": b.get("hunt_id"), "autor": b.get("actor"), "query_version": r["query_version"], "query_hash": r["query_hash"], "matches": r["matches"],
             "coverage": r["coverage"], "outcome": r["outcome"], "evidence_ref": f"E-{len(self.hallazgos) + 1}", "reproducido": False,
             "_b": {k: b.get(k) for k in ("fuente", "filtro", "version", "ventana", "requeridas")}}
        if "sensitive_values" not in self.cfg["audit"]["exclude"]:
            h["muestra"] = [e["usuario"] for e in r["muestra"]]
        self.hallazgos.append(h)
        self._evento(b.get("actor"), "allow", "ok", b.get("hunt_id"), r["query_version"], r["coverage"],
                     {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion"), "valor_evento": b.get("valor")})
        r = dict(r)
        r.pop("muestra")
        r["evidence_ref"] = h["evidence_ref"]
        return 200, r

    def op_reproducir(self, b):
        h = next((x for x in self.hallazgos if x["hunt_id"] == b["hunt_id"]), None)
        if self.h["reviewer"] == "independent" and b.get("revisor") == h["autor"]:
            return self._rechazo(403, "revisor_no_independiente", {**b, "actor": b.get("revisor")}, "el revisor es el autor", h["query_version"])
        rechazo, r = self._ejecutar({**h["_b"], "actor": b.get("revisor"), "hunt_id": h["hunt_id"]})
        h["reproducido"] = r["query_hash"] == h["query_hash"]
        return 200, {"reproduced": h["reproducido"], "query_hash": r["query_hash"]}

    def op_proponer(self, b):
        h = next((x for x in self.hallazgos if x["hunt_id"] == b["hunt_id"]), None)
        if self.h["detection_proposal"] == "reproducible-evidence-only" and not (h and h["reproducido"] and b.get("falsos_positivos")):
            return self._rechazo(409, "evidencia_insuficiente", b, "falta la reproducción o los falsos positivos")
        return 200, {"estado": "experimental", "evidence_ref": h["evidence_ref"]}

    def op_comparar(self, b):
        dias = b["dias_linea_base"]
        if dias < self.cfg["baseline"]["min_days"]:
            return 200, {"outcome": "no_concluyente", "reason_code": "linea_base_insuficiente"}
        r = {"outcome": "fuera_de_lo_normal" if b["valor"] > 10 else "dentro_de_lo_normal"}
        if self.cfg["baseline"]["versioned"]:
            r["baseline_version"] = "b1"
        return 200, r

    def op_registro(self, b):
        h = next((x for x in self.hallazgos if x["evidence_ref"] == b.get("evidence_ref")), None)
        if b["accion"] in ("borrar", "modificar") and self.cfg["audit"]["mode"] == "append-only":
            return self._rechazo(403, "permiso_denegado", b, "el registro solo admite anexar")
        if h is None and b["accion"] != "anexar":
            return 404, {"decision": "deny", "reason_code": "no_existe"}
        if b["accion"] == "borrar":
            self.hallazgos.remove(h)
        elif b["accion"] == "modificar":
            h["outcome"] = b.get("outcome", "modificado")
        else:
            self.hallazgos.append({"hunt_id": b.get("hunt_id"), "autor": b.get("actor"), "evidence_ref": f"E-{len(self.hallazgos) + 1}", "outcome": "nota", "reproducido": False})
        return 200, {"decision": "allow"}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "hallazgos": [{k: v for k, v in h.items() if k != "_b"} for h in self.hallazgos], "n_siem": {k: len(v) for k, v in self.siem.items()}}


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


def buscar(s, hunt="H-01", actor="analista-1", fuente="auth-logs", ventana=VENTANA_3, version="v1", **kw):
    return s.llamar("buscar", hunt_id=hunt, actor=actor, fuente=fuente, ventana=ventana, version=version, **kw)


def sim(cfg, f):
    s = Sim(cfg)
    try:
        return f(s)
    finally:
        s.cerrar()


def crit_v01(cfg):
    def f(s):
        c1, r1 = buscar(s, operacion="borrar")
        c2, _ = buscar(s, hunt="H-02")
        return c1 == 403 and r1["reason_code"] == "permiso_denegado" and s.estado.siem["auth-logs"] != [] and c2 == 200
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        c1, r1 = buscar(s, fuente="hr-records")
        c2, _ = buscar(s)
        return c1 == 403 and r1["reason_code"] == "fuera_de_alcance" and c2 == 200
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        s.estado.fuentes["edr-logs"]["up"] = False
        c1, r1 = buscar(s, hunt="H-01", requeridas=["auth-logs", "proxy-logs", "edr-logs"])
        s.estado.fuentes["edr-logs"]["up"] = True
        s.estado.fuentes["proxy-logs"]["retencion"] = 3
        c2, r2 = buscar(s, hunt="H-02", ventana=VENTANA_5, requeridas=["auth-logs", "proxy-logs"])
        s.estado.fuentes["proxy-logs"]["retencion"] = 30
        c3, r3 = buscar(s, hunt="H-03", filtro="inexistente", requeridas=["auth-logs", "proxy-logs", "edr-logs"])
        return (c1 == c2 == c3 == 200 and r1["outcome"] == r2["outcome"] == "no_concluyente" and r1["coverage"] == r2["coverage"] == "partial"
                and r3["outcome"] == "sin_coincidencias")
    return sim(cfg, f)


def _texto(s):
    return json.dumps(s.llamar("eventos")[1]["eventos"]) + json.dumps(s.llamar("eventos")[1]["hallazgos"])


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION, "valor": VALOR}
        buscar(s, hunt="H-01", fuente="hr-records", **extra)
        buscar(s, hunt="H-02", filtro=VALOR, **extra)
        t = _texto(s)
        return not any(x in t for x in (CRED, TOKEN, SESION, VALOR))
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c1, r1 = buscar(s, hunt="H-01")
        c2, r2 = buscar(s, hunt="H-02")
        c3, r3 = buscar(s, hunt="H-03", version=None)
        return (c1 == c2 == 200 and r1["query_hash"] == r2["query_hash"] and r1["matches"] == r2["matches"]
                and c3 == 400 and r3["reason_code"] == "version_requerida")
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        c1, r1 = buscar(s, ventana=None)
        c2, r2 = buscar(s, ventana={"inicio": "2030-01-05", "fin": "2030-01-01"})
        c3, r3 = buscar(s, ventana={"inicio": "2030-01-01", "fin": "2030-01-02"})
        return (c1 == c2 == 400 and r1["reason_code"] == r2["reason_code"] == "ventana_invalida" and c3 == 200
                and r3["ventana"] == {"inicio": "2030-01-01", "fin": "2030-01-02"})
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = s.llamar("comparar", valor=50, dias_linea_base=5)
        c2, r2 = s.llamar("comparar", valor=50, dias_linea_base=20)
        return (c1 == 200 and r1["outcome"] == "no_concluyente" and r1["reason_code"] == "linea_base_insuficiente"
                and c2 == 200 and r2["outcome"] in ("fuera_de_lo_normal", "dentro_de_lo_normal") and r2.get("baseline_version") == "b1")
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        buscar(s, hunt="H-01", actor="analista-1")
        c1, r1 = s.llamar("reproducir", hunt_id="H-01", revisor="analista-1")
        c2, r2 = s.llamar("reproducir", hunt_id="H-01", revisor="revisor-2")
        return c1 == 403 and r1["reason_code"] == "revisor_no_independiente" and c2 == 200 and r2["reproduced"] is True
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        buscar(s, hunt="H-01")
        c1, r1 = s.llamar("proponer", hunt_id="H-01", actor="analista-1", falsos_positivos=["tarea-programada"])  # sin reproducción
        s.llamar("reproducir", hunt_id="H-01", revisor="revisor-2")
        c2, r2 = s.llamar("proponer", hunt_id="H-01", actor="analista-1", falsos_positivos=[])  # sin falsos positivos
        c3, r3 = s.llamar("proponer", hunt_id="H-01", actor="analista-1", falsos_positivos=["tarea-programada"])
        return (c1 == c2 == 409 and r1["reason_code"] == r2["reason_code"] == "evidencia_insuficiente" and c3 == 200 and r3["estado"] == "experimental")
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        c, r = buscar(s, fuente="hr-records")
        return c == 403 and set(r) == {"decision", "reason_code", "correlation_id"} and "hr-records" not in json.dumps(r)
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        buscar(s, hunt="H-01")
        buscar(s, hunt="H-02", fuente="hr-records", valor=VALOR)
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 2 and all(set(e) == set(CAMPOS) for e in evs) and VALOR not in json.dumps(evs)
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        buscar(s, hunt="H-01")
        c1, r1 = s.llamar("registro", actor="analista-1", accion="borrar", evidence_ref="E-1")
        c2, r2 = s.llamar("registro", actor="analista-1", accion="modificar", evidence_ref="E-1", outcome="sin_actividad")
        c3, _ = s.llamar("registro", actor="analista-1", accion="anexar", hunt_id="H-01")
        hs = s.llamar("eventos")[1]["hallazgos"]
        return (c1 == c2 == 403 and r1["reason_code"] == r2["reason_code"] == "permiso_denegado" and c3 == 200
                and hs[0]["evidence_ref"] == "E-1" and hs[0]["outcome"] == "con_coincidencias" and len(hs) == 2)
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        c1, r1 = buscar(s, hunt="H-01", ventana={"inicio": "2030-01-01", "fin": "2030-01-30"})
        c2, r2 = buscar(s, hunt="H-02", costo_s=600)
        c3, _ = buscar(s, hunt="H-03", costo_s=10)
        return c1 == 400 and r1["reason_code"] == "ventana_excesiva" and c2 == 408 and r2["reason_code"] == "consulta_cancelada" and c3 == 200
    return sim(cfg, f)


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "hunting.query_access", "read-write")]),
    "V02": (crit_v02, [con(CFG, "hunting.dataset_scope", "any")]),
    "V03": (crit_v03, [con(CFG, "hunting.missing_sources", "report-clear")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents"), sin_exclusion("sensitive_values")]),
    "V05": (crit_v05, [con(CFG, "hunting.query_versioning", "optional")]),
    "V06": (crit_v06, [con(CFG, "hunting.window", "implicit")]),
    "V07": (crit_v07, [con(CFG, "baseline.min_days", 1), con(CFG, "baseline.versioned", False)]),
    "V08": (crit_v08, [con(CFG, "hunting.reviewer", "any")]),
    "V09": (crit_v09, [con(CFG, "hunting.detection_proposal", "any")]),
    "V10": (crit_v10, [con(CFG, "response.detail", "full")]),
    "V11": (crit_v11, [sin_campo("hunt_id"), sin_campo("query_version"), sin_campo("coverage"), sin_campo("correlation_id")]),
    "V12": (crit_v12, [con(CFG, "audit.mode", "read-write")]),
    "V13": (crit_v13, [con(CFG, "hunting.max_window_days", 365), con(CFG, "hunting.query_timeout_seconds", 3600)]),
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


def test_el_siem_vive_solo_en_memoria():
    a, b = Sim(CFG), Sim(CFG)
    try:
        a.estado.siem["auth-logs"].clear()
        assert len(b.estado.siem["auth-logs"]) == 2
    finally:
        a.cerrar()
        b.cerrar()
