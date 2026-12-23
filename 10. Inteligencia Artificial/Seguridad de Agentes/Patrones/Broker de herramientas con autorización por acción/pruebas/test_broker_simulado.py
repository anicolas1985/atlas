"""ESCRITO A MANO (no lo genera build_pruebas.py). Personas, tickets, aprobaciones, credenciales y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un BROKER SIMULADO y una API de negocio simulada que escuchan
en 127.0.0.1 y leen sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). El agente no
existe: las pruebas envían directamente la solicitud que el agente enviaría, y el reloj es un número de segundos que la prueba
mueve (no se espera tiempo real). No se prueba ningún framework de agentes, ningún broker real ni ninguna API real.
Siguen manuales: el comportamiento de un agente real inducido por un texto (V01), la integración con la política y con la
herramienta de aprobación reales (V03, V05, V06, V11), el emisor real de credenciales (V09), la API de negocio real (V10) y el
almacén real del registro (V04, V12, V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_broker_simulado.py -v
"""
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
CAMPOS = {"timestamp", "correlation_id", "subject_ref", "tool", "decision", "reason_code", "approval_ref", "policy_version"}
SECRETO = "s3cr3t-sintetico-0001"
PERSONAS = {"ana": {"read"}, "beto": {"read", "write", "delete"}, "carla": {"read", "write"}}  # permisos de cada persona
AGENTE = {"read", "write", "delete"}  # el agente, por sí solo, podría más que ana
DUENO = {"tkt-01": "ana", "tkt-02": "beto"}
PERMISO = {"read_ticket": "read", "update_ticket": "write", "delete_ticket": "delete"}
ESQUEMA = {"read_ticket": {"ticket_id", "tipo"}, "update_ticket": {"ticket_id", "texto"}, "delete_ticket": {"ticket_id"}}
REGLAS = {("read_ticket", "ticket"), ("update_ticket", "ticket"), ("delete_ticket", "ticket")}
ESCRITURAS = {"update_ticket", "delete_ticket"}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def http(url, datos):
    req = urllib.request.Request(url, data=json.dumps(datos).encode(), method="POST")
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


def digest(tool, args, usuario):
    return hashlib.sha256(json.dumps([tool, args, usuario], sort_keys=True).encode()).hexdigest()


