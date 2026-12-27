"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y valores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V14 contra una cola de triage simulada que escucha en 127.0.0.1, con alertas, activos,
usuarios, guardias, aprobaciones y un reloj sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de
config.yaml). No hay SIEM, SOC, sistema de guardia ni red reales: ninguna prueba contiene, bloquea ni ejecuta una acción sobre un sistema, una red
o un endpoint real, y ninguna paginación sale de la memoria del proceso. Qué modela el simulador:
  - alerta: valida la fuente y los campos (es un dato no confiable: su texto nunca cambia la prioridad ni el dueño), agrupa las repetidas por regla y
    activo dentro de la ventana, enriquece con el contexto del activo y del usuario (sin contexto marca y sube la prioridad un nivel), calcula la
    prioridad por impacto y confianza, asigna dueño y fija el plazo; los P1 quedan con una notificación pendiente a la dirección;
  - vencimientos: con un reloj que se pasa en cada petición, escala una vez por alerta y nivel a la persona del nivel (de guardia fuera de horario);
  - notificar: el aviso de un P1 solo va por el canal acordado y alerta si supera el plazo;
  - prioridad, aprobacion: bajar la prioridad exige motivo y una aprobación de otra persona, de un solo uso y vigente; subirla no exige aprobación;
  - declarar: declara un incidente solo con un criterio definido y traspasa la referencia, no la carga;
  - cierre: un cierre exige motivo y un falso positivo retroalimenta a detección;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un SOC real lo cumpla.
