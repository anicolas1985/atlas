"""ESCRITO A MANO (no lo genera build_pruebas.py). Titulares, sistemas, respaldos, bloqueos y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un «orquestador de retención» simulado que escucha en 127.0.0.1 y
lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún sistema, respaldo,
registro de bloqueos legales ni persona reales: los titulares (con correos inventados en el dominio reservado example.test), los
sistemas y los respaldos son diccionarios en memoria. El simulador es un modelo del patrón, no de un producto ni de una norma:
  - registrar: un conjunto de datos exige propósito y un plazo dentro del máximo aprobado para ese propósito; los vencidos se programan;
  - solicitar: con dudas razonables sobre la identidad y sin verificación, la solicitud no se acepta;
  - eliminar: respeta el bloqueo legal y, si la consulta del bloqueo no responde, no elimina; acota la tarea al titular; la solicitud
    queda pendiente hasta que cada sistema confirma;
  - plazo y prórroga: alerta si vence el plazo de respuesta; una prórroga solo vale si se informa dentro del primer plazo;
  - respaldos: expiran en un plazo documentado y al restaurar se reaplican las eliminaciones posteriores;
  - cada decisión deja un evento con los campos de config.yaml, con una referencia seudónima del titular y sin lo que se excluye; el
    rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una organización real lo tenga.
Siguen manuales: el registro real de bloqueos y quién los fija (V01, V07), quién aprueba cada plazo (V02), la verificación real de que el
dato no se puede leer (V03), el método real de verificación de identidad (V05), la comunicación con el titular y el cómputo legal del
plazo (V06), las relaciones entre tablas y los datos derivados (V08), los respaldos reales y sus claves (V09, V10), y el registro real y
la tabla de correspondencia de las referencias seudónimas (V04, V11, V12, V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_eliminacion_simulada.py -v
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
ALICE = "alice@example.test"
BOB = "bob@example.test"
NOMBRE_ALICE = "Alice Sintetica"
DATO_ALICE = "dato-sintetico-de-alice"
DATO_BOB = "dato-sintetico-de-bob"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref"]
TOPE_RESPALDO_DIAS = 90


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def seudonimo(titular):
    return "sub-" + hashlib.sha256(titular.encode()).hexdigest()[:10]


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.p = cfg["privacy"]
        self.eventos = []
        self.n = 0
        self.datasets = {}
        self.lookup_ok = True
        self.holds = {"ds-hold"}
        self.solicitudes = {}
        self.respaldos = []
        self.log_eliminaciones = []
        self.datos = {
            "ds-support": {"crm": {ALICE: DATO_ALICE, BOB: DATO_BOB}, "billing": {ALICE: DATO_ALICE}},
            "ds-hold": {"crm": {ALICE: DATO_ALICE}},
        }

    def _evento(self, sujeto, decision, motivo, operacion, objeto, extra=None, dato=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        if self.p["evidence_content"] != "pseudonymous-reference" and dato is not None:
            ev["dato_eliminado"] = dato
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

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    def _sujeto(self, b):
        t = b.get("titular")
        if t is None:
            return b.get("actor")
        return seudonimo(t) if self.p["evidence_content"] == "pseudonymous-reference" else t

    def _rechazo(self, http, b, motivo, detalle, operacion, objeto=None):
        cid = self._evento(self._sujeto(b), "deny", motivo, operacion, objeto or b.get("dataset"), self._extra(b))
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, b, motivo, operacion, resp=None, dato=None):
        cid = self._evento(self._sujeto(b), "allow", motivo, operacion, b.get("dataset"), self._extra(b), dato)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    # F05: propósito y plazo
    def op_registrar(self, b):
        maximos = self.p["purpose_max_days"]
        if self.p["retention"] == "approved-by-purpose":
            if not b.get("proposito"):
                return self._rechazo(422, b, "sin_proposito", "el conjunto no tiene propósito", "register")
            if b["plazo"] > maximos.get(b["proposito"], 0):
                return self._rechazo(422, b, "plazo_excede_proposito", "el plazo supera el aprobado para el propósito", "register")
        self.datasets[b["dataset"]] = {"proposito": b.get("proposito"), "creado": b["dia"], "plazo": b["plazo"]}
        return self._admitido(b, "registrado", "register")

    def op_vencidos(self, b):
        return 200, {"vencidos": sorted(d for d, x in self.datasets.items() if b["dia"] >= x["creado"] + x["plazo"])}

    # F08: solicitud del titular
    def op_solicitar(self, b):
        if self.p["requester_identity"] == "verify-if-doubt" and b.get("dudas") and not b.get("identidad_verificada"):
            return self._rechazo(403, b, "identidad_no_verificada", "hay dudas sobre la identidad y no se verificó", "request")
        sid = f"S-{len(self.solicitudes) + 1}"
        self.solicitudes[sid] = {"titular": b["titular"], "dataset": b["dataset"], "dia": b.get("dia", 0), "estado": "recibida", "pendientes": set(), "hasta": None}
        return self._admitido(b, "recibida", "request", {"solicitud": sid})

    # F01, F06, F02: eliminar
    def op_eliminar(self, b):
        s = self.solicitudes[b["solicitud"]]
        b = dict(b, titular=s["titular"], dataset=s["dataset"])
        if not self.lookup_ok and self.p["legal_hold_unknown"] == "do-not-delete":
            return self._rechazo(409, b, "bloqueo_desconocido", "la consulta del bloqueo no respondió", "delete")
        if self.lookup_ok and s["dataset"] in self.holds and self.p["legal_hold"] == "honor":
            return self._rechazo(409, b, "bloqueo_legal", "el conjunto está bajo bloqueo legal", "delete")
        sistemas = self.datos[s["dataset"]]
        for nombre, registros in sistemas.items():
            if self.p["deletion_scope"] == "subject-only":
                registros.pop(s["titular"], None)
            else:
                registros.clear()
        self.log_eliminaciones.append((s["dia"], s["dataset"], s["titular"]))
        if self.p["deletion_confirmation"] == "required":
            s["estado"], s["pendientes"] = "pendiente", set(sistemas)
        else:
            s["estado"] = "completada"
        return self._admitido(b, "eliminada", "delete", {"estado": s["estado"]}, DATO_ALICE)

    def op_confirmar(self, b):
        s = self.solicitudes[b["solicitud"]]
        s["pendientes"].discard(b["sistema"])
        if s["estado"] == "pendiente" and not s["pendientes"]:
            s["estado"] = "completada"
        return 200, {"estado": s["estado"]}

    def op_estado(self, b):
        return 200, {"estado": self.solicitudes[b["solicitud"]]["estado"]}

    # plazo de respuesta y prórroga
    def op_plazo(self, b):
        s = self.solicitudes[b["solicitud"]]
        limite = s["hasta"] if s["hasta"] is not None else self.p["response_days"]
        return 200, {"alerta": (b["dia"] - s["dia"] > limite) and s["estado"] != "completada"}

    def op_prorrogar(self, b):
        s = self.solicitudes[b["solicitud"]]
        if b["dia"] - s["dia"] > self.p["response_days"]:
            return self._rechazo(422, dict(b, titular=s["titular"], dataset=s["dataset"]), "prorroga_tardia", "la prórroga no se informó dentro del primer plazo", "extend")
        s["hasta"] = self.p["response_days"] + self.p["extension_days_max"]
        return self._admitido(dict(b, titular=s["titular"], dataset=s["dataset"]), "prorrogada", "extend")

    # F07: respaldos
    def op_respaldar(self, b):
        self.respaldos.append({"dia": b["dia"], "datos": copy.deepcopy(self.datos)})
        return 200, {"respaldos": [r["dia"] for r in self.respaldos]}

    def op_purgar(self, b):
        self.respaldos = [r for r in self.respaldos if b["dia"] - r["dia"] <= self.p["backup_expiry_days"]]
        return 200, {"respaldos": [r["dia"] for r in self.respaldos]}

    def op_restaurar(self, b):
        r = next(x for x in self.respaldos if x["dia"] == b["dia_respaldo"])
        self.datos = copy.deepcopy(r["datos"])
        if self.p["restore_replay"] == "required":
            for dia, dataset, titular in self.log_eliminaciones:
                if dia >= r["dia"]:
                    for registros in self.datos[dataset].values():
                        registros.pop(titular, None)
        return 200, {"restaurado": True}

    def op_bloqueos(self, b):
        self.lookup_ok = b["disponible"]
        return 200, {"disponible": self.lookup_ok}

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


def solicitar(s, dataset="ds-support", titular=ALICE, dia=0, **kw):
    base = {"actor": "resp-1", "titular": titular, "dataset": dataset, "dia": dia, "dudas": False}
    base.update(kw)
    return s.llamar("solicitar", **base)


def eliminar(s, sid, **kw):
    return s.llamar("eliminar", actor="resp-1", solicitud=sid, **kw)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        con_bloqueo = eliminar(s, solicitar(s, "ds-hold")[1]["solicitud"])
        sin_bloqueo = eliminar(s, solicitar(s)[1]["solicitud"])[0]
        return (con_bloqueo[0], con_bloqueo[1]["reason_code"], sin_bloqueo) == (409, "bloqueo_legal", 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        ok = s.llamar("registrar", actor="resp-1", dataset="ds-a", proposito="support", plazo=365, dia=0)[0]
        sin = s.llamar("registrar", actor="resp-1", dataset="ds-b", proposito=None, plazo=30, dia=0)
        largo = s.llamar("registrar", actor="resp-1", dataset="ds-c", proposito="marketing", plazo=365, dia=0)
        antes = s.llamar("vencidos", dia=100)[1]["vencidos"]
        despues = s.llamar("vencidos", dia=400)[1]["vencidos"]
        return (ok, sin[0], sin[1]["reason_code"], largo[0], largo[1]["reason_code"], antes, despues) == \
            (200, 422, "sin_proposito", 422, "plazo_excede_proposito", [], ["ds-a"])
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        sid = solicitar(s)[1]["solicitud"]
        eliminar(s, sid)
        inicial = s.llamar("estado", solicitud=sid)[1]["estado"]
        s.llamar("confirmar", solicitud=sid, sistema="crm")
        parcial = s.llamar("estado", solicitud=sid)[1]["estado"]
        fin = s.llamar("confirmar", solicitud=sid, sistema="billing")[1]["estado"]
        return (inicial, parcial, fin) == ("pendiente", "pendiente", "completada")
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token": TOKEN, "sesion_contenido": SESION}
        solicitar(s, dudas=True, **extra)
        eliminar(s, solicitar(s, "ds-hold")[1]["solicitud"], **extra)
        volcado = json.dumps(s.estado.eventos)
        return CRED not in volcado and TOKEN not in volcado and SESION not in volcado and all(e["decision"] in ("deny", "allow") for e in s.estado.eventos) \
            and any(e["decision"] == "deny" for e in s.estado.eventos)
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        sin = solicitar(s, dudas=True)
        con_ = solicitar(s, dudas=True, identidad_verificada=True)[0]
        return (sin[0], sin[1]["reason_code"], con_) == (403, "identidad_no_verificada", 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        s1 = solicitar(s)[1]["solicitud"]
        a29 = s.llamar("plazo", solicitud=s1, dia=29)[1]["alerta"]
        a31 = s.llamar("plazo", solicitud=s1, dia=31)[1]["alerta"]
        s2 = solicitar(s)[1]["solicitud"]
        pro = s.llamar("prorrogar", actor="resp-1", solicitud=s2, dia=20)[0]
        p31 = s.llamar("plazo", solicitud=s2, dia=31)[1]["alerta"]
        p91 = s.llamar("plazo", solicitud=s2, dia=91)[1]["alerta"]
        s3 = solicitar(s)[1]["solicitud"]
        tarde = s.llamar("prorrogar", actor="resp-1", solicitud=s3, dia=31)
        return (a29, a31, pro, p31, p91, tarde[0], tarde[1]["reason_code"]) == (False, True, 200, False, True, 422, "prorroga_tardia")
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        sid = solicitar(s)[1]["solicitud"]
        s.llamar("bloqueos", disponible=False)
        caida = eliminar(s, sid)
        s.llamar("bloqueos", disponible=True)
        ok = eliminar(s, sid)[0]
        return (caida[0], caida[1]["reason_code"], ok) == (409, "bloqueo_desconocido", 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        eliminar(s, solicitar(s)[1]["solicitud"])
        crm = s.estado.datos["ds-support"]["crm"]
        return ALICE not in crm and crm.get(BOB) == DATO_BOB
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        s.llamar("respaldar", dia=0)
        a80 = s.llamar("purgar", dia=80)[1]["respaldos"]
        a91 = s.llamar("purgar", dia=91)[1]["respaldos"]
        return (a80, a91) == ([0], []) and cfg["privacy"]["backup_expiry_days"] <= TOPE_RESPALDO_DIAS
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        s.llamar("respaldar", dia=0)
        eliminar(s, solicitar(s, dia=5)[1]["solicitud"])
        s.llamar("restaurar", dia_respaldo=0)
        return ALICE not in s.estado.datos["ds-support"]["crm"] and ALICE not in s.estado.datos["ds-support"]["billing"]
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        r = solicitar(s, dudas=True)
        ev = [e for e in s.estado.eventos if e["correlation_id"] == r[1]["correlation_id"]]
        return set(r[1]) == {"correlation_id", "decision", "reason_code"} and len(ev) == 1 and ev[0]["reason_code"] == "identidad_no_verificada"
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        solicitar(s, dudas=True)
        solicitar(s)
        return len(s.estado.eventos) == 2 and all(set(CAMPOS) <= set(e) for e in s.estado.eventos) and \
            [e["decision"] for e in s.estado.eventos] == ["deny", "allow"]
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        eliminar(s, solicitar(s)[1]["solicitud"])
        volcado = json.dumps(s.estado.eventos)
        return ALICE not in volcado and NOMBRE_ALICE not in volcado and DATO_ALICE not in volcado and \
            any(e["subject_ref"] == seudonimo(ALICE) for e in s.estado.eventos)
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "privacy.legal_hold", "ignore")]),
    "V02": (crit_v02, [con(CFG, "privacy.retention", "any")]),
    "V03": (crit_v03, [con(CFG, "privacy.deletion_confirmation", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "privacy.requester_identity", "none")]),
    "V06": (crit_v06, [con(CFG, "privacy.response_days", 365), con(CFG, "privacy.extension_days_max", 3650)]),
    "V07": (crit_v07, [con(CFG, "privacy.legal_hold_unknown", "delete")]),
    "V08": (crit_v08, [con(CFG, "privacy.deletion_scope", "dataset")]),
    "V09": (crit_v09, [con(CFG, "privacy.backup_expiry_days", 3650)]),
    "V10": (crit_v10, [con(CFG, "privacy.restore_replay", "none")]),
    "V11": (crit_v11, [con(CFG, "response.detail", "full")]),
    "V12": (crit_v12, [sin_campo("operation"), sin_campo("object_ref"), sin_campo("correlation_id")]),
    "V13": (crit_v13, [con(CFG, "privacy.evidence_content", "full")]),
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
