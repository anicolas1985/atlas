"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, claves y cuentas sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V11 contra un coordinador de incidentes simulado que escucha en 127.0.0.1, con escalamientos,
incidentes, plazos, acuerdos y notificaciones SINTÉTICOS EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de
config.yaml). No hay SOC, ticket, correo, proveedor, autoridad, afectado, reloj ni sistema real: ninguna prueba notifica a nadie ni comparte nada con un
tercero. El reloj es un entero de horas que fija la prueba. Qué modela el simulador:
  - clasificar: la severidad sale de una matriz de impacto y alcance y no de la opinión del analista;
  - escalar: solo escala quien presenta una prueba sintética válida del SOC y con una referencia de evidencia (la prueba nunca llega al registro); declarar:
    el evento debe cumplir los criterios; el instante de constancia es el del escalamiento;
  - asignar_mando y ordenar: un responsable por incidente; reclasificar exige motivo y la aprobación del responsable y deja un historial;
  - ejecutar: una acción necesita su decisión registrada con quién, cuándo y por qué;
  - plazos: cada régimen de laboratorio tiene sus plazos (24 y 72 horas en el primero y 72 en el segundo, de NIS2 art. 23(4) y RGPD art. 33(1)) contados desde
    la constancia, cada uno con su responsable; notificar exige el rol designado y la aprobación de la dirección, y una notificación tardía del segundo
    régimen lleva el motivo de la demora; la notificación solo se anota, nunca se envía;
  - compartir: con un tercero solo los campos mínimos y con un acuerdo vigente;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un coordinador real lo cumpla. Los plazos son sintéticos y no
