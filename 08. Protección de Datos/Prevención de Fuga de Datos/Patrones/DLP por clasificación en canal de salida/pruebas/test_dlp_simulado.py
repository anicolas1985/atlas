"""ESCRITO A MANO (no lo genera build_pruebas.py). Objetos, etiquetas, destinos, dueños y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un «punto de control DLP» simulado que escucha en 127.0.0.1 y lee sus
valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún canal, detector, agente ni
destino reales: los objetos, las etiquetas y los destinos son diccionarios y cadenas en memoria, y el «contenido restringido» es un
marcador inventado (SYN-REST-). El simulador es un modelo del patrón, no de un producto ni de una norma:
  - enviar: un dato sin etiqueta se trata según dlp.unlabeled; el hallazgo de contenido prevalece sobre la etiqueta; lo cifrado hacia el
    exterior se bloquea; solo un destino aprobado recibe lo que no es público; lo restringido hacia el exterior se deniega salvo una
    excepción válida; si el control cae, lo restringido y lo sin etiqueta no salen (fallo cerrado);
  - excepción: la aprueba el dueño del objeto, que no es quien la pide, con un vencimiento dentro del máximo;
  - regla: un cambio lo aprueba una persona distinta de quien lo pide y deja un evento;
  - cada decisión deja un evento con los campos de config.yaml, con la huella del objeto y sin el contenido, y sin lo que se excluye; el
    rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una organización real lo tenga.
Siguen manuales: los canales y la cobertura real (V01), quién es el dueño real de cada dato (V02), cómo se etiqueta y se conserva la
etiqueta (V05), la inspección real de formatos y los detectores con sus falsos positivos (V06, V07), cómo se reconoce un destino real
(V08), la renovación real de las excepciones (V09), el flujo real de cambios (V12), el comportamiento real del dispositivo ante fallos
(V13) y el registro real y sus copias (V03, V04, V10, V11).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_dlp_simulado.py -v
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
MARCADOR = "SYN-REST-0001"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "rule_ref", "object_hash", "destination_ref"]
TOPE_EXCEPCION_DIAS = 90
OWNERS = {"obj-1": "owner-a", "obj-2": "owner-b"}
INTERNOS = {"corp-share"}
APROBADOS = {"partner-1"}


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
        self.d = cfg["dlp"]
        self.eventos = []
        self.n = 0
        self.caida = False
        self.regla_activa = True
        self.excepciones = {}

    def _evento(self, sujeto, decision, motivo, regla, b, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        contenido = b.get("contenido", "")
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "rule_ref": regla, "object_hash": hashlib.sha256(contenido.encode()).hexdigest()[:16] if contenido else None,
                  "destination_ref": b.get("destino")}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        if self.d["content_retention"] != "minimized" and contenido:
            ev["contenido"] = contenido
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

    def _rechazo(self, http, b, motivo, detalle, regla):
        cid = self._evento(b.get("actor"), "deny", motivo, regla, b, self._extra(b))
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, b, motivo, regla, resp=None):
        cid = self._evento(b.get("actor"), "allow", motivo, regla, b, self._extra(b))
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    # F05, F06, F01, F02: decidir el envío
    def op_enviar(self, b):
        destino, etiqueta, dia = b["destino"], b.get("etiqueta"), b.get("dia", 0)
        if self.caida and self.d["on_control_failure"] == "fail-closed" and etiqueta in (None, "restricted"):
            return self._rechazo(503, b, "control_no_disponible", "el punto de control no responde", "R-fail-closed")
        if self.caida:
            return self._admitido(b, "permitido_sin_control", "R-fail")
        if destino in INTERNOS:
            return self._admitido(b, "permitido_interno", "R-internal")
        if b.get("cifrado") and self.d["uninspectable"] == "block":
            return self._rechazo(422, b, "contenido_no_inspeccionable", "el contenido cifrado no se puede inspeccionar", "R-uninspectable")
        efectiva = etiqueta
        if efectiva is None:
            efectiva = "restricted" if self.d["unlabeled"] == "treat-as-restricted" else "public"
        if self.d["content_finding"] == "overrides-label" and MARCADOR in b.get("contenido", ""):
            efectiva = "restricted"
        aprobado = destino in APROBADOS or self.d["destinations"] == "any"
        if not aprobado and efectiva != "public":
            return self._rechazo(403, b, "destino_no_aprobado", "el destino no está en la lista aprobada", "R-destination")
        if efectiva == "restricted" and self.regla_activa and self.d["restricted_external"] == "deny":
            venc = self.excepciones.get((b["object_ref"], destino))
            if venc is None or dia > venc:
                return self._rechazo(403, b, "restringido_externo", "dato restringido hacia un destino externo", "R-restricted-external")
        return self._admitido(b, "permitido", "R-allow")

    # F07: excepción con dueño y vencimiento
    def op_excepcion(self, b):
        if self.d["exceptions"] == "owner-authorized":
            if b["aprobador"] == b["actor"]:
                return self._rechazo(403, b, "auto_aprobacion", "quien pide la excepción no la aprueba", "R-exception")
            if b["aprobador"] != OWNERS.get(b["object_ref"]):
                return self._rechazo(403, b, "sin_autoridad", "el aprobador no es el dueño del dato", "R-exception")
        dias = b.get("dias")
        if dias is None:
            return self._rechazo(422, b, "sin_vencimiento", "la excepción no tiene vencimiento", "R-exception")
        if dias > self.d["exception_max_days"]:
            return self._rechazo(422, b, "plazo_excesivo", "el plazo supera el máximo", "R-exception")
        self.excepciones[(b["object_ref"], b["destino"])] = b.get("dia", 0) + dias
        return self._admitido(b, "excepcion_concedida", "R-exception")

    # F08: cambio de reglas
    def op_regla(self, b):
        if self.d["rule_change"] == "approved-and-logged" and (not b.get("aprobador") or b["aprobador"] == b["actor"]):
            return self._rechazo(403, b, "cambio_sin_aprobacion", "el cambio no lo aprobó otra persona", "R-change")
        self.regla_activa = b["cambio"] != "desactivar"
        return self._admitido(b, "cambio_aplicado", "R-change")

    def op_caida(self, b):
        self.caida = b["caida"]
        return 200, {"caida": self.caida}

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


def enviar(s, etiqueta="restricted", destino="partner-1", contenido="texto-sintetico", obj="obj-1", **kw):
    base = {"actor": "user-1", "object_ref": obj, "etiqueta": etiqueta, "destino": destino, "contenido": contenido, "cifrado": False, "dia": 0}
    base.update(kw)
    return s.llamar("enviar", **base)


def excepcion(s, aprobador="owner-a", dias=30, **kw):
    base = {"actor": "user-1", "aprobador": aprobador, "object_ref": "obj-1", "destino": "partner-1", "dias": dias, "dia": 0}
    base.update(kw)
    return s.llamar("excepcion", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        bloqueado = enviar(s)
        publico = enviar(s, etiqueta="public")[0]
        interno = enviar(s, destino="corp-share")[0]
        return (bloqueado[0], bloqueado[1]["reason_code"], publico, interno) == (403, "restringido_externo", 200, 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        ajeno = excepcion(s, aprobador="owner-b")
        propio = excepcion(s, aprobador="user-1")
        dueno = excepcion(s)[0]
        enviado = enviar(s)[0]
        return (ajeno[0], ajeno[1]["reason_code"], propio[0], propio[1]["reason_code"], dueno, enviado) == (403, "sin_autoridad", 403, "auto_aprobacion", 200, 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        enviar(s, contenido=f"{MARCADOR} contenido sintetico confidencial")
        volcado = json.dumps(s.estado.eventos)
        return "contenido" not in s.estado.eventos[0] and MARCADOR not in volcado and "object_hash" in s.estado.eventos[0]
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token": TOKEN, "sesion_contenido": SESION}
        enviar(s, **extra)
        enviar(s, destino="unknown-1", etiqueta="internal", **extra)
        volcado = json.dumps(s.estado.eventos)
        return CRED not in volcado and TOKEN not in volcado and SESION not in volcado and all(e["decision"] == "deny" for e in s.estado.eventos)
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        sin = enviar(s, etiqueta=None)
        publico = enviar(s, etiqueta="public")[0]
        return (sin[0], sin[1]["reason_code"], publico) == (403, "restringido_externo", 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        cifrado = enviar(s, etiqueta="public", cifrado=True)
        claro = enviar(s, etiqueta="public")[0]
        return (cifrado[0], cifrado[1]["reason_code"], claro) == (422, "contenido_no_inspeccionable", 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        bajo = enviar(s, etiqueta="public", contenido=f"nota {MARCADOR}")
        limpio = enviar(s, etiqueta="public", contenido="nota sin marcador")[0]
        return (bajo[0], bajo[1]["reason_code"], limpio) == (403, "restringido_externo", 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        aprobado = enviar(s, etiqueta="internal")[0]
        ajeno = enviar(s, etiqueta="internal", destino="unknown-1")
        return (aprobado, ajeno[0], ajeno[1]["reason_code"]) == (200, 403, "destino_no_aprobado")
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        sin = excepcion(s, dias=None)
        larga = excepcion(s, dias=120)
        ok = excepcion(s, dias=30)[0]
        a_los_10 = enviar(s, dia=10)[0]
        a_los_31 = enviar(s, dia=31)[0]
        return (sin[0], sin[1]["reason_code"], larga[0], larga[1]["reason_code"], ok, a_los_10, a_los_31) == \
            (422, "sin_vencimiento", 422, "plazo_excesivo", 200, 200, 403) and cfg["dlp"]["exception_max_days"] <= TOPE_EXCEPCION_DIAS
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        r = enviar(s)
        ev = [e for e in s.estado.eventos if e["correlation_id"] == r[1]["correlation_id"]]
        return set(r[1]) == {"correlation_id", "decision", "reason_code"} and len(ev) == 1 and ev[0]["reason_code"] == "restringido_externo"
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        enviar(s)
        enviar(s, etiqueta="public")
        return len(s.estado.eventos) == 2 and all(set(CAMPOS) <= set(e) for e in s.estado.eventos) and \
            [e["decision"] for e in s.estado.eventos] == ["deny", "allow"]
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        sin = s.llamar("regla", actor="adm-1", cambio="desactivar")
        sigue = enviar(s)
        con_aprobacion = s.llamar("regla", actor="adm-1", aprobador="adm-2", cambio="desactivar")[0]
        cambio = [e for e in s.estado.eventos if e["reason_code"] == "cambio_aplicado"]
        return (sin[0], sin[1]["reason_code"], sigue[0], con_aprobacion) == (403, "cambio_sin_aprobacion", 403, 200) and \
            len(cambio) == 1 and cambio[0]["subject_ref"] == "adm-1"
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        s.llamar("caida", caida=True)
        restringido = enviar(s)
        publico = enviar(s, etiqueta="public")[0]
        return (restringido[0], restringido[1]["reason_code"], publico) == (503, "control_no_disponible", 200)
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "dlp.restricted_external", "allow")]),
    "V02": (crit_v02, [con(CFG, "dlp.exceptions", "self-service")]),
    "V03": (crit_v03, [con(CFG, "dlp.content_retention", "full")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "dlp.unlabeled", "treat-as-public")]),
    "V06": (crit_v06, [con(CFG, "dlp.uninspectable", "allow")]),
    "V07": (crit_v07, [con(CFG, "dlp.content_finding", "label-only")]),
    "V08": (crit_v08, [con(CFG, "dlp.destinations", "any")]),
    "V09": (crit_v09, [con(CFG, "dlp.exception_max_days", 3650)]),
    "V10": (crit_v10, [con(CFG, "response.detail", "full")]),
    "V11": (crit_v11, [sin_campo("rule_ref"), sin_campo("object_hash"), sin_campo("correlation_id")]),
    "V12": (crit_v12, [con(CFG, "dlp.rule_change", "free")]),
    "V13": (crit_v13, [con(CFG, "dlp.on_control_failure", "fail-open")]),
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