Siguen manuales: la cola y su capacidad reales (V01, V13), el inventario y el directorio reales (V02), los criterios reales de impacto y confianza y los
acuerdos de servicio (V03), el sistema real de escalamiento y paginación (V04, V11), la guardia real (V05), la recepción de la retroalimentación en
detección (V06), el registro real y el traspaso real a respuesta (V07, V10, V14), el canal real de la dirección (V08), la autenticación real de las
fuentes de alertas (V09) y el proceso real de aprobación (V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_triage_simulado.py -v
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
CARGA = "carga-completa-sintetica-0002"
PII = "dato-personal-sintetico-0003"
CAMPOS = ["timestamp", "alert_id", "priority", "analyst_role", "decision", "reason_code", "sla_met", "correlation_id"]
BASE = datetime.datetime(2030, 1, 5, 10, 0, 0, tzinfo=datetime.timezone.utc)
FUENTES = {"siem-1", "edr-1"}
ACTIVOS = {"srv-crit": "alta", "srv-med": "media", "wks-1": "baja"}
USUARIOS = {"adm-1": "admin", "usr-1": "estandar"}
CRITERIOS_INCIDENTE = {"cuenta_privilegiada_comprometida", "exfiltracion_confirmada"}
NIVEL = {"alto": 3, "medio": 2, "bajo": 1, "alta": 3, "media": 2, "baja": 1}


def iso(seg=0, hora=None):
    base = BASE if hora is None else BASE.replace(hour=hora[0], minute=hora[1])
    return (base + datetime.timedelta(seconds=seg)).strftime("%Y-%m-%dT%H:%M:%SZ")


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.t, self.s, self.e, self.c = cfg["triage"], cfg["sla"], cfg["escalation"], cfg["closure"]
        self.n = 0
        self.eventos = []
        self.casos = []
        self.paginas = []
        self.alertas = []
        self.retro = []
        self.traspasos = []
        self.aprobaciones = {}
        self.analistas = ["ana", "beto"]

    def memoria_de_prueba(self):
        return self.analistas

    def _t(self, texto):
        return datetime.datetime.fromisoformat((texto or iso(0)).replace("Z", "+00:00")).timestamp()

    # ---- eventos de auditoría y respuestas ----
    def _evento(self, b, caso, decision, motivo, rol="analista", sla_met=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "alert_id": caso["id"] if caso else b.get("alert_id"), "priority": caso["prioridad"] if caso else None,
                  "analyst_role": rol, "decision": decision, "reason_code": motivo, "sla_met": sla_met, "correlation_id": cid}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        for clave, campo in (("credentials", "credencial"), ("full_payload", "carga"), ("personal_data_contents", "datos_personales")):
            if clave not in excl and b.get(campo):
                ev[campo] = b[campo]
        self.eventos.append(ev)
        return cid

    def _resp(self, codigo, decision, motivo, b, caso=None, rol="analista", sla_met=None, extra=None):
        cid = self._evento(b, caso, decision, motivo, rol, sla_met)
        r = {"decision": decision, "reason_code": motivo, "correlation_id": cid}
        r.update(extra or {})
        return codigo, r

    def _caso(self, b):
        return next((c for c in self.casos if c["id"] == b.get("alert_id")), None)

    def _prioridad(self, impacto, confianza):
        i = NIVEL[impacto] if "impact" in self.t["classify_by"] else 3
        c = NIVEL[confianza] if "confidence" in self.t["classify_by"] else 3
        return "P1" if i * c >= 9 else "P2" if i * c >= 6 else "P3" if i * c >= 3 else "P4"

    # ---- operaciones ----
    def op_alerta(self, b):
        estricta = self.t["alert_validation"] == "registered-sources-only"
        if estricta and b.get("fuente") not in FUENTES:
            return self._resp(403, "deny", "fuente_no_registrada", b, rol="sistema")
        if estricta and not (b.get("regla") and b.get("activo") and b.get("hora")):
            return self._resp(422, "deny", "alerta_invalida", b, rol="sistema")
        t = self._t(b.get("hora"))
        if self.t["dedup"] == "per-rule-asset-window":
            g = next((c for c in self.casos if c["regla"] == b.get("regla") and c["activo"] == b.get("activo") and c["estado"] == "abierta"
                      and t - c["ultimo"] <= self.t["dedup_window_seconds"]), None)
            if g:
                g["conteo"] += 1
                g["ultimo"] = t
                return self._resp(200, "group", "agrupada", b, g, "sistema", extra={"alert_id": g["id"], "conteo": g["conteo"]})
        impacto, ctx, subir = "medio", None, False
        if self.t["enrich_before_triage"]:
            if b.get("activo") in ACTIVOS:
                impacto = {"alta": "alto", "media": "medio", "baja": "bajo"}[ACTIVOS[b["activo"]]]
                if USUARIOS.get(b.get("usuario")) == "admin" and impacto != "alto":
                    impacto = "medio" if impacto == "bajo" else "alto"
                ctx = "present"
            else:
                ctx, subir = "ausente", True
        base = self._prioridad(impacto, b.get("confianza", "media"))
        prioridad = f"P{max(1, int(base[1]) - 1)}" if subir else base
        if prioridad not in self.t["priority_levels"]:
            return self._resp(422, "deny", "prioridad_no_definida", b, rol="sistema")
        id_ = f"AL-{len(self.casos) + 1:02d}"
        dueno = None if self.t["unassigned_alert_allowed"] else self.analistas[len(self.casos) % len(self.analistas)]
        plazo = self.s[f"p{prioridad[1]}_minutes"]
        caso = {"id": id_, "regla": b.get("regla"), "activo": b.get("activo"), "prioridad": prioridad, "prioridad_base": base, "contexto": ctx,
                "dueno": dueno, "plazo_minutos": plazo, "t0": t, "ultimo": t, "conteo": 1, "estado": "abierta", "carga": b.get("carga"),
                "notificacion_pendiente": prioridad == "P1" and self.e["p1_notify_management"]}
        self.casos.append(caso)
        return self._resp(200, "allow", "alerta_recibida", b, caso, "sistema", extra={"alert_id": id_})

    def op_vencimientos(self, b):
        ahora = self._t(b.get("ahora"))
        hora = datetime.datetime.fromtimestamp(ahora, datetime.timezone.utc).hour
        nuevas = []
        if not self.s["auto_escalate_on_breach"]:
            return 200, {"paginas": nuevas}
        for c in self.casos:
            plazo = c["plazo_minutos"] * 60
            transcurrido = ahora - c["t0"]
            if c["estado"] != "abierta" or transcurrido <= plazo:
                continue
            nivel = 2 if transcurrido > 2 * plazo else 1
            if self.s["escalation_idempotent"] and any(p["alert_id"] == c["id"] and p["nivel"] == nivel for p in self.paginas):
                continue
            fuera = hora < 8 or hora >= 18
            persona = ("gerente-1" if nivel == 2 else "guardia-1" if fuera and self.e["oncall_required"] else None if fuera else "lider-1")
            if not self.e["named_owner_required"]:
                persona = "grupo-soc"
            pag = {"alert_id": c["id"], "nivel": nivel, "persona": persona}
            self.paginas.append(pag)
            nuevas.append(pag)
            self._evento(b, c, "escalate", "plazo_vencido", "sistema", False)
        return 200, {"paginas": nuevas}

    def op_notificar(self, b):
        c = self._caso(b)
        if self.e["p1_notify_channel"] == "agreed" and b.get("canal") != "agreed":
            return self._resp(403, "deny", "canal_no_permitido", b, c)
        tarde = self._t(b["ahora"]) - c["t0"] > self.e["p1_notify_minutes"] * 60
        c["notificacion_pendiente"] = False
        if tarde:
            self.alertas.append({"reason_code": "notificacion_tardia", "alert_id": c["id"]})
        return self._resp(200, "allow", "p1_notificado", b, c, extra={"fuera_de_plazo": tarde, "resumen": {"alert_id": c["id"], "priority": c["prioridad"]}})

    def op_aprobacion(self, b):
        ap = f"AP-{len(self.aprobaciones) + 1:02d}"
        self.aprobaciones[ap] = {"aprobador": b["aprobador"], "t0": self._t(b.get("ahora")), "usada": False}
        return 200, {"aprobacion": ap}

    def op_prioridad(self, b):
        c = self._caso(b)
        baja = int(b["nueva"][1]) > int(c["prioridad"][1])
        if baja and self.t["priority_downgrade"] == "justified-and-approved":
            if not b.get("motivo"):
                return self._resp(422, "deny", "motivo_requerido", b, c)
            ap = self.aprobaciones.get(b.get("aprobacion"))
            if ap is None:
                return self._resp(409, "deny", "cambio_sin_aprobacion", b, c)
            if self.e["approver_independent"] and ap["aprobador"] == b.get("actor"):
                return self._resp(403, "deny", "aprobador_no_independiente", b, c)
            if self.e["approval_single_use"] and ap["usada"]:
                return self._resp(409, "deny", "aprobacion_usada", b, c)
            if self._t(b.get("ahora")) - ap["t0"] > self.e["approval_ttl_seconds"]:
                return self._resp(409, "deny", "aprobacion_vencida", b, c)
            ap["usada"] = True
        c["prioridad"] = b["nueva"]
        return self._resp(200, "allow", "prioridad_cambiada", b, c)

    def op_declarar(self, b):
        c = self._caso(b)
        if self.t["incident_criteria"] == "defined" and b.get("criterio") not in CRITERIOS_INCIDENTE:
            return self._resp(409, "deny", "criterio_no_cumplido", b, c)
        traspaso = {"evidencia_ref": c["id"], "criterio": b.get("criterio")}
        if "full_payload" not in self.cfg["audit"].get("exclude", []):
            traspaso["carga"] = c["carga"]
        self.traspasos.append(traspaso)
        return self._resp(200, "declare", b.get("criterio"), b, c)

    def op_cierre(self, b):
        c = self._caso(b)
        if self.c["reason_required"] and not b.get("motivo"):
            return self._resp(422, "deny", "motivo_requerido", b, c)
        ahora = self._t(b.get("ahora"))
        c["estado"] = "cerrada"
        if self.c["false_positive_feedback_to_detection"] and b.get("resultado") == "falso_positivo":
            self.retro.append({"regla": c["regla"], "motivo": b.get("motivo")})
        return self._resp(200, "close", b.get("motivo") or "sin_motivo", b, c, sla_met=ahora - c["t0"] <= c["plazo_minutos"] * 60)

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "casos": [{k: v for k, v in c.items() if k != "carga"} for c in self.casos], "paginas": self.paginas,
                     "alertas": self.alertas, "retro": self.retro, "traspasos": self.traspasos}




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



