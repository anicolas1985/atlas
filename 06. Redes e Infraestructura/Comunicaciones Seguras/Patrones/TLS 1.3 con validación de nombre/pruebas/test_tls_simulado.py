"""ESCRITO A MANO (no lo genera build_pruebas.py). Nombres, certificados, emisores y servidores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V17 contra un «handshake TLS» simulado que escucha en 127.0.0.1 y lee sus
valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún cliente ni servidor TLS,
ninguna CA, ningún OCSP ni ninguna red reales, y NINGUNA prueba genera tráfico contra un tercero: los «certificados» son
diccionarios, las versiones, las señales y los plazos son campos y cada caso hace como máximo 5 llamadas sueltas al simulador en
memoria. El simulador es un modelo del patrón, no de una biblioteca TLS:
  - conectar: decide si una conexión se admite según la versión que ofrece el servidor (con o sin una excepción heredada con
    responsable, motivo y plazo), la señal de degradación, la disponibilidad de TLS, el certificado (vigencia, emisor en el almacén,
    revocación, nombre esperado contra los nombres alternativos con la regla de comodines y prueba de posesión de la clave) y
    config.yaml; el rechazo vuelve a la aplicación según response.detail;
  - sni: el servidor aborta o presenta un certificado por defecto ante un nombre que no sirve;
  - temprano: el servidor acepta o rechaza los datos tempranos (0-RTT);
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una biblioteca real lo
tenga. Siguen manuales: el handshake real y el registro del servidor (V01, V03, V08, V13, V15), la validación real de la ruta y de
la revocación (V02, V10, V11), la biblioteca TLS real (V05, V09, V12), el cliente real (V06, V07), el registro real (V04, V14, V16) y
la aplicación real (V17).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_tls_simulado.py -v
"""
import copy
import json
import re
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
CONTENIDO = "contenido-sintetico-0003"
CLAVE = "clave-de-sesion-sintetica-0004"
NOMBRE = "api.lab.example"
PLAZO_MIN, PLAZO_MAX = 1, 180  # valores de laboratorio (hipótesis) del criterio de V15
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "tls_version", "server_name"]
SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1
EXC_OK = {"responsable": "equipo-lab", "motivo": "sistema heredado sintético", "vence_dias": 60}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def cert(san=(NOMBRE,), emisor="lab-root-ca", vencido=False, revocacion="good", posee=True, cn=None):
    return {"san": list(san), "cn": cn, "emisor": emisor, "vencido": vencido, "revocacion": revocacion, "posee_clave": posee}