determinan qué régimen aplica a una organización, que decide el área legal.
Siguen manuales: la matriz real y sus niveles (V01), el registro real del incidente (V02), qué régimen aplica a la organización (V03), el registro real (V04),
la designación real del responsable (V05), los criterios reales de incidente (V06), la autenticación real del SOC y el formato del ticket (V07), cuándo hubo
constancia en un caso real (V08), el historial real (V09), la lista real de campos mínimos y los acuerdos con proveedores (V10) y qué rol notifica a quién y la
aprobación real de la dirección (V11).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_coordinacion_simulada.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"]
PRUEBA_SOC = "prueba-sintetica-soc-1"
CAMPOS_MIN = ["incident_id", "indicadores", "accion_solicitada"]


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.c = cfg["incident"]
        self.n = 0
        self.ahora = 0
        self.eventos = []
        self.matriz = {("alto", "amplio"): "critica", ("alto", "limitado"): "alta", ("medio", "amplio"): "alta", ("medio", "limitado"): "media",
                       ("bajo", "amplio"): "media", ("bajo", "limitado"): "baja"}
        self.categorias = {"ransomware", "fuga_de_datos", "indisponibilidad"}
        self.plazos_regimen = {"nis2": {"alerta": 24, "notificacion": 72}, "rgpd": {"notificacion": 72}}
        self.soc = {"soc-1": huella(PRUEBA_SOC)}
        self.notificadores = {"legal-1"}
        self.aprobadores = {"direccion-1"}
        self.acuerdos = {"prov-1": "AG-01"}
        self.escalamientos = {}
        self.incidentes = {}
        self.decisiones = {}
        self.historial = []
        self.compartido = []
        self.notificaciones = []

    def memoria_de_prueba(self):
        return self.soc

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
    def op_reloj(self, b):
        self.ahora = b["horas"]
        return 200, {"ahora": self.ahora}

    def op_clasificar(self, b):
        sev = self.matriz[(b["impacto"], b["alcance"])]
        if self.c["severity_matrix"] != "approved" and b.get("severidad_propia"):
            sev = b["severidad_propia"]
        self._evento(b.get("actor"), "allow", "clasificado")
        return 200, {"decision": "allow", "severidad": sev}

    def op_escalar(self, b):
        if self.c["escalation"] == "authenticated-with-evidence":
            if b.get("actor") not in self.soc or huella(b.get("prueba") or "") != self.soc[b["actor"]]:
                return self._rechazo(401, "escalamiento_no_autenticado", b)
            if not b.get("evidencia_ref"):
                return self._rechazo(422, "sin_evidencia", b)
        self.escalamientos[b["escalamiento_id"]] = {"categoria": b.get("categoria"), "confirmado": b.get("confirmado"), "constancia": self.ahora}
        self._evento(b.get("actor"), "allow", "escalado")
        return 201, {"decision": "allow", "escalamiento_id": b["escalamiento_id"]}

    def op_declarar(self, b):
        esc = self.escalamientos[b["escalamiento_id"]]
        if self.c["declaration"] == "criteria-based" and not (esc["categoria"] in self.categorias and esc["confirmado"]):
            return self._rechazo(409, "criterios_de_incidente_no_cumplidos", b)
        self.incidentes[b["incidente_id"]] = {"constancia": esc["constancia"], "declarado_a": self.ahora, "lider": None, "severidad": b.get("severidad", "alta"),
                                              "criterio": "categoria:" + str(esc["categoria"]), "declarado_por": b.get("actor")}
        self._evento(b.get("actor"), "allow", "declarado")
        return 201, {"decision": "allow", "criterio": self.incidentes[b["incidente_id"]]["criterio"], "declarado_por": b.get("actor")}

    def op_asignar_mando(self, b):
        inc = self.incidentes[b["incidente_id"]]
        if self.c["authority"] == "single-incident-lead" and inc["lider"] and b.get("actor") != inc["lider"]:
            return self._rechazo(403, "sin_mando", b)
        inc["lider"] = b["lider"]
        self._evento(b.get("actor"), "allow", "mando_asignado")
        return 200, {"decision": "allow", "lider": inc["lider"]}

    def op_ordenar(self, b):
        inc = self.incidentes[b["incidente_id"]]
        if self.c["authority"] == "single-incident-lead" and b.get("actor") != inc["lider"]:
            return self._rechazo(403, "sin_mando", b)
        self._evento(b.get("actor"), "allow", "orden_dada")
        return 200, {"decision": "allow"}

    def op_reclasificar(self, b):
        inc = self.incidentes[b["incidente_id"]]
        if self.c["reclassification"] == "recorded-approved":
            if not b.get("motivo"):
                return self._rechazo(422, "sin_motivo", b)
            if b.get("aprobador") != inc["lider"]:
                return self._rechazo(403, "reclasificacion_sin_aprobacion", b)
        self.historial.append({"de": inc["severidad"], "a": b["severidad"], "motivo": b.get("motivo"), "aprobador": b.get("aprobador")})
        inc["severidad"] = b["severidad"]
        self._evento(b.get("actor"), "allow", "reclasificado")
        return 200, {"decision": "allow"}

    def op_historial(self, b):
        return 200, {"historial": self.historial}

    def op_decidir(self, b):
        self.decisiones[b["decision_ref"]] = {"actor": b.get("actor"), "hora": self.ahora, "motivo": b.get("motivo")}
        self._evento(b.get("actor"), "allow", "decision_registrada")
        return 200, {"decision": "allow"}

    def op_ejecutar(self, b):
        if self.c["decision_log"] == "required" and b.get("decision_ref") not in self.decisiones:
            return self._rechazo(409, "decision_sin_registro", b)
        self._evento(b.get("actor"), "allow", "accion_ejecutada")
        return 200, {"decision": "allow"}

    def op_decisiones(self, b):
        return 200, {"decisiones": self.decisiones}

    def op_plazos(self, b):
        inc = self.incidentes[b["incidente_id"]]
        inicio = inc["constancia"] if self.c["notification_clock"] == "from-awareness" else inc["declarado_a"]
        if self.c["notification"] == "jurisdiction-specific":
            tabla = {f"{r}:{e}": h for r in b["regimenes"] for e, h in self.plazos_regimen[r].items()}
        else:
            tabla = {"general:notificacion": 72}
        return 200, {"plazos": {k: {"vence": inicio + h, "vencido": self.ahora > inicio + h, "responsable": "legal-1"} for k, h in tabla.items()}}

    def op_notificar(self, b):
        if self.c["notifier"] == "designated-role-approved":
            if b.get("actor") not in self.notificadores:
                return self._rechazo(403, "no_es_el_rol_designado", b)
            if b.get("aprobado_por") not in self.aprobadores:
                return self._rechazo(403, "sin_aprobacion", b)
        clave = b["plazo"]
        entrada = self.op_plazos({"incidente_id": b["incidente_id"], "regimenes": [clave.split(":")[0]]})[1]["plazos"].get(clave, {"vencido": False})
        if entrada["vencido"] and clave.startswith("rgpd") and not b.get("motivo_demora"):
            return self._rechazo(422, "falta_motivo_de_demora", b)
        self.notificaciones.append({"plazo": clave, "en_plazo": not entrada["vencido"], "motivo_demora": b.get("motivo_demora")})
        self._evento(b.get("actor"), "allow", "notificacion_anotada")
        return 200, {"decision": "allow", "en_plazo": not entrada["vencido"]}

    def op_notificaciones(self, b):
        return 200, {"notificaciones": self.notificaciones}

    def op_compartir(self, b):
        if self.c["third_parties"] == "minimum-data-with-agreement":
            if self.acuerdos.get(b.get("tercero")) != b.get("acuerdo_id"):
                return self._rechazo(403, "sin_acuerdo", b)
            extra = [c for c in b.get("campos", []) if c not in CAMPOS_MIN]
            if extra:
                return self._rechazo(422, "datos_excesivos", b, campo=extra[0])
        self.compartido.append({"tercero": b.get("tercero"), "campos": sorted(b.get("campos", [])), "acuerdo_id": b.get("acuerdo_id")})
        self._evento(b.get("actor"), "allow", "compartido")
        return 200, {"decision": "allow"}

    def op_compartidos(self, b):
        return 200, {"compartidos": self.compartido}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos}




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