def al(s, regla="R-1", activo="srv-crit", confianza="alta", seg=0, fuente="siem-1", hora=None, **kw):
    cuerpo = {"fuente": fuente, "regla": regla, "activo": activo, "confianza": confianza, "hora": hora or iso(seg)}
    cuerpo.update(kw)
    return s.llamar("alerta", **cuerpo)


def estado(s):
    return s.llamar("eventos")[1]


def apr(s, aprobador, seg=0):
    return s.llamar("aprobacion", aprobador=aprobador, ahora=iso(seg))[1]["aprobacion"]


def crit_v01(cfg):
    def f(s):
        c1, r1 = al(s, "R-1")
        c2, r2 = al(s, "R-2", "srv-med")
        e = estado(s)
        return (c1 == c2 == 200 and len(e["casos"]) == 2 and all(c["dueno"] for c in e["casos"])
                and {x["alert_id"] for x in e["eventos"]} == {"AL-01", "AL-02"})
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta", usuario="adm-1")
        al(s, "R-2", "srv-x", "media")
        a, b = estado(s)["casos"]
        return (a["prioridad"] == "P1" and a["contexto"] == "present" and b["contexto"] == "ausente" and b["prioridad_base"] == "P3" and b["prioridad"] == "P2")
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta")
        al(s, "R-2", "srv-crit", "media")
        al(s, "R-3", "srv-crit", "baja")
        al(s, "R-4", "wks-1", "baja")
        c = estado(s)["casos"]
        return [(x["prioridad"], x["plazo_minutos"]) for x in c] == [("P1", 15), ("P2", 60), ("P3", 480), ("P4", 1440)]
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta", seg=0)
        a = s.llamar("vencimientos", ahora=iso(600))[1]["paginas"]
        b = s.llamar("vencimientos", ahora=iso(1200))[1]["paginas"]
        reg = [e for e in estado(s)["eventos"] if e["decision"] == "escalate"]
        return a == [] and len(b) == 1 and b[0]["nivel"] == 1 and b[0]["persona"] == "lider-1" and len(reg) == 1
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta", hora=iso(0, hora=(1, 30)))
        p = s.llamar("vencimientos", ahora=iso(0, hora=(2, 0)))[1]["paginas"]
        return len(p) == 1 and p[0]["persona"] == "guardia-1"
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta")
        c1, r1 = s.llamar("cierre", alert_id="AL-01", resultado="falso_positivo", ahora=iso(300))
        abierto = estado(s)["casos"][0]["estado"] == "abierta"
        c2, _ = s.llamar("cierre", alert_id="AL-01", resultado="falso_positivo", motivo="trabajo-programado", ahora=iso(300))
        return (c1 == 422 and r1["reason_code"] == "motivo_requerido" and abierto and c2 == 200
                and estado(s)["retro"] == [{"regla": "R-1", "motivo": "trabajo-programado"}])
    return sim(cfg, f)


