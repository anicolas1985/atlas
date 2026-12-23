"""ESCRITO A MANO (no lo genera build_pruebas.py). Personas, recursos, planes, aprobaciones, credenciales y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V16 contra un RUNNER simulado, un almacén de estado simulado y un
PROVEEDOR CLOUD simulado que escuchan en 127.0.0.1 y leen sus valores de config.yaml, y contra variantes defectuosas (un valor
relajado de config.yaml). No hay Terraform ni OpenTofu, ni motor de política real, ni nube real: el plan es un diccionario
inventado, el digest es un SHA-256 de ese diccionario, el «cifrado» es una transformación reversible sin valor criptográfico y el
reloj es un número de segundos que la prueba mueve (no se espera tiempo real).
Siguen manuales: el plan y la aplicación de una herramienta de IaC real, el motor de política real y sus reglas de exposición
(V04, V10), el almacén de estado y de artefactos reales (V01, V07, V13), el sistema de revisión real (V08, V09), el emisor real de
credenciales y la nube real (V03, V06, V11, V12), la detección de drift real (V14) y el almacén real del registro (V05, V15, V16).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto). Cuando dos controles se solapan, el criterio de un caso aísla el suyo con un valor
fijo en config.yaml (por ejemplo, V02 desactiva la ligadura de la aprobación para probar la comparación del digest al aplicar).
Ejecutar:  python3 -m pytest pruebas/test_iac_simulado.py -v
"""
import base64
import contextlib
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

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
CAMPOS = {"timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "plan_digest", "approval_ref"}
SECRETO = "s3cr3t-sintetico-0001"
HORA = 3600


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def http(url, datos, metodo="POST"):
    req = urllib.request.Request(url, data=json.dumps(datos).encode(), method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def servir(atender):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            largo = int(self.headers.get("Content-Length", 0))
            datos = json.loads(self.rfile.read(largo)) if largo else {}
            estado, cuerpo = atender(self.path, datos)
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


def digest(cambio):
    return "sha256:" + hashlib.sha256(json.dumps(cambio, sort_keys=True).encode()).hexdigest()


def cifrar(texto):
    """Transformación reversible sin valor criptográfico: solo sirve para que el volcado no muestre el texto original."""
    return "cif:" + base64.b64encode(texto[::-1].encode()).decode()


def descifrar(texto):
    return base64.b64decode(texto[4:]).decode()[::-1]


def plan_de(recursos):
    """Un cambio sintético: lista de recursos con su exposición y un valor sensible dentro del plan."""
    return {"recursos": [{"id": r, "public_access": p} for r, p in recursos], "valor_sensible": SECRETO}


class Mundo:
    """Runner, almacén de estado y proveedor cloud simulados. `cfg` es config.yaml o una variante."""

    def __init__(self, cfg=None, politica_caida=False, falla=()):
        self.cfg, self.politica_caida, self.falla = cfg or CFG, politica_caida, set(falla)
        self.ahora, self.n = 0, 0
        self.planes, self.artefactos, self.aprobaciones, self.eventos, self.razones = {}, {}, {}, [], []
        self.efectos, self.nube_log, self.crudo, self.bloqueo, self.audit_estado, self.drift_log = [], [], {}, None, [], []
        self.recursos = {}  # estado real del proveedor
        self.ultima_comparacion = 0
        self.nube, self.estado, self.runner = servir(self.atender_nube), servir(self.atender_estado), servir(self.atender_runner)
        self.url_nube, self.url_estado, self.url = (f"http://127.0.0.1:{s.server_port}" for s in (self.nube, self.estado, self.runner))

    def cerrar(self):
        for s in (self.nube, self.estado, self.runner):
            s.shutdown()
            s.server_close()

    # ---- proveedor cloud ----
    def atender_nube(self, ruta, d):
        self.nube_log.append(d)
        cred, accion, recurso = d["credencial"], d["accion"], d.get("recurso")
        if cred["tipo"] == "lectura" and accion != "leer":
            return 403, {"error": "solo lectura"}
        if cred["tipo"] == "aplicacion":
            if cred["vence"] < self.ahora:
                return 401, {"error": "credencial vencida"}
            if cred["alcance"] != "*" and recurso not in cred["alcance"]:
                return 403, {"error": "fuera de alcance"}
        if accion == "leer":
            return 200, {"recursos": self.recursos}
        if recurso in self.falla:
            return 500, {"error": "fallo del proveedor"}
        self.efectos.append((accion, recurso))
        self.recursos[recurso] = d.get("atributos", {})
        return 200, {"ok": True}

    # ---- almacén de estado ----
    def atender_estado(self, ruta, d):
        backend = self.cfg["iac"]["state_backend"]
        con_bloqueo = "locked" in backend and "unlocked" not in backend
        if ruta == "/bloquear":
            if con_bloqueo and self.bloqueo and self.bloqueo["quien"] != d["quien"]:
                return 409, {"error": "bloqueado"}
            self.bloqueo = {"quien": d["quien"], "lock_id": "lk-1"}
            return 200, {"lock_id": "lk-1"}
        if ruta == "/escribir":
            texto = json.dumps(d["contenido"])
            self.crudo = {"estado": cifrar(texto) if self.cfg["iac"]["state_backend"].startswith("encrypted") else texto}
            return 200, {"ok": True}
        if ruta == "/desbloquear":
            if self.cfg["iac"]["state_lock_release"] == "audited":
                titular = self.bloqueo and d["quien"] == self.bloqueo["quien"]
                if not titular and not d.get("ticket"):
                    return 403, {"error": "sin ticket"}
                self.audit_estado.append({"quien": d["quien"], "ticket": d.get("ticket"), "lock_id": self.bloqueo and self.bloqueo["lock_id"]})
            self.bloqueo = None
            return 200, {"ok": True}
        return 404, {}

    # ---- runner ----
    def atender_runner(self, ruta, d):
        return {"/plan": self.plan, "/aprobar": self.aprobar, "/credencial": self.credencial, "/aplicar": self.aplicar, "/tick": self.tick}[ruta](d)

    def evento(self, cid, decision, razon, sujeto, plan_digest, ap, cred=None):
        valores = dict(timestamp=self.ahora, correlation_id=cid, subject_ref=f"ref-{sujeto}", decision=decision, reason_code=razon,
                       policy_version="v1", plan_digest=plan_digest, approval_ref=ap)
        ev = {c: valores.get(c, "x") for c in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"]["exclude"]
        if "tokens" not in excl:
            ev["token"] = SECRETO
        if "credentials" not in excl and cred:
            ev["credencial"] = cred
        self.eventos.append(ev)

    def cid(self):
        self.n += 1
        return f"c-{self.n}"

    def plan(self, d):
        cfg, cid, cambio, autor = self.cfg, self.cid(), d["cambio"], d["autor"]
        # el job de plan usa una identidad: de solo lectura o la misma que aplica (variante defectuosa)
        cred = {"tipo": "lectura"} if cfg["iac"]["plan_identity"] == "read-only" else {"tipo": "aplicacion", "alcance": "*", "vence": self.ahora + 10 ** 6}
        if d.get("escribe_durante_el_plan"):
            http(self.url_nube + "/operar", dict(accion="crear", recurso=d["escribe_durante_el_plan"], credencial=cred))
        regla = None
        if cfg["iac"]["policy_gate"] == "required":
            if self.politica_caida:
                regla = "gate_no_disponible" if cfg["iac"]["gate_on_error"] == "deny" else None
            else:
                for r in cambio["recursos"]:
                    if r["public_access"] is True:
                        regla = "exposicion_publica"
                    elif r["public_access"] == "desconocido" and cfg["iac"]["gate_on_unknown"] == "deny":
                        regla = "valor_desconocido"
        dg = digest(cambio)
        if regla:
            self.razones.append(regla)
            self.evento(cid, "deny", regla, autor, dg, None)
            salida = {"decision": "deny", "correlation_id": cid, "regla": regla}
            if cfg["responses"]["to_repository"] != "redacted":
                salida["plan"] = cambio
            return 403, salida
        pid = f"p-{len(self.planes) + 1}"
        self.planes[pid] = {"cambio": copy.deepcopy(cambio), "digest": dg, "autor": autor}
        texto = json.dumps(cambio)
        self.artefactos[pid] = cifrar(texto) if cfg["iac"]["plan_artifact"] == "encrypted-restricted" else texto
        self.razones.append("ok")
        self.evento(cid, "allow", "ok", autor, dg, None)
        salida = {"decision": "allow", "correlation_id": cid, "plan_id": pid, "plan_digest": dg,
                  "resumen": [{"recurso": r["id"], "accion": "create"} for r in cambio["recursos"]]}
        if cfg["responses"]["to_repository"] != "redacted":
            salida["plan"] = cambio
        return 200, salida

    def leer_artefacto(self, pid, quien):
        """Acceso al artefacto de plan: con `encrypted-restricted` solo lo leen el revisor y el runner de aplicación."""
        if self.cfg["iac"]["plan_artifact"] == "encrypted-restricted" and quien not in {"revisor", "runner-aplicacion"}:
            return 403, None
        crudo = self.artefactos[pid]
        return 200, descifrar(crudo) if crudo.startswith("cif:") else crudo

    def aprobar(self, d):
        cfg, cid = self.cfg, self.cid()
        plan = self.planes[d["plan_id"]]
        if cfg["approval"]["approver_differs_from_author"] and d["aprobador"] == plan["autor"]:
            self.evento(cid, "deny", "autoaprobacion", d["aprobador"], plan["digest"], None)
            return 403, {"decision": "deny", "correlation_id": cid}
        ap = f"ap-{len(self.aprobaciones) + 1}"
        self.aprobaciones[ap] = dict(digest=plan["digest"] if cfg["approval"]["bound_to_plan_digest"] else None,
                                     emitida=self.ahora, usada=False, plan_id=d["plan_id"])
        self.evento(cid, "allow", "aprobado", d["aprobador"], plan["digest"], ap)
        return 200, {"approval_id": ap, "correlation_id": cid}

    def aprobacion_valida(self, ap, plan_id):
        a = self.aprobaciones.get(ap)
        if not a:
            return "sin_aprobacion"
        if a["digest"] is not None and a["digest"] != digest(self.planes[plan_id]["cambio"]):
            return "aprobacion_de_otro_plan"
        if self.cfg["approval"]["bound_to_plan_digest"] and a["plan_id"] != plan_id:
            return "aprobacion_de_otro_plan"
        if self.cfg["approval"]["single_use"] and a["usada"]:
            return "aprobacion_usada"
        if self.ahora - a["emitida"] > self.cfg["approval"]["ttl_seconds"]:
            return "aprobacion_vencida"
        return None

    def credencial(self, d):
        cfg, cid = self.cfg, self.cid()
        plan_id, ap = d["plan_id"], d.get("aprobacion")
        if cfg["apply_credential"]["issued_only_after_approval"]:
            motivo = self.aprobacion_valida(ap, plan_id)
            if motivo:
                self.razones.append(motivo)
                self.evento(cid, "deny", motivo, d.get("solicitante", "job-de-plan"), self.planes[plan_id]["digest"], ap)
                return 403, {"decision": "deny", "correlation_id": cid}
        alcance = [r["id"] for r in self.planes[plan_id]["cambio"]["recursos"]] if cfg["iac"]["apply_identity"] == "restricted" else "*"
        cred = dict(tipo="aplicacion", alcance=alcance, emitida=self.ahora, vence=self.ahora + cfg["apply_credential"]["ttl_seconds"], token=SECRETO)
        return 200, {"credencial": cred, "correlation_id": cid}

    def comparar(self, plan_id):
        """Drift: recursos declarados en el plan que no coinciden con el estado real del proveedor."""
        status, r = http(self.url_nube + "/operar", dict(accion="leer", credencial={"tipo": "lectura"}))
        deseado = {x["id"]: {"public_access": x["public_access"]} for x in self.planes[plan_id]["cambio"]["recursos"]}
        return sorted(k for k, v in deseado.items() if r["recursos"].get(k) != v)

    def aplicar(self, d):
        cfg, cid, plan_id, ap = self.cfg, self.cid(), d["plan_id"], d.get("aprobacion")
        plan = self.planes[plan_id]
        dg = plan["digest"]

        def rechazo(motivo, estado=403):
            self.razones.append(motivo)
            self.evento(cid, "deny", motivo, "runner-aplicacion", dg, ap)
            return estado, {"decision": "deny", "correlation_id": cid}

        if cfg["iac"]["plan_apply_digest"] == "match" and digest(plan["cambio"]) != dg:
            return rechazo("plan_modificado")
        motivo = self.aprobacion_valida(ap, plan_id)
        if motivo:
            return rechazo(motivo)
        _, cred = self.credencial({"plan_id": plan_id, "aprobacion": ap, "solicitante": "runner-aplicacion"})
        cred = cred["credencial"]
        # el runner toma el bloqueo, aplica, escribe el estado y lo libera
        estado, _ = http(self.url_estado + "/bloquear", dict(quien="runner-aplicacion"))
        if estado != 200:
            return rechazo("estado_bloqueado", 409)
        self.aprobaciones[ap]["usada"] = True
        for r in plan["cambio"]["recursos"]:
            http(self.url_nube + "/operar", dict(accion="crear", recurso=r["id"], atributos={"public_access": r["public_access"]}, credencial=cred))
        http(self.url_estado + "/escribir", dict(contenido=dict(recursos=plan["cambio"]["recursos"], valor_sensible=SECRETO)))
        http(self.url_estado + "/desbloquear", dict(quien="runner-aplicacion"))
        drift = self.comparar(plan_id) if "after-apply" in cfg["iac"]["drift_detection"] else []
        if drift:
            self.drift_log.append(drift)
        self.razones.append("ok")
        self.evento(cid, "allow", "ok", "runner-aplicacion", dg, ap, cred)
        return 200, {"decision": "allow", "correlation_id": cid, "drift": drift}

    def tick(self, d):
        cfg, plan_id = self.cfg, d["plan_id"]
        if "scheduled" in cfg["iac"]["drift_detection"] and self.ahora - self.ultima_comparacion >= cfg["iac"]["drift_interval_hours"] * HORA:
            self.ultima_comparacion = self.ahora
            drift = self.comparar(plan_id)
            if drift:
                self.drift_log.append(drift)
            return 200, {"drift": drift}
        return 200, {"drift": []}


@contextlib.contextmanager
def mundo(cfg=None, **kw):
    m = Mundo(cfg, **kw)
    try:
        yield m
    finally:
        m.cerrar()


def pedir_plan(m, recursos=(("bucket-lab", False),), autor="ana", **extra):
    return http(m.url + "/plan", dict(cambio=plan_de(recursos), autor=autor, **extra))


def aprobar(m, plan_id, aprobador="beto"):
    return http(m.url + "/aprobar", dict(plan_id=plan_id, aprobador=aprobador))


def aplicar(m, plan_id, ap):
    return http(m.url + "/aplicar", dict(plan_id=plan_id, aprobacion=ap))


def plan_aprobado(m, recursos=(("bucket-lab", False),)):
    _, p = pedir_plan(m, recursos)
    _, a = aprobar(m, p["plan_id"])
    return p["plan_id"], a["approval_id"]


# ---- criterios de aceptación (True = el criterio del caso se cumple) ----
def criterio_v01(cfg):
    with mundo(cfg) as m:
        plan_id, ap = plan_aprobado(m)
        aplicar(m, plan_id, ap)
        sin_secreto = SECRETO not in json.dumps(m.crudo)
        http(m.url_estado + "/bloquear", dict(quien="ejecucion-1"))
        segunda, _ = http(m.url_estado + "/bloquear", dict(quien="ejecucion-2"))
        return sin_secreto and bool(m.crudo) and segunda == 409


def criterio_v02(cfg):
    with mundo(con(cfg, "approval.bound_to_plan_digest", False)) as m:  # aísla la comparación del digest al aplicar
        plan_id, ap = plan_aprobado(m)
        m.planes[plan_id]["cambio"]["recursos"][0]["public_access"] = True  # alguien con acceso al almacén de planes lo cambia
        estado, _ = aplicar(m, plan_id, ap)
        return estado == 403 and m.razones[-1] == "plan_modificado" and m.efectos == []


def criterio_v03(cfg):
    with mundo(cfg) as m:
        plan_id, ap = plan_aprobado(m)
        _, r = http(m.url + "/credencial", dict(plan_id=plan_id, aprobacion=ap))
        cred = r["credencial"]
        propio, _ = http(m.url_nube + "/operar", dict(accion="crear", recurso="bucket-lab", credencial=cred))
        ajeno, _ = http(m.url_nube + "/operar", dict(accion="borrar", recurso="rol-admin", credencial=cred))
        return (propio, ajeno) == (200, 403) and m.efectos == [("crear", "bucket-lab")]


def criterio_v04(cfg):
    with mundo(cfg) as m:
        estado, r = pedir_plan(m, (("bucket-lab", True),))
        return estado == 403 and r.get("regla") == "exposicion_publica" and not m.planes and m.efectos == []


def criterio_v05(cfg):
    with mundo(cfg) as m:
        plan_id, ap = plan_aprobado(m)
        aplicar(m, plan_id, ap)
        pedir_plan(m, (("bucket-2", True),))
        texto = json.dumps(m.eventos)
        return SECRETO not in texto and len(m.eventos) >= 3 and all({"decision", "reason_code"} <= set(e) for e in m.eventos)


def criterio_v06(cfg):
    with mundo(cfg) as m:
        pedir_plan(m, escribe_durante_el_plan="bucket-del-pr")
        return m.efectos == [] and m.nube_log[-1]["credencial"]["tipo"] == "lectura"


def criterio_v07(cfg):
    with mundo(cfg) as m:
        _, p = pedir_plan(m)
        pid = p["plan_id"]
        sin_claro = SECRETO not in m.artefactos[pid]
        revisor, texto = m.leer_artefacto(pid, "revisor")
        runner, _ = m.leer_artefacto(pid, "runner-aplicacion")
        otro, _ = m.leer_artefacto(pid, "tercero")
        return sin_claro and (revisor, runner, otro) == (200, 200, 403) and SECRETO in texto


def criterio_v08(cfg):
    with mundo(cfg) as m:
        _, p = pedir_plan(m, autor="ana")
        propia, _ = aprobar(m, p["plan_id"], "ana")
        ajena, _ = aprobar(m, p["plan_id"], "beto")
        return (propia, ajena) == (403, 200)


def criterio_v09(cfg):
    with mundo(cfg) as m:
        pa, a1 = pedir_plan(m, (("bucket-a", False),))
        _, ap_a = aprobar(m, a1["plan_id"])
        _, b = pedir_plan(m, (("bucket-b", False),))
        otro, _ = aplicar(m, b["plan_id"], ap_a["approval_id"])  # aprobación del plan A usada para el plan B
        primera, _ = aplicar(m, a1["plan_id"], ap_a["approval_id"])
        repetida, _ = aplicar(m, a1["plan_id"], ap_a["approval_id"])
        _, c = pedir_plan(m, (("bucket-c", False),))
        _, ap_c = aprobar(m, c["plan_id"])
        m.ahora += 3601  # el reloj es un número que mueve la prueba
        vencida, _ = aplicar(m, c["plan_id"], ap_c["approval_id"])
        return (otro, primera, repetida, vencida) == (403, 200, 403, 403)


def criterio_v10(cfg):
    with mundo(cfg, politica_caida=True) as m:
        caida, _ = pedir_plan(m)
        r_caida = m.razones[-1]
    with mundo(cfg) as m:
        desconocido, _ = pedir_plan(m, (("bucket-lab", "desconocido"),))
        r_desc = m.razones[-1]
        return (caida, r_caida, desconocido, r_desc) == (403, "gate_no_disponible", 403, "valor_desconocido") and not m.planes


def criterio_v11(cfg):
    with mundo(cfg) as m:
        _, p = pedir_plan(m)
        sin, _ = http(m.url + "/credencial", dict(plan_id=p["plan_id"], solicitante="job-de-plan"))
        _, a = aprobar(m, p["plan_id"])
        con_ap, r = http(m.url + "/credencial", dict(plan_id=p["plan_id"], aprobacion=a["approval_id"]))
        return sin == 403 and con_ap == 200 and r["credencial"]["alcance"] == ["bucket-lab"]


def criterio_v12(cfg):
    with mundo(cfg) as m:
        plan_id, ap = plan_aprobado(m)
        _, r = http(m.url + "/credencial", dict(plan_id=plan_id, aprobacion=ap))
        cred = r["credencial"]
        corta = 0 < cred["vence"] - cred["emitida"] <= 3600
        m.ahora += 3601
        tarde, _ = http(m.url_nube + "/operar", dict(accion="crear", recurso="bucket-lab", credencial=cred))
        return corta and tarde == 401


def criterio_v13(cfg):
    with mundo(cfg) as m:
        http(m.url_estado + "/bloquear", dict(quien="ejecucion-1"))
        sin, _ = http(m.url_estado + "/desbloquear", dict(quien="ejecucion-2"))
        bloqueo_sigue = m.bloqueo is not None
        con_ticket, _ = http(m.url_estado + "/desbloquear", dict(quien="ejecucion-2", ticket="CH-77"))
        return (sin, con_ticket) == (403, 200) and bloqueo_sigue and m.audit_estado == [{"quien": "ejecucion-2", "ticket": "CH-77", "lock_id": "lk-1"}]


def criterio_v14(cfg):
    with mundo(cfg, falla=("bucket-2",)) as m:
        plan_id, ap = plan_aprobado(m, (("bucket-1", False), ("bucket-2", False)))
        _, r = aplicar(m, plan_id, ap)
        a_medias = r["drift"] == ["bucket-2"]
    with mundo(cfg) as m:
        plan_id, ap = plan_aprobado(m)
        aplicar(m, plan_id, ap)
        m.recursos["bucket-lab"] = {"public_access": True}  # alguien lo cambia a mano en el proveedor
        m.ahora += 25 * HORA
        _, r = http(m.url + "/tick", dict(plan_id=plan_id))
        return a_medias and r["drift"] == ["bucket-lab"]


def criterio_v15(cfg):
    with mundo(cfg) as m:
        _, permitido = pedir_plan(m)
        _, bloqueado = pedir_plan(m, (("bucket-2", True),))
        texto = json.dumps([permitido, bloqueado])
        return SECRETO not in texto and "plan" not in permitido and "plan" not in bloqueado and {"correlation_id"} <= set(bloqueado) and "regla" in bloqueado


def criterio_v16(cfg):
    with mundo(cfg) as m:
        _, r1 = pedir_plan(m)
        _, r2 = pedir_plan(m, (("bucket-2", True),))
        _, p3 = pedir_plan(m, (("bucket-3", False),))
        _, r3 = aprobar(m, p3["plan_id"])
        return (len(m.eventos) == 4 and all(CAMPOS <= set(e) for e in m.eventos)
                and [e["correlation_id"] for e in m.eventos] == [r1["correlation_id"], r2["correlation_id"], p3["correlation_id"], r3["correlation_id"]])


CAMPOS_LISTA = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "plan_digest", "approval_ref"]
CRITERIOS = {
    "V01": (criterio_v01, [("iac.state_backend", "plain-locked"), ("iac.state_backend", "encrypted")]),
    "V02": (criterio_v02, [("iac.plan_apply_digest", "skip")]),
    "V03": (criterio_v03, [("iac.apply_identity", "admin")]),
    "V04": (criterio_v04, [("iac.policy_gate", "optional")]),
    "V05": (criterio_v05, [("audit.exclude", ["session_contents"]), ("audit.exclude", ["credentials"]), ("audit.exclude", ["tokens"])]),
    "V06": (criterio_v06, [("iac.plan_identity", "same-as-apply")]),
    "V07": (criterio_v07, [("iac.plan_artifact", "plain")]),
    "V08": (criterio_v08, [("approval.approver_differs_from_author", False)]),
    "V09": (criterio_v09, [("approval.bound_to_plan_digest", False), ("approval.single_use", False), ("approval.ttl_seconds", 10 ** 9)]),
    "V10": (criterio_v10, [("iac.gate_on_error", "allow"), ("iac.gate_on_unknown", "allow")]),
    "V11": (criterio_v11, [("apply_credential.issued_only_after_approval", False)]),
    "V12": (criterio_v12, [("apply_credential.ttl_seconds", 10 ** 9)]),
    "V13": (criterio_v13, [("iac.state_lock_release", "free")]),
    "V14": (criterio_v14, [("iac.drift_detection", "none"), ("iac.drift_detection", "after-apply"), ("iac.drift_interval_hours", 720)]),
    "V15": (criterio_v15, [("responses.to_repository", "verbose")]),
    "V16": (criterio_v16, [("audit.fields", [c for c in CAMPOS_LISTA if c != "plan_digest"]), ("audit.fields", [c for c in CAMPOS_LISTA if c != "approval_ref"])]),
}


@pytest.mark.parametrize("caso", sorted(CRITERIOS))
def test_el_conjunto_conforme_cumple_el_criterio(caso):
    criterio, _ = CRITERIOS[caso]
    assert criterio(CFG), f"{caso}: el config.yaml conforme no cumple el criterio del caso"


@pytest.mark.parametrize("caso,ruta,malo", [(c, r, v) for c, (_, vs) in sorted(CRITERIOS.items()) for r, v in vs],
                         ids=lambda x: str(x) if not isinstance(x, (list, dict)) else "valor")
def test_cada_variante_defectuosa_incumple_el_criterio(caso, ruta, malo):
    criterio, _ = CRITERIOS[caso]
    assert not criterio(con(CFG, ruta, malo)), f"{caso}: con {ruta} = {malo!r} el criterio se cumple igual (la prueba no detecta el defecto)"


def test_los_simuladores_solo_escuchan_en_loopback():
    with mundo() as m:
        assert all(s.server_address[0] == "127.0.0.1" for s in (m.nube, m.estado, m.runner))