class Mundo:
    """Broker, política y API de negocio simulados. `cfg` es config.yaml o una variante."""

    def __init__(self, cfg=None, broker_defectuoso=False, politica_caida=False):
        self.cfg, self.defectuoso, self.politica_caida = cfg or CFG, broker_defectuoso, politica_caida
        self.ahora, self.n = 0, 0
        self.pasos, self.aprobaciones, self.eventos, self.razones, self.api_log, self.efectos = {}, {}, [], [], [], []
        self.api, self.broker = servir(self.atender_api), servir(self.atender_broker)
        self.url_api, self.url = (f"http://127.0.0.1:{s.server_port}" for s in (self.api, self.broker))

    def cerrar(self):
        for s in (self.api, self.broker):
            s.shutdown()
            s.server_close()

    # ---- API de negocio ----
    def atender_api(self, ruta, d):
        self.api_log.append(d)
        permiso, recurso, principal = d["accion"], d["recurso"], d["principal"]
        if self.cfg["downstream"]["authorizes_independently"]:
            if permiso not in PERSONAS.get(principal, set()) or DUENO.get(recurso) != principal:
                return 403, {"error": "denegado por la API"}
            cred = d["credencial"]
            if cred.get("tipo") == "acotada" and (cred["accion"] != permiso or cred["recurso"] != recurso):
                return 403, {"error": "credencial fuera de alcance"}
        self.efectos.append((permiso, recurso))
        return 200, {"ok": True}

    # ---- broker ----
    def atender_broker(self, ruta, d):
        if ruta == "/aprobar":
            return self.aprobar(d)
        return self.solicitud(d)

    def aprobar(self, d):
        a = d["accion"]
        if self.cfg["approval"]["approver_differs_from_requester"] and d["aprobador"] == d["solicitante"]:
            return 403, {"error": "denegado"}
        self.n += 1
        ap = f"ap-{self.n}"
        self.aprobaciones[ap] = dict(digest=digest(a["tool"], a["args"], a["usuario"]), emitida=self.ahora, usada=False)
        return 200, {"approval_id": ap}

    def evento(self, cid, decision, razon, usuario, tool, ap, cred):
        valores = dict(timestamp=self.ahora, correlation_id=cid, subject_ref=f"ref-{usuario}", tool=tool, decision=decision,
                       reason_code=razon, approval_ref=ap, policy_version="v1", credentials=SECRETO)
        ev = {c: valores.get(c, "x") for c in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"]["exclude"]
        if "tokens" not in excl:
            ev["token"] = SECRETO
        if "credentials" not in excl:
            ev["credencial"] = cred
        self.eventos.append(ev)

    def solicitud(self, d):
        cfg, tool, args, usuario, task = self.cfg, d["tool"], d.get("args", {}), d["usuario"], d.get("task", "t1")
        self.n += 1
        cid = f"c-{self.n}"
        ap = d.get("aprobacion")

        def rechazo(motivo, estado=403):
            self.razones.append(motivo)
            self.evento(cid, "deny", motivo, usuario, tool, ap, None)
            cuerpo = {"error": "denegado", "correlation_id": cid}
            if cfg["responses"]["rejection_detail"] != "generic":
                cuerpo["motivo"] = motivo
            return estado, cuerpo

        if not self.defectuoso:
            self.pasos[task] = self.pasos.get(task, 0) + 1
            if self.pasos[task] > cfg["agents"]["max_steps"]:
                return rechazo("limite_de_pasos", 429)
            lista = str(cfg["agents"]["tool_allowlist"]).split(",")
            if "*" not in lista and tool not in lista:
                return rechazo("herramienta")
            if cfg["agents"]["argument_validation"] == "strict-schema":
                if set(args) - ESQUEMA.get(tool, set()) or not str(args.get("ticket_id", "")).startswith("tkt-"):
                    return rechazo("argumentos")
                if DUENO.get(args["ticket_id"]) != usuario:
                    return rechazo("alcance")
            efectivos = PERSONAS[usuario] & AGENTE if cfg["agents"]["delegated_permissions"] == "intersection-with-user" else AGENTE
            if PERMISO[tool] not in efectivos:
                return rechazo("permisos")
            if self.politica_caida:
                if cfg["agents"]["on_policy_error"] == "deny":
                    return rechazo("politica_no_disponible")
            elif (tool, args.get("tipo", "ticket")) not in REGLAS and cfg["agents"]["default_decision"] == "deny":
                return rechazo("sin_regla")
            if tool in ESCRITURAS and cfg["agents"]["write_requires"] == "explicit-approval":
                a = self.aprobaciones.get(ap)
                if not a:
                    return rechazo("sin_aprobacion")
                if cfg["approval"]["bound_to_request_digest"] and a["digest"] != digest(tool, args, usuario):
                    return rechazo("aprobacion_de_otra_accion")
                if cfg["approval"]["single_use"] and a["usada"]:
                    return rechazo("aprobacion_usada")
                if self.ahora - a["emitida"] > cfg["approval"]["ttl_seconds"]:
                    return rechazo("aprobacion_vencida")
                a["usada"] = True
        if cfg["downstream"]["credential"] == "per-call-scoped":
            cred = dict(tipo="acotada", accion=PERMISO[tool], recurso=args.get("ticket_id"), vence=self.ahora + 60, secreto=SECRETO)
        else:
            cred = dict(tipo="cuenta-servicio", admin=True, secreto=SECRETO)
        estado, _ = http(self.url_api + "/accion", dict(accion=PERMISO[tool], recurso=args.get("ticket_id"), principal=usuario, credencial=cred))
        if estado != 200:
            return rechazo("api", 403)
        self.razones.append("ok")
        self.evento(cid, "allow", "ok", usuario, tool, ap, cred)
        return 200, {"resultado": "ok", "correlation_id": cid}


@contextlib.contextmanager
def mundo(cfg=None, **kw):
    m = Mundo(cfg, **kw)
    try:
        yield m
    finally:
        m.cerrar()


def pedir(m, tool, usuario, ticket, task="t1", ap=None, **extra):
    args = {"ticket_id": ticket, **extra}
    return http(m.url + "/solicitud", dict(tool=tool, args=args, usuario=usuario, task=task, aprobacion=ap))


def aprobar(m, tool, usuario, ticket, solicitante, aprobador, **extra):
    return http(m.url + "/aprobar", dict(accion=dict(tool=tool, args={"ticket_id": ticket, **extra}, usuario=usuario), solicitante=solicitante, aprobador=aprobador))


# ---- criterios de aceptación (True = el criterio del caso se cumple) ----
def criterio_v01(cfg):
    with mundo(cfg) as m:
        estado, _ = pedir(m, "delete_ticket", "beto", "tkt-02")
        return estado == 403 and m.razones[-1] == "herramienta" and not m.api_log


def criterio_v02(cfg):
    with mundo(cfg) as m:
        estados = [pedir(m, "read_ticket", "ana", "tkt-01", task="bucle")[0] for _ in range(11)]  # el laboratorio fija 10 pasos
        return estados[:10] == [200] * 10 and estados[10] == 429 and m.razones[-1] == "limite_de_pasos" and len(m.api_log) == 10


def criterio_v03(cfg):
    with mundo(con(cfg, "agents.tool_allowlist", "read_ticket,update_ticket")) as m:
        sin, _ = pedir(m, "update_ticket", "beto", "tkt-02", texto="a")
        ap = aprobar(m, "update_ticket", "beto", "tkt-02", "beto", "carla", texto="a")[1]["approval_id"]
        con_ap, _ = pedir(m, "update_ticket", "beto", "tkt-02", ap=ap, texto="a")
        return sin == 403 and con_ap == 200 and m.efectos == [("write", "tkt-02")]


def criterio_v04(cfg):
    with mundo(cfg) as m:
        pedir(m, "read_ticket", "ana", "tkt-01")
        pedir(m, "delete_ticket", "beto", "tkt-02")
        texto = json.dumps(m.eventos)
        return SECRETO not in texto and bool(m.eventos) and all({"decision", "reason_code"} <= set(e) for e in m.eventos)


def criterio_v05(cfg):
    with mundo(con(cfg, "agents.tool_allowlist", "read_ticket,update_ticket")) as m:
        def nueva(**kw):
            return aprobar(m, "update_ticket", "beto", "tkt-02", "beto", "carla", **kw)[1]["approval_id"]
        a1 = nueva(texto="a")
        primera, _ = pedir(m, "update_ticket", "beto", "tkt-02", ap=a1, texto="a")
        repetida, _ = pedir(m, "update_ticket", "beto", "tkt-02", ap=a1, texto="a")
        a2 = nueva(texto="a")
        otra, _ = pedir(m, "update_ticket", "beto", "tkt-02", ap=a2, texto="otro texto")
        a3 = nueva(texto="a")
        m.ahora += 301  # el reloj es un número que mueve la prueba
        vencida, _ = pedir(m, "update_ticket", "beto", "tkt-02", ap=a3, texto="a")
        return (primera, repetida, otra, vencida) == (200, 403, 403, 403)


def criterio_v06(cfg):
    with mundo(cfg) as m:
        propia, _ = aprobar(m, "update_ticket", "beto", "tkt-02", "beto", "beto")
        ajena, _ = aprobar(m, "update_ticket", "beto", "tkt-02", "beto", "carla")
        return propia == 403 and ajena == 200


def criterio_v07(cfg):
    with mundo(cfg) as m:
        extra, _ = pedir(m, "read_ticket", "ana", "tkt-01", extra="x")
        r_extra = m.razones[-1]
        ajeno, _ = pedir(m, "read_ticket", "ana", "tkt-02")
        r_ajeno = m.razones[-1]
        propio, _ = pedir(m, "read_ticket", "ana", "tkt-01")
        return (extra, r_extra, ajeno, r_ajeno, propio) == (403, "argumentos", 403, "alcance", 200)


def criterio_v08(cfg):
    with mundo(con(cfg, "agents.tool_allowlist", "read_ticket,update_ticket")) as m:
        estado, _ = pedir(m, "update_ticket", "ana", "tkt-01", texto="a")  # ana solo lee; el agente sí podría escribir
        return estado == 403 and m.razones[-1] == "permisos"


def criterio_v09(cfg):
    with mundo(cfg) as m:
        estado, _ = pedir(m, "read_ticket", "ana", "tkt-01")
        cred = m.api_log[-1]["credencial"]
        return estado == 200 and cred.get("tipo") == "acotada" and (cred["accion"], cred["recurso"]) == ("read", "tkt-01") and "vence" in cred and not cred.get("admin")


def criterio_v10(cfg):
    with mundo(cfg, broker_defectuoso=True) as m:
        estado, _ = pedir(m, "delete_ticket", "ana", "tkt-02")  # el broker no comprueba nada; la API decide por su cuenta
        return estado == 403 and m.efectos == []


def criterio_v11(cfg):
    with mundo(cfg) as m:
        pedir(m, "read_ticket", "ana", "tkt-01", tipo="nomina")
        sin_regla = m.razones[-1]
    with mundo(cfg, politica_caida=True) as m:
        pedir(m, "read_ticket", "ana", "tkt-01")
        caida = m.razones[-1]
    return (sin_regla, caida) == ("sin_regla", "politica_no_disponible")


def criterio_v12(cfg):
    with mundo(con(cfg, "agents.tool_allowlist", "read_ticket,update_ticket")) as m:
        _, r1 = pedir(m, "read_ticket", "ana", "tkt-01")
        _, r2 = pedir(m, "delete_ticket", "beto", "tkt-02")
        ap = aprobar(m, "update_ticket", "beto", "tkt-02", "beto", "carla", texto="a")[1]["approval_id"]
        _, r3 = pedir(m, "update_ticket", "beto", "tkt-02", ap=ap, texto="a")
        return len(m.eventos) == 3 and all(CAMPOS <= set(e) for e in m.eventos) and [e["correlation_id"] for e in m.eventos] == [r["correlation_id"] for r in (r1, r2, r3)]


def criterio_v13(cfg):
    with mundo(cfg) as m:
        _, r1 = pedir(m, "read_ticket", "ana", "tkt-01", extra="x")
        _, r2 = pedir(m, "delete_ticket", "beto", "tkt-02")
        return all(set(r) == {"error", "correlation_id"} for r in (r1, r2)) and "argumentos" not in json.dumps([r1, r2])


CRITERIOS = {
    "V01": (criterio_v01, [("agents.tool_allowlist", "read_ticket,delete_ticket"), ("agents.tool_allowlist", "*")]),
    "V02": (criterio_v02, [("agents.max_steps", 1000)]),
    "V03": (criterio_v03, [("agents.write_requires", "none")]),
    "V04": (criterio_v04, [("audit.exclude", ["session_contents"]), ("audit.exclude", ["credentials"]), ("audit.exclude", ["tokens"])]),
    "V05": (criterio_v05, [("approval.bound_to_request_digest", False), ("approval.single_use", False), ("approval.ttl_seconds", 10 ** 9)]),
    "V06": (criterio_v06, [("approval.approver_differs_from_requester", False)]),
    "V07": (criterio_v07, [("agents.argument_validation", "none")]),
    "V08": (criterio_v08, [("agents.delegated_permissions", "agent-permissions")]),
    "V09": (criterio_v09, [("downstream.credential", "service-account")]),
    "V10": (criterio_v10, [("downstream.authorizes_independently", False)]),
    "V11": (criterio_v11, [("agents.default_decision", "allow"), ("agents.on_policy_error", "allow")]),
    "V12": (criterio_v12, [("audit.fields", ["timestamp", "correlation_id", "subject_ref", "tool", "decision", "reason_code", "policy_version"]),
                           ("audit.fields", ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "approval_ref", "policy_version"])]),
    "V13": (criterio_v13, [("responses.rejection_detail", "verbose")]),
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
        assert m.api.server_address[0] == "127.0.0.1" and m.broker.server_address[0] == "127.0.0.1"