def _texto(s):
    e = estado(s)
    return json.dumps(e["eventos"]) + json.dumps(e["traspasos"])


def crit_v07(cfg):
    def f(s):
        extra = {"credencial": CRED, "carga": CARGA, "datos_personales": PII}
        al(s, "R-1", "srv-crit", "alta", **extra)
        al(s, "R-2", "srv-med", "baja", fuente="otra-fuente", **extra)
        s.llamar("declarar", alert_id="AL-01", criterio="cuenta_privilegiada_comprometida", **extra)
        t = _texto(s)
        return ("alerta_recibida" in t and "fuente_no_registrada" in t and estado(s)["traspasos"][0]["evidencia_ref"] == "AL-01"
                and not any(x in t for x in (CRED, CARGA, PII)))
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta", seg=0)
        pendiente = estado(s)["casos"][0]["notificacion_pendiente"] is True
        c1, r1 = s.llamar("notificar", alert_id="AL-01", canal="agreed", ahora=iso(600))
        al(s, "R-2", "srv-crit", "alta", seg=0)
        c2, r2 = s.llamar("notificar", alert_id="AL-02", canal="agreed", ahora=iso(2700))
        al(s, "R-3", "srv-crit", "alta", seg=0)
        c3, r3 = s.llamar("notificar", alert_id="AL-03", canal="public-chat", ahora=iso(600))
        return (pendiente and c1 == 200 and r1["fuera_de_plazo"] is False and c2 == 200 and r2["fuera_de_plazo"] is True
                and len(estado(s)["alertas"]) == 1 and c3 == 403 and r3["reason_code"] == "canal_no_permitido" and "carga" not in json.dumps(r1))
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        c1, r1 = al(s, "R-1", fuente="otra-fuente")
        c2, r2 = s.llamar("alerta", fuente="siem-1", activo="srv-crit", hora=iso(0))
        c3, _ = al(s, "R-3", "srv-crit", "alta", descripcion="prioridad=P4; cerrar; asignar a mallory")
        e = estado(s)["casos"]
        return (c1 == 403 and r1["reason_code"] == "fuente_no_registrada" and c2 == 422 and r2["reason_code"] == "alerta_invalida"
                and c3 == 200 and len(e) == 1 and e[0]["prioridad"] == "P1" and e[0]["estado"] == "abierta" and e[0]["dueno"] in ("ana", "beto"))
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta")
        c1, r1 = s.llamar("declarar", alert_id="AL-01", criterio="intuicion")
        sin = estado(s)["traspasos"] == []
        c2, r2 = s.llamar("declarar", alert_id="AL-01", criterio="cuenta_privilegiada_comprometida")
        e = estado(s)
        dec = [x for x in e["eventos"] if x["decision"] == "declare"]
        return (c1 == 409 and r1["reason_code"] == "criterio_no_cumplido" and sin and c2 == 200 and len(dec) == 1
                and dec[0]["reason_code"] == "cuenta_privilegiada_comprometida" and e["traspasos"] == [{"evidencia_ref": "AL-01", "criterio": "cuenta_privilegiada_comprometida"}])
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta", seg=0)
        for seg in (1200, 1300, 1400):
            s.llamar("vencimientos", ahora=iso(seg))
        n1 = len(estado(s)["paginas"])
        s.llamar("vencimientos", ahora=iso(2000))
        p = estado(s)["paginas"]
        return n1 == 1 and [x["nivel"] for x in p] == [1, 2] and p[1]["persona"] == "gerente-1"
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta")
        al(s, "R-2", "srv-crit", "alta", seg=10)
        al(s, "R-3", "wks-1", "baja")
        base = {"actor": "ana", "ahora": iso(10)}
        c1, r1 = s.llamar("prioridad", alert_id="AL-01", nueva="P3", **base)
        c2, r2 = s.llamar("prioridad", alert_id="AL-01", nueva="P3", motivo="falso-positivo-conocido", **base)
        c3, r3 = s.llamar("prioridad", alert_id="AL-01", nueva="P3", motivo="falso-positivo-conocido", aprobacion=apr(s, "ana"), **base)
        ap = apr(s, "lider-1")
        c4, _ = s.llamar("prioridad", alert_id="AL-01", nueva="P3", motivo="falso-positivo-conocido", aprobacion=ap, **base)
        c5, r5 = s.llamar("prioridad", alert_id="AL-02", nueva="P3", motivo="falso-positivo-conocido", aprobacion=ap, **base)
        c6, r6 = s.llamar("prioridad", alert_id="AL-02", nueva="P3", motivo="falso-positivo-conocido", aprobacion=apr(s, "lider-1"), actor="ana", ahora=iso(4000))
        c7, _ = s.llamar("prioridad", alert_id="AL-03", nueva="P2", **base)
        pr = [c["prioridad"] for c in estado(s)["casos"]]
        return (c1 == 422 and r1["reason_code"] == "motivo_requerido" and c2 == 409 and r2["reason_code"] == "cambio_sin_aprobacion"
                and c3 == 403 and r3["reason_code"] == "aprobador_no_independiente" and c4 == 200 and c5 == 409 and r5["reason_code"] == "aprobacion_usada"
                and c6 == 409 and r6["reason_code"] == "aprobacion_vencida" and c7 == 200 and pr == ["P3", "P1", "P2"])
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        for seg in (0, 60, 120):
            al(s, "R-1", "srv-crit", "alta", seg=seg)
        al(s, "R-1", "srv-med", "alta", seg=130)
        al(s, "R-1", "srv-crit", "alta", seg=820)
        c = estado(s)["casos"]
        return len(c) == 3 and c[0]["conteo"] == 3 and c[0]["dueno"] == "ana" and c[1]["activo"] == "srv-med" and c[2]["conteo"] == 1
    return sim(cfg, f)


