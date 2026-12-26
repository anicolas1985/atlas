"""ESCRITO A MANO (no lo genera build_pruebas.py). Datasets, etiquetas, destinos, dueños y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un «motor de clasificación y punto de salida» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún catálogo,
canal, agente ni destino reales: los datasets, las etiquetas y los destinos son diccionarios y cadenas en memoria. El simulador es un
modelo del patrón, no de un producto ni de una norma:
  - etiquetar: solo el dueño del dataset, solo con un valor de la taxonomía y, si baja la etiqueta, con la aprobación de una segunda persona;
  - transferir: si el catálogo cae no se transfiere; un dataset sin etiqueta queda retenido; lo no público solo va a destinos aprobados; lo
    restringido no sale al exterior salvo una excepción vigente;
  - excepción: la aprueba el dueño del dataset, que no es quien la pide, con un vencimiento dentro del máximo;
  - política: un cambio lo aprueba una persona distinta de quien lo pide y deja un evento;
  - cada decisión y cada cambio de etiqueta dejan un evento con los campos de config.yaml, sin lo que se excluye; el rechazo vuelve al
    origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una organización real lo tenga.
Siguen manuales: quién es el dueño real, el revisor y el aprobador (V01, V06, V09, V12), la cola real de revisión (V02), los canales y su
cobertura (V03), la taxonomía real y cómo la entienden los sistemas conectados (V05), cómo se reconoce un destino real (V07), la
renovación real de las excepciones (V08), el catálogo real y su alta disponibilidad (V13) y el registro real y sus copias (V04, V10, V11).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_etiquetado_simulado.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "dataset_ref", "label", "destination_ref"]
TOPE_EXCEPCION_DIAS = 90
OWNERS = {"ds-1": "owner-a", "ds-2": "owner-b"}
REVISORES = {"steward-1"}
INTERNOS = {"corp-share"}
APROBADOS = {"partner-1"}
RANGO = {"public": 0, "internal": 1, "restricted": 2}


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
        self.c = cfg["classification"]
        self.eventos = []
        self.n = 0
        self.caida = False
        self.regla_activa = True
        self.excepciones = {}
        self.catalogo = {"ds-1": None, "ds-2": None}

    def _evento(self, sujeto, decision, motivo, b, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        ds = b.get("dataset")
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "dataset_ref": ds, "label": b.get("etiqueta") or self.catalogo.get(ds), "destination_ref": b.get("destino")}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and extra.get("credencial"):
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and extra.get("token"):
            ev["token"] = extra["token"]
        if "session_contents" not in excl and extra.get("sesion_contenido"):
            ev["sesion_contenido"] = extra["sesion_contenido"]
        self.eventos.append(ev)
        return cid

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    def _rechazo(self, http, b, motivo, detalle):
        cid = self._evento(b.get("actor"), "deny", motivo, b, self._extra(b))
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, b, motivo):
        cid = self._evento(b.get("actor"), "allow", motivo, b, self._extra(b))
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": motivo}

    # F05, F01: etiquetar
    def op_etiquetar(self, b):
        ds, nueva = b["dataset"], b["etiqueta"]
        if self.c["label_authority"] == "data-owner" and b["actor"] != OWNERS[ds]:
            return self._rechazo(403, b, "sin_autoridad", "quien etiqueta no es el dueño")
        if self.c["label_values"] == "approved-taxonomy" and nueva not in self.c["taxonomy"]:
            return self._rechazo(422, b, "etiqueta_fuera_de_taxonomia", "el valor no está en la taxonomía aprobada")
        actual = self.catalogo[ds]
        if actual is not None and RANGO.get(nueva, 0) < RANGO.get(actual, 0) and self.c["downgrade"] == "second-person-approved":
            if not b.get("aprobador") or b["aprobador"] == b["actor"] or b["aprobador"] not in REVISORES:
                return self._rechazo(403, b, "baja_sin_aprobacion", "una baja la aprueba una segunda persona")
        self.catalogo[ds] = nueva
        return self._admitido(b, "etiqueta_asignada")

    # F06, F02: decidir la transferencia
    def op_transferir(self, b):
        ds, destino, dia = b["dataset"], b["destino"], b.get("dia", 0)
        if self.caida and self.c["on_catalog_failure"] == "fail-closed":
            return self._rechazo(503, b, "catalogo_no_disponible", "el catálogo no responde")
        etiqueta = self.catalogo[ds]
        if etiqueta is None:
            if self.c["unknown_label"] == "review":
                return self._rechazo(409, b, "etiqueta_pendiente_de_revision", "el dataset no tiene etiqueta")
            etiqueta = "internal"
        if destino in INTERNOS:
            return self._admitido(b, "permitido_interno")
        if etiqueta != "public" and self.c["destinations"] == "approved-list" and destino not in APROBADOS:
            return self._rechazo(403, b, "destino_no_aprobado", "el destino no está en la lista aprobada")
        if etiqueta == "restricted" and self.regla_activa and self.c["external_transfer"] == "policy-based":
            venc = self.excepciones.get((ds, destino))
            if venc is None or dia > venc:
                return self._rechazo(403, b, "restringido_externo", "dataset restringido hacia un destino externo")
        return self._admitido(b, "permitido")

    # F07: excepción con dueño y vencimiento
    def op_excepcion(self, b):
        if self.c["exception_authority"] == "owner-distinct-from-requester":
            if b["aprobador"] == b["actor"]:
                return self._rechazo(403, b, "auto_aprobacion", "quien pide la excepción no la aprueba")
            if b["aprobador"] != OWNERS.get(b["dataset"]):
                return self._rechazo(403, b, "sin_autoridad", "el aprobador no es el dueño del dataset")
        dias = b.get("dias")
        if dias is None:
            return self._rechazo(422, b, "sin_vencimiento", "la excepción no tiene vencimiento")
        if dias > self.c["exception_max_days"]:
            return self._rechazo(422, b, "plazo_excesivo", "el plazo supera el máximo")
        self.excepciones[(b["dataset"], b["destino"])] = b.get("dia", 0) + dias
        return self._admitido(b, "excepcion_concedida")

    # F08: cambio de la política
    def op_politica(self, b):
        if self.c["policy_change"] == "approved-and-logged" and (not b.get("aprobador") or b["aprobador"] == b["actor"]):
            return self._rechazo(403, b, "cambio_sin_aprobacion", "el cambio no lo aprobó otra persona")
        self.regla_activa = b["cambio"] != "desactivar_regla"
        return self._admitido(b, "politica_cambiada")

    def op_caida(self, b):
        self.caida = b["caida"]
        return 200, {"caida": self.caida}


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


def etiquetar(s, etiqueta="restricted", dataset="ds-1", actor="owner-a", **kw):
    return s.llamar("etiquetar", actor=actor, dataset=dataset, etiqueta=etiqueta, **kw)


def transferir(s, destino="partner-1", dataset="ds-1", **kw):
    base = {"actor": "user-1", "dataset": dataset, "destino": destino, "dia": 0}
    base.update(kw)
    return s.llamar("transferir", **base)


def excepcion(s, aprobador="owner-a", dias=30, **kw):
    base = {"actor": "user-1", "aprobador": aprobador, "dataset": "ds-1", "destino": "partner-1", "dias": dias, "dia": 0}
    base.update(kw)
    return s.llamar("excepcion", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        ajeno = etiquetar(s, actor="user-1")
        dueno = etiquetar(s)[0]
        return (ajeno[0], ajeno[1]["reason_code"], dueno) == (403, "sin_autoridad", 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        sin = transferir(s)
        etiquetar(s, etiqueta="public", dataset="ds-2", actor="owner-b")
        publico = transferir(s, dataset="ds-2")[0]
        return (sin[0], sin[1]["reason_code"], publico) == (409, "etiqueta_pendiente_de_revision", 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        etiquetar(s)
        etiquetar(s, etiqueta="public", dataset="ds-2", actor="owner-b")
        bloqueado = transferir(s)
        publico = transferir(s, dataset="ds-2")[0]
        interno = transferir(s, destino="corp-share")[0]
        return (bloqueado[0], bloqueado[1]["reason_code"], publico, interno) == (403, "restringido_externo", 200, 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token": TOKEN, "sesion_contenido": SESION}
        etiquetar(s, etiqueta="internal", dataset="ds-2", actor="owner-b")
        transferir(s, dataset="ds-2", **extra)
        transferir(s, dataset="ds-2", destino="unknown-1", **extra)
        volcado = json.dumps(s.estado.eventos)
        return CRED not in volcado and TOKEN not in volcado and SESION not in volcado and \
            [e["decision"] for e in s.estado.eventos if e["reason_code"] != "etiqueta_asignada"] == ["allow", "deny"]
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        inventada = etiquetar(s, etiqueta="ultra-secreto")
        valida = etiquetar(s)[0]
        return (inventada[0], inventada[1]["reason_code"], valida) == (422, "etiqueta_fuera_de_taxonomia", 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        etiquetar(s)
        sin = etiquetar(s, etiqueta="public")
        propia = etiquetar(s, etiqueta="public", aprobador="owner-a")
        segunda = etiquetar(s, etiqueta="public", aprobador="steward-1")[0]
        etiquetar(s, etiqueta="internal", dataset="ds-2", actor="owner-b")
        subida = etiquetar(s, etiqueta="restricted", dataset="ds-2", actor="owner-b")[0]
        return (sin[0], sin[1]["reason_code"], propia[0], propia[1]["reason_code"], segunda, subida) == \
            (403, "baja_sin_aprobacion", 403, "baja_sin_aprobacion", 200, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        etiquetar(s, etiqueta="internal")
        aprobado = transferir(s)[0]
        ajeno = transferir(s, destino="unknown-1")
        return (aprobado, ajeno[0], ajeno[1]["reason_code"]) == (200, 403, "destino_no_aprobado")
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        etiquetar(s)
        sin = excepcion(s, dias=None)
        larga = excepcion(s, dias=120)
        ok = excepcion(s, dias=30)[0]
        a_los_10 = transferir(s, dia=10)[0]
        a_los_31 = transferir(s, dia=31)[0]
        return (sin[0], sin[1]["reason_code"], larga[0], larga[1]["reason_code"], ok, a_los_10, a_los_31) == \
            (422, "sin_vencimiento", 422, "plazo_excesivo", 200, 200, 403) and cfg["classification"]["exception_max_days"] <= TOPE_EXCEPCION_DIAS
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        etiquetar(s)
        ajeno = excepcion(s, aprobador="owner-b")
        propio = excepcion(s, aprobador="user-1")
        dueno = excepcion(s)[0]
        enviado = transferir(s)[0]
        return (ajeno[0], ajeno[1]["reason_code"], propio[0], propio[1]["reason_code"], dueno, enviado) == (403, "sin_autoridad", 403, "auto_aprobacion", 200, 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        etiquetar(s)
        r = transferir(s)
        ev = [e for e in s.estado.eventos if e["correlation_id"] == r[1]["correlation_id"]]
        return set(r[1]) == {"correlation_id", "decision", "reason_code"} and len(ev) == 1 and ev[0]["reason_code"] == "restringido_externo"
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        etiquetar(s)
        etiquetar(s, etiqueta="public", dataset="ds-2", actor="owner-b")
        transferir(s)
        transferir(s, dataset="ds-2")
        cambio = [e for e in s.estado.eventos if e["reason_code"] == "etiqueta_asignada"]
        transf = [e for e in s.estado.eventos if e["reason_code"] != "etiqueta_asignada"]
        return len(cambio) == 2 and all(set(CAMPOS[:7] + ["label"]) <= set(e) for e in cambio) and \
            len(transf) == 2 and all(set(CAMPOS) <= set(e) for e in transf) and [e["decision"] for e in transf] == ["deny", "allow"]
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        etiquetar(s)
        sin = s.llamar("politica", actor="adm-1", cambio="desactivar_regla")
        propia = s.llamar("politica", actor="adm-1", aprobador="adm-1", cambio="desactivar_regla")
        sigue = transferir(s)
        con_aprobacion = s.llamar("politica", actor="adm-1", aprobador="adm-2", cambio="desactivar_regla")[0]
        cambio = [e for e in s.estado.eventos if e["reason_code"] == "politica_cambiada"]
        return (sin[0], sin[1]["reason_code"], propia[0], propia[1]["reason_code"], sigue[0], con_aprobacion) == \
            (403, "cambio_sin_aprobacion", 403, "cambio_sin_aprobacion", 403, 200) and len(cambio) == 1 and cambio[0]["subject_ref"] == "adm-1"
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        etiquetar(s)
        etiquetar(s, etiqueta="public", dataset="ds-2", actor="owner-b")
        s.llamar("caida", caida=True)
        restringido = transferir(s)
        publico = transferir(s, dataset="ds-2")
        return (restringido[0], restringido[1]["reason_code"], publico[0], publico[1]["reason_code"]) == \
            (503, "catalogo_no_disponible", 503, "catalogo_no_disponible")
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "classification.label_authority", "anyone")]),
    "V02": (crit_v02, [con(CFG, "classification.unknown_label", "allow-as-internal")]),
    "V03": (crit_v03, [con(CFG, "classification.external_transfer", "allow-all")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "classification.label_values", "free-text")]),
    "V06": (crit_v06, [con(CFG, "classification.downgrade", "free")]),
    "V07": (crit_v07, [con(CFG, "classification.destinations", "any")]),
    "V08": (crit_v08, [con(CFG, "classification.exception_max_days", 3650)]),
    "V09": (crit_v09, [con(CFG, "classification.exception_authority", "self-service")]),
    "V10": (crit_v10, [con(CFG, "response.detail", "full")]),
    "V11": (crit_v11, [sin_campo("dataset_ref"), sin_campo("label"), sin_campo("destination_ref"), sin_campo("correlation_id")]),
    "V12": (crit_v12, [con(CFG, "classification.policy_change", "free")]),
    "V13": (crit_v13, [con(CFG, "classification.on_catalog_failure", "fail-open")]),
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
