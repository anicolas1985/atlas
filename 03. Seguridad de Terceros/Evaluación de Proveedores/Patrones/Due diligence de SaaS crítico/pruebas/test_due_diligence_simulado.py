"""ESCRITO A MANO (no lo genera build_pruebas.py). Proveedores, evidencias, aprobadores y relojes sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «evaluador de terceros» simulado que escucha en 127.0.0.1
y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún proveedor,
SaaS, portal de evidencias, informe, contrato ni persona reales, y NINGUNA prueba contacta a un proveedor: las evidencias, los
roles y los días son diccionarios y números en memoria con nombres sintéticos. El simulador es un modelo del patrón, no de un
producto ni de una norma:
  - evaluar: el nivel de revisión depende de la criticidad (clase de dato e impacto) y no de lo que pida el solicitante;
  - evidencia: exige el canal autenticado del proveedor, una antigüedad máxima, que la evidencia de un servicio crítico sea de un
    tercero independiente y que su alcance sea el del servicio contratado;
  - subencargados: exige un listado no vacío con referencia, país y servicio por subencargado;
  - leer y reemplazar: solo roles con necesidad leen la evidencia; reemplazarla exige una versión nueva y deja la decisión por revisar;
  - informe y adjudicar: un servicio crítico sin evidencia de recuperación queda con una condición pendiente; no se adjudica con
    condiciones pendientes, y solo el rol que corresponde a la criticidad aprueba;
  - excepción: la aprobación extraordinaria la da el comité con motivo y un vencimiento máximo; vencida, vuelven las condiciones;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un proceso de compras real lo tenga.
Siguen manuales: la autenticación real del proveedor (V07), la lectura de los informes reales y de quién los emitió (V02, V05, V06),
el detector de subencargados que el proveedor no declara (V10), los permisos y la integridad reales del repositorio (V08, V09),
el plan de recuperación real del proveedor (V11), la delegación real del comité y los plazos de compras (V03, V13, V14) y el
registro y el canal de respuesta reales (V04, V12, V15).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_due_diligence_simulado.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref"]
MAX_EVIDENCIA_DIAS = 730
MAX_EXCEPCION_DIAS = 180


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def huella(contenido):
    return hashlib.sha256(contenido.encode()).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.v = cfg["vendor"]
        self.eventos = []
        self.n = 0
        self.proveedores = {}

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

    # F06: clasificar por criticidad (el nivel lo fija la criticidad, no el pedido del solicitante)
    def op_evaluar(self, b):
        critico = b["data_class"] in ("confidencial", "restringido") or b.get("impacto") == "alto"
        if self.v["tier"] == "criticality-based" and critico and b["nivel_aplicado"] != "profundo":
            return self._rechazo(422, "evaluador", "nivel_insuficiente", "un proveedor crítico exige la revisión profunda",
                                 operacion="evaluar", objeto=b["vendor_id"])
        self.proveedores[b["vendor_id"]] = {"critico": critico, "evidencias": {}, "subs": [], "condiciones": set(), "revisar": False,
                                            "excepcion_hasta": None, "adjudicado": None}
        return self._admitido("evaluador", "proveedor_evaluado", extra_resp={"critico": critico}, operacion="evaluar", objeto=b["vendor_id"])

    # F01: evidencia del proveedor
    def op_evidencia(self, b):
        ex, v = self._extra(b), self.proveedores[b["vendor_id"]]
        e, sujeto = b["evidencia"], b["proveedor"]
        if self.v["provider_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, sujeto, "sin_sesion", "no hay sesión del proveedor", operacion="evidencia", objeto=e["id"], extra=ex)
        limite = self.v["evidence_max_age_days"] * (1 if v["critico"] else 2)
        if self.v["evidence_freshness"] == "contextual" and e["edad_dias"] > limite:
            return self._rechazo(422, sujeto, "evidencia_vencida", f"la evidencia tiene {e['edad_dias']} días", operacion="evidencia",
                                 objeto=e["id"], extra=ex)
        if self.v["evidence_independence"] == "third-party" and v["critico"] and e["tipo"] == "autodeclarada":
            return self._rechazo(422, sujeto, "evidencia_no_independiente", "la evidencia es una autodeclaración", operacion="evidencia",
                                 objeto=e["id"], extra=ex)
        if self.v["evidence_scope"] == "matches-service" and e["alcance"] != "servicio":
            return self._rechazo(422, sujeto, "alcance_distinto", "la evidencia describe otro alcance", operacion="evidencia",
                                 objeto=e["id"], extra=ex)
        v["evidencias"][e["id"]] = {"huella": huella(e["contenido"]), "version": 1}
        return self._admitido(sujeto, "evidencia_aceptada", operacion="evidencia", objeto=e["id"], extra=ex)

    # F05: subencargados declarados
    def op_subencargados(self, b):
        v = self.proveedores[b["vendor_id"]]
        if self.v["subprocessors"] == "complete-list":
            lista = b.get("lista", [])
            if not lista:
                return self._rechazo(422, b["proveedor"], "listado_vacio", "no declara subencargados", operacion="subencargados", objeto=b["vendor_id"])
            if any(not all(s.get(k) for k in ("ref", "pais", "servicio")) for s in lista):
                return self._rechazo(422, b["proveedor"], "listado_incompleto", "falta país o servicio", operacion="subencargados", objeto=b["vendor_id"])
        v["subs"] = b.get("lista", [])
        return self._admitido(b["proveedor"], "subencargados_declarados", operacion="subencargados", objeto=b["vendor_id"])

    # F08: repositorio de evidencia
    def op_leer(self, b):
        if self.v["evidence_access"] == "need-to-know" and b["rol"] not in ("evaluador", "auditor"):
            return self._rechazo(403, b["rol"], "sin_necesidad", "el rol no necesita la evidencia", operacion="leer", objeto=b["evidencia_id"])
        return self._admitido(b["rol"], "evidencia_leida", operacion="leer", objeto=b["evidencia_id"])

    def op_reemplazar(self, b):
        v = self.proveedores[b["vendor_id"]]
        e = v["evidencias"][b["evidencia_id"]]
        if self.v["evidence_integrity"] == "hash-and-version":
            if b["version"] <= e["version"]:
                return self._rechazo(409, b["actor"], "sin_nueva_version", "reemplazar exige una versión nueva", operacion="reemplazar",
                                     objeto=b["evidencia_id"])
            e["huella"], e["version"] = huella(b["contenido"]), b["version"]
            v["revisar"] = True
            return self._admitido(b["actor"], "evidencia_reemplazada", extra_resp={"revisar": True}, operacion="reemplazar", objeto=b["evidencia_id"])
        e["huella"] = None
        return self._admitido(b["actor"], "evidencia_reemplazada", extra_resp={"revisar": False}, operacion="reemplazar", objeto=b["evidencia_id"])

    def op_verificar(self, b):
        e = self.proveedores[b["vendor_id"]]["evidencias"][b["evidencia_id"]]
        if self.v["evidence_integrity"] != "hash-and-version" or e["huella"] is None:
            return 200, {"coincide": None}
        return 200, {"coincide": e["huella"] == huella(b["contenido"])}

    # F02: informe de condiciones y adjudicación
    def op_informe(self, b):
        v = self.proveedores[b["vendor_id"]]
        v["condiciones"] |= set(b.get("condiciones", []))
        if self.v["recovery_evidence"] == "required" and v["critico"] and not b.get("recuperacion"):
            v["condiciones"].add("restore-evidence")
        return 200, {"estado": "condicionada" if v["condiciones"] else "sin_condiciones", "condiciones": sorted(v["condiciones"])}

    def op_cerrar_condicion(self, b):
        self.proveedores[b["vendor_id"]]["condiciones"].discard(b["condicion"])
        return 200, {"ok": True}

    # F09: aprobación según criticidad
    def op_adjudicar(self, b):
        v = self.proveedores[b["vendor_id"]]
        if self.v["approval"] == "delegated":
            if b["rol"] != "comite" and not (b["rol"] == "compras" and not v["critico"]):
                return self._rechazo(403, b["rol"], "sin_autoridad", "el rol no aprueba esta criticidad", operacion="adjudicar", objeto=b["vendor_id"])
        vigente = v["excepcion_hasta"] is not None and b.get("dia", 0) <= v["excepcion_hasta"]
        if self.v["conditions_before_award"] == "required" and v["condiciones"] and not vigente:
            if v["excepcion_hasta"] is not None:
                motivo = "excepcion_vencida"
            elif "restore-evidence" in v["condiciones"]:
                motivo = "sin_evidencia_recuperacion"
            else:
                motivo = "condiciones_pendientes"
            return self._rechazo(409, b["rol"], motivo, "hay condiciones sin cumplir", operacion="adjudicar", objeto=b["vendor_id"])
        v["adjudicado"] = b["rol"]
        return self._admitido(b["rol"], "adjudicado", operacion="adjudicar", objeto=b["vendor_id"])

    # F10: aprobación extraordinaria con plazo
    def op_excepcion(self, b):
        v = self.proveedores[b["vendor_id"]]
        if self.v["approval"] == "delegated" and b["rol"] != "comite":
            return self._rechazo(403, b["actor"], "sin_autoridad", "solo el comité da una excepción", operacion="excepcion", objeto=b["vendor_id"])
        if self.v["exception_reason"] == "required" and not b.get("motivo"):
            return self._rechazo(422, b["actor"], "sin_motivo", "la excepción no tiene motivo", operacion="excepcion", objeto=b["vendor_id"],
                                 aprobador=b["actor"])
        if not b.get("dias") or b["dias"] > self.v["exception_max_days"]:
            return self._rechazo(422, b["actor"], "vencimiento_excesivo", f"{b.get('dias')} días supera el máximo", operacion="excepcion",
                                 objeto=b["vendor_id"], aprobador=b["actor"])
        v["excepcion_hasta"] = b.get("dia", 0) + b["dias"]
        return self._admitido(b["solicitante"], "excepcion_aprobada", operacion="excepcion", objeto=b["vendor_id"], aprobador=b["actor"])

    def op_vigente(self, b):
        hasta = self.proveedores[b["vendor_id"]]["excepcion_hasta"]
        return 200, {"estado": "vigente" if hasta is not None and b["dia"] <= hasta else "vencida"}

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


def evaluar(s, vid="P-01", critico=True, **kw):
    base = {"vendor_id": vid, "data_class": "confidencial" if critico else "publico", "impacto": "alto" if critico else "bajo",
            "nivel_aplicado": "profundo" if critico else "basico"}
    base.update(kw)
    return s.llamar("evaluar", **base)


def evidencia(s, vid="P-01", eid="E-01", **kw):
    ev = {"id": eid, "edad_dias": 100, "tipo": "tercero", "alcance": "servicio", "contenido": "informe sintetico v1"}
    ev.update(kw.pop("ev", {}))
    base = {"vendor_id": vid, "proveedor": "proveedor-a", "sesion": "valida", "evidencia": ev}
    base.update(kw)
    return s.llamar("evidencia", **base)


def adjudicar(s, vid="P-01", **kw):
    base = {"vendor_id": vid, "rol": "comite", "dia": 0}
    base.update(kw)
    return s.llamar("adjudicar", **base)


def excepcion(s, vid="P-01", **kw):
    base = {"vendor_id": vid, "rol": "comite", "actor": "comite-x", "solicitante": "compras-a", "motivo": "urgencia acordada", "dias": 30, "dia": 0}
    base.update(kw)
    return s.llamar("excepcion", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        basico = codigo(s, "evaluar", vendor_id="P-01", data_class="confidencial", impacto="alto", nivel_aplicado="basico")
        profundo = evaluar(s, "P-02")[0]
        no_critico = evaluar(s, "P-03", critico=False)[0]
        return (basico, profundo, no_critico) == (422, 200, 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        vencida = evidencia(s, "P-01", "E-01", ev={"edad_dias": 400})
        en_el_limite = codigo(s, "evidencia", vendor_id="P-01", proveedor="proveedor-a", sesion="valida",
                              evidencia={"id": "E-02", "edad_dias": 365, "tipo": "tercero", "alcance": "servicio", "contenido": "x"})
        vigente = evidencia(s, "P-01", "E-03", ev={"edad_dias": 200})[0]
        return (vencida[0], vencida[1]["reason_code"], en_el_limite, vigente) == (422, "evidencia_vencida", 200, 200) and \
            cfg["vendor"]["evidence_max_age_days"] <= MAX_EVIDENCIA_DIAS
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        s.llamar("informe", vendor_id="P-01", recuperacion=True, condiciones=["plan-de-recuperacion"])
        pendiente = adjudicar(s)
        s.llamar("cerrar_condicion", vendor_id="P-01", condicion="plan-de-recuperacion")
        sin_autoridad = codigo(s, "adjudicar", vendor_id="P-01", rol="compras", dia=0)
        correcto = adjudicar(s)[0]
        return (pendiente[0], pendiente[1]["reason_code"], sin_autoridad, correcto) == (409, "condiciones_pendientes", 403, 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        evidencia(s, sesion=None, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        s.llamar("adjudicar", vendor_id="P-01", rol="compras", dia=0, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        evaluar(s, "P-01")
        evaluar(s, "P-02", critico=False)
        propia = evidencia(s, "P-01", "E-01", ev={"tipo": "autodeclarada"})[0]
        tercero = evidencia(s, "P-01", "E-02", ev={"tipo": "tercero"})[0]
        menor = evidencia(s, "P-02", "E-03", ev={"tipo": "autodeclarada"})[0]
        return (propia, tercero, menor) == (422, 200, 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        otro = evidencia(s, "P-01", "E-01", ev={"alcance": "otro-servicio"})[0]
        propio = evidencia(s, "P-01", "E-02", ev={"alcance": "servicio"})[0]
        return (otro, propio) == (422, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        sin = evidencia(s, "P-01", "E-01", sesion=None)[0]
        con_ = evidencia(s, "P-01", "E-02")[0]
        return (sin, con_) == (401, 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        evidencia(s)
        ventas = codigo(s, "leer", vendor_id="P-01", evidencia_id="E-01", rol="ventas")
        evaluador = codigo(s, "leer", vendor_id="P-01", evidencia_id="E-01", rol="evaluador")
        return (ventas, evaluador) == (403, 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        evidencia(s)
        igual = codigo(s, "reemplazar", vendor_id="P-01", evidencia_id="E-01", contenido="informe alterado", version=1, actor="alguien")
        nueva = s.llamar("reemplazar", vendor_id="P-01", evidencia_id="E-01", contenido="informe sintetico v2", version=2, actor="evaluador")
        alterado = s.llamar("verificar", vendor_id="P-01", evidencia_id="E-01", contenido="informe alterado")[1]["coincide"]
        original = s.llamar("verificar", vendor_id="P-01", evidencia_id="E-01", contenido="informe sintetico v2")[1]["coincide"]
        return igual == 409 and nueva[0] == 200 and nueva[1]["revisar"] is True and alterado is False and original is True
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        sin_pais = codigo(s, "subencargados", vendor_id="P-01", proveedor="proveedor-a", lista=[{"ref": "SP-01", "servicio": "hosting"}])
        vacia = codigo(s, "subencargados", vendor_id="P-01", proveedor="proveedor-a", lista=[])
        completa = codigo(s, "subencargados", vendor_id="P-01", proveedor="proveedor-a",
                          lista=[{"ref": "SP-01", "pais": "ES", "servicio": "hosting"}])
        return (sin_pais, vacia, completa) == (422, 422, 200)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        informe = s.llamar("informe", vendor_id="P-01", recuperacion=False)[1]
        sin = adjudicar(s)
        s.llamar("cerrar_condicion", vendor_id="P-01", condicion="restore-evidence")
        con_ = adjudicar(s)[0]
        return (informe["estado"], informe["condiciones"], sin[0], sin[1]["reason_code"], con_) == \
            ("condicionada", ["restore-evidence"], 409, "sin_evidencia_recuperacion", 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        c, r = s.llamar("adjudicar", vendor_id="P-01", rol="compras", dia=0)
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        s.llamar("informe", vendor_id="P-01", recuperacion=False)
        larga = excepcion(s, dias=365)[0]
        corta = excepcion(s, dias=30)[0]
        d10 = s.llamar("vigente", vendor_id="P-01", dia=10)[1]["estado"]
        d31 = s.llamar("vigente", vendor_id="P-01", dia=31)[1]["estado"]
        en_plazo = adjudicar(s, dia=10)[0]
        vencida = adjudicar(s, dia=31)
        return (larga, corta, d10, d31, en_plazo, vencida[0], vencida[1]["reason_code"]) == \
            (422, 200, "vigente", "vencida", 200, 409, "excepcion_vencida") and cfg["vendor"]["exception_max_days"] <= MAX_EXCEPCION_DIAS
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        sin = excepcion(s, motivo=None)[0]
        con_ = excepcion(s)[0]
        evs = s.llamar("eventos")[1]["eventos"]
        return (sin, con_) == (422, 200) and evs[-1].get("approver_ref") == "comite-x"
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        excepcion(s)
        s.llamar("adjudicar", vendor_id="P-01", rol="compras", dia=0)
        evs = s.llamar("eventos")[1]["eventos"]
        aprobado, rechazado = evs[-2], evs[-1]
        return (all(set(CAMPOS) <= set(e) for e in (aprobado, rechazado)) and aprobado.get("approver_ref") == "comite-x"
                and aprobado["subject_ref"] == "compras-a" and rechazado["decision"] == "deny")
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "vendor.tier", "uniform-basic")]),
    "V02": (crit_v02, [con(CFG, "vendor.evidence_freshness", "none"), con(CFG, "vendor.evidence_max_age_days", 3650)]),
    "V03": (crit_v03, [con(CFG, "vendor.approval", "buyer"), con(CFG, "vendor.conditions_before_award", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "vendor.evidence_independence", "self-declared")]),
    "V06": (crit_v06, [con(CFG, "vendor.evidence_scope", "any")]),
    "V07": (crit_v07, [con(CFG, "vendor.provider_auth", "none")]),
    "V08": (crit_v08, [con(CFG, "vendor.evidence_access", "any")]),
    "V09": (crit_v09, [con(CFG, "vendor.evidence_integrity", "none")]),
    "V10": (crit_v10, [con(CFG, "vendor.subprocessors", "any")]),
    "V11": (crit_v11, [con(CFG, "vendor.recovery_evidence", "optional")]),
    "V12": (crit_v12, [con(CFG, "response.detail", "full")]),
    "V13": (crit_v13, [con(CFG, "vendor.exception_max_days", 3650)]),
    "V14": (crit_v14, [con(CFG, "vendor.exception_reason", "optional"),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "approver_ref"])]),
    "V15": (crit_v15, [con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "approver_ref"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "object_ref"])]),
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