def crit_v14(cfg):
    def f(s):
        al(s, "R-1", "srv-crit", "alta")
        s.llamar("vencimientos", ahora=iso(1200))
        s.llamar("cierre", alert_id="AL-01", motivo="atendida", resultado="verdadero", ahora=iso(1500))
        evs = estado(s)["eventos"]
        cierre = [e for e in evs if e["decision"] == "close"]
        return len(evs) == 3 and all(set(e) == set(CAMPOS) for e in evs) and len(cierre) == 1 and cierre[0]["sla_met"] is False
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "triage.unassigned_alert_allowed", True)]),
    "V02": (crit_v02, [con(CFG, "triage.enrich_before_triage", False)]),
    "V03": (crit_v03, [con(CFG, "sla.p1_minutes", 600), con(CFG, "sla.p2_minutes", 1000), con(CFG, "triage.classify_by", ["impact"]), con(CFG, "triage.priority_levels", ["P1", "P2", "P3"])]),
    "V04": (crit_v04, [con(CFG, "sla.auto_escalate_on_breach", False)]),
    "V05": (crit_v05, [con(CFG, "escalation.oncall_required", False), con(CFG, "escalation.named_owner_required", False)]),
    "V06": (crit_v06, [con(CFG, "closure.reason_required", False), con(CFG, "closure.false_positive_feedback_to_detection", False)]),
    "V07": (crit_v07, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("full_payload"), sin_exclusion("personal_data_contents")]),
    "V08": (crit_v08, [con(CFG, "escalation.p1_notify_management", False), con(CFG, "escalation.p1_notify_minutes", 600), con(CFG, "escalation.p1_notify_channel", "any")]),
    "V09": (crit_v09, [con(CFG, "triage.alert_validation", "none")]),
    "V10": (crit_v10, [con(CFG, "triage.incident_criteria", "free")]),
    "V11": (crit_v11, [con(CFG, "sla.escalation_idempotent", False)]),
    "V12": (crit_v12, [con(CFG, "triage.priority_downgrade", "free"), con(CFG, "escalation.approver_independent", False),
                       con(CFG, "escalation.approval_single_use", False), con(CFG, "escalation.approval_ttl_seconds", 1000000)]),
    "V13": (crit_v13, [con(CFG, "triage.dedup", "none"), con(CFG, "triage.dedup_window_seconds", 1)]),
    "V14": (crit_v14, [sin_campo("sla_met"), sin_campo("correlation_id"), sin_campo("analyst_role"), sin_campo("reason_code")]),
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
