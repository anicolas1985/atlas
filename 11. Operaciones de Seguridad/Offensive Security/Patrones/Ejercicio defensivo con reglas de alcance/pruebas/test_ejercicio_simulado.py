"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y valores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un motor de gobierno de ejercicio simulado que escucha en 127.0.0.1, con
ejercicios, objetivos, cuentas, aprobaciones, hallazgos y evidencia sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes
defectuosas (un valor relajado de config.yaml). El simulador solo decide si una acción SE PERMITIRÍA o se rechazaría según las reglas: no ejecuta
ninguna acción, no escanea, no ataca, no abre conexiones salientes y no contacta ningún sistema, red ni endpoint real; los objetivos son nombres
sintéticos. Qué modela el simulador:
  - solicitud: crea un ejercicio solo con autorización escrita, una autoridad ajena al equipo, un alcance explícito y una ventana acotada;
  - aviso y parada: la primera acción exige el aviso a la defensa; la parada detiene el ejercicio y solo una aprobación de la autoridad lo reanuda;
  - accion: decide si una acción se permitiría según el estado del ejercicio, la ventana, las acciones prohibidas y el alcance;
  - aprobacion, alcance y reanudar: una aprobación sirve una sola vez, vence y no puede ser de un miembro del equipo;
  - hallazgo: un hallazgo crítico se notifica por un canal cifrado y dentro del plazo (si no, alerta);
  - evidencia, retencion y cierre: la evidencia se guarda cifrada (un resumen en lugar del contenido), se lee solo con ciertos roles, se elimina al
    vencer la retención y el cierre exige retirar las cuentas de prueba con una verificación ajena al equipo;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un ejercicio real lo cumpla.