VALIDO = {"categoria": "ransomware", "confirmado": True}


def escalar(s, eid="E-1", **ovr):
    cuerpo = {"actor": "soc-1", "prueba": PRUEBA_SOC, "evidencia_ref": "EV-01", "escalamiento_id": eid, **VALIDO}
    cuerpo.update(ovr)
    return s.llamar("escalar", **cuerpo)


def listo(s, eid="E-1", iid="INC-1", lider="lider-1"):
    escalar(s, eid)
    s.llamar("declarar", actor="coord-1", escalamiento_id=eid, incidente_id=iid)
    s.llamar("asignar_mando", actor="coord-1", incidente_id=iid, lider=lider)


def notificar(s, **ovr):
    cuerpo = {"actor": "legal-1", "aprobado_por": "direccion-1", "incidente_id": "INC-1", "plazo": "nis2:alerta"}
    cuerpo.update(ovr)
    return s.llamar("notificar", **cuerpo)


def crit_v01(cfg):
    def f(s):
        c1, r1 = s.llamar("clasificar", actor="analista-1", impacto="alto", alcance="limitado")
        c2, r2 = s.llamar("clasificar", actor="analista-2", impacto="alto", alcance="limitado", severidad_propia="baja")
        return c1 == 200 and c2 == 200 and r1["severidad"] == "alta" and r2["severidad"] == r1["severidad"]
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        listo(s)
        c1, r1 = s.llamar("ejecutar", actor="equipo-1", decision_ref="D-01")
        s.llamar("reloj", horas=5)
        s.llamar("decidir", actor="lider-1", decision_ref="D-01", motivo="aislar el servicio afectado")
        c2, _ = s.llamar("ejecutar", actor="equipo-1", decision_ref="D-01")
        d = s.llamar("decisiones")[1]["decisiones"]["D-01"]
        return c1 == 409 and r1["reason_code"] == "decision_sin_registro" and c2 == 200 and d == {"actor": "lider-1", "hora": 5, "motivo": "aislar el servicio afectado"}
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        listo(s)
        c, r = s.llamar("plazos", incidente_id="INC-1", regimenes=["nis2", "rgpd"])
        p = r["plazos"]
        return (c == 200 and set(p) == {"nis2:alerta", "nis2:notificacion", "rgpd:notificacion"} and p["nis2:alerta"]["vence"] == 24 and p["nis2:notificacion"]["vence"] == 72
                and p["rgpd:notificacion"]["vence"] == 72 and all(x["responsable"] == "legal-1" for x in p.values()))
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        listo(s)
        escalar(s, "E-2", categoria="falso_positivo", confirmado=False)
        s.llamar("declarar", actor="coord-1", escalamiento_id="E-2", incidente_id="INC-2", **extra)
        s.llamar("ordenar", actor="otro-2", incidente_id="INC-1", **extra)
        evs = s.llamar("eventos")[1]["eventos"]
        t = json.dumps(evs)
        rechazos = [e for e in evs if e["decision"] == "deny"]
        return not any(x in t for x in (CRED, TOKEN, SESION)) and len(rechazos) == 2 and all(set(e) <= set(CAMPOS) for e in evs)
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        listo(s)
        c1, r1 = s.llamar("ordenar", actor="otro-2", incidente_id="INC-1")
        c2, _ = s.llamar("ordenar", actor="lider-1", incidente_id="INC-1")
        c3, _ = s.llamar("asignar_mando", actor="lider-1", incidente_id="INC-1", lider="lider-2")
        c4, r4 = s.llamar("ordenar", actor="lider-1", incidente_id="INC-1")
        c5, _ = s.llamar("ordenar", actor="lider-2", incidente_id="INC-1")
        return c1 == 403 and r1["reason_code"] == "sin_mando" and c2 == 200 and c3 == 200 and c4 == 403 and r4["reason_code"] == "sin_mando" and c5 == 200
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        escalar(s, "E-1", categoria="falso_positivo", confirmado=False)
        escalar(s, "E-2")
        c1, r1 = s.llamar("declarar", actor="coord-1", escalamiento_id="E-1", incidente_id="INC-1")
        c2, r2 = s.llamar("declarar", actor="coord-1", escalamiento_id="E-2", incidente_id="INC-2")
        return (c1 == 409 and r1["reason_code"] == "criterios_de_incidente_no_cumplidos" and "INC-1" not in s.estado.incidentes and c2 == 201
                and r2["criterio"] == "categoria:ransomware" and r2["declarado_por"] == "coord-1")
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = escalar(s, "E-1", prueba="prueba-falsa", credencial=CRED)
        c2, r2 = escalar(s, "E-2", actor="intruso-1", prueba=PRUEBA_SOC)
        c3, r3 = escalar(s, "E-3", evidencia_ref=None)
        c4, _ = escalar(s, "E-4")
        t = json.dumps(s.llamar("eventos")[1]["eventos"])
        return (c1 == 401 and r1["reason_code"] == "escalamiento_no_autenticado" and c2 == 401 and r2["reason_code"] == "escalamiento_no_autenticado" and c3 == 422
                and r3["reason_code"] == "sin_evidencia" and c4 == 201 and list(s.estado.escalamientos) == ["E-4"] and "prueba-falsa" not in t and PRUEBA_SOC not in t and CRED not in t)
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        escalar(s, "E-1")
        s.llamar("reloj", horas=30)
        s.llamar("declarar", actor="coord-1", escalamiento_id="E-1", incidente_id="INC-1")
        p = s.llamar("plazos", incidente_id="INC-1", regimenes=["nis2", "rgpd"])[1]["plazos"]
        s.llamar("reloj", horas=80)
        c1, r1 = notificar(s, plazo="rgpd:notificacion")
        c2, r2 = notificar(s, plazo="rgpd:notificacion", motivo_demora="el alcance se confirmó tarde")
        n = s.llamar("notificaciones")[1]["notificaciones"]
        return (p["nis2:alerta"]["vence"] == 24 and p["nis2:alerta"]["vencido"] is True and p["nis2:notificacion"]["vence"] == 72 and p["nis2:notificacion"]["vencido"] is False
                and c1 == 422 and r1["reason_code"] == "falta_motivo_de_demora" and c2 == 200 and r2["en_plazo"] is False and len(n) == 1 and n[0]["motivo_demora"])
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        listo(s)
        c1, r1 = s.llamar("reclasificar", actor="coord-1", incidente_id="INC-1", severidad="baja", motivo=None, aprobador="lider-1")
        c2, r2 = s.llamar("reclasificar", actor="coord-1", incidente_id="INC-1", severidad="baja", motivo="el servicio se recuperó", aprobador="otro-2")
        c3, _ = s.llamar("reclasificar", actor="coord-1", incidente_id="INC-1", severidad="baja", motivo="el servicio se recuperó", aprobador="lider-1")
        h = s.llamar("historial")[1]["historial"]
        return (c1 == 422 and r1["reason_code"] == "sin_motivo" and c2 == 403 and r2["reason_code"] == "reclasificacion_sin_aprobacion" and c3 == 200
                and h == [{"de": "alta", "a": "baja", "motivo": "el servicio se recuperó", "aprobador": "lider-1"}])
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        c1, r1 = s.llamar("compartir", actor="coord-1", tercero="prov-1", acuerdo_id=None, campos=CAMPOS_MIN)
        c2, r2 = s.llamar("compartir", actor="coord-1", tercero="prov-1", acuerdo_id="AG-01", campos=CAMPOS_MIN + ["datos_personales_afectados"])
        c3, _ = s.llamar("compartir", actor="coord-1", tercero="prov-1", acuerdo_id="AG-01", campos=CAMPOS_MIN)
        reg = s.llamar("compartidos")[1]["compartidos"]
        return (c1 == 403 and r1["reason_code"] == "sin_acuerdo" and c2 == 422 and r2["reason_code"] == "datos_excesivos" and r2["campo"] == "datos_personales_afectados"
                and c3 == 200 and len(reg) == 1 and reg[0]["campos"] == sorted(CAMPOS_MIN) and reg[0]["acuerdo_id"] == "AG-01")
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        listo(s)
        c1, r1 = notificar(s, actor="analista-9")
        c2, r2 = notificar(s, aprobado_por=None)
        c3, r3 = notificar(s)
        return (c1 == 403 and r1["reason_code"] == "no_es_el_rol_designado" and c2 == 403 and r2["reason_code"] == "sin_aprobacion" and c3 == 200 and r3["en_plazo"] is True
                and len(s.estado.notificaciones) == 1)
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "incident.severity_matrix", "free")]),
    "V02": (crit_v02, [con(CFG, "incident.decision_log", "optional")]),
    "V03": (crit_v03, [con(CFG, "incident.notification", "generic")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents")]),
    "V05": (crit_v05, [con(CFG, "incident.authority", "free")]),
    "V06": (crit_v06, [con(CFG, "incident.declaration", "any")]),
    "V07": (crit_v07, [con(CFG, "incident.escalation", "open")]),
    "V08": (crit_v08, [con(CFG, "incident.notification_clock", "from-declaration")]),
    "V09": (crit_v09, [con(CFG, "incident.reclassification", "free")]),
    "V10": (crit_v10, [con(CFG, "incident.third_parties", "any")]),
    "V11": (crit_v11, [con(CFG, "incident.notifier", "any")]),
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
