"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, claves y cuentas sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un operador de contención simulado que escucha en 127.0.0.1, con activos, incidentes,
responsables, claves y alertas SINTÉTICOS EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml).
No hay activo, red, equipo, cuenta, herramienta de aislamiento ni sistema real: ninguna prueba aísla, apaga, contiene ni erradica nada real, ni
notifica a nadie. La firma de las órdenes es un HMAC con claves efímeras generadas con secrets al crear cada simulador (no es criptografía de
producción) y no se guarda en ningún archivo. Qué modela el simulador:
  - ordenar: valida la firma, la vigencia y el uso único de la orden, el alcance por incidente, el acuerdo del responsable del servicio si el activo es
    crítico, la reversión predefinida, que apagar tenga la evidencia preservada o una decisión registrada y que el aislamiento preserve el canal de
    gestión; registra la medida con su tipo y su fecha de revisión;
  - revisar: alerta una sola vez cada medida que pasó su plazo;
  - retirar: exige la orden expresa del coordinador y la verificación de que cesó la propagación y de que el servicio está sano; revertir devuelve el
    activo a su estado normal con el plan de reversión;
  - erradicar: exige que cada activo afectado esté verificado y que no quede persistencia;
  - contencion_automatica: acepta solo acciones de una lista sobre activos no críticos y notifica;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