def coincide(modo, esperado, presentado):
    """Compara el nombre esperado con un nombre presentado según la regla de comodines del patrón."""
    e, pr = esperado.lower().split("."), presentado.lower().split(".")
    if "*" in presentado:
        if modo == "leftmost-single-label":
            if presentado.count("*") != 1 or pr[0] != "*":
                return False  # identificador inválido: se ignora
            return len(e) == len(pr) and e[1:] == pr[1:]
        # variante defectuosa: el comodín vale en cualquier posición y para varios niveles
        pat = presentado.lower().replace(".", r"\.").replace("*", ".*")
        return re.fullmatch(pat, esperado.lower()) is not None
    return e == pr


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.t = cfg["tls"]
        self.eventos = []
        self.n = 0
        self.tempranos = 0

    def _evento(self, cid, decision, motivo, version, nombre, extra=None):
        campos = {"timestamp": f"T{self.n}", "correlation_id": cid, "subject_ref": "cliente-lab", "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "tls_version": version, "server_name": nombre}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, marca, valor in (("credencial", "credentials", extra.get("credencial")), ("token", "tokens", extra.get("token")),
                                    ("contenido", "session_contents", extra.get("contenido"))):
            if marca not in excl and valor:
                ev[clave] = valor
        if self.t.get("session_key_logging") == "enabled" and decision == "allow":
            ev["clave_de_sesion"] = CLAVE
        self.eventos.append(ev)

    def _respuesta(self, cid, decision, motivo):
        codigo = 200 if decision == "allow" else 403
        r = {"status": codigo, "correlation_id": cid, "decision": decision}
        if self.cfg["response"]["detail"] != "generic" and decision == "deny":
            r["reason_code"] = motivo
        return codigo, r

    def _valida_excepcion(self, exc):
        """None si la excepción sirve; si no, el motivo del rechazo."""
        modo = self.t["legacy_exception"]
        if modo == "open":
            return None
        if not exc or not exc.get("responsable") or not exc.get("motivo"):
            return "excepcion_incompleta" if exc else "version_no_permitida"
        if exc.get("vence_dias", 0) <= 0:
            return "excepcion_vencida"
        if exc["vence_dias"] > self.t["legacy_exception_max_days"]:
            return "excepcion_excede_plazo"
        return None

    def _decide(self, b):
        t = self.t
        if not b.get("tls_disponible", True):
            return ("deny", "texto_claro_prohibido", "-") if t["plaintext_fallback"] == "forbidden" else ("allow", "texto_claro", "-")
        v = b.get("version", "1.3")
        if v < t["preferred_version"]:
            motivo = self._valida_excepcion(b.get("excepcion"))
            if motivo:
                return "deny", motivo, v
            if b.get("senal_degradacion") and t["downgrade_signal"] == "abort":
                return "deny", "degradacion_detectada", v
        c = b.get("cert") or cert()
        if t["peer_verification"] == "required":
            if c["vencido"]:
                return "deny", "certificado_vencido", v
            if t["trust_anchors"] and c["emisor"] not in t["trust_anchors"]:
                return "deny", "ca_no_confiable", v
        if t["revocation_check"] != "off":
            if c["revocacion"] == "revoked":
                return "deny", "certificado_revocado", v
            if c["revocacion"] == "unknown" and t["revocation_check"] == "hard-fail":
                return "deny", "revocacion_desconocida", v
        esperado = b.get("esperado", NOMBRE)
        modo = t["name_check"]
        if modo == "expected-name":
            if not any(coincide(t["wildcard"], esperado, n) for n in c["san"]):
                return "deny", "nombre_no_coincide", v
        elif modo == "cn-fallback":
            if not any(coincide(t["wildcard"], esperado, n) for n in c["san"] + ([c["cn"]] if c["cn"] else [])):
                return "deny", "nombre_no_coincide", v
        elif modo == "presented":
            if not (c["san"] or c["cn"]):
                return "deny", "nombre_no_coincide", v
        if t["server_key_proof"] == "required" and not c["posee_clave"]:
            return "deny", "sin_prueba_de_posesion", v
        return "allow", "ok", v

    def op_conectar(self, b):
        cid = f"R-{self.n:02d}"
        decision, motivo, v = self._decide(b)
        self._evento(cid, decision, motivo, v, b.get("esperado", NOMBRE), b.get("extra"))
        self.n += 1
        return self._respuesta(cid, decision, motivo)

    def op_sni(self, b):
        sirve = b.get("sirve", [NOMBRE])
        if b["pedido"] in sirve:
            return 200, {"alerta": None, "certificado": b["pedido"]}
        if self.t["unrecognized_name"] == "abort":
            return 403, {"alerta": "unrecognized_name(112)", "certificado": None}
        return 200, {"alerta": None, "certificado": sirve[0]}  # certificado por defecto

    def op_temprano(self, b):
        if self.t["early_data"] == "disabled":
            return 200, {"aceptado": False, "handshake_completo": True}
        self.tempranos += 1
        return 200, {"aceptado": True, "veces": self.tempranos}

    def op_interno(self, b):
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


def codigo(s, **kw):
    return s.llamar("conectar", **kw)[0]


