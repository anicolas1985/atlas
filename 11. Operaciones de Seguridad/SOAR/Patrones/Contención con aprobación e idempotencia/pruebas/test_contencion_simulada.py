"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, firmas y credenciales sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V18 contra un orquestador y un EDR simulados que escuchan en 127.0.0.1, con activos
sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay SOAR, EDR, red ni
equipo reales: ninguna prueba aísla, bloquea ni ejecuta una acción sobre otro sistema. La clave de firma y las credenciales del conector son
efímeras: se generan con secrets al crear cada simulador, viven en memoria y no se guardan en ningún archivo. Qué modela el simulador:
  - contener: verifica la firma del webhook (HMAC con una clave efímera), el estado de la parada manual, el alcance de la lista de activos, la
    aprobación según el impacto (atada a la acción y al activo, con vencimiento y de un solo uso) y la clave de idempotencia (se registra al
    aceptar la orden, también si queda pendiente, y se libera al revertir o vencer); después llama al EDR con una credencial del conector
    (nueva por operación o fija) y aplica el tiempo de espera, los reintentos y la confirmación del resultado;
  - aprobar: el aprobador debe estar autenticado y ser distinto del solicitante;
  - liberar y expirar: la reversión y el vencimiento de la contención; liberar exige una persona autenticada con rol de respuesta;
  - parar: el interruptor de la automatización;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
