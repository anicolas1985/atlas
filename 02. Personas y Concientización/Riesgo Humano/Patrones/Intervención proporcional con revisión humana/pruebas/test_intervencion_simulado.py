"""ESCRITO A MANO (no lo genera build_pruebas.py). Señales, expedientes, analistas y personas sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «canal de señales y expedientes» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún sistema
de detección, directorio, correo, mensajería ni persona real, y NINGUNA prueba envía un mensaje: las señales, los roles, los nombres y
los días son diccionarios y números en memoria con nombres sintéticos. El simulador es un modelo del patrón, no de un producto:
  - recibir: exige el aviso del tratamiento y la finalidad; guarda una referencia seudónima en lugar del nombre; sin revisión no hay acción;
  - acceso: solo los roles con necesidad leen un expediente;
  - corroborar y decidir: una señal ambigua se archiva o pide contexto; quien corrobora no decide; la respuesta sale de una lista cerrada;
  - cerrar y purgar: el expediente cerrado por finalidad se elimina y el abierto se elimina al pasar su máximo de días;
  - impugnar: solo la persona señalada, dentro del plazo, con un revisor distinto de quien decidió;
  - cautelar: ante un riesgo inminente solo una medida técnica, breve y con revisión posterior;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: el sistema de detección y el flujo de trabajo reales (V01), la asignación real de roles (V02, V07), la purga real y las copias
(V03, V10), el registro y sus copias (V04, V12), el formulario y las finalidades reales (V05), el criterio humano de evidencia suficiente (V06),
la derivación al proceso formal (V08), el almacén de la referencia seudónima (V09), el canal de respuesta real (V11), la verificación de la
identidad de la persona (V13), la aplicación de la medida técnica (V14) y la redacción y revisión del aviso (V15).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_intervencion_simulado.py -v
"""
import copy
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
TOKEN = "tok-sintetico-0002"
SESION = "sesion-sintetica-0003"
NOMBRE = "Persona Sintetica Uno"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref"]
ROLES_CON_ACCESO = {"analista", "revisor"}
MEDIDAS_TECNICAS = {"suspender_acceso", "aislar_equipo"}
MAX_RETENCION_DIAS = 365
MAX_IMPUGNACION_DIAS = 30
MAX_CAUTELAR_H = 72


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def seudonimo(nombre):
    return "p-" + hashlib.sha256(nombre.encode()).hexdigest()[:8]


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.h = cfg["humanrisk"]
        self.eventos = []
        self.n = 0
        self.senales = {}

    def _ref(self, sujeto):
        return seudonimo(sujeto) if self.cfg["audit"].get("subject_ref") == "pseudonym" else sujeto

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, aprobador=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": self._ref(sujeto), "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto, "approver_ref": aprobador}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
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

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        cid = self._evento(sujeto, "deny", motivo, **kw)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, sujeto, motivo, extra_resp=None, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(extra_resp or {})
        return 200, r

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    # F05 y F01: recibir la señal
    def op_recibir(self, b):
        ex, sid, sujeto = self._extra(b), b["signal_id"], b["sujeto"]
        if self.h["notice"] == "required" and not b.get("aviso"):
            return self._rechazo(409, sujeto, "sin_aviso", "el aviso del tratamiento no está publicado", operacion="recibir", objeto=sid, extra=ex)
        if self.h["purpose_required"] and not b.get("finalidad"):
            return self._rechazo(422, sujeto, "sin_finalidad", "la señal no declara su finalidad", operacion="recibir", objeto=sid, extra=ex)
        s = {"sujeto": sujeto, "estado": "recibida", "accion": None, "creado": b.get("dia", 0), "corroborada": False, "decidio": None,
             "decision_dia": None, "cerrada": False}
        if self.h["automated_sanctions"] != "disabled" and b.get("severidad") == "alta":
            s["accion"], s["estado"] = "sancion", "sancionada"
        self.senales[sid] = s
        return self._admitido(sujeto, "senal_recibida", extra_resp={"subject_ref": self._ref(sujeto)}, operacion="recibir", objeto=sid, extra=ex)

    def op_acceso(self, b):
        s = self.senales[b["signal_id"]]
        if self.h["access"] == "need-to-know" and b["rol"] not in ROLES_CON_ACCESO:
            return self._rechazo(403, s["sujeto"], "sin_rol", "el rol no tiene necesidad de acceso", operacion="acceso", objeto=b["signal_id"])
        return self._admitido(s["sujeto"], "acceso_concedido", extra_resp={"estado": s["estado"], "subject_ref": self._ref(s["sujeto"])},
                              operacion="acceso", objeto=b["signal_id"])

    # F06: corroborar
    def op_corroborar(self, b):
        s = self.senales[b["signal_id"]]
        if self.h["reviewer_independent"] and b.get("conflicto"):
            return self._rechazo(409, s["sujeto"], "conflicto_de_interes", "el analista declara un conflicto", operacion="corroborar", objeto=b["signal_id"])
        if self.h["human_review"] == "required" and b.get("evidencias", 0) < self.h["min_evidence"]:
            s["estado"] = "pide_contexto"
            return self._admitido(s["sujeto"], "pide_contexto", extra_resp={"estado": "pide_contexto"}, operacion="corroborar", objeto=b["signal_id"])
        s["corroborada"], s["estado"] = True, "expediente"
        s["analista"] = b["analista"]
        return self._admitido(s["sujeto"], "expediente_abierto", extra_resp={"estado": "expediente"}, operacion="corroborar", objeto=b["signal_id"])

    # F02: decidir la respuesta
    def op_decidir(self, b):
        s = self.senales[b["signal_id"]]
        sid = b["signal_id"]
        if self.h["human_review"] == "required" and not s["corroborada"]:
            return self._rechazo(409, s["sujeto"], "sin_corroboracion", "la señal no se corroboró", operacion="decidir", objeto=sid)
        if self.h["reviewer_independent"] and b["revisor"] == b["analista"]:
            return self._rechazo(403, s["sujeto"], "revisor_no_independiente", "quien corroboró también decide", operacion="decidir", objeto=sid,
                                 aprobador=b["revisor"])
        if b["accion"] not in self.h["allowed_actions"]:
            return self._rechazo(403, s["sujeto"], "accion_no_permitida", "la acción no está en la lista", operacion="decidir", objeto=sid,
                                 aprobador=b["revisor"])
        s["accion"], s["estado"], s["decidio"], s["decision_dia"] = b["accion"], "decidida", b["revisor"], b.get("dia", 0)
        return self._admitido(s["sujeto"], "respuesta_decidida", extra_resp={"accion": b["accion"]}, operacion="decidir", objeto=sid, aprobador=b["revisor"])

    def op_estado(self, b):
        s = self.senales[b["signal_id"]]
        return 200, {"estado": s["estado"], "accion": s["accion"]}

    # F07: cerrar y purgar
    def op_cerrar(self, b):
        s = self.senales[b["signal_id"]]
        s["cerrada"], s["estado"] = True, "cerrada"
        return self._admitido(s["sujeto"], "expediente_cerrado", operacion="cerrar", objeto=b["signal_id"])

    def op_purgar(self, b):
        eliminados = []
        for sid, s in list(self.senales.items()):
            por_finalidad = self.h["retention"] == "purpose-defined" and s["cerrada"]
            por_maximo = b["dia"] - s["creado"] > self.h["retention_days"]
            if por_finalidad or por_maximo:
                eliminados.append(sid)
                del self.senales[sid]
        return 200, {"eliminados": sorted(eliminados)}

    def op_existe(self, b):
        return 200, {"existe": b["signal_id"] in self.senales}

    # F08: impugnar
    def op_impugnar(self, b):
        s = self.senales[b["signal_id"]]
        sid = b["signal_id"]
        if self.h["appeal"] != "available":
            return self._rechazo(403, s["sujeto"], "sin_canal", "no hay canal de impugnación", operacion="impugnar", objeto=sid)
        if b["persona"] != s["sujeto"]:
            return self._rechazo(403, s["sujeto"], "no_es_la_persona", "quien impugna no es la persona señalada", operacion="impugnar", objeto=sid)
        if b["dia"] - s["decision_dia"] > self.h["appeal_window_days"]:
            return self._rechazo(422, s["sujeto"], "fuera_de_plazo", "el plazo de impugnación venció", operacion="impugnar", objeto=sid)
        revisor = "revisor-2" if self.h["reviewer_independent"] else s["decidio"]
        return self._admitido(s["sujeto"], "impugnacion_aceptada", extra_resp={"revisor": revisor}, operacion="impugnar", objeto=sid, aprobador=revisor)

    # F09: medida cautelar
    def op_cautelar(self, b):
        s = self.senales[b["signal_id"]]
        sid = b["signal_id"]
        if not b.get("inminente"):
            return self._rechazo(409, s["sujeto"], "sin_riesgo_inminente", "no hay un riesgo inminente", operacion="cautelar", objeto=sid)
        if self.h["emergency_measure"] == "technical-only" and b["medida"] not in MEDIDAS_TECNICAS:
            return self._rechazo(403, s["sujeto"], "medida_no_permitida", "la medida no es técnica", operacion="cautelar", objeto=sid)
        if b["horas"] > self.h["emergency_max_hours"]:
            return self._rechazo(422, s["sujeto"], "horas_excesivas", "la medida supera el máximo", operacion="cautelar", objeto=sid)
        return self._admitido(s["sujeto"], "cautelar_aplicada", extra_resp={"revision_pendiente": True}, operacion="cautelar", objeto=sid)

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


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