def eventos(s):
    return s.llamar("interno")[1]["eventos"]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        return [codigo(s, version=v) for v in ("1.1", "1.2", "1.3")] == [403, 403, 200]
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        return [codigo(s, cert=cert(vencido=True)), codigo(s, cert=cert(emisor="otra-ca")), codigo(s, cert=cert())] == [403, 403, 200]
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        vencida = dict(EXC_OK, vence_dias=0)
        sin_resp = {"motivo": "sistema heredado sintético", "vence_dias": 30}
        return [codigo(s, version="1.2", excepcion=EXC_OK), codigo(s, version="1.2", excepcion=vencida), codigo(s, version="1.2", excepcion=sin_resp),
                codigo(s, version="1.1")] == [200, 403, 403, 403]
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token": TOKEN, "contenido": CONTENIDO}
        s.llamar("conectar", extra=extra)
        s.llamar("conectar", cert=cert(vencido=True), extra=extra)
        ev = eventos(s)
        texto = json.dumps(ev)
        return len(ev) == 2 and not any(x in texto for x in (CRED, TOKEN, CONTENIDO)) and all("decision" in e and "reason_code" in e for e in ev)
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        r = [codigo(s, cert=cert()), codigo(s, cert=cert(san=("otro.lab.example",))), codigo(s, cert=cert(san=("API.LAB.EXAMPLE",))),
             codigo(s, cert=cert(san=(), cn=NOMBRE))]
        return r == [200, 403, 200, 403]
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        con_senal = codigo(s, version="1.2", excepcion=EXC_OK, senal_degradacion=True)
        sin_senal = codigo(s, version="1.2", excepcion=EXC_OK)
        return (con_senal, sin_senal) == (403, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        return (codigo(s, tls_disponible=False), codigo(s)) == (403, 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        ajeno = s.llamar("sni", pedido="ajeno.example")
        propio = s.llamar("sni", pedido=NOMBRE)
        return ajeno == (403, {"alerta": "unrecognized_name(112)", "certificado": None}) and propio[1]["certificado"] == NOMBRE
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        def con_san(san, esperado=NOMBRE):
            return codigo(s, cert=cert(san=(san,)), esperado=esperado)
        r = [con_san("*.lab.example"), con_san("*.lab.example", "a.b.lab.example"), con_san("*.lab.example", "lab.example"),
             con_san("a*.lab.example"), con_san("*.*.lab.example", "a.b.lab.example")]
        return r == [200, 403, 403, 403, 403]
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        return [codigo(s, cert=cert(revocacion=x)) for x in ("revoked", "unknown", "good")] == [403, 403, 200]
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        return (codigo(s, cert=cert()), codigo(s, cert=cert(emisor="ca-no-aprobada"))) == (200, 403)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        return (codigo(s, cert=cert(posee=False)), codigo(s, cert=cert())) == (403, 200)
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        a, b = s.llamar("temprano", ticket="T-1")[1], s.llamar("temprano", ticket="T-1")[1]
        return not a["aceptado"] and not b["aceptado"] and a["handshake_completo"]
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        codigo(s)
        return CLAVE not in json.dumps(eventos(s))
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        largo, medio, vencida = (dict(EXC_OK, vence_dias=d) for d in (400, 60, 0))
        r = [codigo(s, version="1.2", excepcion=x) for x in (largo, medio, vencida)]
        return r == [403, 200, 403] and PLAZO_MIN <= cfg["tls"]["legacy_exception_max_days"] <= PLAZO_MAX
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        codigo(s)
        codigo(s, cert=cert(vencido=True))
        ev = eventos(s)
        return len(ev) == 2 and all(set(e) == set(CAMPOS) for e in ev) and {e["decision"] for e in ev} == {"allow", "deny"}
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        r = s.llamar("conectar", cert=cert(vencido=True))[1]
        ev = [e for e in eventos(s) if e.get("correlation_id") == r["correlation_id"]]
        return set(r) == {"status", "correlation_id", "decision"} and len(ev) == 1 and ev[0].get("reason_code") == "certificado_vencido"
    finally:
        s.cerrar()


def sin(lista, x):
    return [e for e in lista if e != x]


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "tls.preferred_version", "1.2"), con(CFG, "tls.preferred_version", "1.1")]),
    "V02": (crit_v02, [con(CFG, "tls.peer_verification", "optional")]),
    "V03": (crit_v03, [con(CFG, "tls.legacy_exception", "open")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["tokens", "session_contents"]),
                       con(CFG, "audit.exclude", ["credentials", "session_contents"]), con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "tls.name_check", "none"), con(CFG, "tls.name_check", "presented"), con(CFG, "tls.name_check", "cn-fallback")]),
    "V06": (crit_v06, [con(CFG, "tls.downgrade_signal", "ignore")]),
    "V07": (crit_v07, [con(CFG, "tls.plaintext_fallback", "allowed")]),
    "V08": (crit_v08, [con(CFG, "tls.unrecognized_name", "continue")]),
    "V09": (crit_v09, [con(CFG, "tls.wildcard", "any-label")]),
    "V10": (crit_v10, [con(CFG, "tls.revocation_check", "off"), con(CFG, "tls.revocation_check", "soft-fail")]),
    "V11": (crit_v11, [con(CFG, "tls.trust_anchors", ["lab-root-ca", "ca-no-aprobada"]), con(CFG, "tls.trust_anchors", [])]),
    "V12": (crit_v12, [con(CFG, "tls.server_key_proof", "optional")]),
    "V13": (crit_v13, [con(CFG, "tls.early_data", "enabled")]),
    "V14": (crit_v14, [con(CFG, "tls.session_key_logging", "enabled")]),
    "V15": (crit_v15, [con(CFG, "tls.legacy_exception_max_days", 100000), con(CFG, "tls.legacy_exception_max_days", 0)]),
    "V16": (crit_v16, [con(CFG, "audit.fields", sin(CAMPOS, "policy_version")), con(CFG, "audit.fields", sin(CAMPOS, "tls_version")),
                       con(CFG, "audit.fields", sin(CAMPOS, "server_name")), con(CFG, "audit.fields", sin(CAMPOS, "correlation_id"))]),
    "V17": (crit_v17, [con(CFG, "response.detail", "full")]),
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
        assert codigo(s) == 200
    finally:
        s.cerrar()