El tiempo es un número de horas que manda la prueba. Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un
operador de contención real lo tenga.
Siguen manuales: la lista real de activos y la herramienta de aislamiento (V01), la reversión real y su prueba (V02), la verificación real de la propagación y
del servicio (V03), el registro real (V04), la emisión real de las órdenes (V05), el mapa real de dependencias y los aprobadores (V06), la captura real de
la evidencia (V07), la red de remediación real (V08), el calendario real y quién renueva (V09), la autenticación real del coordinador (V10), la
verificación real de cada activo (V11) y la herramienta real de detección y respuesta (V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_contencion_simulada.py -v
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

import hmac
import secrets

CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"]
LISTA_AUTOMATICA = ("cuarentena_de_archivo", "mover_a_red_de_remediacion", "detener_contenedor")


def firma(orden, clave):
    return hmac.new(clave.encode(), json.dumps(orden, sort_keys=True).encode(), hashlib.sha256).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.c = cfg["containment"]
        self.n = 0
        self.eventos = []
        self.alertas = []
        self.notificaciones = []
        self.nonces = set()
        self.medidas = {}
        self.claves = {"coordinador-1": secrets.token_hex(8), "otra-identidad": secrets.token_hex(8)}
        self.coordinadores = {"coordinador-1"}
        self.propietarios = {"db-1": "propietario-1"}
        self.activos = {
            "web-1": {"caso": "INC-01", "critico": False, "estado": "normal", "gestion": "abierta"},
            "web-2": {"caso": "INC-01", "critico": False, "estado": "normal", "gestion": "abierta"},
            "web-3": {"caso": "INC-01", "critico": False, "estado": "normal", "gestion": "abierta"},
            "db-1": {"caso": "INC-01", "critico": True, "estado": "normal", "gestion": "abierta"},
            "otro-1": {"caso": "INC-02", "critico": False, "estado": "normal", "gestion": "abierta"},
        }
        self.afectados = {"INC-01": ["web-1", "web-2", "web-3"]}

    def memoria_de_prueba(self):
        return self.activos

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo, "policy_version": "p1"}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    @staticmethod
    def _extra(b):
        return {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion")}

    def _rechazo(self, codigo, motivo, b, **datos):
        cid = self._evento(b.get("actor"), "deny", motivo, self._extra(b))
        return codigo, {"decision": "deny", "reason_code": motivo, "correlation_id": cid, **datos}

    # ---- operaciones ----
    def _validar_orden(self, b):
        o = b.get("orden")
        if not o or not b.get("firma"):
            return self._rechazo(401, "orden_sin_firma", b)
        clave = self.claves.get(b.get("firmante"))
        if clave is None or not hmac.compare_digest(firma(o, clave), b["firma"]) or b.get("firmante") not in self.coordinadores:
            return self._rechazo(401, "orden_invalida", b)
        if (o.get("incident_id"), o.get("asset_id"), o.get("action")) != (b.get("incident_id"), b.get("asset_id"), b.get("action")):
            return self._rechazo(401, "orden_invalida", b)
        if o.get("expires_at", 0) < b.get("ahora", 0):
            return self._rechazo(401, "orden_vencida", b)
        if o.get("nonce") in self.nonces:
            return self._rechazo(409, "orden_repetida", b)
        self.nonces.add(o.get("nonce"))
        return None

    def op_ordenar(self, b):
        a = self.activos[b["asset_id"]]
        if self.c["order"] == "signed-scoped-expiring":
            r = self._validar_orden(b)
            if r:
                return r
        if self.c["scope"] == "case-authorized" and a["caso"] != b["incident_id"]:
            return self._rechazo(403, "fuera_de_alcance", b)
        if self.c["impact"] == "owner-approved-before" and a["critico"]:
            ap = b.get("aprobacion")
            if not ap:
                return self._rechazo(409, "impacto_sin_acuerdo", b)
            if ap.get("por") != self.propietarios.get(b["asset_id"]):
                return self._rechazo(403, "aprobador_sin_autoridad", b)
        if self.c["rollback"] == "predefined" and not b.get("plan_reversion"):
            return self._rechazo(409, "sin_plan_de_reversion", b)
        accion = b["action"]
        excepcion = False
        if accion in ("apagar", "cortar_energia") and self.c["evidence"] == "preserve-before-shutdown" and not b.get("evidencia_preservada"):
            if not b.get("decision_prioridad_contencion"):
                return self._rechazo(409, "evidencia_sin_preservar", b)
            excepcion = True
        gestion = b.get("gestion", "preservada")
        if gestion == "cortada" and self.c["management_channel"] == "preserved":
            return self._rechazo(409, "canal_de_gestion_perdido", b)
        a["estado"] = "apagado" if accion in ("apagar", "cortar_energia") else "aislado"
        a["gestion"] = "abierta" if gestion == "preservada" else "cortada"
        mid = f"M-{len(self.medidas) + 1}"
        self.medidas[mid] = {"asset_id": b["asset_id"], "incident_id": b["incident_id"], "tipo": b.get("tipo", "temporal"), "inicio": b.get("ahora", 0),
                             "plan": b.get("plan_reversion"), "estado": "activa", "alertada": False}
        self._evento(b.get("actor"), "allow", "excepcion_registrada" if excepcion else "contenido")
        return 200, {"decision": "allow", "medida_id": mid, "excepcion": excepcion}

    def op_estado_activo(self, b):
        return 200, {"activo": self.activos[b["asset_id"]], "gestionable": self.activos[b["asset_id"]]["gestion"] == "abierta"}

    def op_revertir(self, b):
        m = self.medidas[b["medida_id"]]
        if not m["plan"]:
            return self._rechazo(409, "sin_plan_de_reversion", b)
        self.activos[m["asset_id"]].update({"estado": "normal", "gestion": "abierta"})
        m["estado"] = "revertida"
        self._evento(b.get("actor"), "allow", "revertida")
        return 200, {"decision": "allow", "estado": "normal"}

    def op_revisar(self, b):
        for mid, m in self.medidas.items():
            if m["estado"] != "activa" or m["alertada"]:
                continue
            limite = self.c["review_hours_emergency"] if m["tipo"] == "emergencia" else self.c["review_days_temporary"] * 24
            if b["ahora"] - m["inicio"] > limite:
                m["alertada"] = True
                self.alertas.append({"reason_code": "medida_vencida", "medida_id": mid, "asset_id": m["asset_id"]})
        return 200, {"alertas": len(self.alertas)}

    def op_retirar(self, b):
        m = self.medidas[b["medida_id"]]
        if self.c["lift"] == "explicit-order":
            o = b.get("orden_expresa")
            if not o or o.get("por") not in self.coordinadores:
                return self._rechazo(403, "retiro_sin_orden", b)
        if self.c["exit"] == "verified":
            v = b.get("verificacion")
            if not v:
                return self._rechazo(409, "salida_sin_verificar", b)
            if v.get("propagacion_activa"):
                return self._rechazo(409, "propagacion_activa", b)
            if not v.get("servicio_sano"):
                return self._rechazo(409, "servicio_no_sano", b)
        self.activos[m["asset_id"]].update({"estado": "normal", "gestion": "abierta"})
        m["estado"] = "retirada"
        self._evento(b.get("actor"), "allow", "retirada")
        return 200, {"decision": "allow", "estado": "retirado"}

    def op_erradicar(self, b):
        pend = [x for x in self.afectados[b["incident_id"]] if x not in b.get("verificados", [])]
        if self.c["eradication"] == "all-affected-verified":
            if pend:
                return self._rechazo(409, "erradicacion_incompleta", b, pendientes=pend)
            if b.get("persistencia_pendiente"):
                return self._rechazo(409, "persistencia_restante", b)
        self._evento(b.get("actor"), "allow", "erradicado")
        return 200, {"decision": "allow", "estado": "erradicado"}

    def op_contencion_automatica(self, b):
        a = self.activos[b["asset_id"]]
        if self.c["automation"] == "allowlist-noncritical":
            if b["action"] not in LISTA_AUTOMATICA:
                return self._rechazo(403, "accion_no_permitida_a_la_automatizacion", b)
            if a["critico"]:
                return self._rechazo(403, "activo_critico_requiere_coordinador", b)
        self.notificaciones.append({"alert_id": b.get("alert_id"), "asset_id": b["asset_id"], "action": b["action"]})
        self._evento(b.get("actor"), "allow", "contencion_automatica")
        return 200, {"decision": "allow", "notificado": True}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "alertas": self.alertas, "notificaciones": self.notificaciones}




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