El tiempo es un número de minutos que manda la prueba; la latencia del EDR, un número de segundos. Todo esto es parte del modelo del patrón:
se comprueba que config.yaml lo active, no que un SOAR o un EDR reales lo tengan.
Siguen manuales: el webhook y el EDR reales (V01, V03, V12), qué acciones son de alto impacto (V02), la autenticación del aprobador (V05), el flujo
y el reloj de aprobación (V06), la lista de activos (V07), el emisor y el almacén de la credencial (V08), la firma real (V09), la reversión en el
EDR (V10), quién acciona la parada (V11), los mensajes y el registro reales (V04, V13, V14), el reintento real del sistema de origen y la vida de la
clave en el almacén real (V15, V17), si el dueño admite una aprobación de varios usos (V16) y quién tiene el rol de respuesta (V18).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_contencion_simulada.py -v
"""
import copy
import hashlib
import hmac
import json
import secrets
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
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
DATO = "equipo-sintetico-0004"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "action_id", "action", "asset_ref", "approver_ref"]
PERMITIDOS = {"A-01", "A-02", "A-07"}
BAJO_IMPACTO = {"release"}
CONECTOR_PERMITE = {"isolate", "release"}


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
        self.s = cfg["soar"]
        self.clave = secrets.token_bytes(16)  # clave de firma efímera
        self.cred_fija = secrets.token_hex(8)
        self.ultima_cred = None
        self.n = 0
        self.eventos = []
        self.aprobaciones = {}
        self.vistas = {}  # clave de idempotencia -> action_id
        self.contenciones = {}
        self.equipos = {"A-01": "normal", "A-02": "normal", "A-07": "normal", "A-DC": "normal"}
        self.edr = {"latencia_s": 1, "confirma": True, "llamadas": 0}
        self.detenida = False

    def firma(self, caso, activo, accion, clave=None):
        return hmac.new(clave or self.clave, f"{caso}|{activo}|{accion}".encode(), hashlib.sha256).hexdigest()

    def _evento(self, actor, decision, motivo, accion_id, accion, activo, aprobador, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo, "policy_version": "p1",
                  "action_id": accion_id or "n/a", "action": accion, "asset_ref": activo, "approver_ref": aprobador or "n/a"}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido"), ("sensitive_values", "dato_equipo")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    @staticmethod
    def _extra(b, cred=None):
        return {"contrasena": b.get("credencial") or cred, "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion"), "dato_equipo": b.get("dato_equipo")}

    def _rechazo(self, codigo, motivo, b, detalle="", aprobador=None):
        cid = self._evento(b.get("actor"), "deny", motivo, None, b.get("action"), b.get("asset_id"), aprobador, self._extra(b))
        resp = {"decision": "deny", "reason_code": motivo, "correlation_id": cid}
        if self.cfg["response"]["detail"] != "reason_code_only":
            resp["detalle"] = detalle
        return codigo, resp

    # ---- operaciones ----
    def op_aprobar(self, b):
        if self.s["approver"] == "distinct-authenticated":
            if not b.get("autenticado"):
                return self._rechazo(401, "aprobador_no_autenticado", {**b, "actor": b.get("aprobador")})
            if b.get("aprobador") == b.get("solicitante"):
                return self._rechazo(403, "aprobador_no_independiente", {**b, "actor": b.get("aprobador")})
        ref = f"AP-{len(self.aprobaciones) + 1}"
        self.aprobaciones[ref] = {"aprobador": b["aprobador"], "action": b["action"], "asset": b["asset_id"], "emitida": b.get("ahora", 0), "usada": False}
        return 200, {"approval_ref": ref}

    def op_contener(self, b):
        s, accion, activo, ahora = self.s, b["action"], b["asset_id"], b.get("ahora", 0)
        if s["webhook_auth"] == "signed" and not hmac.compare_digest(str(b.get("firma")), self.firma(b["case_id"], activo, accion)):
            return self._rechazo(401, "firma_invalida", b, "la firma no coincide con la clave del orquestador")
        if self.detenida:
            return self._rechazo(503, "automatizacion_detenida", b, "la automatización está detenida")
        if s["scope"] == "allowlist" and activo not in PERMITIDOS:
            return self._rechazo(403, "fuera_de_alcance", b, f"el activo {activo} no está en la lista permitida {sorted(PERMITIDOS)}")
        ap, aprobador = self.aprobaciones.get(b.get("approval_ref")), None
        if s["impact_approval"] == "required" and accion not in BAJO_IMPACTO:
            if not ap:
                return self._rechazo(403, "aprobacion_requerida", b, f"la acción {accion} es de alto impacto")
            if s["approval_binding"] == "action-asset-expiring":
                if (ap["action"], ap["asset"]) != (accion, activo):
                    return self._rechazo(403, "aprobacion_no_corresponde", b, "la aprobación es de otra acción u otro activo")
                if ahora - ap["emitida"] > s["approval_ttl_minutes"]:
                    return self._rechazo(403, "aprobacion_vencida", b, "la aprobación venció")
        aprobador = ap["aprobador"] if ap else None
        clave = {"case-action-asset": (b["case_id"], accion, activo), "case": (b["case_id"],)}.get(s["idempotency_key"])
        if clave is not None and clave in self.vistas:
            aid = self.vistas[clave]
            self._evento(b.get("actor"), "duplicate", "duplicada", aid, accion, activo, aprobador, self._extra(b))
            if self.contenciones.get(aid, {}).get("estado") == "pendiente":
                return 202, {"decision": "pending", "estado": "pendiente", "action_id": aid, "duplicada": True}
            return 200, {"decision": "allow", "estado": "duplicada", "action_id": aid}
        if s["impact_approval"] == "required" and accion not in BAJO_IMPACTO:
            if not ap:
                return self._rechazo(403, "aprobacion_requerida", b, f"la acción {accion} es de alto impacto")
            if s["approval_binding"] == "action-asset-expiring":
                if (ap["action"], ap["asset"]) != (accion, activo):
                    return self._rechazo(403, "aprobacion_no_corresponde", b, "la aprobación es de otra acción u otro activo")
                if ahora - ap["emitida"] > s["approval_ttl_minutes"]:
                    return self._rechazo(403, "aprobacion_vencida", b, "la aprobación venció")
            if s["approval_use"] == "single-use" and ap["usada"]:
                return self._rechazo(403, "aprobacion_usada", b, "la aprobación ya autorizó una orden", aprobador)
        cred = secrets.token_hex(8) if s["credential"] == "short-lived" else self.cred_fija
        self.ultima_cred = cred
        cred_ref = hashlib.sha256(cred.encode()).hexdigest()[:8]
        if s["connector_scope"] == "isolate-release-only" and accion not in CONECTOR_PERMITE:
            return self._rechazo(403, "credencial_sin_permiso", b, "el conector no puede esa acción", aprobador)
        aid = f"ACT-{self.n + 1}"
        vence = ahora + s["containment_ttl_hours"] * 60 if s["rollback"] == "required" else None
        if s["idempotency_pending"] == "register-on-accept":
            self._aceptar(aid, clave, ap, activo, vence, "pendiente")
        intentos = 0
        while True:
            intentos += 1
            self.edr["llamadas"] += 1
            if self.edr["latencia_s"] <= s["timeout_seconds"]:
                break
            if intentos >= s["max_retries"]:
                self._evento(b.get("actor"), "pending", "edr_sin_respuesta", aid, accion, activo, aprobador, self._extra(b, cred))
                return 202, {"decision": "pending", "estado": "pendiente", "action_id": aid, "intentos": intentos, "alerta": True, "credential_ref": cred_ref}
        if s["confirm_result"] == "required" and not self.edr["confirma"]:
            self._evento(b.get("actor"), "pending", "sin_confirmacion", aid, accion, activo, aprobador, self._extra(b, cred))
            return 202, {"decision": "pending", "estado": "pendiente_confirmacion", "action_id": aid, "credential_ref": cred_ref}
        self.equipos[activo] = "contenido" if accion == "isolate" else "normal"
        self._aceptar(aid, clave, ap, activo, vence, "contenida")
        self._evento(b.get("actor"), "allow", "ok", aid, accion, activo, aprobador, self._extra(b, cred))
        return 200, {"decision": "allow", "estado": "contenida", "action_id": aid, "credential_ref": cred_ref, "vence_min": vence}

    def _aceptar(self, aid, clave, ap, activo, vence, estado):
        """Registra la acción: su clave, su estado y el consumo de la aprobación (al aceptar la orden o al terminarla, según config.yaml)."""
        self.contenciones[aid] = {"activo": activo, "vence": vence, "estado": estado, "clave": clave}
        if clave is not None:
            self.vistas[clave] = aid
        if ap:
            ap["usada"] = True

    def _cerrar(self, aid, estado):
        c = self.contenciones[aid]
        if c["estado"] == "contenida":
            self.equipos[c["activo"]] = "normal"
        c["estado"] = estado
        if self.s["idempotency_lifecycle"] == "release-on-reversal":
            self.vistas.pop(c["clave"], None)

    def op_liberar(self, b):
        if self.s["rollback"] != "required":
            return 409, {"decision": "deny", "reason_code": "reversion_no_disponible"}
        if self.s["release_auth"] == "authenticated-role":
            if not b.get("autenticado"):
                return self._rechazo(401, "liberador_no_autenticado", b)
            if b.get("rol") != "respuesta":
                return self._rechazo(403, "liberador_sin_rol", b)
        if self.contenciones.get(b.get("action_id"), {}).get("estado") not in ("contenida", "pendiente"):
            return self._rechazo(404, "accion_desconocida", b)
        self._cerrar(b["action_id"], "liberada")
        return 200, {"estado": "liberada"}

    def op_expirar(self, b):
        for aid, c in list(self.contenciones.items()):
            if c["estado"] in ("contenida", "pendiente") and c["vence"] is not None and c["vence"] <= b["ahora"]:
                self._cerrar(aid, "vencida")
        return 200, {}

    def op_parar(self, b):
        if self.s["kill_switch"] != "available":
            return 409, {"decision": "deny", "reason_code": "sin_interruptor"}
        self.detenida = bool(b["detener"])
        return 200, {"detenida": self.detenida}

    def op_estado(self, b):
        return 200, {"eventos": self.eventos, "equipos": self.equipos, "llamadas": self.edr["llamadas"]}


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


def aprobar(s, accion="isolate", activo="A-01", ahora=0, solicitante="analista-1", aprobador="aprobador-2"):
    return s.llamar("aprobar", solicitante=solicitante, aprobador=aprobador, autenticado=True, action=accion, asset_id=activo, ahora=ahora)[1]["approval_ref"]


def liberar(s, action_id, autenticado=True, rol="respuesta"):
    return s.llamar("liberar", actor="respondedor-1", autenticado=autenticado, rol=rol, action_id=action_id)


def contener(s, caso="C-01", activo="A-01", accion="isolate", ref=None, ahora=0, firma=True, **kw):
    cuerpo = {"actor": "orquestador", "case_id": caso, "asset_id": activo, "action": accion, "approval_ref": ref, "ahora": ahora}
    if firma is True:
        cuerpo["firma"] = s.estado.firma(caso, activo, accion)
    elif firma:
        cuerpo["firma"] = firma
    cuerpo.update(kw)
    return s.llamar("contener", **cuerpo)


def crit_v01(cfg):
    def f(s):
        c1, r1 = contener(s, "C-01", "A-01", ref=aprobar(s, activo="A-01"))
        c2, r2 = contener(s, "C-01", "A-01", ref="AP-1")
        c3, r3 = contener(s, "C-01", "A-02", ref=aprobar(s, activo="A-02"))
        return (c1 == c2 == c3 == 200 and r2["estado"] == "duplicada" and r2["action_id"] == r1["action_id"] and r3["estado"] == "contenida"
                and s.llamar("estado")[1]["llamadas"] == 2)
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        c1, r1 = contener(s, "C-01", "A-01")
        c2, _ = contener(s, "C-02", "A-02", accion="release")
        c3, _ = contener(s, "C-03", "A-07", ref=aprobar(s, activo="A-07"))
        return c1 == 403 and r1["reason_code"] == "aprobacion_requerida" and c2 == 200 and c3 == 200
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        s.estado.edr["latencia_s"] = 120
        c, r = contener(s, ref=aprobar(s))
        return c == 202 and r["estado"] == "pendiente" and r["intentos"] <= 3 and r["alerta"] is True and s.estado.equipos["A-01"] == "normal"
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION, "dato_equipo": DATO}
        contener(s, "C-01", "A-DC", **extra)  # rechazo por alcance
        contener(s, "C-02", "A-01", ref=aprobar(s), **extra)
        t = json.dumps(s.llamar("estado")[1]["eventos"])
        return not any(x in t for x in (CRED, TOKEN, SESION, DATO, s.estado.ultima_cred or CRED))
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c1, r1 = s.llamar("aprobar", solicitante="analista-1", aprobador="analista-1", autenticado=True, action="isolate", asset_id="A-01")
        c2, r2 = s.llamar("aprobar", solicitante="analista-1", aprobador="aprobador-2", autenticado=False, action="isolate", asset_id="A-01")
        c3, _ = s.llamar("aprobar", solicitante="analista-1", aprobador="aprobador-2", autenticado=True, action="isolate", asset_id="A-01")
        return (c1 == 403 and r1["reason_code"] == "aprobador_no_independiente" and c2 == 401 and r2["reason_code"] == "aprobador_no_autenticado" and c3 == 200)
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        ref = aprobar(s, activo="A-01", ahora=0)
        c1, r1 = contener(s, "C-01", "A-02", ref=ref)
        c2, r2 = contener(s, "C-02", "A-01", ref=ref, ahora=30)
        c3, _ = contener(s, "C-03", "A-01", ref=ref, ahora=10)
        return (c1 == 403 and r1["reason_code"] == "aprobacion_no_corresponde" and c2 == 403 and r2["reason_code"] == "aprobacion_vencida" and c3 == 200)
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = contener(s, "C-01", "A-DC", ref=aprobar(s, activo="A-DC"))
        c2, _ = contener(s, "C-02", "A-01", ref=aprobar(s, activo="A-01"))
        return c1 == 403 and r1["reason_code"] == "fuera_de_alcance" and c2 == 200
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        c1, r1 = contener(s, "C-01", "A-01", accion="wipe", ref=aprobar(s, "wipe", "A-01"))
        _, r2 = contener(s, "C-02", "A-01", ref=aprobar(s, "isolate", "A-01"))
        _, r3 = contener(s, "C-03", "A-02", ref=aprobar(s, "isolate", "A-02"))
        t = json.dumps(s.llamar("estado")[1]["eventos"])
        return (c1 == 403 and r1["reason_code"] == "credencial_sin_permiso" and r2["credential_ref"] != r3["credential_ref"]
                and s.estado.ultima_cred not in t)
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        c1, r1 = contener(s, "C-01", ref=aprobar(s), firma=False)
        otra = s.estado.firma("C-01", "A-01", "isolate", clave=secrets.token_bytes(16))
        c2, r2 = contener(s, "C-01", ref="AP-1", firma=otra)
        c3, _ = contener(s, "C-01", ref="AP-1")
        return c1 == c2 == 401 and r1["reason_code"] == r2["reason_code"] == "firma_invalida" and c3 == 200
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        _, r1 = contener(s, "C-01", "A-01", ref=aprobar(s, activo="A-01"))
        contenido = s.llamar("estado")[1]["equipos"]["A-01"] == "contenido"
        c2, _ = liberar(s, r1["action_id"])
        liberado = s.llamar("estado")[1]["equipos"]["A-01"] == "normal"
        contener(s, "C-02", "A-02", ref=aprobar(s, activo="A-02"))
        s.llamar("expirar", ahora=25 * 60)
        return contenido and c2 == 200 and liberado and s.llamar("estado")[1]["equipos"]["A-02"] == "normal"
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        c0, _ = s.llamar("parar", actor="analista-1", detener=True)
        c1, r1 = contener(s, "C-01", ref=aprobar(s))
        s.llamar("parar", actor="analista-1", detener=False)
        c2, _ = contener(s, "C-01", ref="AP-1")
        return c0 == 200 and c1 == 503 and r1["reason_code"] == "automatizacion_detenida" and c2 == 200
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        c1, r1 = contener(s, "C-01", "A-01", ref=aprobar(s, activo="A-01"))
        s.estado.edr["confirma"] = False
        c2, r2 = contener(s, "C-02", "A-02", ref=aprobar(s, activo="A-02"))
        return c1 == 200 and r1["estado"] == "contenida" and c2 == 202 and r2["estado"] == "pendiente_confirmacion" and s.estado.equipos["A-02"] == "normal"
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        c, r = contener(s, "C-01", "A-DC")
        return c == 403 and set(r) == {"decision", "reason_code", "correlation_id"} and "A-DC" not in json.dumps(r)
    return sim(cfg, f)


def crit_v14(cfg):
    def f(s):
        contener(s, "C-01", "A-01", ref=aprobar(s), dato_equipo=DATO)
        contener(s, "C-02", "A-DC", dato_equipo=DATO)
        evs = s.llamar("estado")[1]["eventos"]
        return len(evs) == 2 and all(set(e) == set(CAMPOS) for e in evs) and DATO not in json.dumps(evs) and evs[0]["approver_ref"] == "aprobador-2"
    return sim(cfg, f)


def crit_v15(cfg):
    def f(s):
        s.estado.edr["latencia_s"] = 120
        ref = aprobar(s)
        c1, r1 = contener(s, "C-01", "A-01", ref=ref)
        n1 = s.llamar("estado")[1]["llamadas"]
        c2, r2 = contener(s, "C-01", "A-01", ref=ref)
        n2 = s.llamar("estado")[1]["llamadas"]
        if not (c1 == c2 == 202 and r2.get("action_id") == r1["action_id"] and n2 == n1 and s.estado.equipos["A-01"] == "normal"):
            return False
        c3, _ = liberar(s, r1["action_id"])  # liberar la acción pendiente libera la clave
        s.estado.edr["latencia_s"] = 1
        c4, r4 = contener(s, "C-01", "A-01", ref=aprobar(s))
        return c3 == 200 and c4 == 200 and r4["estado"] == "contenida"
    return sim(cfg, f)


def crit_v16(cfg):
    def f(s):
        ref = aprobar(s)
        c1, _ = contener(s, "C-01", "A-01", ref=ref, ahora=1)
        c2, r2 = contener(s, "C-02", "A-01", ref=ref, ahora=2)
        n = s.llamar("estado")[1]["llamadas"]
        c3, _ = contener(s, "C-02", "A-01", ref=aprobar(s, ahora=2), ahora=2)
        return c1 == 200 and c2 == 403 and r2["reason_code"] == "aprobacion_usada" and n == 1 and c3 == 200
    return sim(cfg, f)


def crit_v17(cfg):
    def f(s):
        c1, r1 = contener(s, "C-01", "A-01", ref=aprobar(s))
        c2, r2 = contener(s, "C-01", "A-01", ref="AP-1")
        if not (c1 == c2 == 200 and r2["estado"] == "duplicada" and r2["action_id"] == r1["action_id"]):
            return False
        liberar(s, r1["action_id"])
        c3, r3 = contener(s, "C-01", "A-01", ref=aprobar(s))
        ok_liberada = c3 == 200 and r3["estado"] == "contenida" and r3["action_id"] != r1["action_id"] and s.estado.equipos["A-01"] == "contenido"
        contener(s, "C-02", "A-02", ref=aprobar(s, activo="A-02"))
        s.llamar("expirar", ahora=25 * 60)
        c4, r4 = contener(s, "C-02", "A-02", ref=aprobar(s, activo="A-02", ahora=25 * 60), ahora=25 * 60)
        return ok_liberada and c4 == 200 and r4["estado"] == "contenida" and s.estado.equipos["A-02"] == "contenido"
    return sim(cfg, f)


def crit_v18(cfg):
    def f(s):
        _, r1 = contener(s, "C-01", "A-01", ref=aprobar(s))
        c1, x1 = liberar(s, r1["action_id"], autenticado=False)
        c2, x2 = liberar(s, r1["action_id"], rol="analista")
        sigue = s.llamar("estado")[1]["equipos"]["A-01"] == "contenido"
        c3, x3 = liberar(s, "ACT-999")
        c4, _ = liberar(s, r1["action_id"])
        return (c1 == 401 and x1["reason_code"] == "liberador_no_autenticado" and c2 == 403 and x2["reason_code"] == "liberador_sin_rol" and sigue
                and c3 == 404 and x3["reason_code"] == "accion_desconocida" and c4 == 200 and s.llamar("estado")[1]["equipos"]["A-01"] == "normal")
    return sim(cfg, f)


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "soar.idempotency_key", "none"), con(CFG, "soar.idempotency_key", "case")]),
    "V02": (crit_v02, [con(CFG, "soar.impact_approval", "none")]),
    "V03": (crit_v03, [con(CFG, "soar.max_retries", 100), con(CFG, "soar.timeout_seconds", 3600)]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents"), sin_exclusion("sensitive_values")]),
    "V05": (crit_v05, [con(CFG, "soar.approver", "any")]),
    "V06": (crit_v06, [con(CFG, "soar.approval_binding", "reusable"), con(CFG, "soar.approval_ttl_minutes", 100000)]),
    "V07": (crit_v07, [con(CFG, "soar.scope", "any")]),
    "V08": (crit_v08, [con(CFG, "soar.connector_scope", "full"), con(CFG, "soar.credential", "static")]),
    "V09": (crit_v09, [con(CFG, "soar.webhook_auth", "none")]),
    "V10": (crit_v10, [con(CFG, "soar.rollback", "none"), con(CFG, "soar.containment_ttl_hours", 8760)]),
    "V11": (crit_v11, [con(CFG, "soar.kill_switch", "none")]),
    "V12": (crit_v12, [con(CFG, "soar.confirm_result", "none")]),
    "V15": (crit_v15, [con(CFG, "soar.idempotency_pending", "register-on-success")]),
    "V16": (crit_v16, [con(CFG, "soar.approval_use", "reusable")]),
    "V17": (crit_v17, [con(CFG, "soar.idempotency_lifecycle", "permanent")]),
    "V18": (crit_v18, [con(CFG, "soar.release_auth", "none")]),
    "V13": (crit_v13, [con(CFG, "response.detail", "full")]),
    "V14": (crit_v14, [sin_campo("action_id"), sin_campo("approver_ref"), sin_campo("asset_ref"), sin_campo("correlation_id")]),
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
        assert s.llamar("estado")[0] == 200
    finally:
        s.cerrar()


def test_las_claves_son_efimeras_y_los_equipos_viven_en_memoria():
    a, b = Sim(CFG), Sim(CFG)
    try:
        assert a.estado.clave != b.estado.clave and a.estado.cred_fija != b.estado.cred_fija
        contener(a, ref=aprobar(a))
        assert b.llamar("estado")[1]["equipos"]["A-01"] == "normal"
    finally:
        a.cerrar()
        b.cerrar()