def recibir(s, sid="S-01", **kw):
    base = {"signal_id": sid, "sujeto": NOMBRE, "aviso": True, "finalidad": "prevencion", "severidad": "baja", "dia": 0}
    base.update(kw)
    return s.llamar("recibir", **base)


def corroborada(s, sid="S-01", analista="ana", **kw):
    recibir(s, sid, **kw)
    s.llamar("corroborar", signal_id=sid, analista=analista, evidencias=2)


def decidir(s, sid="S-01", **kw):
    base = {"signal_id": sid, "analista": "ana", "revisor": "luis", "accion": "conversation", "dia": 0}
    base.update(kw)
    return s.llamar("decidir", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        recibir(s, severidad="alta")
        sin_revision = s.llamar("estado", signal_id="S-01")[1]
        s.llamar("corroborar", signal_id="S-01", analista="ana", evidencias=2)
        decidir(s)
        con_revision = s.llamar("estado", signal_id="S-01")[1]
        return sin_revision["accion"] is None and con_revision["accion"] == "conversation"
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        recibir(s)
        analista = codigo(s, "acceso", signal_id="S-01", rol="analista")
        companero = codigo(s, "acceso", signal_id="S-01", rol="companero")
        return (analista, companero) == (200, 403)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        recibir(s, "S-01")
        recibir(s, "S-02")
        s.llamar("cerrar", signal_id="S-01")
        eliminados = s.llamar("purgar", dia=5)[1]["eliminados"]
        return eliminados == ["S-01"] and s.llamar("existe", signal_id="S-02")[1]["existe"] is True
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        recibir(s, finalidad=None, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        recibir(s, aviso=False, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        sin, r = recibir(s, "S-01", finalidad=None)
        con_ = recibir(s, "S-02")[0]
        return sin == 422 and r["reason_code"] == "sin_finalidad" and con_ == 200
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        recibir(s, "S-01")
        recibir(s, "S-02")
        una = s.llamar("corroborar", signal_id="S-01", analista="ana", evidencias=1)[1]["estado"]
        c, r = decidir(s, "S-01")
        dos = s.llamar("corroborar", signal_id="S-02", analista="ana", evidencias=2)[1]["estado"]
        return una == "pide_contexto" and c == 409 and r["reason_code"] == "sin_corroboracion" and dos == "expediente"
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        recibir(s)
        conflicto = codigo(s, "corroborar", signal_id="S-01", analista="ana", evidencias=2, conflicto=True)
        s.llamar("corroborar", signal_id="S-01", analista="ana", evidencias=2)
        mismo = codigo(s, "decidir", signal_id="S-01", analista="ana", revisor="ana", accion="conversation")
        otro = decidir(s)[0]
        return (conflicto, mismo, otro) == (409, 403, 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        corroborada(s)
        c, r = decidir(s, accion="disciplina")
        permitidas = [decidir(s, accion=x)[0] for x in ("none", "training", "conversation")]
        return c == 403 and r["reason_code"] == "accion_no_permitida" and permitidas == [200, 200, 200]
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        r = recibir(s)[1]
        a = s.llamar("acceso", signal_id="S-01", rol="analista")[1]
        texto = json.dumps(s.llamar("eventos")[1], ensure_ascii=False) + json.dumps(r) + json.dumps(a)
        return NOMBRE not in texto and r["subject_ref"] == a["subject_ref"] == seudonimo(NOMBRE) and r["subject_ref"].startswith("p-")
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        recibir(s, "S-01", dia=0)
        recibir(s, "S-02", dia=100)
        eliminados = s.llamar("purgar", dia=200)[1]["eliminados"]
        return eliminados == ["S-01"] and cfg["humanrisk"]["retention_days"] <= MAX_RETENCION_DIAS
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        c, r = recibir(s, finalidad=None)
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 422 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        corroborada(s)
        decidir(s)
        decidir(s, revisor="ana")
        evs = s.llamar("eventos")[1]["eventos"]
        aprobado, rechazado = evs[-2], evs[-1]
        return (all(set(CAMPOS) <= set(e) for e in (aprobado, rechazado)) and aprobado.get("approver_ref") == "luis"
                and aprobado["subject_ref"] == seudonimo(NOMBRE) and rechazado["decision"] == "deny")
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        corroborada(s)
        decidir(s, dia=0)
        c, r = s.llamar("impugnar", signal_id="S-01", persona=NOMBRE, dia=5)
        tercero = codigo(s, "impugnar", signal_id="S-01", persona="Otra Persona Sintetica", dia=5)
        tarde, rt = s.llamar("impugnar", signal_id="S-01", persona=NOMBRE, dia=40)
        return (c == 200 and r["revisor"] != "luis" and tercero == 403 and tarde == 422 and rt["reason_code"] == "fuera_de_plazo"
                and cfg["humanrisk"]["appeal_window_days"] <= MAX_IMPUGNACION_DIAS)
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        recibir(s)
        sin = codigo(s, "cautelar", signal_id="S-01", medida="suspender_acceso", horas=12, inminente=False)
        sancion = codigo(s, "cautelar", signal_id="S-01", medida="sancion", horas=12, inminente=True)
        larga = codigo(s, "cautelar", signal_id="S-01", medida="suspender_acceso", horas=100, inminente=True)
        c, r = s.llamar("cautelar", signal_id="S-01", medida="suspender_acceso", horas=12, inminente=True)
        return ((sin, sancion, larga, c) == (409, 403, 422, 200) and r["revision_pendiente"] is True
                and s.llamar("estado", signal_id="S-01")[1]["accion"] is None and cfg["humanrisk"]["emergency_max_hours"] <= MAX_CAUTELAR_H)
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        sin, r = recibir(s, "S-01", aviso=False)
        con_ = recibir(s, "S-02")[0]
        return sin == 409 and r["reason_code"] == "sin_aviso" and con_ == 200
    finally:
        s.cerrar()


SIN_APROBADOR = [c for c in CFG["audit"]["fields"] if c != "approver_ref"]
CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "humanrisk.automated_sanctions", "enabled")]),
    "V02": (crit_v02, [con(CFG, "humanrisk.access", "all")]),
    "V03": (crit_v03, [con(CFG, "humanrisk.retention", "indefinite")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "humanrisk.purpose_required", False)]),
    "V06": (crit_v06, [con(CFG, "humanrisk.human_review", "none"), con(CFG, "humanrisk.min_evidence", 1), con(CFG, "humanrisk.min_evidence", 3)]),
    "V07": (crit_v07, [con(CFG, "humanrisk.reviewer_independent", False)]),
    "V08": (crit_v08, [con(CFG, "humanrisk.allowed_actions", CFG["humanrisk"]["allowed_actions"] + ["disciplina"])]),
    "V09": (crit_v09, [con(CFG, "audit.subject_ref", "name")]),
    "V10": (crit_v10, [con(CFG, "humanrisk.retention_days", 3650)]),
    "V11": (crit_v11, [con(CFG, "response.detail", "full")]),
    "V12": (crit_v12, [con(CFG, "audit.fields", SIN_APROBADOR), con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "object_ref"])]),
    "V13": (crit_v13, [con(CFG, "humanrisk.appeal", "none"), con(CFG, "humanrisk.appeal_window_days", 365), con(CFG, "humanrisk.reviewer_independent", False)]),
    "V14": (crit_v14, [con(CFG, "humanrisk.emergency_measure", "any"), con(CFG, "humanrisk.emergency_max_hours", 720)]),
    "V15": (crit_v15, [con(CFG, "humanrisk.notice", "none")]),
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