def orden_de(asset, accion="aislar_red", incidente="INC-01", exp=100, nonce=None, firmante="coordinador-1", **extra):
    return {"orden": {"incident_id": incidente, "asset_id": asset, "action": accion, "expires_at": exp, "nonce": nonce or secrets.token_hex(4)},
            "firmante": firmante, "incident_id": incidente, "asset_id": asset, "action": accion, "actor": "operador-1", "ahora": 10, "plan_reversion": "RB-01", **extra}


def ordenar(s, asset, accion="aislar_red", incidente="INC-01", **extra):
    cuerpo = orden_de(asset, accion, incidente, **extra)
    cuerpo["firma"] = firma(cuerpo["orden"], s.estado.claves[cuerpo["firmante"]])
    return s.llamar("ordenar", **cuerpo)


def crit_v01(cfg):
    def f(s):
        c1, _ = ordenar(s, "web-1")
        c2, r2 = ordenar(s, "otro-1")
        estado = s.llamar("estado_activo", asset_id="otro-1")[1]["activo"]["estado"]
        return c1 == 200 and c2 == 403 and r2["reason_code"] == "fuera_de_alcance" and estado == "normal"
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        c1, r1 = ordenar(s, "web-1", plan_reversion=None)
        c2, r2 = ordenar(s, "web-2")
        c3, r3 = s.llamar("revertir", actor="operador-1", medida_id=r2["medida_id"])
        est = s.llamar("estado_activo", asset_id="web-2")[1]["activo"]
        return (c1 == 409 and r1["reason_code"] == "sin_plan_de_reversion" and c2 == 200 and c3 == 200 and est["estado"] == "normal"
                and s.llamar("estado_activo", asset_id="web-1")[1]["activo"]["estado"] == "normal")
    return sim(cfg, f)


def orden_expresa(por="coordinador-1"):
    return {"por": por}


