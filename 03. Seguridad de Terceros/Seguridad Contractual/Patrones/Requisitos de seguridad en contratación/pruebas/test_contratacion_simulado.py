"""ESCRITO A MANO (no lo genera build_pruebas.py). Contratos, cláusulas, proveedores y roles sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V20 contra un «revisor de contratos» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún proveedor, contrato,
documento, repositorio ni persona reales, y NINGUNA prueba contacta a un proveedor: los contratos y sus cláusulas son diccionarios en
memoria con nombres sintéticos (C-001, CL-12). La contrapropuesta del proveedor viene de un tercero y se trata como entrada no
confiable. El simulador es un modelo del patrón, no de un producto ni de una norma:
  - revisar: un contrato sin plazo de notificación, con un plazo mayor que el máximo, sin derecho de auditoría o evidencia equivalente,
    sin plan de salida si es crítico, sin condiciones de subcontratación y traslado de requisitos, sin ubicación de datos y aviso de
    cambio, sin requisitos de seguridad, sin devolución de datos, sin asistencia en incidentes, sin derechos de terminación o sin
    requisitos de personal cuando hay acceso se rechaza con un motivo propio;
  - negociar: una cláusula distinta del catálogo solo entra con motivo y con la aprobación de legal y de seguridad;
  - verificar y firmar: la versión final se compara con la matriz y una cláusula eliminada bloquea la firma; la firma exige legal y
    seguridad, y el dueño del servicio si el contrato es crítico;
  - catálogo y expediente: solo el responsable legal edita el catálogo y solo los roles que lo necesitan leen el expediente;
  - vigencia: una renovación o un cambio de alcance dejan la revisión pendiente;
  - responder y registrar: al origen vuelve lo que fija response.detail; cada decisión deja un evento con los campos de config.yaml y
    sin lo que se excluye.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un proceso real lo tenga.
Siguen manuales: el texto real de los contratos y su exigibilidad (V01, V02, V08, V11), el máximo real de horas y el momento desde el que
corre (V05), el contenido y la prueba del plan de salida y de la devolución de datos (V03, V09), el aviso operativo de un cambio de
subencargado y las ubicaciones reales (V06, V07), la asistencia real del proveedor (V10), el acceso real del personal (V12), la lectura
del texto firmado y las cláusulas debilitadas (V13), la autoridad real de firma y la criticidad (V14), la decisión de aceptar el riesgo
de una desviación (V15), los permisos reales (V16, V17), el cambio real de alcance (V18) y el registro y el canal de respuesta reales
(V04, V19, V20).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_contratacion_simulado.py -v
"""
import copy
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
TOKEN = "tok-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref"]
MAX_HORAS = 72
LECTORES = ("legal", "seguridad", "compras", "auditoria")


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.v = cfg["contract"]
        self.eventos = []
        self.n = 0
        self.contratos = {}
        self.verificadas = {}
        self.desviaciones = []
        self.catalogo = {"version": 1}

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        if "session_contents" not in excl and "sesion_contenido" in extra:
            ev["sesion_contenido"] = extra["sesion_contenido"]
        self.eventos.append(ev)
        return cid

    def _respuesta(self, http, decision, motivo, cid, detalle=None):
        r = {"correlation_id": cid, "decision": decision, "reason_code": motivo}
        if detalle is not None and self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        return self._respuesta(http, "deny", motivo, self._evento(sujeto, "deny", motivo, **kw), detalle)

    def _admitido(self, http, sujeto, motivo, decision="allow", **kw):
        return self._respuesta(http, decision, motivo, self._evento(sujeto, decision, motivo, **kw))

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    # F01, F06 y F02: revisión de cláusulas y cobertura
    def _faltante(self, b):
        """Devuelve (motivo, detalle) de la primera cláusula que falta, o None."""
        v, cl, critico = self.v, b["clausulas"], b.get("critico", False)
        n = cl.get("notificacion") or {}
        if v["notification_deadline"] == "contract-defined" and (not n.get("definida") or n.get("horas") is None):
            return "sin_plazo_notificacion", "falta el plazo de notificación"
        if isinstance(n.get("horas"), int) and n["horas"] > v["notification_max_hours"]:
            return "plazo_excesivo", "el plazo supera el máximo"
        if v["audit_rights"] == "reviewed" and cl.get("auditoria") not in ("derecho", "evidencia_equivalente"):
            return "sin_auditoria", "falta el derecho de auditoría o la evidencia equivalente"
        if v["exit_plan"] == "required-if-critical" and critico and not cl.get("salida"):
            return "sin_salida", "falta el plan de salida de un contrato crítico"
        sub = cl.get("subcontratacion") or {}
        if v["subcontracting"] == "authorization-or-notice":
            if not sub.get("condiciones"):
                return "sin_subcontratacion", "faltan las condiciones de subcontratación"
            if not sub.get("traslado"):
                return "sin_traslado_requisitos", "falta el traslado de requisitos a los subcontratistas"
        ub = cl.get("ubicacion") or {}
        if v["data_location"] == "specified-with-change-notice":
            if not ub.get("paises"):
                return "sin_ubicacion", "falta la ubicación de los datos"
            if not ub.get("aviso_cambio"):
                return "sin_aviso_ubicacion", "falta el aviso de cambio de ubicación"
        if v["data_security"] == "required" and not cl.get("seguridad_datos"):
            return "sin_requisitos_seguridad", "faltan los requisitos de seguridad de datos y sistemas"
        if v["data_return"] == "required" and not cl.get("devolucion_datos"):
            return "sin_devolucion_datos", "falta la devolución de los datos"
        if v["incident_assistance"] == "required" and not cl.get("asistencia"):
            return "sin_asistencia_incidentes", "falta la asistencia en incidentes"
        if v["termination_rights"] == "required" and not cl.get("terminacion"):
            return "sin_terminacion", "faltan los derechos de terminación"
        if v["personnel_notice"] == "required-if-access" and b.get("acceso_personal") and not cl.get("personal"):
            return "sin_requisitos_personal", "faltan los requisitos de personal externo"
        return None

    def op_revisar(self, b):
        ex, cid = self._extra(b), b["contract_id"]
        falta = self._faltante(b)
        if falta:
            return self._rechazo(422, cid, falta[0], falta[1], operacion="revisar", objeto=cid, extra=ex)
        self.contratos[cid] = {"contract_id": cid, "critico": b.get("critico", False), "revision_pendiente": False,
                               "matriz": sorted(k for k, x in b["clausulas"].items() if x)}
        return self._admitido(200, cid, "contrato_cubierto", operacion="revisar", objeto=cid, extra=ex)

    # F08: contrapropuesta del proveedor
    def op_contraoferta(self, b):
        cid, ex = b["contract_id"], self._extra(b)
        if b.get("igual_catalogo"):
            return self._admitido(200, cid, "clausula_del_catalogo", operacion="contraoferta", objeto=b["clausula"], extra=ex)
        if self.v["catalog_deviation"] == "approved-with-reason" and not (
                {"legal", "seguridad"} <= set(b.get("aprobaciones", [])) and b.get("motivo")):
            return self._rechazo(409, cid, "desviacion_sin_aprobacion", "la desviación no tiene motivo o aprobación",
                                 operacion="contraoferta", objeto=b["clausula"], extra=ex)
        self.desviaciones.append({"contract_id": cid, "clausula": b["clausula"], "motivo": b.get("motivo")})
        return self._admitido(200, cid, "desviacion_aprobada", operacion="contraoferta", objeto=b["clausula"], extra=ex)

    # F07: versión final contra la matriz
    def op_verificar_final(self, b):
        cid = b["contract_id"]
        faltan = sorted(set(b["matriz"]) - set(b["final"]))
        if self.v["final_version_check"] == "required" and faltan:
            self.verificadas[cid] = False
            return self._rechazo(409, cid, "clausula_eliminada", "la versión final pierde " + ",".join(faltan), operacion="verificar_final", objeto=cid)
        self.verificadas[cid] = True
        return self._admitido(200, cid, "version_verificada", operacion="verificar_final", objeto=cid)

    # F09: aprobación de la firma
    def op_firmar(self, b):
        cid = b["contract_id"]
        if self.v["final_version_check"] == "required" and not self.verificadas.get(cid):
            return self._rechazo(409, cid, "version_no_verificada", "la versión final no se verificó", operacion="firmar", objeto=cid)
        if self.v["signoff"] == "legal-security-owner-if-critical":
            necesarias = {"legal", "seguridad"} | ({"dueno"} if b.get("critico") else set())
            if not necesarias <= set(b.get("aprobaciones", [])):
                return self._rechazo(403, cid, "sin_aprobacion", "falta una aprobación", operacion="firmar", objeto=cid)
        return self._admitido(200, cid, "firma_habilitada", operacion="firmar", objeto=cid)

    # F10: edición del catálogo
    def op_catalogo_editar(self, b):
        if self.v["catalog_edit"] == "legal-owner" and b["rol"] != "legal":
            return self._rechazo(403, b["actor"], "sin_autoridad", "solo el responsable legal edita", operacion="catalogo_editar", objeto=b["clausula"])
        self.catalogo["version"] += 1
        return self._admitido(200, b["actor"], "catalogo_editado", operacion="catalogo_editar", objeto=b["clausula"])

    def op_catalogo(self, b):
        return 200, dict(self.catalogo)

    # F11: consulta del expediente
    def op_expediente(self, b):
        if self.v["contract_access"] == "need-to-know" and b["rol"] not in LECTORES:
            return self._rechazo(403, b["rol"], "sin_necesidad", "el rol no necesita el expediente", operacion="expediente", objeto="expediente")
        return 200, {"contratos": [dict(c) for c in self.contratos.values()]}

    # F12: renovación o cambio de alcance
    def op_renovar(self, b):
        cid = b["contract_id"]
        if self.v["review"] == "on-renewal-or-scope-change" and b["evento"] in ("renovacion", "cambio_alcance"):
            self.contratos[cid]["revision_pendiente"] = True
            return self._admitido(200, cid, "revision_disparada", operacion="renovar", objeto=cid)
        return self._admitido(200, cid, "evento_registrado", operacion="renovar", objeto=cid)

    def op_revision(self, b):
        self.contratos[b["contract_id"]]["revision_pendiente"] = False
        return self._admitido(200, b["contract_id"], "requisitos_revisados", operacion="revision", objeto=b["contract_id"])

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
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def llamar(self, op, **cuerpo):
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_address[1]}/{op}", json.dumps(cuerpo).encode(),
                                     {"Content-Type": "application/json"})
        try:
            with SIN_PROXY.open(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def clausulas(**ov):
    base = {"notificacion": {"definida": True, "horas": 24}, "auditoria": "derecho", "salida": True,
            "subcontratacion": {"condiciones": True, "traslado": True}, "ubicacion": {"paises": ["ES"], "aviso_cambio": True},
            "seguridad_datos": True, "devolucion_datos": True, "asistencia": True, "terminacion": True, "personal": True}
    base.update(ov)
    return base


def rev(s, cid="C-001", critico=True, acceso=True, **ov):
    extra = {k: ov.pop(k) for k in ("credencial", "token", "sesion_contenido") if k in ov}
    return s.llamar("revisar", contract_id=cid, critico=critico, acceso_personal=acceso, clausulas=clausulas(**ov), **extra)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        sin = rev(s, notificacion={"definida": False, "horas": None})
        con_ = rev(s, "C-002")
        return (sin[0], sin[1]["reason_code"], con_[0]) == (422, "sin_plazo_notificacion", 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        sin = rev(s, auditoria=None)
        derecho = rev(s, "C-002", auditoria="derecho")[0]
        equiv = rev(s, "C-003", auditoria="evidencia_equivalente")[0]
        return (sin[0], sin[1]["reason_code"], derecho, equiv) == (422, "sin_auditoria", 200, 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        critico = rev(s, salida=False)
        no_critico = rev(s, "C-002", critico=False, salida=False)[0]
        con_plan = rev(s, "C-003", salida=True)[0]
        return (critico[0], critico[1]["reason_code"], no_critico, con_plan) == (422, "sin_salida", 200, 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        rev(s, "C-001", auditoria=None, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        rev(s, "C-002", credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        largo = rev(s, notificacion={"definida": True, "horas": 96})
        sin_cifra = rev(s, "C-002", notificacion={"definida": True, "horas": None})
        ok = rev(s, "C-003", notificacion={"definida": True, "horas": 24})[0]
        return (largo[0], largo[1]["reason_code"], sin_cifra[1]["reason_code"], ok) == (422, "plazo_excesivo", "sin_plazo_notificacion", 200) and \
            cfg["contract"]["notification_max_hours"] <= MAX_HORAS
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        sin = rev(s, subcontratacion={"condiciones": False, "traslado": False})
        sin_traslado = rev(s, "C-002", subcontratacion={"condiciones": True, "traslado": False})
        ok = rev(s, "C-003")[0]
        return (sin[1]["reason_code"], sin_traslado[1]["reason_code"], sin[0], ok) == ("sin_subcontratacion", "sin_traslado_requisitos", 422, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        sin = rev(s, ubicacion={"paises": [], "aviso_cambio": False})
        sin_aviso = rev(s, "C-002", ubicacion={"paises": ["ES"], "aviso_cambio": False})
        ok = rev(s, "C-003")[0]
        return (sin[1]["reason_code"], sin_aviso[1]["reason_code"], sin[0], ok) == ("sin_ubicacion", "sin_aviso_ubicacion", 422, 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        sin = rev(s, seguridad_datos=False)
        ok = rev(s, "C-002")[0]
        return (sin[0], sin[1]["reason_code"], ok) == (422, "sin_requisitos_seguridad", 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        sin = rev(s, devolucion_datos=False)
        ok = rev(s, "C-002")[0]
        return (sin[0], sin[1]["reason_code"], ok) == (422, "sin_devolucion_datos", 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        sin = rev(s, asistencia=False)
        ok = rev(s, "C-002")[0]
        return (sin[0], sin[1]["reason_code"], ok) == (422, "sin_asistencia_incidentes", 200)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        sin = rev(s, terminacion=False)
        ok = rev(s, "C-002")[0]
        return (sin[0], sin[1]["reason_code"], ok) == (422, "sin_terminacion", 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        con_acceso = rev(s, acceso=True, personal=False)
        sin_acceso = rev(s, "C-002", acceso=False, personal=False)[0]
        completo = rev(s, "C-003", acceso=True, personal=True)[0]
        return (con_acceso[0], con_acceso[1]["reason_code"], sin_acceso, completo) == (422, "sin_requisitos_personal", 200, 200)
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        matriz = ["notificacion", "salida", "auditoria"]
        falta = s.llamar("verificar_final", contract_id="C-001", matriz=matriz, final=["notificacion", "auditoria"])
        firma_bloqueada = s.llamar("firmar", contract_id="C-001", critico=False, aprobaciones=["legal", "seguridad"])[0]
        completa = s.llamar("verificar_final", contract_id="C-002", matriz=matriz, final=matriz)
        return (falta[0], falta[1]["reason_code"], firma_bloqueada, completa[0]) == (409, "clausula_eliminada", 409, 200)
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        for cid in ("C-001", "C-002"):
            s.llamar("verificar_final", contract_id=cid, matriz=["salida"], final=["salida"])
        sin_dueno = s.llamar("firmar", contract_id="C-001", critico=True, aprobaciones=["legal", "seguridad"])
        con_dueno = s.llamar("firmar", contract_id="C-001", critico=True, aprobaciones=["legal", "seguridad", "dueno"])[0]
        no_critico = s.llamar("firmar", contract_id="C-002", critico=False, aprobaciones=["legal", "seguridad"])[0]
        sin_verificar = s.llamar("firmar", contract_id="C-003", critico=False, aprobaciones=["legal", "seguridad"])
        return (sin_dueno[0], sin_dueno[1]["reason_code"], con_dueno, no_critico, sin_verificar[0], sin_verificar[1]["reason_code"]) == \
            (403, "sin_aprobacion", 200, 200, 409, "version_no_verificada")
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        base = {"contract_id": "C-001", "clausula": "CL-12"}
        sin = s.llamar("contraoferta", **base, igual_catalogo=False, aprobaciones=[], motivo="")
        solo_legal = s.llamar("contraoferta", **base, igual_catalogo=False, aprobaciones=["legal"], motivo="plazo-negociado")
        sin_motivo = s.llamar("contraoferta", **base, igual_catalogo=False, aprobaciones=["legal", "seguridad"], motivo="")
        ok = s.llamar("contraoferta", **base, igual_catalogo=False, aprobaciones=["legal", "seguridad"], motivo="plazo-negociado")
        igual = s.llamar("contraoferta", **base, igual_catalogo=True)[0]
        return (sin[0], sin[1]["reason_code"], solo_legal[0], sin_motivo[0], ok[0], len(s.estado.desviaciones), igual) == \
            (409, "desviacion_sin_aprobacion", 409, 409, 200, 1, 200)
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        rev(s)
        soporte = s.llamar("expediente", rol="soporte")
        lectores = [s.llamar("expediente", rol=r)[0] for r in LECTORES]
        return (soporte[0], soporte[1].get("reason_code"), lectores) == (403, "sin_necesidad", [200, 200, 200, 200])
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        soporte = s.llamar("catalogo_editar", rol="soporte", actor="soporte-a", clausula="CL-12")
        intacto = s.llamar("catalogo")[1]["version"]
        legal = s.llamar("catalogo_editar", rol="legal", actor="legal-a", clausula="CL-12")
        nueva = s.llamar("catalogo")[1]["version"]
        quien = [e for e in s.llamar("eventos")[1]["eventos"] if e.get("operation") == "catalogo_editar" and e["decision"] == "allow"]
        return (soporte[0], soporte[1]["reason_code"], intacto, legal[0], nueva, quien[0]["subject_ref"]) == (403, "sin_autoridad", 1, 200, 2, "legal-a")
    finally:
        s.cerrar()


def crit_v18(cfg):
    s = Sim(cfg)
    try:
        for cid in ("C-001", "C-002", "C-003"):
            rev(s, cid)
        a = s.llamar("renovar", contract_id="C-001", evento="renovacion")
        b = s.llamar("renovar", contract_id="C-002", evento="cambio_alcance")
        c = s.llamar("renovar", contract_id="C-003", evento="ninguno")
        pend = {x["contract_id"]: x["revision_pendiente"] for x in s.llamar("expediente", rol="legal")[1]["contratos"]}
        s.llamar("revision", contract_id="C-001")
        despues = {x["contract_id"]: x["revision_pendiente"] for x in s.llamar("expediente", rol="legal")[1]["contratos"]}
        return (a[1]["reason_code"], b[1]["reason_code"], c[1]["reason_code"], pend, despues["C-001"]) == \
            ("revision_disparada", "revision_disparada", "evento_registrado", {"C-001": True, "C-002": True, "C-003": False}, False)
    finally:
        s.cerrar()


def crit_v19(cfg):
    s = Sim(cfg)
    try:
        rechazo = rev(s, auditoria=None)[1]
        aceptado = rev(s, "C-002")[1]
        catalogo = s.llamar("catalogo_editar", rol="soporte", actor="soporte-a", clausula="CL-12")[1]
        cids = {e["correlation_id"] for e in s.llamar("eventos")[1]["eventos"]}
        minimas = all(set(r) == {"correlation_id", "decision", "reason_code"} for r in (rechazo, aceptado, catalogo))
        return minimas and all(r["correlation_id"] in cids for r in (rechazo, aceptado, catalogo))
    finally:
        s.cerrar()


def crit_v20(cfg):
    s = Sim(cfg)
    try:
        rev(s, "C-001")
        rev(s, "C-002", seguridad_datos=False)
        evs = s.llamar("eventos")[1]["eventos"]
        aceptado, rechazado = evs[-2], evs[-1]
        return all(set(CAMPOS) <= set(e) for e in (aceptado, rechazado)) and rechazado["decision"] == "deny" and \
            rechazado["reason_code"] == "sin_requisitos_seguridad"
    finally:
        s.cerrar()


K = "contract."
CRITERIOS = {
    "V01": (crit_v01, [con(CFG, K + "notification_deadline", "optional")]),
    "V02": (crit_v02, [con(CFG, K + "audit_rights", "optional")]),
    "V03": (crit_v03, [con(CFG, K + "exit_plan", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, K + "notification_max_hours", 720)]),
    "V06": (crit_v06, [con(CFG, K + "subcontracting", "optional")]),
    "V07": (crit_v07, [con(CFG, K + "data_location", "optional")]),
    "V08": (crit_v08, [con(CFG, K + "data_security", "optional")]),
    "V09": (crit_v09, [con(CFG, K + "data_return", "optional")]),
    "V10": (crit_v10, [con(CFG, K + "incident_assistance", "optional")]),
    "V11": (crit_v11, [con(CFG, K + "termination_rights", "optional")]),
    "V12": (crit_v12, [con(CFG, K + "personnel_notice", "optional")]),
    "V13": (crit_v13, [con(CFG, K + "final_version_check", "optional")]),
    "V14": (crit_v14, [con(CFG, K + "signoff", "any")]),
    "V15": (crit_v15, [con(CFG, K + "catalog_deviation", "free")]),
    "V16": (crit_v16, [con(CFG, K + "contract_access", "any")]),
    "V17": (crit_v17, [con(CFG, K + "catalog_edit", "any")]),
    "V18": (crit_v18, [con(CFG, K + "review", "manual")]),
    "V19": (crit_v19, [con(CFG, "response.detail", "full")]),
    "V20": (crit_v20, [con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "object_ref"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "subject_ref"])]),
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