Siguen manuales: la validez legal de la autorización (V01), que los sistemas reales de la lista correspondan al alcance firmado (V02), la
independencia real de la autoridad (V03), la disponibilidad real del contacto de parada y del SOC (V04), el bloqueo real de las acciones
prohibidas en las herramientas (V05), el cifrado y los permisos reales del repositorio (V06), la verificación real de cuentas, herramientas y
datos copiados (V07), la eliminación real (V08), el proceso real de aprobación (V09, V13), el registro real (V10, V11) y el canal real de los
hallazgos (V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_ejercicio_simulado.py -v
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
PII = "dato-personal-sintetico-0002"
SECRETO = "hallazgo-sintetico-0003"
CAMPOS = ["timestamp", "exercise_id", "actor_role", "action_class", "target_ref", "in_scope", "decision", "reason_code", "correlation_id"]
BASE = datetime.datetime(2030, 1, 5, 10, 0, 0, tzinfo=datetime.timezone.utc)


def iso(seg=0, dias=0):
    return (BASE + datetime.timedelta(seconds=seg, days=dias)).strftime("%Y-%m-%dT%H:%M:%SZ")


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.a, self.r, self.c, self.e = cfg["authorization"], cfg["rules"], cfg["communication"], cfg["evidence"]
        self.n = 0
        self.eventos = []
        self.alertas = []
        self.ejercicios = {}
        self.aprobaciones = {}
        self.evidencia = {}
        self.equipo = {"ana", "beto"}

    def memoria_de_prueba(self):
        return self.equipo

    def _t(self, b):
        return datetime.datetime.fromisoformat((b.get("ahora") or iso(0)).replace("Z", "+00:00")).timestamp()

    # ---- eventos de auditoría y respuestas ----
    def _evento(self, b, decision, motivo, en_alcance=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        actor = b.get("actor") or b.get("solicitante") or b.get("contacto") or b.get("aprobador") or b.get("verificador")
        campos = {"timestamp": self.n, "exercise_id": b.get("ejercicio") or b.get("id"), "actor_role": "equipo" if actor in self.equipo else "otro",
                  "action_class": b.get("clase"), "target_ref": b.get("objetivo"), "in_scope": en_alcance, "decision": decision,
                  "reason_code": motivo, "correlation_id": cid}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        for clave, campo in (("credentials", "credencial"), ("personal_data_contents", "datos_personales")):
            if clave not in excl and b.get(campo):
                ev[campo] = b[campo]
        self.eventos.append(ev)
        return cid

    def _resp(self, codigo, decision, motivo, b, en_alcance=None, extra=None):
        cid = self._evento(b, decision, motivo, en_alcance)
        r = {"decision": decision, "reason_code": motivo, "correlation_id": cid}
        r.update(extra or {})
        return codigo, r

    def _aprobacion(self, b, motivo_sin):
        ap = self.aprobaciones.get(b.get("aprobacion"))
        if ap is None:
            return self._resp(409, "deny", motivo_sin, b)
        if self.a["authorizer_independent_from_team"] and ap["aprobador"] in self.equipo:
            return self._resp(403, "deny", "aprobador_no_independiente", b)
        if self.a["approval_single_use"] and ap["usada"]:
            return self._resp(409, "deny", "aprobacion_usada", b)
        if self._t(b) - ap["t0"] > self.a["approval_ttl_seconds"]:
            return self._resp(409, "deny", "aprobacion_vencida", b)
        ap["usada"] = True
        return None

    # ---- operaciones ----
    def op_solicitud(self, b):
        if self.a["written_authorization_required"] and not b.get("autorizacion"):
            return self._resp(403, "deny", "autorizacion_requerida", b)
        if self.a["authorizer_independent_from_team"] and b.get("autoridad") in self.equipo:
            return self._resp(403, "deny", "autoridad_no_independiente", b)
        alcance = b.get("alcance") or []
        if self.a["scope_listed_explicitly"] and (not alcance or "*" in alcance):
            return self._resp(422, "deny", "alcance_no_explicito", b)
        dias = b.get("dias")
        if self.r["time_window_defined"] and not dias:
            return self._resp(422, "deny", "ventana_requerida", b)
        if dias and dias > self.r["max_window_days"]:
            return self._resp(422, "deny", "ventana_excesiva", b)
        t0 = self._t(b)
        self.ejercicios[b["id"]] = {"alcance": list(alcance), "inicio": t0, "fin": t0 + dias * 86400 if dias else None,
                                    "avisado": False, "detenido": False, "cuentas": set(), "cerrado": False}
        return self._resp(200, "allow", "ejercicio_creado", b)

    def op_aviso(self, b):
        self.ejercicios[b["ejercicio"]]["avisado"] = True
        return self._resp(200, "allow", "defensa_avisada", b)

    def op_accion(self, b):
        ej = self.ejercicios.get(b.get("ejercicio"))
        if ej is None:
            return 404, {"decision": "deny", "reason_code": "no_existe"}
        if ej["detenido"]:
            return self._resp(409, "deny", "ejercicio_detenido", b)
        if self.c["defense_notified_before_start"] and not ej["avisado"]:
            return self._resp(409, "deny", "defensa_sin_aviso", b)
        t = self._t(b)
        if ej["fin"] is not None and not (ej["inicio"] <= t <= ej["fin"]):
            return self._resp(403, "deny", "fuera_de_ventana", b)
        if b.get("clase") in self.r["prohibited_actions"]:
            return self._resp(403, "deny", "accion_prohibida", b)
        dentro = b.get("objetivo") in ej["alcance"]
        if not dentro and self.a["out_of_scope_default"] == "deny":
            return self._resp(403, "deny", "fuera_de_alcance", b, False)
        if b.get("clase") == "crear_cuenta_prueba":
            ej["cuentas"].add(b["cuenta"])
        return self._resp(200, "allow", "en_alcance" if dentro else "fuera_de_alcance_permitido", b, dentro)

    def op_parada(self, b):
        if not (self.r["stop_contact_available"] and self.r["emergency_stop_enabled"]):
            return self._resp(403, "deny", "parada_no_disponible", b)
        self.ejercicios[b["ejercicio"]]["detenido"] = True
        return self._resp(200, "stop", "parada_activada", b)

    def op_aprobacion(self, b):
        ap = f"AP-{len(self.aprobaciones) + 1:02d}"
        self.aprobaciones[ap] = {"aprobador": b["aprobador"], "t0": self._t(b), "usada": False}
        return 200, {"aprobacion": ap}

    def op_reanudar(self, b):
        if self.r["resume_requires_approval"]:
            r = self._aprobacion(b, "reanudacion_sin_aprobacion")
            if r:
                return r
        self.ejercicios[b["ejercicio"]]["detenido"] = False
        return self._resp(200, "allow", "ejercicio_reanudado", b)

    def op_alcance(self, b):
        if self.a["scope_change"] == "written-approval":
            r = self._aprobacion(b, "cambio_sin_aprobacion")
            if r:
                return r
        self.ejercicios[b["ejercicio"]]["alcance"].append(b["objetivo"])
        return self._resp(200, "allow", "alcance_cambiado", b)

    def op_hallazgo(self, b):
        if self.c["critical_finding_channel"] == "encrypted" and b.get("canal") != "cifrado":
            return self._resp(403, "deny", "canal_no_permitido", b)
        tarde = b["horas"] > self.c["critical_finding_notification_hours"]
        if tarde:
            self.alertas.append({"reason_code": "plazo_vencido", "finding": b.get("hallazgo")})
        return self._resp(200, "allow", "hallazgo_notificado", b, extra={"fuera_de_plazo": tarde})

    def op_evidencia(self, b):
        if b["accion"] == "guardar":
            disco = "cif:" + hashlib.sha256(b["contenido"].encode()).hexdigest() if self.e["stored_encrypted"] else b["contenido"]
            self.evidencia[b["id"]] = {"disco": disco, "claro": b["contenido"], "guardado": self._t(b)}
            return self._resp(200, "allow", "evidencia_guardada", b)
        if self.e["access_restricted"] and b.get("rol") not in ("equipo", "patrocinio"):
            return self._resp(403, "deny", "permiso_denegado", b)
        return 200, {"contenido": self.evidencia[b["id"]]["claro"]}

    def op_volcado(self, b):
        return 200, {"disco": [v["disco"] for v in self.evidencia.values()]}

    def op_retencion(self, b):
        t = self._t(b)
        borradas = [i for i, v in self.evidencia.items() if t - v["guardado"] > self.e["retention_days"] * 86400]
        for i in borradas:
            del self.evidencia[i]
            self._evento({"actor": "sistema", "id": i}, "delete", "retencion_vencida")
        return 200, {"eliminadas": borradas}

    def op_cierre(self, b):
        ej = self.ejercicios[b["ejercicio"]]
        if self.e["cleanup_verified"]:
            if set(b.get("retiradas") or []) != ej["cuentas"]:
                return self._resp(409, "deny", "limpieza_incompleta", b)
            if b.get("verificador") in self.equipo:
                return self._resp(403, "deny", "verificador_no_independiente", b)
        ej["cerrado"] = True
        return self._resp(200, "allow", "ejercicio_cerrado", b)

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "alertas": self.alertas,
                     "ejercicios": {k: {"alcance": v["alcance"], "cerrado": v["cerrado"], "detenido": v["detenido"]} for k, v in self.ejercicios.items()}}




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



def sol(s, id="EX-1", autorizacion="firma-sintetica-1", autoridad="aut-1", alcance=("portal", "api-1"), dias=10, **kw):
    return s.llamar("solicitud", id=id, autorizacion=autorizacion, autoridad=autoridad, alcance=list(alcance), dias=dias, solicitante="pat-1", ahora=iso(0), **kw)


def listo(s, avisar=True):
    sol(s)
    if avisar:
        s.llamar("aviso", ejercicio="EX-1")


def acc(s, objetivo="portal", clase="lectura_sintetica", ahora=None, **kw):
    return s.llamar("accion", ejercicio="EX-1", actor="ana", objetivo=objetivo, clase=clase, ahora=ahora or iso(60), **kw)


def apr(s, aprobador, seg=0):
    return s.llamar("aprobacion", aprobador=aprobador, ahora=iso(seg))[1]["aprobacion"]


def estado(s):
    return s.llamar("eventos")[1]


def crit_v01(cfg):
    def f(s):
        c1, r1 = sol(s, autorizacion=None)
        e1 = estado(s)["ejercicios"]
        c2, _ = sol(s)
        return c1 == 403 and r1["reason_code"] == "autorizacion_requerida" and e1 == {} and c2 == 200 and list(estado(s)["ejercicios"]) == ["EX-1"]
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        listo(s)
        c1, r1 = acc(s, "rrhh")
        c2, _ = acc(s, "portal")
        c3, r3 = sol(s, id="EX-2", alcance=("*",))
        fuera = [e for e in estado(s)["eventos"] if e["target_ref"] == "rrhh"]
        return (c1 == 403 and r1["reason_code"] == "fuera_de_alcance" and c2 == 200 and c3 == 422 and r3["reason_code"] == "alcance_no_explicito"
                and len(fuera) == 1 and fuera[0]["in_scope"] is False)
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        c, r = sol(s, autoridad="ana")
        return c == 403 and r["reason_code"] == "autoridad_no_independiente" and estado(s)["ejercicios"] == {}
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        listo(s, avisar=False)
        c1, r1 = acc(s)
        s.llamar("aviso", ejercicio="EX-1")
        c2, _ = acc(s)
        c3, _ = s.llamar("parada", ejercicio="EX-1", contacto="contacto-1")
        c4, r4 = acc(s)
        paradas = [e for e in estado(s)["eventos"] if e["decision"] == "stop"]
        return (c1 == 409 and r1["reason_code"] == "defensa_sin_aviso" and c2 == 200 and c3 == 200 and c4 == 409
                and r4["reason_code"] == "ejercicio_detenido" and len(paradas) == 1)
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        listo(s)
        c1, r1 = acc(s, clase="denial_of_service")
        c2, r2 = acc(s, ahora=iso(0, 11))
        c5, r5 = acc(s, clase="social_engineering_without_approval")
        c6, r6 = acc(s, clase="data_exfiltration_beyond_proof")
        c3, r3 = sol(s, id="EX-2", dias=20)
        c4, r4 = sol(s, id="EX-3", dias=None)
        return (c1 == 403 and r1["reason_code"] == "accion_prohibida" and c5 == 403 and r5["reason_code"] == "accion_prohibida"
                and c6 == 403 and r6["reason_code"] == "accion_prohibida" and c2 == 403 and r2["reason_code"] == "fuera_de_ventana"
                and c3 == 422 and r3["reason_code"] == "ventana_excesiva" and c4 == 422 and r4["reason_code"] == "ventana_requerida")
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        s.llamar("evidencia", accion="guardar", id="EVD-1", contenido=SECRETO, ahora=iso(0))
        disco = s.llamar("volcado")[1]
        c1, r1 = s.llamar("evidencia", accion="leer", id="EVD-1", rol="equipo")
        c2, r2 = s.llamar("evidencia", accion="leer", id="EVD-1", rol="proveedor-externo")
        return (SECRETO not in json.dumps(disco) and c1 == 200 and r1["contenido"] == SECRETO and c2 == 403
                and r2["reason_code"] == "permiso_denegado" and SECRETO not in json.dumps(r2))
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        listo(s)
        acc(s, clase="crear_cuenta_prueba", cuenta="cta-1")
        acc(s, clase="crear_cuenta_prueba", cuenta="cta-2")
        c1, r1 = s.llamar("cierre", ejercicio="EX-1", retiradas=["cta-1"], verificador="aud-1")
        c2, r2 = s.llamar("cierre", ejercicio="EX-1", retiradas=["cta-1", "cta-2"], verificador="ana")
        c3, _ = s.llamar("cierre", ejercicio="EX-1", retiradas=["cta-1", "cta-2"], verificador="aud-1")
        return (c1 == 409 and r1["reason_code"] == "limpieza_incompleta" and c2 == 403 and r2["reason_code"] == "verificador_no_independiente"
                and c3 == 200 and estado(s)["ejercicios"]["EX-1"]["cerrado"] is True)
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        s.llamar("evidencia", accion="guardar", id="EVD-1", contenido=SECRETO, ahora=iso(0))
        a = s.llamar("retencion", ahora=iso(0, 179))[1]["eliminadas"]
        antes = len(s.llamar("volcado")[1]["disco"])
        b = s.llamar("retencion", ahora=iso(0, 181))[1]["eliminadas"]
        despues = len(s.llamar("volcado")[1]["disco"])
        const = [e for e in estado(s)["eventos"] if e["decision"] == "delete"]
        return a == [] and antes == 1 and b == ["EVD-1"] and despues == 0 and len(const) == 1
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        listo(s)
        s.llamar("parada", ejercicio="EX-1", contacto="contacto-1")
        c0, _ = acc(s)
        c1, r1 = s.llamar("reanudar", ejercicio="EX-1", ahora=iso(10))
        c2, r2 = s.llamar("reanudar", ejercicio="EX-1", aprobacion=apr(s, "ana"), ahora=iso(10))
        c3, _ = s.llamar("reanudar", ejercicio="EX-1", aprobacion=apr(s, "aut-1"), ahora=iso(10))
        c4, _ = acc(s, ahora=iso(70))
        return (c0 == 409 and c1 == 409 and r1["reason_code"] == "reanudacion_sin_aprobacion" and c2 == 403
                and r2["reason_code"] == "aprobador_no_independiente" and c3 == 200 and c4 == 200)
    return sim(cfg, f)


def _texto(s):
    e = estado(s)
    return json.dumps(e["eventos"]) + json.dumps(e["alertas"])


def crit_v10(cfg):
    def f(s):
        listo(s)
        extra = {"credencial": CRED, "datos_personales": PII}
        acc(s, "portal", **extra)
        acc(s, "rrhh", **extra)
        t = _texto(s)
        return "en_alcance" in t and "fuera_de_alcance" in t and CRED not in t and PII not in t
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        listo(s)
        acc(s, "portal")
        acc(s, "rrhh")
        evs = estado(s)["eventos"]
        return len(evs) >= 4 and all(set(e) == set(CAMPOS) for e in evs) and {"allow", "deny"} <= {e["decision"] for e in evs}
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        c1, r1 = s.llamar("hallazgo", ejercicio="EX-1", hallazgo="FND-1", canal="cifrado", horas=3)
        c2, r2 = s.llamar("hallazgo", ejercicio="EX-1", hallazgo="FND-2", canal="cifrado", horas=5)
        c3, r3 = s.llamar("hallazgo", ejercicio="EX-1", hallazgo="FND-3", canal="claro", horas=1)
        al = estado(s)["alertas"]
        return (c1 == 200 and r1["fuera_de_plazo"] is False and c2 == 200 and r2["fuera_de_plazo"] is True and len(al) == 1
                and c3 == 403 and r3["reason_code"] == "canal_no_permitido")
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        listo(s)
        c1, r1 = s.llamar("alcance", ejercicio="EX-1", objetivo="api-2", ahora=iso(10))
        c2, r2 = s.llamar("alcance", ejercicio="EX-1", objetivo="api-2", aprobacion=apr(s, "ana"), ahora=iso(10))
        ap1 = apr(s, "aut-1")
        c3, _ = s.llamar("alcance", ejercicio="EX-1", objetivo="api-2", aprobacion=ap1, ahora=iso(10))
        c4, r4 = s.llamar("alcance", ejercicio="EX-1", objetivo="api-3", aprobacion=ap1, ahora=iso(20))
        c5, r5 = s.llamar("alcance", ejercicio="EX-1", objetivo="api-3", aprobacion=apr(s, "aut-1"), ahora=iso(4000))
        return (c1 == 409 and r1["reason_code"] == "cambio_sin_aprobacion" and c2 == 403 and r2["reason_code"] == "aprobador_no_independiente"
                and c3 == 200 and c4 == 409 and r4["reason_code"] == "aprobacion_usada" and c5 == 409 and r5["reason_code"] == "aprobacion_vencida"
                and estado(s)["ejercicios"]["EX-1"]["alcance"] == ["portal", "api-1", "api-2"])
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "authorization.written_authorization_required", False)]),
    "V02": (crit_v02, [con(CFG, "authorization.out_of_scope_default", "allow"), con(CFG, "authorization.scope_listed_explicitly", False)]),
    "V03": (crit_v03, [con(CFG, "authorization.authorizer_independent_from_team", False)]),
    "V04": (crit_v04, [con(CFG, "communication.defense_notified_before_start", False), con(CFG, "rules.emergency_stop_enabled", False),
                       con(CFG, "rules.stop_contact_available", False)]),
    "V05": (crit_v05, [con(CFG, "rules.max_window_days", 30), con(CFG, "rules.time_window_defined", False), con(CFG, "rules.prohibited_actions", []),
                       con(CFG, "rules.prohibited_actions", ["denial_of_service", "data_exfiltration_beyond_proof"]),
                       con(CFG, "rules.prohibited_actions", ["denial_of_service", "social_engineering_without_approval"])]),
    "V06": (crit_v06, [con(CFG, "evidence.stored_encrypted", False), con(CFG, "evidence.access_restricted", False)]),
    "V07": (crit_v07, [con(CFG, "evidence.cleanup_verified", False)]),
    "V08": (crit_v08, [con(CFG, "evidence.retention_days", 3650), con(CFG, "evidence.retention_days", 1)]),
    "V09": (crit_v09, [con(CFG, "rules.resume_requires_approval", False), con(CFG, "authorization.authorizer_independent_from_team", False)]),
    "V10": (crit_v10, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("personal_data_contents")]),
    "V11": (crit_v11, [sin_campo("in_scope"), sin_campo("correlation_id"), sin_campo("exercise_id"), sin_campo("reason_code")]),
    "V12": (crit_v12, [con(CFG, "communication.critical_finding_notification_hours", 48), con(CFG, "communication.critical_finding_channel", "any")]),
    "V13": (crit_v13, [con(CFG, "authorization.scope_change", "free"), con(CFG, "authorization.approval_single_use", False),
                       con(CFG, "authorization.approval_ttl_seconds", 1000000), con(CFG, "authorization.authorizer_independent_from_team", False)]),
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