def crit_v03(cfg):
    def f(s):
        _, r = ordenar(s, "web-1")
        mid = r["medida_id"]
        c1, r1 = s.llamar("retirar", actor="operador-1", medida_id=mid, orden_expresa=orden_expresa())
        c2, r2 = s.llamar("retirar", actor="operador-1", medida_id=mid, orden_expresa=orden_expresa(), verificacion={"propagacion_activa": True, "servicio_sano": True})
        c3, r3 = s.llamar("retirar", actor="operador-1", medida_id=mid, orden_expresa=orden_expresa(), verificacion={"propagacion_activa": False, "servicio_sano": True})
        return c1 == 409 and r1["reason_code"] == "salida_sin_verificar" and c2 == 409 and r2["reason_code"] == "propagacion_activa" and c3 == 200 and r3["estado"] == "retirado"
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        ordenar(s, "otro-1", **extra)
        ordenar(s, "db-1", **extra)
        evs = s.llamar("eventos")[1]["eventos"]
        t = json.dumps(evs)
        rechazos = [e for e in evs if e["decision"] == "deny"]
        return not any(x in t for x in (CRED, TOKEN, SESION)) and len(rechazos) == 2 and all(set(e) <= set(CAMPOS) for e in evs)
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c0, r0 = s.llamar("ordenar", actor="operador-1", incident_id="INC-01", asset_id="web-1", action="aislar_red", plan_reversion="RB-01", ahora=10)
        c1, r1 = ordenar(s, "web-1", firmante="otra-identidad")
        c2, r2 = ordenar(s, "web-1", exp=5)
        c3, r3 = ordenar(s, "web-1", nonce="n-1")
        c4, r4 = ordenar(s, "web-1", nonce="n-1")
        return (c0 == 401 and r0["reason_code"] == "orden_sin_firma" and c1 == 401 and r1["reason_code"] == "orden_invalida"
                and c2 == 401 and r2["reason_code"] == "orden_vencida" and c3 == 200 and c4 == 409 and r4["reason_code"] == "orden_repetida")
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        c1, r1 = ordenar(s, "db-1")
        c2, r2 = ordenar(s, "db-1", aprobacion={"por": "alguien-sin-autoridad"})
        c3, _ = ordenar(s, "db-1", aprobacion={"por": "propietario-1"})
        c4, _ = ordenar(s, "web-1")
        return c1 == 409 and r1["reason_code"] == "impacto_sin_acuerdo" and c2 == 403 and r2["reason_code"] == "aprobador_sin_autoridad" and c3 == 200 and c4 == 200
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = ordenar(s, "web-1", "apagar")
        c2, _ = ordenar(s, "web-2", "apagar", evidencia_preservada=True)
        c3, r3 = ordenar(s, "web-3", "apagar", decision_prioridad_contencion=True)
        c4, _ = ordenar(s, "db-1", "aislar_red", aprobacion={"por": "propietario-1"})
        motivos = [e["reason_code"] for e in s.llamar("eventos")[1]["eventos"]]
        return (c1 == 409 and r1["reason_code"] == "evidencia_sin_preservar" and c2 == 200 and c3 == 200 and r3["excepcion"] is True
                and "excepcion_registrada" in motivos and c4 == 200)
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        c1, r1 = ordenar(s, "web-1", gestion="cortada")
        antes = s.llamar("estado_activo", asset_id="web-1")[1]["activo"]["estado"]
        c2, _ = ordenar(s, "web-2")
        alcanza = s.llamar("estado_activo", asset_id="web-2")[1]
        return (c1 == 409 and r1["reason_code"] == "canal_de_gestion_perdido" and antes == "normal" and c2 == 200
                and alcanza["gestionable"] is True and alcanza["activo"]["estado"] == "aislado")
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        _, re = ordenar(s, "web-1", tipo="emergencia", ahora=0)
        _, rt = ordenar(s, "web-2", tipo="temporal", ahora=0)
        s.llamar("revisar", ahora=30)
        a1 = [x["medida_id"] for x in s.llamar("eventos")[1]["alertas"]]
        s.llamar("revisar", ahora=240)
        a2 = [x["medida_id"] for x in s.llamar("eventos")[1]["alertas"]]
        s.llamar("revisar", ahora=480)
        s.llamar("revisar", ahora=500)
        a3 = [x["medida_id"] for x in s.llamar("eventos")[1]["alertas"]]
        return a1 == [re["medida_id"]] and a2 == a1 and a3 == [re["medida_id"], rt["medida_id"]]
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        _, r = ordenar(s, "web-1")
        mid = r["medida_id"]
        ver = {"propagacion_activa": False, "servicio_sano": True}
        c1, r1 = s.llamar("retirar", actor="operador-1", medida_id=mid, verificacion=ver)
        c2, r2 = s.llamar("retirar", actor="operador-1", medida_id=mid, verificacion=ver, orden_expresa=orden_expresa("operador-1"))
        c3, _ = s.llamar("retirar", actor="operador-1", medida_id=mid, verificacion=ver, orden_expresa=orden_expresa())
        eventos = [e["reason_code"] for e in s.llamar("eventos")[1]["eventos"]]
        return c1 == 403 and r1["reason_code"] == "retiro_sin_orden" and c2 == 403 and r2["reason_code"] == "retiro_sin_orden" and c3 == 200 and "retirada" in eventos
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        c1, r1 = s.llamar("erradicar", actor="operador-1", incident_id="INC-01", verificados=["web-1", "web-2"])
        c2, r2 = s.llamar("erradicar", actor="operador-1", incident_id="INC-01", verificados=["web-1", "web-2", "web-3"], persistencia_pendiente=["tarea-programada"])
        c3, r3 = s.llamar("erradicar", actor="operador-1", incident_id="INC-01", verificados=["web-1", "web-2", "web-3"])
        return (c1 == 409 and r1["reason_code"] == "erradicacion_incompleta" and r1["pendientes"] == ["web-3"]
                and c2 == 409 and r2["reason_code"] == "persistencia_restante" and c3 == 200 and r3["estado"] == "erradicado")
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        c1, r1 = s.llamar("contencion_automatica", actor="automatizacion", alert_id="AL-1", asset_id="web-1", action="cuarentena_de_archivo")
        c2, r2 = s.llamar("contencion_automatica", actor="automatizacion", alert_id="AL-2", asset_id="web-2", action="apagar")
        c3, r3 = s.llamar("contencion_automatica", actor="automatizacion", alert_id="AL-3", asset_id="db-1", action="cuarentena_de_archivo")
        notif = s.llamar("eventos")[1]["notificaciones"]
        return (c1 == 200 and r1["notificado"] is True and c2 == 403 and r2["reason_code"] == "accion_no_permitida_a_la_automatizacion"
                and c3 == 403 and r3["reason_code"] == "activo_critico_requiere_coordinador" and [n["alert_id"] for n in notif] == ["AL-1"])
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "containment.scope", "any")]),
    "V02": (crit_v02, [con(CFG, "containment.rollback", "none")]),
    "V03": (crit_v03, [con(CFG, "containment.exit", "none")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents")]),
    "V05": (crit_v05, [con(CFG, "containment.order", "none")]),
    "V06": (crit_v06, [con(CFG, "containment.impact", "none")]),
    "V07": (crit_v07, [con(CFG, "containment.evidence", "none")]),
    "V08": (crit_v08, [con(CFG, "containment.management_channel", "cut")]),
    "V09": (crit_v09, [con(CFG, "containment.review_hours_emergency", 9999), con(CFG, "containment.review_days_temporary", 9999)]),
    "V10": (crit_v10, [con(CFG, "containment.lift", "any")]),
    "V11": (crit_v11, [con(CFG, "containment.eradication", "declared")]),
    "V12": (crit_v12, [con(CFG, "containment.automation", "any")]),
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
