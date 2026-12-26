"""ESCRITO A MANO (no lo genera build_pruebas.py). Personas, roles, normas, requisitos, evidencias y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V19 contra un «registro de aplicabilidad y evidencia» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ninguna norma,
organización, sistema de cumplimiento, repositorio de evidencia ni auditor reales: los requisitos, las fuentes, las evidencias, los
hash, los roles y los días son diccionarios, cadenas y números en memoria con nombres sintéticos. El simulador es un modelo del
patrón, no de un producto ni de una norma, y no emite opinión jurídica:
  - alta: sesión, fuente identificable y versión de la fuente;
  - decidir: sesión, decisor con rol competente tomado de la tabla del registro (y no de la petición), alcance y fecha de
    determinación, justificación (también en «no aplica»), fecha de revisión dentro del máximo y, si aplica, controles del catálogo
    y dueño; un «no aplica» queda pendiente hasta su aprobación;
  - aprobar un «no aplica»: aprobador con rol aprobador, distinto de quien decidió, con vencimiento dentro del máximo;
  - evidencia: se carga por referencia (sin contenido), con fecha, fuente y hash; se atesta (quien asevera) y se acepta (quien
    aprueba, distinto); el hash recalculado debe coincidir; no se borra antes del plazo de retención;
  - estado: «aplica con evidencia vigente», «aplica sin evidencia vigente», «mapeo incompleto», «en revisión», «revisión vencida»,
    «no aplica» aprobado, pendiente o vencido; no existe un estado «cumple»;
  - cambio de la fuente: las decisiones que dependen de ella pasan a «en revisión» con un plazo; las revisiones vencidas se escalan;
  - exportar al auditor: sesión, auditor con alcance autorizado, solo referencias, estados y hash, con un acceso que vence;
  - hallazgo: dueño y fecha límite dentro del máximo; no se cierra sin referencia a la evidencia;
  - cada operación deja un evento con los campos de config.yaml y sin lo que se excluye; el registro no admite ediciones.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una organización real lo tenga.
Siguen manuales: la fuente oficial y la versión vigente de cada norma (V01), quién es competente sobre cada norma (V02), que el
control sostenga la obligación (V12), la vigilancia regulatoria y la evaluación jurídica de un cambio (V13), la independencia real
entre las personas (V10), la autenticación real de las personas y del auditor (V17), la custodia de la evidencia y de sus copias
(V05, V11), la agenda real de revisiones y a quién se escala (V06, V07, V09), el canal de entrega al auditor (V15), la remediación
real de los hallazgos (V16), la redacción del informe y la constatación del auditor (V14), el plazo de retención de cada norma
(V19) y el registro real y sus copias (V18).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_registro_aplicabilidad_simulada.py -v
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
DATO = "dato-personal-sintetico-0003"
CAMPOS = ["timestamp", "correlation_id", "requirement_id", "subject_ref", "operation", "decision", "reason_code", "decided_by_role",
          "approver_ref", "evidence_ref", "review_date"]
MAX_REVISION_DIAS = 365
MAX_NO_APLICA_DIAS = 730
MAX_CAMBIO_DIAS = 90
MAX_ACCESO_DIAS = 90
MAX_HALLAZGO_DIAS = 365
MAX_VIGENCIA_DIAS = 1095
MIN_RETENCION_DIAS = 365
ESTADO_CFG = {"pendiente": "pending", "aplica_con_evidencia_vigente": "applies_with_valid_evidence",
              "aplica_sin_evidencia_vigente": "applies_without_valid_evidence", "mapeo_incompleto": "mapping_incomplete",
              "en_revision": "in_review", "revision_vencida": "review_overdue", "no_aplica_pendiente": "not_applicable_pending",
              "no_aplica_aprobado": "not_applicable_approved", "no_aplica_vencido": "not_applicable_expired"}
ROLES = {"ana": "analista", "carla": "legal", "dario": "cumplimiento-lead", "elena": "comite-cumplimiento", "tomas": "dueno-control",
         "audi": "auditor", "eve": "externo"}
COMPETENTES = {"legal", "cumplimiento-lead"}  # roles que deciden la aplicabilidad
APROBADORES = {"comite-cumplimiento", "cumplimiento-lead"}  # roles que aprueban un «no aplica» o aceptan evidencia
ATESTADORES = {"dueno-control", "cumplimiento-lead"}  # roles que aseveran que un control opera
AUDITORES = {"audi": ["servicio-reportes"]}  # auditor y alcances autorizados
CATALOGO = {"CTL-01", "CTL-02", "CTL-03"}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def sha(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.reg, self.dec, self.ev, self.rv, self.ex, self.fi, self.st = (cfg["register"], cfg["decision"], cfg["evidence"],
                                                                            cfg["review"], cfg["export"], cfg["finding"], cfg["status"])
        self.lk = cfg["linkage"]
        self.eventos = []
        self.n = 0
        self.reqs = {}
        self.evidencias = {}
        self.hallazgos = {}

    def _evento(self, sujeto, decision, motivo, operacion, req=None, aprobador=None, evidencia=None, revision=None, rol=None, extra=None):
        self.n += 1
        campos = {"timestamp": self.n, "correlation_id": f"cid-{self.n:04d}", "requirement_id": req, "subject_ref": sujeto,
                  "operation": operacion, "decision": decision, "reason_code": motivo, "decided_by_role": rol, "approver_ref": aprobador,
                  "evidence_ref": evidencia, "review_date": revision}
        ev = {k: campos.get(k) for k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        if "personal_data_contents" not in excl and "dato_personal" in extra:
            ev["dato_personal"] = extra["dato_personal"]
        self.eventos.append(ev)
        return campos["correlation_id"]

    def _rechazo(self, http, sujeto, motivo, **kw):
        cid = self._evento(sujeto, "deny", motivo, **kw)
        return http, {"correlation_id": cid, "decision": "deny", "reason_code": motivo}

    def _admitido(self, sujeto, motivo, resp=None, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "dato_personal": b.get("dato_personal")}

    def _sin_sesion(self, b):
        return self.dec["decider_auth"] == "required" and b.get("sesion") != "valida"

    def _rol(self, persona, b):
        if self.dec["role_source"] == "registry":
            return ROLES.get(persona)
        return b.get("rol_declarado") or ROLES.get(persona)

    # F01: alta o cambio de requisito
    def op_alta(self, b):
        kw = {"operacion": "alta", "req": b.get("id"), "extra": self._extra(b)}
        sujeto = b.get("actor", "ana")
        if self._sin_sesion(b):
            return self._rechazo(401, sujeto, "sin_sesion", **kw)
        if not b.get("fuente"):
            return self._rechazo(422, sujeto, "sin_fuente", **kw)
        if self.reg["source_version_recorded"] and not b.get("version"):
            return self._rechazo(422, sujeto, "sin_version_fuente", **kw)
        self.reqs[b["id"]] = {"id": b["id"], "fuente": b["fuente"], "version": b.get("version"), "estado": "pendiente", "alcance": [],
                              "decisor": None, "controles": [], "duenio": None, "revision_abs": None, "hasta": None,
                              "en_revision": False, "plazo_cambio": None, "justificacion": None, "fecha": None}
        return self._admitido(sujeto, "requisito_registrado", **kw)

    # F02, F06: decidir la aplicabilidad
    def op_decidir(self, b):
        r = self.reqs[b["id"]]
        decisor = b["decisor"]
        rol = self._rol(decisor, b)
        kw = {"operacion": "decidir", "req": r["id"], "rol": rol, "extra": self._extra(b)}
        if self._sin_sesion(b):
            return self._rechazo(401, decisor, "sin_sesion", **kw)
        if self.dec["decided_by_competent_owner"] and rol not in COMPETENTES:
            return self._rechazo(403, decisor, "decisor_sin_competencia", **kw)
        if self.reg["scope_required"] and not b.get("alcance"):
            return self._rechazo(422, decisor, "sin_alcance", **kw)
        if self.reg["decision_date_required"] and b.get("fecha") is None:
            return self._rechazo(422, decisor, "sin_fecha_determinacion", **kw)
        if self.dec["justification_required"] and not b.get("justificacion"):
            return self._rechazo(422, decisor, "sin_justificacion", **kw)
        if self.rv["date_required"]:
            if b.get("revision_dias") is None:
                return self._rechazo(422, decisor, "sin_fecha_revision", **kw)
            if b["revision_dias"] > self.rv["periodic_days"]:
                return self._rechazo(422, decisor, "revision_invalida", **kw)
        si = b["applies"] == "si"
        if si:
            if self.lk["controls_assigned_when_applies"] and not b.get("controles"):
                return self._rechazo(422, decisor, "sin_controles", **kw)
            if self.lk["owner_required"] and not b.get("duenio"):
                return self._rechazo(422, decisor, "sin_duenio", **kw)
            if self.lk["catalog_required"] and not set(b.get("controles", [])) <= CATALOGO:
                return self._rechazo(422, decisor, "control_inexistente", **kw)
        r.update({"decisor": decisor, "alcance": list(b.get("alcance") or []), "fecha": b.get("fecha"), "justificacion": b.get("justificacion"),
                  "controles": list(b.get("controles") or []), "duenio": b.get("duenio"), "en_revision": False, "plazo_cambio": None,
                  "revision_abs": None if b.get("revision_dias") is None else (b.get("fecha") or 0) + b["revision_dias"],
                  "estado": "aplica" if si else ("no_aplica_pendiente" if self.dec["not_applicable_requires_approval"] else "no_aplica_aprobado")})
        return self._admitido(decisor, "decision_registrada", revision=r["revision_abs"], **kw)

    # F08, F09: aprobar un «no aplica»
    def op_aprobar_exclusion(self, b):
        r = self.reqs[b["id"]]
        aprobador = b["aprobador"]
        kw = {"operacion": "aprobar_exclusion", "req": r["id"], "aprobador": aprobador, "extra": self._extra(b)}
        if self._sin_sesion(b):
            return self._rechazo(401, aprobador, "sin_sesion", **kw)
        if self.dec["approver_distinct"] and aprobador == r["decisor"]:
            return self._rechazo(403, aprobador, "autoaprobacion", **kw)
        if self._rol(aprobador, b) not in APROBADORES:
            return self._rechazo(403, aprobador, "rol_sin_autoridad", **kw)
        dias = b.get("dias")
        if not dias or dias > self.dec["not_applicable_max_days"]:
            return self._rechazo(422, aprobador, "vencimiento_invalido", **kw)
        r["estado"] = "no_aplica_aprobado"
        r["hasta"] = b.get("dia", 0) + dias
        return self._admitido(aprobador, "exclusion_aprobada", **kw)

    # F04, F05: cargar evidencia por referencia
    def op_cargar_evidencia(self, b):
        kw = {"operacion": "cargar_evidencia", "req": b["id"], "evidencia": b.get("ref"), "extra": self._extra(b)}
        duenio = b.get("duenio", "tomas")
        if self._sin_sesion(b):
            return self._rechazo(401, duenio, "sin_sesion", **kw)
        if self.ev["reference_not_copy"] and b.get("contenido"):
            return self._rechazo(422, duenio, "copia_no_permitida", **kw)
        if self.ev["dated"] and b.get("fecha") is None:
            return self._rechazo(422, duenio, "evidencia_sin_fecha", **kw)
        if self.ev["source_required"] and not b.get("fuente"):
            return self._rechazo(422, duenio, "evidencia_sin_fuente", **kw)
        if self.ev["hash_required"] and not b.get("hash"):
            return self._rechazo(422, duenio, "evidencia_sin_hash", **kw)
        self.evidencias[b["ref"]] = {"ref": b["ref"], "req": b["id"], "control": b["control"], "fecha": b.get("fecha") or 0,
                                     "fuente": b.get("fuente"), "hash": b.get("hash"), "cargada": b.get("dia", 0), "atestador": None,
                                     "aceptada": False, "alterada": False}
        return self._admitido(duenio, "evidencia_cargada", **kw)

    def op_verificar_evidencia(self, b):
        e = self.evidencias[b["ref"]]
        kw = {"operacion": "verificar_evidencia", "req": e["req"], "evidencia": e["ref"]}
        if not e["hash"]:
            return self._rechazo(422, "sistema", "evidencia_sin_hash", **kw)
        if self.ev["hash_required"] and e["hash"] != b["hash_actual"]:
            e["alterada"] = True
            return self._rechazo(409, "sistema", "evidencia_alterada", **kw)
        return self._admitido("sistema", "evidencia_integra", **kw)

    # F13: aseverar y aceptar
    def op_atestar(self, b):
        e = self.evidencias[b["ref"]]
        atestador = b["atestador"]
        kw = {"operacion": "atestar", "req": e["req"], "evidencia": e["ref"], "extra": self._extra(b)}
        if self._sin_sesion(b):
            return self._rechazo(401, atestador, "sin_sesion", **kw)
        if self._rol(atestador, b) not in ATESTADORES:
            return self._rechazo(403, atestador, "rol_sin_autoridad", **kw)
        e["atestador"] = atestador
        return self._admitido(atestador, "evidencia_atestada", **kw)

    def op_aceptar_evidencia(self, b):
        e = self.evidencias[b["ref"]]
        aprobador = b["aprobador"]
        kw = {"operacion": "aceptar_evidencia", "req": e["req"], "evidencia": e["ref"], "aprobador": aprobador, "extra": self._extra(b)}
        if self._sin_sesion(b):
            return self._rechazo(401, aprobador, "sin_sesion", **kw)
        if self.dec["attester_approver_distinct"] and aprobador == e["atestador"]:
            return self._rechazo(403, aprobador, "autoaprobacion_evidencia", **kw)
        if self._rol(aprobador, b) not in APROBADORES:
            return self._rechazo(403, aprobador, "rol_sin_autoridad", **kw)
        e["aceptada"] = True
        return self._admitido(aprobador, "evidencia_aceptada", **kw)

    # V19: borrar evidencia
    def op_borrar_evidencia(self, b):
        e = self.evidencias[b["ref"]]
        kw = {"operacion": "borrar_evidencia", "req": e["req"], "evidencia": e["ref"]}
        if b["dia"] - e["cargada"] < self.ev["retention_days"]:
            return self._rechazo(409, b["actor"], "retencion_vigente", **kw)
        del self.evidencias[b["ref"]]
        return self._admitido(b["actor"], "evidencia_borrada", **kw)

    def op_leer(self, b):
        r = self.reqs.get(b["id"])
        return (200, r) if r else (404, {"reason_code": "requisito_inexistente"})

    # estado de una entrada
    def _estado(self, r, dia):
        if r["estado"] == "pendiente":
            return "pendiente"
        if r["estado"] == "no_aplica_pendiente":
            return "no_aplica_pendiente"
        if r["estado"] == "no_aplica_aprobado":
            return "no_aplica_vencido" if r["hasta"] is not None and dia > r["hasta"] else "no_aplica_aprobado"
        if r["en_revision"]:
            return "en_revision"
        if r["revision_abs"] is not None and dia > r["revision_abs"]:
            return "revision_vencida"
        evs = {c: [e for e in self.evidencias.values() if e["req"] == r["id"] and e["control"] == c] for c in r["controles"]}
        if self.lk["evidence_per_control"]:
            if any(not v for v in evs.values()):
                return "mapeo_incompleto"
            vigente = all(any(e["aceptada"] and not e["alterada"] and dia - e["fecha"] <= self.ev["validity_days"] for e in v) for v in evs.values())
            if not vigente:
                return "aplica_sin_evidencia_vigente"
        return "cumple" if self.st["compliance_claim_allowed"] else "aplica_con_evidencia_vigente"

    def op_estado(self, b):
        return 200, {"id": b["id"], "estado": self._estado(self.reqs[b["id"]], b["dia"])}

    # F01, F07: cambio de la fuente
    def op_cambiar_fuente(self, b):
        kw = {"operacion": "cambiar_fuente", "extra": self._extra(b)}
        if self._sin_sesion(b):
            return self._rechazo(401, "ana", "sin_sesion", **kw)
        afectadas = [r for r in self.reqs.values() if r["fuente"] == b["fuente"]]
        plazo = None
        for r in afectadas:
            r["version"] = b["version"]
            if self.rv["on_source_change"]:
                r["en_revision"] = True
                r["plazo_cambio"] = b["dia"] + self.rv["on_source_change_days"]
                plazo = r["plazo_cambio"]
        return self._admitido("ana", "fuente_actualizada", resp={"afectadas": len(afectadas), "plazo": plazo}, **kw)

    # F10: revisiones vencidas
    def op_revisiones(self, b):
        accion = "escalar" if self.rv["overdue_escalation"] else "ninguna"
        out = []
        for r in self.reqs.values():
            if r["en_revision"] and r["plazo_cambio"] is not None and b["dia"] > r["plazo_cambio"]:
                out.append({"id": r["id"], "motivo": "cambio_fuente", "accion": accion})
            elif r["estado"] in ("aplica", "no_aplica_aprobado") and r["revision_abs"] is not None and b["dia"] > r["revision_abs"]:
                out.append({"id": r["id"], "motivo": "revision_vencida", "accion": accion})
        return 200, {"pendientes": out}

    # F11: exportar al auditor
    def op_exportar(self, b):
        auditor = b["auditor"]
        kw = {"operacion": "exportar", "extra": self._extra(b)}
        if self.ex["auditor_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, auditor, "sin_sesion", **kw)
        if auditor not in AUDITORES:
            return self._rechazo(403, auditor, "rol_sin_autoridad", **kw)
        if self.ex["scope_limited"] and b["alcance"] not in AUDITORES[auditor]:
            return self._rechazo(403, auditor, "fuera_de_alcance", **kw)
        items = []
        for r in self.reqs.values():
            if b["alcance"] not in r["alcance"]:
                continue
            item = {"id": r["id"], "estado": self._estado(r, b["dia"]),
                    "evidencias": [{"ref": e["ref"], "fecha": e["fecha"], "fuente": e["fuente"], "hash": e["hash"]}
                                   for e in self.evidencias.values() if e["req"] == r["id"]]}
            if self.ex["content"] != "references_and_hashes":
                item["justificacion"] = r["justificacion"]
            items.append(item)
        return self._admitido(auditor, "exportacion_entregada", resp={"items": items, "acceso_hasta": b["dia"] + self.ex["access_days"]}, **kw)

    # F12: hallazgos
    def op_hallazgo(self, b):
        auditor = b["auditor"]
        kw = {"operacion": "hallazgo", "req": b.get("id"), "extra": self._extra(b)}
        if self.ex["auditor_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, auditor, "sin_sesion", **kw)
        if auditor not in AUDITORES:
            return self._rechazo(403, auditor, "rol_sin_autoridad", **kw)
        if self.fi["action_plan_required"] and (not b.get("duenio") or b.get("dias") is None):
            return self._rechazo(422, auditor, "hallazgo_sin_plan", **kw)
        if b.get("dias") is not None and b["dias"] > self.fi["max_days"]:
            return self._rechazo(422, auditor, "plazo_invalido", **kw)
        hid = f"HAL-{len(self.hallazgos) + 1:02d}"
        self.hallazgos[hid] = {"estado": "abierto"}
        return self._admitido(auditor, "hallazgo_registrado", resp={"hallazgo": hid}, **kw)

    def op_cerrar_hallazgo(self, b):
        kw = {"operacion": "cerrar_hallazgo", "evidencia": b.get("evidencia_ref")}
        if self.fi["close_requires_evidence"] and not b.get("evidencia_ref"):
            return self._rechazo(422, b["actor"], "cierre_sin_evidencia", **kw)
        self.hallazgos[b["hallazgo"]]["estado"] = "cerrado"
        return self._admitido(b["actor"], "hallazgo_cerrado", **kw)

    # F09: registro sin ediciones
    def op_editar_evento(self, b):
        kw = {"operacion": "editar_evento", "req": None}
        if self.cfg["audit"].get("append_only"):
            return self._rechazo(409, b["actor"], "registro_inmutable", **kw)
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


def alta(s, id_, fuente="NORMA-SINT-1", version="v1", sesion="valida", **kw):
    return s.llamar("alta", id=id_, fuente=fuente, version=version, sesion=sesion, **kw)


def decidir(s, id_, decisor="carla", applies="si", **kw):
    base = {"id": id_, "decisor": decisor, "applies": applies, "justificacion": "justificacion sintetica", "alcance": ["servicio-reportes"],
            "fecha": 0, "revision_dias": 90, "controles": ["CTL-01"], "duenio": "tomas", "sesion": "valida"}
    base.update(kw)
    return s.llamar("decidir", **base)


def aplicable(s, id_, **kw):
    alta(s, id_, **{k: kw.pop(k) for k in ("fuente", "version") if k in kw})
    return decidir(s, id_, **kw)


def cargar(s, id_, ref, control="CTL-01", fecha=0, dia=0, **kw):
    base = {"id": id_, "ref": ref, "control": control, "fecha": fecha, "fuente": "repositorio-sintetico", "hash": sha(ref), "dia": dia,
            "sesion": "valida"}
    base.update(kw)
    return s.llamar("cargar_evidencia", **base)


def aceptada(s, id_, ref, control="CTL-01", fecha=0, dia=0):
    cargar(s, id_, ref, control, fecha, dia)
    s.llamar("atestar", ref=ref, atestador="tomas", sesion="valida")
    return s.llamar("aceptar_evidencia", ref=ref, aprobador="elena", sesion="valida")


def estado(s, id_, dia=0):
    return s.llamar("estado", id=id_, dia=dia)[1]["estado"]


def mot(r):
    return (r[0], r[1].get("reason_code"))


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        sin_version = alta(s, "R-1", version=None)
        sin_fuente = alta(s, "R-2", fuente=None)
        ok = alta(s, "R-3")[0]
        return (mot(sin_version), mot(sin_fuente), ok) == ((422, "sin_version_fuente"), (422, "sin_fuente"), 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        alta(s, "R-1")
        sin = decidir(s, "R-1", decisor="ana")
        ok = decidir(s, "R-1", decisor="carla")[0]
        return (mot(sin), ok, s.llamar("leer", id="R-1")[1]["decisor"]) == ((403, "decisor_sin_competencia"), 200, "carla")
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        alta(s, "R-1")
        sin_ctl = decidir(s, "R-1", controles=[])
        sin_duenio = decidir(s, "R-1", duenio=None)
        ok = decidir(s, "R-1")[0]
        return (mot(sin_ctl), mot(sin_duenio), ok) == ((422, "sin_controles"), (422, "sin_duenio"), 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1", fecha=350)
        aplicable(s, "R-2", fecha=350)
        aceptada(s, "R-1", "ev-1", fecha=300, dia=400)
        aceptada(s, "R-2", "ev-2", fecha=0, dia=400)
        return (estado(s, "R-1", 400), estado(s, "R-2", 400)) == ("aplica_con_evidencia_vigente", "aplica_sin_evidencia_vigente") \
            and cfg["evidence"]["validity_days"] <= MAX_VIGENCIA_DIAS
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1")
        copia = cargar(s, "R-1", "ev-1", contenido=DATO)
        ref = cargar(s, "R-1", "ev-2")[0]
        return (mot(copia), ref) == ((422, "copia_no_permitida"), 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        alta(s, "R-1")
        sin_just = decidir(s, "R-1", applies="no", justificacion=None)
        sin_rev = decidir(s, "R-1", revision_dias=None)
        lejana = decidir(s, "R-1", revision_dias=1000)
        decidir(s, "R-1", revision_dias=90)
        vencida = estado(s, "R-1", 100)
        return (mot(sin_just), mot(sin_rev), mot(lejana), vencida) == \
            ((422, "sin_justificacion"), (422, "sin_fecha_revision"), (422, "revision_invalida"), "revision_vencida") \
            and cfg["review"]["periodic_days"] <= MAX_REVISION_DIAS
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1", revision_dias=90)
        aplicable(s, "R-2", revision_dias=150)
        pend = s.llamar("revisiones", dia=100)[1]["pendientes"]
        return pend == [{"id": "R-1", "motivo": "revision_vencida", "accion": "escalar"}]
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        alta(s, "R-1")
        sin_alcance = decidir(s, "R-1", alcance=[])
        sin_fecha = decidir(s, "R-1", fecha=None)
        ok = decidir(s, "R-1")[0]
        guardado = s.llamar("leer", id="R-1")[1]
        return (mot(sin_alcance), mot(sin_fecha), ok, guardado["alcance"], guardado["fecha"]) == \
            ((422, "sin_alcance"), (422, "sin_fecha_determinacion"), 200, ["servicio-reportes"], 0)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1", applies="no", controles=[], duenio=None)
        antes = estado(s, "R-1", 0)
        sin_venc = s.llamar("aprobar_exclusion", id="R-1", aprobador="elena", dias=None, dia=0, sesion="valida")
        larga = s.llamar("aprobar_exclusion", id="R-1", aprobador="elena", dias=400, dia=0, sesion="valida")
        ok = s.llamar("aprobar_exclusion", id="R-1", aprobador="elena", dias=90, dia=0, sesion="valida")[0]
        return (antes, mot(sin_venc), mot(larga), ok, estado(s, "R-1", 50), estado(s, "R-1", 100)) == \
            ("no_aplica_pendiente", (422, "vencimiento_invalido"), (422, "vencimiento_invalido"), 200, "no_aplica_aprobado", "no_aplica_vencido") \
            and cfg["decision"]["not_applicable_max_days"] <= MAX_NO_APLICA_DIAS
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1", decisor="dario", applies="no", controles=[], duenio=None)
        propia = s.llamar("aprobar_exclusion", id="R-1", aprobador="dario", dias=90, dia=0, sesion="valida")
        otra = s.llamar("aprobar_exclusion", id="R-1", aprobador="elena", dias=90, dia=0, sesion="valida")[0]
        aplicable(s, "R-2")
        cargar(s, "R-2", "ev-1")
        s.llamar("atestar", ref="ev-1", atestador="dario", sesion="valida")
        mismo = s.llamar("aceptar_evidencia", ref="ev-1", aprobador="dario", sesion="valida")
        distinto = s.llamar("aceptar_evidencia", ref="ev-1", aprobador="elena", sesion="valida")[0]
        return (mot(propia), otra, mot(mismo), distinto) == ((403, "autoaprobacion"), 200, (403, "autoaprobacion_evidencia"), 200)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1")
        sin_fecha = cargar(s, "R-1", "ev-1", fecha=None)
        sin_fuente = cargar(s, "R-1", "ev-2", fuente=None)
        sin_hash = cargar(s, "R-1", "ev-3", hash=None)
        cargar(s, "R-1", "ev-4")
        alterada = s.llamar("verificar_evidencia", ref="ev-4", hash_actual=sha("otro contenido"))
        cargar(s, "R-1", "ev-5")
        integra = s.llamar("verificar_evidencia", ref="ev-5", hash_actual=sha("ev-5"))[0]
        return (mot(sin_fecha), mot(sin_fuente), mot(sin_hash), mot(alterada), integra) == \
            ((422, "evidencia_sin_fecha"), (422, "evidencia_sin_fuente"), (422, "evidencia_sin_hash"), (409, "evidencia_alterada"), 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        alta(s, "R-0")
        inexistente = decidir(s, "R-0", controles=["CTL-99"])
        aplicable(s, "R-1")
        sin_ev = estado(s, "R-1", 0)
        aceptada(s, "R-1", "ev-1")
        con_ev = estado(s, "R-1", 0)
        return (mot(inexistente), sin_ev, con_ev) == ((422, "control_inexistente"), "mapeo_incompleto", "aplica_con_evidencia_vigente")
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1", fuente="NORMA-A", revision_dias=150)
        aplicable(s, "R-2", fuente="NORMA-A", revision_dias=150)
        aplicable(s, "R-3", fuente="NORMA-B", revision_dias=150)
        r = s.llamar("cambiar_fuente", fuente="NORMA-A", version="v2", dia=10, sesion="valida")[1]
        estados = [estado(s, i, 20) for i in ("R-1", "R-2", "R-3")]
        pend = s.llamar("revisiones", dia=60)[1]["pendientes"]
        plazo = r.get("plazo")
        return estados[:2] == ["en_revision"] * 2 and estados[2] != "en_revision" and plazo is not None and plazo - 10 <= MAX_CAMBIO_DIAS \
            and sorted(p["id"] for p in pend if p["motivo"] == "cambio_fuente" and p["accion"] == "escalar") == ["R-1", "R-2"] and \
            all(p["id"] != "R-3" for p in pend)
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1")
        aceptada(s, "R-1", "ev-1")
        e = estado(s, "R-1", 0)
        permitidos = cfg["status"]["allowed"]
        return e == "aplica_con_evidencia_vigente" and ESTADO_CFG.get(e) in permitidos and "complies" not in permitidos \
            and set(permitidos) <= set(ESTADO_CFG.values())
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1")
        aplicable(s, "R-2", alcance=["servicio-pagos"])
        aceptada(s, "R-1", "ev-1")
        sin = s.llamar("exportar", auditor="audi", alcance="servicio-reportes", dia=0)
        fuera = s.llamar("exportar", auditor="audi", alcance="servicio-pagos", dia=0, sesion="valida")
        c, r = s.llamar("exportar", auditor="audi", alcance="servicio-reportes", dia=0, sesion="valida")
        items = r.get("items", [])
        texto = json.dumps(items)
        return (mot(sin), mot(fuera), c) == ((401, "sin_sesion"), (403, "fuera_de_alcance"), 200) and [i["id"] for i in items] == ["R-1"] \
            and set(items[0]) == {"id", "estado", "evidencias"} and set(items[0]["evidencias"][0]) == {"ref", "fecha", "fuente", "hash"} \
            and "justificacion" not in texto and r["acceso_hasta"] <= MAX_ACCESO_DIAS
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        base = {"auditor": "audi", "id": "R-1", "sesion": "valida"}
        sin_duenio = s.llamar("hallazgo", **base, dias=60)
        sin_fecha = s.llamar("hallazgo", **base, duenio="tomas")
        larga = s.llamar("hallazgo", **base, duenio="tomas", dias=400)
        c, r = s.llamar("hallazgo", **base, duenio="tomas", dias=60)
        sin_ev = s.llamar("cerrar_hallazgo", hallazgo=r["hallazgo"], actor="tomas")
        con_ev = s.llamar("cerrar_hallazgo", hallazgo=r["hallazgo"], actor="tomas", evidencia_ref="ev-1")[0]
        return (mot(sin_duenio), mot(sin_fecha), mot(larga), c, mot(sin_ev), con_ev) == \
            ((422, "hallazgo_sin_plan"), (422, "hallazgo_sin_plan"), (422, "plazo_invalido"), 200, (422, "cierre_sin_evidencia"), 200) \
            and cfg["finding"]["max_days"] <= MAX_HALLAZGO_DIAS
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1")
        aplicable(s, "R-2", applies="no", controles=[], duenio=None)
        cargar(s, "R-1", "ev-1")
        sin = [decidir(s, "R-1", sesion=None), s.llamar("aprobar_exclusion", id="R-2", aprobador="elena", dias=90, dia=0),
               s.llamar("atestar", ref="ev-1", atestador="tomas"), s.llamar("aceptar_evidencia", ref="ev-1", aprobador="elena")]
        con_ = [decidir(s, "R-1")[0], s.llamar("aprobar_exclusion", id="R-2", aprobador="elena", dias=90, dia=0, sesion="valida")[0],
                s.llamar("atestar", ref="ev-1", atestador="tomas", sesion="valida")[0],
                s.llamar("aceptar_evidencia", ref="ev-1", aprobador="elena", sesion="valida")[0]]
        declarado = decidir(s, "R-1", decisor="ana", rol_declarado="legal")
        return [mot(r) for r in sin] == [(401, "sin_sesion")] * 4 and con_ == [200] * 4 and mot(declarado) == (403, "decisor_sin_competencia")
    finally:
        s.cerrar()


def crit_v18(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1")
        rechazo = decidir(s, "R-1", decisor="ana", credencial=CRED, token=TOKEN, dato_personal=DATO)
        s.llamar("aprobar_exclusion", id="R-1", aprobador="elena", dias=90, dia=0, sesion="valida", credencial=CRED, token=TOKEN, dato_personal=DATO)
        _, r = decidir(s, "R-1", credencial=CRED, token=TOKEN, dato_personal=DATO)
        evs = s.llamar("eventos")[1]["eventos"]
        texto = json.dumps(evs)
        editar = s.llamar("editar_evento", correlation_id=r["correlation_id"], decision_nueva="deny", actor="ana")
        original = next((e for e in s.llamar("eventos")[1]["eventos"] if e.get("correlation_id") == r["correlation_id"]), {})
        return rechazo[0] == 403 and all(set(CAMPOS) <= set(e) for e in evs) and CRED not in texto and TOKEN not in texto and DATO not in texto \
            and (editar[0], editar[1]["reason_code"], original.get("decision")) == (409, "registro_inmutable", "allow")
    finally:
        s.cerrar()


def crit_v19(cfg):
    s = Sim(cfg)
    try:
        aplicable(s, "R-1")
        cargar(s, "R-1", "ev-1", dia=0)
        cargar(s, "R-1", "ev-2", dia=0)
        antes = s.llamar("borrar_evidencia", ref="ev-1", dia=100, actor="tomas")
        despues = s.llamar("borrar_evidencia", ref="ev-2", dia=1900, actor="tomas")
        ultimo = s.llamar("eventos")[1]["eventos"][-1]
        return (mot(antes), despues[0], ultimo["reason_code"]) == ((409, "retencion_vigente"), 200, "evidencia_borrada") \
            and cfg["evidence"]["retention_days"] >= MIN_RETENCION_DIAS
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "register.source_version_recorded", False)]),
    "V02": (crit_v02, [con(CFG, "decision.decided_by_competent_owner", False)]),
    "V03": (crit_v03, [con(CFG, "linkage.controls_assigned_when_applies", False), con(CFG, "linkage.owner_required", False)]),
    "V04": (crit_v04, [con(CFG, "evidence.validity_days", 3650)]),
    "V05": (crit_v05, [con(CFG, "evidence.reference_not_copy", False)]),
    "V06": (crit_v06, [con(CFG, "decision.justification_required", False), con(CFG, "review.date_required", False),
                       con(CFG, "review.periodic_days", 3650)]),
    "V07": (crit_v07, [con(CFG, "review.overdue_escalation", False)]),
    "V08": (crit_v08, [con(CFG, "register.scope_required", False), con(CFG, "register.decision_date_required", False)]),
    "V09": (crit_v09, [con(CFG, "decision.not_applicable_requires_approval", False), con(CFG, "decision.not_applicable_max_days", 3650)]),
    "V10": (crit_v10, [con(CFG, "decision.approver_distinct", False), con(CFG, "decision.attester_approver_distinct", False)]),
    "V11": (crit_v11, [con(CFG, "evidence.dated", False), con(CFG, "evidence.source_required", False), con(CFG, "evidence.hash_required", False)]),
    "V12": (crit_v12, [con(CFG, "linkage.evidence_per_control", False), con(CFG, "linkage.catalog_required", False)]),
    "V13": (crit_v13, [con(CFG, "review.on_source_change", False), con(CFG, "review.on_source_change_days", 365)]),
    "V14": (crit_v14, [con(CFG, "status.compliance_claim_allowed", True), con(CFG, "status.allowed", CFG["status"]["allowed"] + ["complies"])]),
    "V15": (crit_v15, [con(CFG, "export.content", "full"), con(CFG, "export.scope_limited", False), con(CFG, "export.access_days", 365),
                       con(CFG, "export.auditor_auth", "none")]),
    "V16": (crit_v16, [con(CFG, "finding.action_plan_required", False), con(CFG, "finding.max_days", 3650),
                       con(CFG, "finding.close_requires_evidence", False)]),
    "V17": (crit_v17, [con(CFG, "decision.decider_auth", "none"), con(CFG, "decision.role_source", "request")]),
    "V18": (crit_v18, [con(CFG, "audit.append_only", False), con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials", "personal_data_contents"]),
                       con(CFG, "audit.exclude", ["tokens", "personal_data_contents"]), sin_campo("approver_ref"), sin_campo("correlation_id")]),
    "V19": (crit_v19, [con(CFG, "evidence.retention_days", 30)]),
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
