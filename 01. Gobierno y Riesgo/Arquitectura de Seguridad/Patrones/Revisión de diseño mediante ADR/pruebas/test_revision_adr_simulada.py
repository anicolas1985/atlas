"""ESCRITO A MANO (no lo genera build_pruebas.py). Personas, roles, ADR, cambios y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V16 contra un «registro de ADR» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún repositorio, sistema
de CI, directorio ni registro de decisiones reales: los ADR, los roles, las excepciones y los días son diccionarios y números en
memoria con nombres sintéticos. El simulador es un modelo del patrón, no de un producto ni de una norma:
  - proponer y editar: un ADR aprobado no se edita ni vuelve a propuesto; solo cambia de estado al ser reemplazado;
  - aprobar: sesión, autor distinto del aprobador, rol del aprobador en el mandato (el rol sale de la tabla del registro y no de la
    petición), revisor que no es el autor ni participó en el diseño, contenido mínimo (secciones y alternativas), vínculo al modelo
    de amenazas con cada amenaza tratada y fecha de revisión dentro del máximo;
  - reemplazar: solo con un ADR aprobado; el reemplazado se conserva con su enlace y el nuevo enlaza al reemplazado;
  - evaluar un cambio: si tiene un disparador, cita un ADR aprobado, vigente (revisión no vencida) y no reemplazado, o una excepción
    vigente; sin respuesta de la verificación no se integra; un cambio urgente tiene un plazo para su ADR;
  - excepción: aprobador distinto del solicitante, con vencimiento dentro del máximo;
  - cada operación deja un evento con los campos de config.yaml y sin lo que se excluye; el registro no admite ediciones; el rechazo
    vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una organización real lo tenga.
Siguen manuales: la autenticación real de las personas (V13), el mandato real y quién ocupa cada rol (V03), la protección real de
la rama y del historial (V01, V09), cómo la verificación real detecta un cambio de límite (V02), que el cambio implementado coincida
con lo decidido (V10), la independencia real del revisor (V06), que el contenido de cada sección sea sustancial (V05), que el modelo
de amenazas sea correcto (V07), el calendario real de revisiones y de excepciones (V08, V11), qué hace la organización al vencer un
plazo (V12) y el registro real y sus copias (V04, V14, V15, V16).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_revision_adr_simulada.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref",
          "approver_ref", "reviewer_ref"]
MAX_REVISION_DIAS = 730
MAX_EXCEPCION_DIAS = 180
MAX_RETROACTIVO_DIAS = 30
ROLES = {"ana": "autor", "luis": "autor", "sofia": "seguridad", "marta": "arq-lead", "tomas": "analista", "eve": "externo"}
APROBADORES = {"arq-lead", "comite-arq"}  # el mandato: roles que aprueban un ADR o una excepción
DISPARADORES = ["trust-boundary-change", "sensitive-data", "identity-change", "critical-dependency"]
SECCIONES = ["context", "decision", "alternatives", "consequences", "residual_risk", "threats"]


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
        self.a = cfg["adr"]
        self.w = cfg["waiver"]
        self.eventos = []
        self.n = 0
        self.adrs = {}
        self.excepciones = {}
        self.urgentes = {}
        self.ci_disponible = True

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, aprobador=None, revisor=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto, "approver_ref": aprobador, "reviewer_ref": revisor}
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

    def _sin_sesion(self, b):
        return self.a["decider_auth"] == "required" and b.get("sesion") != "valida"

    def _rol(self, persona, b):
        if self.a["role_source"] == "registry":
            return ROLES.get(persona)
        return b.get("rol_declarado") or ROLES.get(persona)

    # F05, F01: proponer
    def op_proponer(self, b):
        ex, autor, adr = self._extra(b), b["autor"], b["adr"]
        kw = {"operacion": "proponer", "objeto": adr["id"], "extra": ex}
        if self._sin_sesion(b):
            return self._rechazo(401, autor, "sin_sesion", "no hay sesión del autor", **kw)
        self.adrs[adr["id"]] = {"id": adr["id"], "estado": "propuesto", "autor": autor, "participantes": adr.get("participantes", [autor]),
                                "secciones": list(adr.get("secciones", [])), "alternativas": adr.get("alternativas", 0),
                                "amenazas_ref": adr.get("amenazas_ref"), "amenazas": adr.get("amenazas", []),
                                "revision_dias": adr.get("revision_dias"), "revision_abs": None, "reemplaza": None,
                                "reemplazado_por": None, "decision": adr.get("decision", "texto")}
        return self._admitido(autor, "adr_propuesto", extra_resp={"adr_id": adr["id"]}, **kw)

    # V01: editar un ADR o cambiarle el estado
    def op_editar(self, b):
        actor, adr = b["actor"], self.adrs[b["adr_id"]]
        kw = {"operacion": "editar", "objeto": adr["id"]}
        if "estado_nuevo" in b:
            if self.a["state"] == "proposed-approved-superseded" and not (adr["estado"] == "propuesto" and b["estado_nuevo"] == "aprobado"):
                return self._rechazo(409, actor, "transicion_invalida", "el estado solo avanza por aprobar o reemplazar", **kw)
            adr["estado"] = b["estado_nuevo"]
            return self._admitido(actor, "estado_cambiado", **kw)
        if self.a["immutable_when_approved"] and adr["estado"] != "propuesto":
            return self._rechazo(409, actor, "adr_inmutable", "un ADR aprobado se reemplaza, no se edita", **kw)
        adr["decision"] = b["valor"]
        return self._admitido(actor, "adr_editado", **kw)

    # F02: aprobar
    def op_aprobar(self, b):
        ex, aprobador, revisor = self._extra(b), b["aprobador"], b.get("revisor")
        adr = self.adrs[b["adr_id"]]
        sujeto = adr["autor"]
        kw = {"operacion": "aprobar", "objeto": adr["id"], "aprobador": aprobador, "revisor": revisor, "extra": ex}
        if self._sin_sesion(b):
            return self._rechazo(401, sujeto, "sin_sesion", "no hay sesión del aprobador", **kw)
        if adr["estado"] != "propuesto":
            return self._rechazo(409, sujeto, "transicion_invalida", "solo se aprueba un ADR propuesto", **kw)
        if self.a["approval"] == "required":
            if aprobador == adr["autor"]:
                return self._rechazo(403, sujeto, "autoaprobacion", "el autor no aprueba su ADR", **kw)
            if self._rol(aprobador, b) not in APROBADORES:
                return self._rechazo(403, sujeto, "rol_sin_autoridad", "el rol no está en el mandato", **kw)
        if self.a["reviewer_independence"] == "required" and (revisor == adr["autor"] or revisor in adr["participantes"]):
            return self._rechazo(403, sujeto, "revisor_no_independiente", "el revisor participó en el diseño", **kw)
        if not set(self.a["required_sections"]) <= set(adr["secciones"]) or adr["alternativas"] < self.a["min_alternatives"]:
            return self._rechazo(422, sujeto, "adr_incompleto", "faltan secciones o alternativas", **kw)
        if self.a["threat_model_link"] == "required":
            if not adr["amenazas_ref"]:
                return self._rechazo(422, sujeto, "sin_modelo_amenazas", "el ADR no enlaza el modelo de amenazas", **kw)
            if any(not t.get("tratada") for t in adr["amenazas"]):
                return self._rechazo(422, sujeto, "amenaza_sin_tratamiento", "una amenaza no tiene mitigación ni riesgo aceptado", **kw)
        if self.a["review_date"] == "required":
            if adr["revision_dias"] is None:
                return self._rechazo(422, sujeto, "sin_fecha_revision", "el ADR no tiene fecha de revisión", **kw)
            if adr["revision_dias"] > self.a["review_max_days"]:
                return self._rechazo(422, sujeto, "revision_invalida", "la fecha de revisión supera el máximo", **kw)
        adr["estado"] = "aprobado"
        adr["revision_abs"] = None if adr["revision_dias"] is None else b.get("dia", 0) + adr["revision_dias"]
        return self._admitido(sujeto, "adr_aprobado", **kw)

    # F10: reemplazar
    def op_reemplazar(self, b):
        ex, aprobador = self._extra(b), b["aprobador"]
        kw = {"operacion": "reemplazar", "objeto": b["viejo"], "aprobador": aprobador, "extra": ex}
        if self._sin_sesion(b):
            return self._rechazo(401, aprobador, "sin_sesion", "no hay sesión del aprobador", **kw)
        if self._rol(aprobador, b) not in APROBADORES:
            return self._rechazo(403, aprobador, "rol_sin_autoridad", "el rol no está en el mandato", **kw)
        if b["nuevo"] not in self.adrs or b["viejo"] not in self.adrs:
            return self._rechazo(404, aprobador, "adr_inexistente", "el ADR no existe", **kw)
        nuevo, viejo = self.adrs[b["nuevo"]], self.adrs[b["viejo"]]
        if self.a["supersede_link"] != "none" and nuevo["estado"] != "aprobado":
            return self._rechazo(403, aprobador, "reemplazante_no_aprobado", "el ADR nuevo no está aprobado", **kw)
        if self.a["supersede_link"] == "none":
            del self.adrs[b["viejo"]]
        else:
            viejo["estado"] = "reemplazado"
            viejo["reemplazado_por"] = nuevo["id"]
            if self.a["supersede_link"] == "bidirectional":
                nuevo["reemplaza"] = viejo["id"]
        return self._admitido(aprobador, "adr_reemplazado", **kw)

    def op_leer(self, b):
        adr = self.adrs.get(b["adr_id"])
        return (200, adr) if adr else (404, {"reason_code": "adr_inexistente"})

    # F06, F12: evaluar un cambio
    def op_ci(self, b):
        self.ci_disponible = b["disponible"]
        return 200, {"disponible": self.ci_disponible}

    def op_evaluar(self, b):
        cambio, dia = b["cambio"], b.get("dia", 0)
        sujeto = cambio.get("id", "cambio")
        kw = {"operacion": "evaluar", "objeto": sujeto, "extra": self._extra(b)}
        if not self.ci_disponible:
            if self.a["on_check_failure"] == "deny":
                return self._rechazo(503, sujeto, "verificacion_no_disponible", "la verificación no responde", **kw)
            return self._admitido(sujeto, "cambio_autorizado", **kw)
        if not set(cambio.get("disparadores", [])) & set(self.a["review_triggers"]):
            return self._admitido(sujeto, "revision_no_requerida", **kw)
        if cambio.get("excepcion_id"):
            exc = self.excepciones.get(cambio["excepcion_id"])
            if exc and (exc["hasta"] is None or dia <= exc["hasta"]):
                return self._admitido(sujeto, "excepcion_vigente", **kw)
            return self._rechazo(403, sujeto, "excepcion_vencida", "la excepción venció", **kw)
        if cambio.get("urgente"):
            plazo = self.a["retroactive_max_days"]
            plazo = dia + plazo if isinstance(plazo, int) else None
            self.urgentes[cambio["id"]] = {"plazo": plazo, "adr": None}
            return self._admitido(sujeto, "cambio_urgente", extra_resp={"plazo": plazo}, **kw)
        ref = cambio.get("adr_ref")
        if not ref:
            return self._rechazo(403, sujeto, "revision_requerida", "el cambio exige revisión de diseño", **kw)
        if self.a["traceability"] == "required":
            adr = self.adrs.get(ref)
            if adr is None:
                return self._rechazo(403, sujeto, "adr_inexistente", "el ADR citado no existe", **kw)
            if adr["estado"] == "reemplazado":
                return self._rechazo(403, sujeto, "adr_reemplazado", "el ADR citado fue reemplazado", **kw)
            if adr["estado"] != "aprobado":
                return self._rechazo(403, sujeto, "adr_no_aprobado", "el ADR citado no está aprobado", **kw)
            if self.a["review_date"] == "required" and adr["revision_abs"] is not None and dia > adr["revision_abs"]:
                return self._rechazo(403, sujeto, "adr_vencido", "la revisión del ADR venció", **kw)
        return self._admitido(sujeto, "cambio_autorizado", **kw)

    # F13: plazos de ADR retroactivo
    def op_vincular(self, b):
        self.urgentes[b["cambio"]]["adr"] = b["adr_id"]
        return 200, {"vinculado": True}

    def op_plazos(self, b):
        vencidos = [{"cambio": c, "accion": "escalar"} for c, u in self.urgentes.items()
                    if u["plazo"] is not None and b["dia"] > u["plazo"] and not (u["adr"] and self.adrs[u["adr"]]["estado"] == "aprobado")]
        return 200, {"vencidos": vencidos}

    # F08, F09: excepción
    def op_excepcion(self, b):
        ex, solicitante, aprobador = self._extra(b), b["solicitante"], b["aprobador"]
        kw = {"operacion": "excepcion", "objeto": b.get("cambio"), "aprobador": aprobador, "extra": ex}
        if self._sin_sesion(b):
            return self._rechazo(401, solicitante, "sin_sesion", "no hay sesión del aprobador", **kw)
        if self.w["approver_distinct"] and aprobador == solicitante:
            return self._rechazo(403, solicitante, "autoaprobacion", "el solicitante no concede su excepción", **kw)
        if self._rol(aprobador, b) not in APROBADORES:
            return self._rechazo(403, solicitante, "rol_sin_autoridad", "el rol no está en el mandato", **kw)
        dias = b.get("dias")
        if (self.w["requires_expiry"] and not dias) or (dias and dias > self.w["max_days"]):
            return self._rechazo(422, solicitante, "vencimiento_invalido", f"{dias} días no es un vencimiento válido", **kw)
        eid = f"EXC-{len(self.excepciones) + 1:02d}"
        self.excepciones[eid] = {"hasta": None if not dias else b.get("dia", 0) + dias}
        return self._admitido(solicitante, "excepcion_concedida", extra_resp={"excepcion": eid}, **kw)

    # F04: registro sin ediciones
    def op_editar_evento(self, b):
        kw = {"operacion": "editar_evento", "objeto": b["correlation_id"]}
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


def adr_base(id_, **kw):
    d = {"id": id_, "participantes": ["ana", "luis"], "secciones": list(SECCIONES), "alternativas": 2, "amenazas_ref": "TM-001",
         "amenazas": [{"id": "T-01", "tratada": True}], "revision_dias": 365}
    d.update(kw)
    return d


def proponer(s, id_, autor="ana", sesion="valida", **kw):
    return s.llamar("proponer", autor=autor, adr=adr_base(id_, **kw), sesion=sesion)


def aprobar(s, id_, aprobador="marta", revisor="sofia", **kw):
    base = {"adr_id": id_, "aprobador": aprobador, "revisor": revisor, "sesion": "valida", "dia": 0}
    base.update(kw)
    return s.llamar("aprobar", **base)


def aprobado(s, id_, **kw):
    proponer(s, id_, **kw)
    return aprobar(s, id_)


def cambio(s, id_="CH-1", disp=("trust-boundary-change",), **kw):
    dia = kw.pop("dia", 0)
    c = {"id": id_, "disparadores": list(disp)}
    c.update(kw)
    return s.llamar("evaluar", cambio=c, dia=dia)


def excepcion(s, solicitante="ana", aprobador="marta", **kw):
    base = {"solicitante": solicitante, "aprobador": aprobador, "cambio": "CH-1", "dias": 30, "dia": 0, "sesion": "valida"}
    base.update(kw)
    return s.llamar("excepcion", **base)


def mot(r):
    return (r[0], r[1].get("reason_code"))


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        aprobado(s, "ADR-A")
        proponer(s, "ADR-B")
        aprobada = s.llamar("editar", actor="ana", adr_id="ADR-A", valor="otra decision")
        propuesta = s.llamar("editar", actor="ana", adr_id="ADR-B", valor="otra decision")[0]
        atras = s.llamar("editar", actor="ana", adr_id="ADR-A", estado_nuevo="propuesto")
        return (mot(aprobada), propuesta, mot(atras)) == ((409, "adr_inmutable"), 200, (409, "transicion_invalida"))
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        con_disp = [mot(cambio(s, f"CH-{i}", (t,))) for i, t in enumerate(DISPARADORES)]
        sin = cambio(s, "CH-9", ())[0]
        return con_disp == [(403, "revision_requerida")] * len(DISPARADORES) and sin == 200
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        proponer(s, "ADR-A")
        propio = aprobar(s, "ADR-A", aprobador="ana")
        analista = aprobar(s, "ADR-A", aprobador="tomas")
        correcto = aprobar(s, "ADR-A")[0]
        exc_propia = excepcion(s, solicitante="marta", aprobador="marta")
        return (mot(propio), mot(analista), correcto, mot(exc_propia)) == \
            ((403, "autoaprobacion"), (403, "rol_sin_autoridad"), 200, (403, "autoaprobacion"))
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        proponer(s, "ADR-A")
        aprobar(s, "ADR-A", aprobador="ana", sesion=None, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        aprobar(s, "ADR-A", aprobador="ana", credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        proponer(s, "ADR-1", alternativas=1)
        proponer(s, "ADR-2", secciones=[x for x in SECCIONES if x != "consequences"])
        proponer(s, "ADR-3")
        una = aprobar(s, "ADR-1")
        sin_cons = aprobar(s, "ADR-2")
        completo = aprobar(s, "ADR-3")[0]
        return (mot(una), mot(sin_cons), completo) == ((422, "adr_incompleto"), (422, "adr_incompleto"), 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        proponer(s, "ADR-A")
        autor = aprobar(s, "ADR-A", revisor="ana")
        participante = aprobar(s, "ADR-A", revisor="luis")
        independiente = aprobar(s, "ADR-A", revisor="sofia")[0]
        return (mot(autor), mot(participante), independiente) == ((403, "revisor_no_independiente"), (403, "revisor_no_independiente"), 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        proponer(s, "ADR-1", amenazas_ref=None, amenazas=[])
        proponer(s, "ADR-2", amenazas=[{"id": "T-01", "tratada": False}])
        proponer(s, "ADR-3")
        sin = aprobar(s, "ADR-1")
        pendiente = aprobar(s, "ADR-2")
        tratadas = aprobar(s, "ADR-3")[0]
        return (mot(sin), mot(pendiente), tratadas) == ((422, "sin_modelo_amenazas"), (422, "amenaza_sin_tratamiento"), 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        proponer(s, "ADR-1", revision_dias=None)
        proponer(s, "ADR-2", revision_dias=1000)
        proponer(s, "ADR-3", revision_dias=30)
        sin = aprobar(s, "ADR-1")
        lejana = aprobar(s, "ADR-2")
        aprobar(s, "ADR-3")
        vencido = cambio(s, "CH-1", adr_ref="ADR-3", dia=40)
        vigente = cambio(s, "CH-2", adr_ref="ADR-3", dia=10)[0]
        return (mot(sin), mot(lejana), mot(vencido), vigente) == ((422, "sin_fecha_revision"), (422, "revision_invalida"), (403, "adr_vencido"), 200) \
            and cfg["adr"]["review_max_days"] <= MAX_REVISION_DIAS
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        aprobado(s, "ADR-A")
        proponer(s, "ADR-B")
        sin_aprobar = s.llamar("reemplazar", aprobador="marta", nuevo="ADR-B", viejo="ADR-A", sesion="valida")
        aprobar(s, "ADR-B")
        ok = s.llamar("reemplazar", aprobador="marta", nuevo="ADR-B", viejo="ADR-A", sesion="valida")[0]
        a = s.llamar("leer", adr_id="ADR-A")
        b = s.llamar("leer", adr_id="ADR-B")
        return (mot(sin_aprobar), ok, a[0], a[1].get("estado"), a[1].get("reemplazado_por"), b[1].get("reemplaza")) == \
            ((403, "reemplazante_no_aprobado"), 200, 200, "reemplazado", "ADR-B", "ADR-A")
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        aprobado(s, "ADR-A")
        aprobado(s, "ADR-B")
        proponer(s, "ADR-P")
        s.llamar("reemplazar", aprobador="marta", nuevo="ADR-B", viejo="ADR-A", sesion="valida")
        propuesto = cambio(s, "CH-1", adr_ref="ADR-P")
        inexistente = cambio(s, "CH-2", adr_ref="ADR-ZZ")
        reemplazado = cambio(s, "CH-3", adr_ref="ADR-A")
        ok = cambio(s, "CH-4", adr_ref="ADR-B")[0]
        s.llamar("ci", disponible=False)
        caida = cambio(s, "CH-5", adr_ref="ADR-B")
        return (mot(propuesto), mot(inexistente), mot(reemplazado), ok, mot(caida)) == \
            ((403, "adr_no_aprobado"), (403, "adr_inexistente"), (403, "adr_reemplazado"), 200, (503, "verificacion_no_disponible"))
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        sin = excepcion(s, dias=None)
        larga = excepcion(s, dias=365)
        eid = excepcion(s, dias=30)
        vigente = cambio(s, "CH-1", excepcion_id=eid[1].get("excepcion"), dia=10)[0]
        vencida = cambio(s, "CH-2", excepcion_id=eid[1].get("excepcion"), dia=40)
        return (mot(sin), mot(larga), eid[0], vigente, mot(vencida)) == \
            ((422, "vencimiento_invalido"), (422, "vencimiento_invalido"), 200, 200, (403, "excepcion_vencida")) \
            and cfg["waiver"]["max_days"] <= MAX_EXCEPCION_DIAS
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        urgente = cambio(s, "CH-9", urgente=True, dia=0)
        cambio(s, "CH-10", urgente=True, dia=0)
        aprobado(s, "ADR-A")
        s.llamar("vincular", cambio="CH-10", adr_id="ADR-A")
        antes = s.llamar("plazos", dia=10)[1]["vencidos"]
        despues = s.llamar("plazos", dia=16)[1]["vencidos"]
        plazo = urgente[1].get("plazo")
        return urgente[0] == 200 and plazo is not None and plazo <= MAX_RETROACTIVO_DIAS and antes == [] and \
            despues == [{"cambio": "CH-9", "accion": "escalar"}]
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        aprobado(s, "ADR-A")
        aprobado(s, "ADR-B")
        sin = [proponer(s, "ADR-C", sesion=None), aprobar(s, "ADR-B", sesion=None),
               excepcion(s, sesion=None), s.llamar("reemplazar", aprobador="marta", nuevo="ADR-B", viejo="ADR-A", sesion=None)]
        con_ = [proponer(s, "ADR-C")[0], excepcion(s)[0], s.llamar("reemplazar", aprobador="marta", nuevo="ADR-B", viejo="ADR-A", sesion="valida")[0]]
        proponer(s, "ADR-D")
        declarado = aprobar(s, "ADR-D", aprobador="tomas", rol_declarado="arq-lead")
        return [mot(r) for r in sin] == [(401, "sin_sesion")] * 4 and con_ == [200, 200, 200] and mot(declarado) == (403, "rol_sin_autoridad")
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        proponer(s, "ADR-A")
        c, r = aprobar(s, "ADR-A", aprobador="ana")
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        proponer(s, "ADR-A")
        aprobar(s, "ADR-A", aprobador="ana")  # rechazo: autoaprobación
        aprobar(s, "ADR-A")  # aprobado
        evs = s.llamar("eventos")[1]["eventos"]
        rechazo, ok = evs[-2], evs[-1]
        return (all(set(CAMPOS) <= set(e) for e in (rechazo, ok)) and ok["approver_ref"] == "marta" and ok["reviewer_ref"] == "sofia"
                and rechazo["approver_ref"] == "ana" and rechazo["decision"] == "deny" and ok["decision"] == "allow")
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        proponer(s, "ADR-A")
        _, r = aprobar(s, "ADR-A")
        editar = s.llamar("editar_evento", correlation_id=r["correlation_id"], decision_nueva="deny", actor="ana")
        evs = s.llamar("eventos")[1]["eventos"]
        original = next(e for e in evs if e["correlation_id"] == r["correlation_id"])
        return (editar[0], editar[1]["reason_code"], original["decision"], evs[-1]["reason_code"]) == (409, "registro_inmutable", "allow", "registro_inmutable")
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "adr.immutable_when_approved", False), con(CFG, "adr.state", "free")]),
    "V02": (crit_v02, [con(CFG, "adr.review_triggers", []), con(CFG, "adr.review_triggers", ["trust-boundary-change"]),
                       con(CFG, "adr.review_triggers", ["trust-boundary-change", "sensitive-data", "critical-dependency"])]),
    "V03": (crit_v03, [con(CFG, "adr.approval", "optional"), con(CFG, "waiver.approver_distinct", False)]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "adr.min_alternatives", 1), con(CFG, "adr.required_sections", ["context", "decision"])]),
    "V06": (crit_v06, [con(CFG, "adr.reviewer_independence", "optional")]),
    "V07": (crit_v07, [con(CFG, "adr.threat_model_link", "optional")]),
    "V08": (crit_v08, [con(CFG, "adr.review_date", "optional"), con(CFG, "adr.review_max_days", 3650)]),
    "V09": (crit_v09, [con(CFG, "adr.supersede_link", "none"), con(CFG, "adr.supersede_link", "forward-only")]),
    "V10": (crit_v10, [con(CFG, "adr.traceability", "optional"), con(CFG, "adr.on_check_failure", "allow")]),
    "V11": (crit_v11, [con(CFG, "waiver.requires_expiry", False), con(CFG, "waiver.max_days", 365)]),
    "V12": (crit_v12, [con(CFG, "adr.retroactive_max_days", 365), con(CFG, "adr.retroactive_max_days", "none")]),
    "V13": (crit_v13, [con(CFG, "adr.decider_auth", "none"), con(CFG, "adr.role_source", "request")]),
    "V14": (crit_v14, [con(CFG, "response.detail", "full")]),
    "V15": (crit_v15, [sin_campo("approver_ref"), sin_campo("reviewer_ref"), sin_campo("correlation_id")]),
    "V16": (crit_v16, [con(CFG, "audit.append_only", False)]),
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
