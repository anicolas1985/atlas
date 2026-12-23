"""ESCRITO A MANO (no lo genera build_pruebas.py). Activos, riesgos, personas, roles y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V19 contra un «registro de riesgo residual» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún
registro de riesgos, GRC, directorio, comité ni persona reales: los activos, las delegaciones y los días son diccionarios y números
en memoria con nombres sintéticos. El simulador es un modelo del patrón, no de un producto ni de una norma:
  - evaluar: la escala debe ser una de las aprobadas y la misma para impacto y probabilidad; el activo debe tener dueño; la severidad
    sale de la criticidad del inventario y no de lo que declare el dueño;
  - aceptar: exige una sesión del aprobador, una delegación registrada y vigente, la autoridad que corresponde a la severidad, que
    el aprobador no sea quien pidió la aceptación, una justificación y una fecha de expiración dentro del máximo;
  - estado y avisos: una aceptación vencida vuelve a reevaluación, y las que vencen dentro del aviso previo se listan;
  - cambio: un cambio relevante reabre la aceptación;
  - delegar: solo la función ejecutiva de riesgo delega, con un vencimiento máximo;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el registro no admite ediciones; el rechazo
    vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una organización real lo tenga.
Siguen manuales: la autenticación real del aprobador (V17), la delegación real del comité y quién es la función ejecutiva
(V02, V14, V19), cómo se clasifica un activo real y si el inventario es correcto (V07), la independencia real entre solicitante y
aprobador (V08), el contenido de la justificación (V12), los avisos reales a las personas (V11), las fuentes reales de cambios
(V13) y el registro real y sus copias (V04, V15, V16, V18).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_riesgo_residual_simulado.py -v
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
MAX_PLAZO_DIAS = 365
MAX_DELEGACION_DIAS = 730
ESCALAS_APROBADAS = {"ESC-1", "ESC-2"}
RANGO = {"low": 0, "medium": 1, "high": 2, "critical": 3}
ROLES = {"service-owner": 0, "domain-lead": 1, "director": 2, "risk-committee": 3}
CAMBIOS_RELEVANTES = {"criticidad_sube", "explotacion_activa"}
EJECUTIVOS = {"exec-1"}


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
        self.r = cfg["risk"]
        self.eventos = []
        self.n = 0
        self.riesgos = {}
        self.activos = {
            "A-01": {"criticidad": "critical", "dueno": "owner-a"},
            "A-02": {"criticidad": "low", "dueno": "owner-b"},
            "A-03": {"criticidad": "high", "dueno": None},
            "A-04": {"criticidad": "medium", "dueno": "owner-a"},
            "A-05": {"criticidad": "high", "dueno": "owner-a"},
        }
        self.delegaciones = {
            "alice": {"rol": "risk-committee", "hasta": 365}, "bob": {"rol": "director", "hasta": 365},
            "dora": {"rol": "domain-lead", "hasta": 365}, "sam": {"rol": "service-owner", "hasta": 365},
            "owner-b": {"rol": "service-owner", "hasta": 365}, "old": {"rol": "director", "hasta": 10},
        }

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, aprobador=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto, "approver_ref": aprobador}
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

    # F05, F01, F06: evaluar con la escala aprobada, con dueño y con la severidad del inventario
    def op_evaluar(self, b):
        ex, actor = self._extra(b), b["actor"]
        activo = self.activos.get(b["asset_id"])
        if activo is None:
            return self._rechazo(422, actor, "activo_inexistente", "el activo no está en el inventario", operacion="evaluar",
                                 objeto=b["asset_id"], extra=ex)
        if self.r["scale"] == "approved" and not {b["escala_impacto"], b["escala_probabilidad"]} <= ESCALAS_APROBADAS:
            return self._rechazo(422, actor, "escala_no_aprobada", "la escala no es una de las aprobadas", operacion="evaluar",
                                 objeto=b["asset_id"], extra=ex)
        if self.r["scale_per_assessment"] == "single" and b["escala_impacto"] != b["escala_probabilidad"]:
            return self._rechazo(422, actor, "escalas_mezcladas", "impacto y probabilidad usan escalas distintas", operacion="evaluar",
                                 objeto=b["asset_id"], extra=ex)
        if self.r["owner"] == "required" and not activo["dueno"]:
            return self._rechazo(422, actor, "sin_dueno", "el activo no tiene dueño", operacion="evaluar", objeto=b["asset_id"], extra=ex)
        if self.r["severity_source"] == "asset-criticality":
            severidad = activo["criticidad"]
        else:
            severidad = b.get("severidad_declarada") or activo["criticidad"]
        rid = f"R-{len(self.riesgos) + 1:02d}"
        self.riesgos[rid] = {"asset": b["asset_id"], "dueno": activo["dueno"], "solicitante": actor, "severidad": severidad,
                             "estado": "evaluado", "hasta": None}
        return self._admitido(actor, "riesgo_evaluado", extra_resp={"risk_id": rid, "severidad": severidad}, operacion="evaluar", objeto=rid)

    # F07, F02: aceptar con autoridad, delegación vigente, separación, justificación y expiración
    def op_aceptar(self, b):
        ex = self._extra(b)
        rid, aprobador = b["risk_id"], b["aprobador"]
        riesgo = self.riesgos[rid]
        sujeto = riesgo["solicitante"]
        kw = {"operacion": "aceptar", "objeto": rid, "aprobador": aprobador, "extra": ex}
        if self.r["approver_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, sujeto, "sin_sesion", "no hay sesión del aprobador", **kw)
        entrada = self.delegaciones.get(aprobador)
        rol = entrada["rol"] if entrada else None
        if self.r["delegation"] == "registered-and-current":
            if entrada is None:
                return self._rechazo(403, sujeto, "sin_delegacion", "el aprobador no tiene delegación registrada", **kw)
            if b["dia"] > entrada["hasta"]:
                return self._rechazo(403, sujeto, "delegacion_vencida", "la delegación del aprobador venció", **kw)
        elif rol is None:
            rol = b.get("rol")
        if self.r["acceptance_authority"] == "delegated":
            necesario = self.r["authority_by_severity"][riesgo["severidad"]]
            if ROLES.get(rol, -1) < ROLES[necesario]:
                return self._rechazo(403, sujeto, "sin_autoridad", f"{rol} no acepta un riesgo {riesgo['severidad']}", **kw)
        if self.r["separation_of_duties"] == "required" and aprobador in (riesgo["solicitante"], riesgo["dueno"]):
            return self._rechazo(403, sujeto, "auto_aceptacion", "el aprobador pidió o es dueño del riesgo", **kw)
        if self.r["acceptance_justification"] == "required" and not b.get("motivo"):
            return self._rechazo(422, sujeto, "sin_justificacion", "la aceptación no tiene justificación", **kw)
        dias = b.get("dias")
        if self.r["expiry"] == "mandatory-if-accepted":
            if not dias:
                return self._rechazo(422, sujeto, "sin_fecha", "la aceptación no tiene fecha de expiración", **kw)
            if dias > self.r["max_acceptance_days"]:
                return self._rechazo(422, sujeto, "plazo_excesivo", f"{dias} días supera el máximo", **kw)
        riesgo["estado"] = "aceptado"
        riesgo["hasta"] = b["dia"] + dias if dias else None
        return self._admitido(sujeto, "riesgo_aceptado", **kw)

    # F08: expiración y aviso previo
    def op_estado(self, b):
        riesgo = self.riesgos[b["risk_id"]]
        vencido = riesgo["estado"] == "aceptado" and riesgo["hasta"] is not None and b["dia"] > riesgo["hasta"]
        if vencido and self.r["on_expiry"] == "reopen":
            riesgo["estado"] = "por_reevaluar"
            self._evento(riesgo["solicitante"], "reopen", "aceptacion_vencida", operacion="estado", objeto=b["risk_id"])
        return 200, {"estado": riesgo["estado"]}

    def op_avisos(self, b):
        lista = [rid for rid, x in self.riesgos.items()
                 if x["estado"] == "aceptado" and x["hasta"] is not None and 0 <= x["hasta"] - b["dia"] <= self.r["expiry_notice_days"]]
        return 200, {"avisos": lista}

    # F11: un cambio relevante reabre la aceptación
    def op_cambio(self, b):
        riesgo = self.riesgos[b["risk_id"]]
        if self.r["reassess_on_change"] == "required" and b["tipo"] in CAMBIOS_RELEVANTES and riesgo["estado"] == "aceptado":
            riesgo["estado"] = "por_reevaluar"
            self._evento(b["actor"], "reopen", "cambio_relevante", operacion="cambio", objeto=b["risk_id"])
        return 200, {"estado": riesgo["estado"]}

    # F09: otorgar una delegación
    def op_delegar(self, b):
        kw = {"operacion": "delegar", "objeto": b["persona"], "aprobador": b["emisor"]}
        if self.r["delegation_issuer"] == "risk-executive" and b["emisor"] not in EJECUTIVOS:
            return self._rechazo(403, b["emisor"], "sin_autoridad_para_delegar", "solo la función ejecutiva delega", **kw)
        dias = b.get("dias")
        if not dias or dias > self.r["delegation_max_days"]:
            return self._rechazo(422, b["emisor"], "vencimiento_excesivo", f"{dias} días no es un vencimiento válido", **kw)
        self.delegaciones[b["persona"]] = {"rol": b["rol"], "hasta": b["dia"] + dias}
        return self._admitido(b["emisor"], "delegacion_otorgada", **kw)

    # F04: registro sin ediciones
    def op_editar(self, b):
        kw = {"operacion": "editar", "objeto": b["correlation_id"]}
        if self.cfg["audit"].get("append_only"):
            return self._rechazo(409, b["actor"], "registro_inmutable", "el registro no admite ediciones", **kw)
        for e in self.eventos:
            if e["correlation_id"] == b["correlation_id"]:
                e["decision"] = b["decision_nueva"]
        return self._admitido(b["actor"], "evento_editado", **kw)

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


def evaluar(s, activo="A-01", actor="owner-a", **kw):
    base = {"actor": actor, "asset_id": activo, "escala_impacto": "ESC-1", "escala_probabilidad": "ESC-1"}
    base.update(kw)
    return s.llamar("evaluar", **base)


def aceptar(s, rid="R-01", aprobador="alice", **kw):
    base = {"risk_id": rid, "aprobador": aprobador, "sesion": "valida", "motivo": "plazo de la corrección acordado", "dias": 30, "dia": 0}
    base.update(kw)
    return s.llamar("aceptar", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        ajena = evaluar(s, escala_impacto="ESC-X", escala_probabilidad="ESC-X")
        aprobada = evaluar(s)[0]
        return (ajena[0], ajena[1]["reason_code"], aprobada) == (422, "escala_no_aprobada", 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)  # R-01 crítico
        evaluar(s, "A-05")  # R-02 alto
        director = aceptar(s, "R-01", "bob")
        jefe_de_dominio = aceptar(s, "R-02", "dora")[0]
        comite = aceptar(s, "R-01", "alice")[0]
        return (director[0], director[1]["reason_code"], jefe_de_dominio, comite) == (403, "sin_autoridad", 403, 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        sin = aceptar(s, dias=None)
        con_ = aceptar(s)[0]
        return (sin[0], sin[1]["reason_code"], con_) == (422, "sin_fecha", 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        aceptar(s, sesion=None, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        aceptar(s, aprobador="dora", credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        mezcla = evaluar(s, escala_impacto="ESC-1", escala_probabilidad="ESC-2")
        igual = evaluar(s, escala_impacto="ESC-2", escala_probabilidad="ESC-2")[0]
        return (mezcla[0], mezcla[1]["reason_code"], igual) == (422, "escalas_mezcladas", 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        sin = evaluar(s, "A-03")
        con_ = evaluar(s, "A-01")[0]
        return (sin[0], sin[1]["reason_code"], con_) == (422, "sin_dueno", 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        c, r = evaluar(s, severidad_declarada="low")
        director = aceptar(s, r["risk_id"], "bob")
        return (c, r["severidad"], director[0], director[1]["reason_code"]) == (200, "critical", 403, "sin_autoridad")
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        evaluar(s, "A-02", actor="owner-b")
        propio = aceptar(s, "R-01", "owner-b")
        otro = aceptar(s, "R-01", "sam")[0]
        return (propio[0], propio[1]["reason_code"], otro) == (403, "auto_aceptacion", 200) and \
            cfg["risk"]["separation_of_duties"] == "required"
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        larga = aceptar(s, dias=400)
        en_el_limite = aceptar(s, dias=180)[0]
        corta = aceptar(s, dias=90)[0]
        return (larga[0], larga[1]["reason_code"], en_el_limite, corta) == (422, "plazo_excesivo", 200, 200) and \
            cfg["risk"]["max_acceptance_days"] <= MAX_PLAZO_DIAS
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        aceptar(s, dias=30)
        d20 = s.llamar("estado", risk_id="R-01", dia=20)[1]["estado"]
        d31 = s.llamar("estado", risk_id="R-01", dia=31)[1]["estado"]
        nueva = aceptar(s, dia=31)[0]
        return (d20, d31, nueva) == ("aceptado", "por_reevaluar", 200)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        evaluar(s, "A-04")
        aceptar(s, "R-01", "alice", dias=30)
        aceptar(s, "R-02", "dora", dias=90)
        avisos = s.llamar("avisos", dia=10)[1]["avisos"]
        return avisos == ["R-01"]
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        sin = aceptar(s, motivo=None)
        con_ = aceptar(s)[0]
        return (sin[0], sin[1]["reason_code"], con_) == (422, "sin_justificacion", 200)
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        evaluar(s, "A-04")
        aceptar(s, "R-01", "alice")
        aceptar(s, "R-02", "bob")
        relevante = s.llamar("cambio", risk_id="R-01", tipo="criticidad_sube", actor="owner-a", dia=5)[1]["estado"]
        menor = s.llamar("cambio", risk_id="R-02", tipo="texto_editado", actor="owner-a", dia=5)[1]["estado"]
        return (relevante, menor) == ("por_reevaluar", "aceptado")
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        evaluar(s, "A-05")
        sin_registro = aceptar(s, "R-01", "zoe", rol="risk-committee")
        vencida = aceptar(s, "R-01", "old", dia=20)
        vigente = aceptar(s, "R-01", "bob", dia=0)[0]
        return (sin_registro[0], sin_registro[1]["reason_code"], vencida[0], vencida[1]["reason_code"], vigente) == \
            (403, "sin_delegacion", 403, "delegacion_vencida", 200)
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        c, r = aceptar(s, "R-01", "bob")
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        aceptar(s, "R-01", "bob")  # rechazo: sin autoridad
        aceptar(s, "R-01", "alice")  # aceptación
        evs = s.llamar("eventos")[1]["eventos"]
        rechazo, aceptado = evs[-2], evs[-1]
        return (all(set(CAMPOS) <= set(e) for e in (rechazo, aceptado)) and aceptado.get("approver_ref") == "alice"
                and rechazo.get("approver_ref") == "bob" and aceptado["subject_ref"] == "owner-a" and rechazo["decision"] == "deny"
                and aceptado["decision"] == "allow")
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        sin = aceptar(s, sesion=None)
        con_ = aceptar(s)[0]
        return (sin[0], sin[1]["reason_code"], con_) == (401, "sin_sesion", 200)
    finally:
        s.cerrar()


def crit_v18(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        _, r = aceptar(s)
        editar = s.llamar("editar", correlation_id=r["correlation_id"], decision_nueva="deny", actor="owner-a")
        evs = s.llamar("eventos")[1]["eventos"]
        original = next(e for e in evs if e["correlation_id"] == r["correlation_id"])
        return (editar[0], editar[1]["reason_code"], original["decision"], evs[-1]["reason_code"]) == (409, "registro_inmutable", "allow", "registro_inmutable")
    finally:
        s.cerrar()


def crit_v19(cfg):
    s = Sim(cfg)
    try:
        evaluar(s, "A-05")
        sin_autoridad = s.llamar("delegar", emisor="bob", persona="eve", rol="risk-committee", dias=30, dia=0)
        larga = s.llamar("delegar", emisor="exec-1", persona="eve", rol="director", dias=1000, dia=0)[0]
        sin_vencimiento = s.llamar("delegar", emisor="exec-1", persona="eve", rol="director", dias=None, dia=0)[0]
        correcta = s.llamar("delegar", emisor="exec-1", persona="eve", rol="director", dias=30, dia=0)[0]
        aceptada = aceptar(s, "R-01", "eve")[0]
        return (sin_autoridad[0], sin_autoridad[1]["reason_code"], larga, sin_vencimiento, correcta, aceptada) == \
            (403, "sin_autoridad_para_delegar", 422, 422, 200, 200) and cfg["risk"]["delegation_max_days"] <= MAX_DELEGACION_DIAS
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "risk.scale", "any")]),
    "V02": (crit_v02, [con(CFG, "risk.acceptance_authority", "owner"), con(CFG, "risk.authority_by_severity.critical", "service-owner")]),
    "V03": (crit_v03, [con(CFG, "risk.expiry", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "risk.scale_per_assessment", "any")]),
    "V06": (crit_v06, [con(CFG, "risk.owner", "optional")]),
    "V07": (crit_v07, [con(CFG, "risk.severity_source", "owner-declared")]),
    "V08": (crit_v08, [con(CFG, "risk.separation_of_duties", "optional")]),
    "V09": (crit_v09, [con(CFG, "risk.max_acceptance_days", 3650)]),
    "V10": (crit_v10, [con(CFG, "risk.on_expiry", "keep")]),
    "V11": (crit_v11, [con(CFG, "risk.expiry_notice_days", 0), con(CFG, "risk.expiry_notice_days", 365)]),
    "V12": (crit_v12, [con(CFG, "risk.acceptance_justification", "optional")]),
    "V13": (crit_v13, [con(CFG, "risk.reassess_on_change", "optional")]),
    "V14": (crit_v14, [con(CFG, "risk.delegation", "none")]),
    "V15": (crit_v15, [con(CFG, "response.detail", "full")]),
    "V16": (crit_v16, [sin_campo("approver_ref"), sin_campo("correlation_id"), sin_campo("object_ref")]),
    "V17": (crit_v17, [con(CFG, "risk.approver_auth", "none")]),
    "V18": (crit_v18, [con(CFG, "audit.append_only", False)]),
    "V19": (crit_v19, [con(CFG, "risk.delegation_issuer", "any"), con(CFG, "risk.delegation_max_days", 3650)]),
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
