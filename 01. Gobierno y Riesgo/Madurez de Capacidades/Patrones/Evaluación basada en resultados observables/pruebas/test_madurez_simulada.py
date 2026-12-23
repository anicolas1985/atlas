"""ESCRITO A MANO (no lo genera build_pruebas.py). Capacidades, evidencias, personas, roles y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V21 contra un «registro de evaluación de madurez» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún
sistema de evaluación, GRC, almacén de evidencias, directorio, comité ni persona reales: las capacidades, las evidencias, las
rúbricas y los días son diccionarios y números en memoria con nombres sintéticos. El simulador es un modelo del patrón, no de un
producto, de una norma ni de un modelo de madurez:
  - subir evidencia: exige capa (diseño, implantación u operación), guarda la huella y rechaza reemplazar una evidencia ya subida con
    otro contenido; la evidencia sensible se guarda por referencia y no se copia;
  - evaluar: exige una sesión del declarante, un evaluador que no sea del equipo del dueño, una versión de rúbrica registrada, una
    muestra declarada y elegida por el evaluador; el nivel sale de la evidencia presentada y no puede superar la capa más débil;
  - la muestra no cambia una vez iniciada la evaluación; la rúbrica solo la publica el comité y una versión publicada no se reescribe;
  - aprobar: exige una sesión del revisor, distinto del evaluador y del equipo del dueño; el nivel aprobado vence a los días de config.yaml;
  - impugnar: el dueño solo consigue una reevaluación con evidencia nueva; nunca cambia el nivel directamente;
  - brechas: se registran con dueño y plazo;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el registro no admite ediciones; el rechazo
    vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una organización real lo tenga.
Siguen manuales: la autenticación real del declarante y del revisor (V10, V12), la independencia real del evaluador y del revisor
(V08, V11), cómo se elige una muestra representativa en una capacidad real (V02, V09), si la evidencia demuestra de verdad lo que dice
(V06, V07), el contenido real de la rúbrica y quién integra el comité (V01, V17), la política real de vigencia (V16) y el almacén
real de evidencias y sus copias (V05, V21), y el registro real y sus copias (V04, V18, V20).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_madurez_simulada.py -v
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
MAX_VIGENCIA_DIAS = 730
CAPAS = {"design": 0, "implementation": 1, "operation": 2}
NIVELES = ["not-demonstrated", "designed", "implemented", "operational"]
COMITE = {"committee-1"}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.m = cfg["maturity"]
        self.eventos = []
        self.n = 0
        self.evidencias = {}
        self.evaluaciones = {}
        self.brechas = {}
        self.rubricas = {"R-1": "criterios-1", "R-2": "criterios-2"}
        # el equipo de cada capacidad: quien lo integra no puede evaluarla ni aprobar su nivel
        self.capacidades = {"CAP-1": {"equipo": {"owner-a", "team-a"}}, "CAP-2": {"equipo": {"owner-b"}}}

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

    # F05: subir evidencia con capa, huella y sin copiar lo sensible
    def op_subir(self, b):
        ex, actor, ref = self._extra(b), b["actor"], b["ref"]
        kw = {"operacion": "subir", "objeto": ref, "extra": ex}
        if self.m["evidence_layers"] == "required" and b.get("capa") not in CAPAS:
            return self._rechazo(422, actor, "sin_capa", "la evidencia no declara si es de diseño, implantación u operación", **kw)
        previa = self.evidencias.get(ref)
        h = huella(b["contenido"])
        if previa and self.m["evidence_integrity"] == "hash-at-upload" and previa["huella"] != h:
            return self._rechazo(409, actor, "evidencia_alterada", "la evidencia ya subida no se reemplaza con otro contenido", **kw)
        reg = {"capa": b.get("capa"), "periodo": b.get("periodo"), "huella": h, "cap": b["cap"]}
        if self.m["sensitive_evidence"] == "copy":
            reg["copia"] = b["contenido"]
        self.evidencias[ref] = reg
        return self._admitido(actor, "evidencia_subida", operacion="subir", objeto=ref, extra=ex)

    # F01, F06, F07: autoevaluación con rúbrica, muestra y evidencia
    def op_evaluar(self, b):
        ex, actor = self._extra(b), b["declarante"]
        cap = self.capacidades[b["cap"]]
        kw = {"operacion": "evaluar", "objeto": b["cap"], "extra": ex}
        if self.m["claimant_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, actor, "sin_sesion", "no hay sesión del declarante", **kw)
        if self.m["assessor_independence"] == "independent" and b["evaluador"] in cap["equipo"]:
            return self._rechazo(403, actor, "evaluador_no_independiente", "el evaluador integra el equipo de la capacidad", **kw)
        if self.m["rubric_version"] == "required" and b.get("rubrica") not in self.rubricas:
            return self._rechazo(422, actor, "sin_version", "la evaluación no indica una versión de rúbrica registrada", **kw)
        if self.m["sample_scope"] == "declared" and not b.get("muestra"):
            return self._rechazo(422, actor, "sin_muestra", "la evaluación no declara muestra", **kw)
        if self.m["sample_chosen_by"] == "evaluator" and b.get("muestra_elegida_por") != "evaluator":
            return self._rechazo(403, actor, "muestra_del_evaluado", "la muestra no la elige quien se evalúa", **kw)
        refs = [r for r in b.get("evidencia_refs", []) if r in self.evidencias]
        capas = {self.evidencias[r]["capa"] for r in refs if self.evidencias[r]["capa"] in CAPAS}
        nivel = b["claim"]
        if not refs:
            if self.m["missing_evidence"] == "not-demonstrated":
                nivel = "not-demonstrated"
        else:
            if self.m["level_cap"] == "weakest-layer":
                soportado = 0
                for i, capa in enumerate(["design", "implementation", "operation"], start=1):
                    if capa in capas:
                        soportado = i
                    else:
                        break
                nivel = NIVELES[min(NIVELES.index(nivel), soportado)]
        aid = f"M-{len(self.evaluaciones) + 1:02d}"
        ficha = {"cap": b["cap"], "level": nivel, "estado": "calificado", "declarante": actor, "evaluador": b["evaluador"],
                 "muestra": b["muestra"] if b.get("muestra") else None, "hasta": None}
        if self.m["level_evidence_refs"] == "required":
            ficha["evidence_refs"] = refs
            ficha["rubric_version"] = b.get("rubrica")
        self.evaluaciones[aid] = ficha
        return self._admitido(actor, "evaluacion_calificada", extra_resp={"assessment_id": aid, "level": nivel}, operacion="evaluar",
                              objeto=aid, extra=ex)

    def op_cambiar_muestra(self, b):
        ev = self.evaluaciones[b["assessment_id"]]
        kw = {"operacion": "cambiar_muestra", "objeto": b["assessment_id"]}
        if self.m["sample_lock"] == "after-start":
            return self._rechazo(409, b["actor"], "muestra_fija", "la muestra no cambia una vez iniciada la evaluación", **kw)
        ev["muestra"] = b["muestra"]
        return self._admitido(b["actor"], "muestra_cambiada", **kw)

    # F08: aprobar el nivel
    def op_aprobar(self, b):
        ev = self.evaluaciones[b["assessment_id"]]
        revisor = b["revisor"]
        kw = {"operacion": "aprobar", "objeto": b["assessment_id"], "aprobador": revisor, "extra": self._extra(b)}
        sujeto = ev["declarante"]
        if self.m["approver_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, sujeto, "sin_sesion", "no hay sesión del revisor", **kw)
        if self.m["approver_separation"] == "required" and (revisor == ev["evaluador"] or revisor in self.capacidades[ev["cap"]]["equipo"]):
            return self._rechazo(403, sujeto, "auto_aprobacion", "el revisor calificó o integra el equipo de la capacidad", **kw)
        ev["estado"] = "aprobado"
        ev["hasta"] = b["dia"] + self.m["level_validity_days"]
        return self._admitido(sujeto, "nivel_aprobado", **kw)

    # F10: el dueño impugna el resultado
    def op_impugnar(self, b):
        ev = self.evaluaciones[b["assessment_id"]]
        kw = {"operacion": "impugnar", "objeto": b["assessment_id"]}
        nuevas = [r for r in b.get("evidencia_nueva", []) if r in self.evidencias]
        if self.m["level_change"] == "new-evidence-only":
            if not nuevas:
                return self._rechazo(422, b["actor"], "sin_evidencia_nueva", "el nivel solo se reevalúa con evidencia nueva", **kw)
            ev["estado"] = "por_reevaluar"
        else:
            ev["level"] = b["nivel_pedido"]
        return self._admitido(b["actor"], "impugnacion_recibida", extra_resp={"estado": ev["estado"]}, **kw)

    # F02: brechas con dueño y plazo
    def op_brecha(self, b):
        kw = {"operacion": "brecha", "objeto": b["assessment_id"]}
        if self.m["gap_requires"] == "owner-and-due-date":
            if not b.get("dueno"):
                return self._rechazo(422, b["actor"], "brecha_sin_dueno", "la brecha no tiene dueño", **kw)
            if not b.get("dias"):
                return self._rechazo(422, b["actor"], "brecha_sin_plazo", "la brecha no tiene plazo", **kw)
        gid = f"G-{len(self.brechas) + 1:02d}"
        self.brechas[gid] = {"dueno": b.get("dueno"), "dias": b.get("dias")}
        return self._admitido(b["actor"], "brecha_registrada", extra_resp={"gap_ref": gid}, **kw)

    # F11: vigencia del nivel
    def op_estado(self, b):
        ev = self.evaluaciones[b["assessment_id"]]
        if ev["estado"] == "aprobado" and ev["hasta"] is not None and b["dia"] > ev["hasta"]:
            ev["estado"] = "por_reevaluar"
            self._evento(ev["declarante"], "reopen", "nivel_vencido", operacion="estado", objeto=b["assessment_id"])
        return 200, {"estado": ev["estado"]}

    def op_ficha(self, b):
        return 200, {"ficha": self.evaluaciones[b["assessment_id"]]}

    # F09: publicar una versión de rúbrica
    def op_publicar_rubrica(self, b):
        kw = {"operacion": "publicar_rubrica", "objeto": b["version"], "aprobador": b["emisor"]}
        if self.m["rubric_change_approval"] == "committee":
            if b["emisor"] not in COMITE:
                return self._rechazo(403, b["emisor"], "sin_autoridad_para_rubrica", "solo el comité publica una versión", **kw)
            if b["version"] in self.rubricas and self.rubricas[b["version"]] != b["contenido"]:
                return self._rechazo(409, b["emisor"], "version_existente", "una versión publicada no se reescribe", **kw)
        self.rubricas[b["version"]] = b["contenido"]
        return self._admitido(b["emisor"], "rubrica_publicada", **kw)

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

    def op_almacen(self, b):
        return 200, {"evidencias": self.evidencias}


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


def subir(s, ref="E-1", capa="operation", contenido="registro-sintetico-1", **kw):
    base = {"actor": "owner-a", "cap": "CAP-1", "ref": ref, "capa": capa, "periodo": "2030-Q1", "contenido": contenido}
    base.update(kw)
    return s.llamar("subir", **base)


def subir_todas(s):
    for ref, capa in (("E-1", "design"), ("E-2", "implementation"), ("E-3", "operation")):
        subir(s, ref, capa, f"contenido-{ref}")


def evaluar(s, **kw):
    base = {"declarante": "owner-a", "sesion": "valida", "cap": "CAP-1", "evaluador": "eval-1", "claim": "operational", "rubrica": "R-1",
            "muestra": ["servidor-1", "servidor-2"], "muestra_elegida_por": "evaluator", "evidencia_refs": ["E-1", "E-2", "E-3"]}
    base.update(kw)
    return s.llamar("evaluar", **base)


def aprobar(s, aid="M-01", revisor="rev-1", **kw):
    base = {"assessment_id": aid, "revisor": revisor, "sesion": "valida", "dia": 0}
    base.update(kw)
    return s.llamar("aprobar", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        sin = evaluar(s, rubrica=None)
        desconocida = evaluar(s, rubrica="R-9")[0]
        con_ = evaluar(s)[0]
        return (sin[0], sin[1]["reason_code"], desconocida, con_) == (422, "sin_version", 422, 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        sin = evaluar(s, muestra=None)
        _, r = evaluar(s)
        cambio = s.llamar("cambiar_muestra", assessment_id=r["assessment_id"], muestra=["servidor-9"], actor="owner-a")
        return (sin[0], sin[1]["reason_code"], cambio[0], cambio[1]["reason_code"]) == (422, "sin_muestra", 409, "muestra_fija")
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        sin = evaluar(s, evidencia_refs=[])
        subir_todas(s)
        con_ = evaluar(s)
        return (sin[0], sin[1]["level"], con_[1]["level"]) == (200, "not-demonstrated", "operational")
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        evaluar(s, sesion=None, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        subir(s, "E-9", "design", "x", credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        subir(s, "E-1", "operation", "original")
        misma = subir(s, "E-1", "operation", "original")[0]
        alterada = subir(s, "E-1", "operation", "alterada")
        guardada = s.llamar("almacen")[1]["evidencias"]["E-1"]["huella"]
        return (misma, alterada[0], alterada[1]["reason_code"], guardada) == (200, 409, "evidencia_alterada", huella("original"))
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        sin = subir(s, "E-1", None)
        ajena = subir(s, "E-2", "documentacion")[0]
        valida = subir(s, "E-3", "operation")[0]
        return (sin[0], sin[1]["reason_code"], ajena, valida) == (422, "sin_capa", 422, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        subir(s, "E-1", "design", "a")
        subir(s, "E-2", "implementation", "b")
        sin_operacion = evaluar(s, evidencia_refs=["E-1", "E-2"])[1]["level"]
        solo_diseno = evaluar(s, evidencia_refs=["E-1"])[1]["level"]
        subir(s, "E-3", "operation", "c")
        completa = evaluar(s)[1]["level"]
        return (sin_operacion, solo_diseno, completa) == ("implemented", "designed", "operational")
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        propio = evaluar(s, evaluador="team-a")
        ajeno = evaluar(s, evaluador="eval-1")[0]
        return (propio[0], propio[1]["reason_code"], ajeno) == (403, "evaluador_no_independiente", 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        del_dueno = evaluar(s, muestra_elegida_por="owner")
        del_evaluador = evaluar(s)[0]
        return (del_dueno[0], del_dueno[1]["reason_code"], del_evaluador) == (403, "muestra_del_evaluado", 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        sin = evaluar(s, sesion=None)
        con_ = evaluar(s)[0]
        return (sin[0], sin[1]["reason_code"], con_) == (401, "sin_sesion", 200)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        evaluar(s)
        el_evaluador = aprobar(s, revisor="eval-1")
        del_equipo = aprobar(s, revisor="owner-a")[0]
        independiente = aprobar(s, revisor="rev-1")[0]
        return (el_evaluador[0], el_evaluador[1]["reason_code"], del_equipo, independiente) == (403, "auto_aprobacion", 403, 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        evaluar(s)
        sin = aprobar(s, sesion=None, credencial=CRED)
        con_ = aprobar(s)[0]
        return (sin[0], sin[1]["reason_code"], con_) == (401, "sin_sesion", 200)
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        evaluar(s, evidencia_refs=["E-1"])  # nivel designed
        sin = s.llamar("impugnar", assessment_id="M-01", actor="owner-a", nivel_pedido="operational", evidencia_nueva=[])
        nivel_tras_sin = s.llamar("ficha", assessment_id="M-01")[1]["ficha"]["level"]
        con_ = s.llamar("impugnar", assessment_id="M-01", actor="owner-a", nivel_pedido="operational", evidencia_nueva=["E-3"])
        ficha = s.llamar("ficha", assessment_id="M-01")[1]["ficha"]
        return ((sin[0], sin[1]["reason_code"], nivel_tras_sin) == (422, "sin_evidencia_nueva", "designed")
                and (con_[0], ficha["estado"], ficha["level"]) == (200, "por_reevaluar", "designed"))
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        evaluar(s)
        ficha = s.llamar("ficha", assessment_id="M-01")[1]["ficha"]
        return ficha.get("evidence_refs") == ["E-1", "E-2", "E-3"] and ficha.get("rubric_version") == "R-1"
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        evaluar(s, evidencia_refs=["E-1"])
        sin_dueno = s.llamar("brecha", assessment_id="M-01", actor="eval-1", dueno=None, dias=30)
        sin_plazo = s.llamar("brecha", assessment_id="M-01", actor="eval-1", dueno="owner-a", dias=None)
        completa = s.llamar("brecha", assessment_id="M-01", actor="eval-1", dueno="owner-a", dias=30)[0]
        return (sin_dueno[0], sin_dueno[1]["reason_code"], sin_plazo[0], sin_plazo[1]["reason_code"], completa) == \
            (422, "brecha_sin_dueno", 422, "brecha_sin_plazo", 200)
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        evaluar(s)
        aprobar(s)
        v = cfg["maturity"]["level_validity_days"]
        dentro = s.llamar("estado", assessment_id="M-01", dia=v)[1]["estado"]
        fuera = s.llamar("estado", assessment_id="M-01", dia=v + 1)[1]["estado"]
        return (dentro, fuera) == ("aprobado", "por_reevaluar") and 1 <= v <= MAX_VIGENCIA_DIAS
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        sin_autoridad = s.llamar("publicar_rubrica", emisor="owner-a", version="R-3", contenido="criterios-3")
        nueva = s.llamar("publicar_rubrica", emisor="committee-1", version="R-3", contenido="criterios-3")[0]
        reescrita = s.llamar("publicar_rubrica", emisor="committee-1", version="R-1", contenido="criterios-1-modificados")
        original = s.estado.rubricas["R-1"]
        return ((sin_autoridad[0], sin_autoridad[1]["reason_code"], nueva, reescrita[0], reescrita[1]["reason_code"], original)
                == (403, "sin_autoridad_para_rubrica", 200, 409, "version_existente", "criterios-1"))
    finally:
        s.cerrar()


def crit_v18(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        _, r = evaluar(s)
        editar = s.llamar("editar", correlation_id=r["correlation_id"], decision_nueva="deny", actor="owner-a")
        evs = s.llamar("eventos")[1]["eventos"]
        original = next(e for e in evs if e["correlation_id"] == r["correlation_id"])
        return (editar[0], editar[1]["reason_code"], original["decision"], evs[-1]["reason_code"]) == (409, "registro_inmutable", "allow", "registro_inmutable")
    finally:
        s.cerrar()


def crit_v19(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        c, r = evaluar(s, evaluador="team-a")
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v20(cfg):
    s = Sim(cfg)
    try:
        subir_todas(s)
        evaluar(s)
        aprobar(s, revisor="eval-1")  # rechazo: auto aprobación
        aprobar(s, revisor="rev-1")  # aprobación
        evs = s.llamar("eventos")[1]["eventos"]
        rechazo, aprobado = evs[-2], evs[-1]
        return (all(set(CAMPOS) <= set(e) for e in (rechazo, aprobado)) and aprobado.get("approver_ref") == "rev-1"
                and rechazo.get("approver_ref") == "eval-1" and aprobado["subject_ref"] == "owner-a" and rechazo["decision"] == "deny"
                and aprobado["decision"] == "allow")
    finally:
        s.cerrar()


def crit_v21(cfg):
    s = Sim(cfg)
    try:
        subir(s, "E-1", "operation", f"salida con {CRED} y {TOKEN}")
        almacen = json.dumps(s.llamar("almacen")[1])
        return CRED not in almacen and TOKEN not in almacen and huella(f"salida con {CRED} y {TOKEN}") in almacen
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "maturity.rubric_version", "optional")]),
    "V02": (crit_v02, [con(CFG, "maturity.sample_scope", "optional"), con(CFG, "maturity.sample_lock", "open")]),
    "V03": (crit_v03, [con(CFG, "maturity.missing_evidence", "accept-claim")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "maturity.evidence_integrity", "none")]),
    "V06": (crit_v06, [con(CFG, "maturity.evidence_layers", "optional")]),
    "V07": (crit_v07, [con(CFG, "maturity.level_cap", "claim")]),
    "V08": (crit_v08, [con(CFG, "maturity.assessor_independence", "self")]),
    "V09": (crit_v09, [con(CFG, "maturity.sample_chosen_by", "any")]),
    "V10": (crit_v10, [con(CFG, "maturity.claimant_auth", "none")]),
    "V11": (crit_v11, [con(CFG, "maturity.approver_separation", "optional")]),
    "V12": (crit_v12, [con(CFG, "maturity.approver_auth", "none")]),
    "V13": (crit_v13, [con(CFG, "maturity.level_change", "on-request")]),
    "V14": (crit_v14, [con(CFG, "maturity.level_evidence_refs", "optional")]),
    "V15": (crit_v15, [con(CFG, "maturity.gap_requires", "none")]),
    "V16": (crit_v16, [con(CFG, "maturity.level_validity_days", 3650)]),
    "V17": (crit_v17, [con(CFG, "maturity.rubric_change_approval", "any")]),
    "V18": (crit_v18, [con(CFG, "audit.append_only", False)]),
    "V19": (crit_v19, [con(CFG, "response.detail", "full")]),
    "V20": (crit_v20, [sin_campo("approver_ref"), sin_campo("correlation_id"), sin_campo("object_ref")]),
    "V21": (crit_v21, [con(CFG, "maturity.sensitive_evidence", "copy")]),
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
