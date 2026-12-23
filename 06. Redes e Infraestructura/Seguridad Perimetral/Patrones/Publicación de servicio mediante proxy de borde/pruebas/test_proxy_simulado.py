"""ESCRITO A MANO (no lo genera build_pruebas.py). Hosts, rutas, direcciones, certificados y backends sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V17 contra un «proxy de borde» simulado que escucha en 127.0.0.1 y lee sus
valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún proxy, WAF, firewall,
balanceador, backend ni red reales, y NINGUNA prueba escanea, genera tráfico ni carga contra un tercero: las «peticiones» son
llamadas sueltas al simulador en memoria (como máximo 5 por caso), los puertos, los encabezados, los tamaños y los certificados son
campos de un diccionario y nunca se envía una línea de petición grande. El simulador es un modelo del patrón, no de un producto:
  - conectar, backend y admin: deciden si una conexión se admite según el puerto, el origen y config.yaml (puertos públicos,
    backend solo desde el proxy con o sin certificado del proxy, administración solo desde su red);
  - solicitar (proxy): rechaza un Host ausente, duplicado o no publicado, una línea de petición mayor que el máximo, una longitud
    ambigua (Content-Length con Transfer-Encoding), lo que coincide con una regla de ejemplo del WAF (una sola regla de coincidencia
    simple, no un WAF) y las rutas que no están en la lista; elimina los encabezados de identidad del cliente, fija la dirección que
    observa, reenvía por TLS, elige un backend sano y reemplaza los encabezados de la respuesta que identifican al backend; el rechazo
    vuelve al cliente según response.detail;
  - salud: cuenta los fallos consecutivos y saca al backend del balanceo al llegar al umbral;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo
tenga. Siguen manuales: el firewall real y su escaneo autorizado (V01), la red y las reglas reales (V02, V03), el registro real
(V04, V17), el proxy y el backend reales (V05, V06, V07, V13, V16), el handshake TLS real (V08, V15), el análisis real de mensajes
(V09, V10), el WAF real (V11), el balanceador real (V12) y las respuestas reales de la aplicación (V14).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_proxy_simulado.py -v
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

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "route_ref"]
HOST = "app.lab.example"
PUBLICADAS = ("/app", "/static")
IDENTIDAD = ("x-user-id", "x-forwarded-user", "x-authenticated-user")
LINEA_MIN, LINEA_MAX = 8000, 16384  # umbrales del criterio de V10
ORIGEN = "198.51.100.7"  # dirección de documentación (RFC 5737), sin tráfico real
FALSA = "203.0.113.9"

SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1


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
        self.p = cfg["perimeter"]
        self.eventos = []
        self.n = 0
        self.fallos = {"b1": 0, "b2": 0}
        self.fuera = set()
        self.ultimo = None  # lo que vio el backend en la última petición reenviada

    def _evento(self, cid, ref, decision, motivo, ruta, t, extra=None):
        campos = {"timestamp": t, "correlation_id": cid, "subject_ref": ref, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "route_ref": ruta}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and extra.get("credencial"):
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and extra.get("token"):
            ev["token"] = extra["token"]
        self.eventos.append(ev)

    def _rechazo(self, status, cid, ref, motivo, regla, ruta, t, extra):
        self._evento(cid, ref, "deny", motivo, ruta, t, extra)
        r = {"status": status, "correlation_id": cid, "decision": "deny"}
        if self.cfg["response"]["detail"] != "generic":
            r.update({"motivo": motivo, "regla": regla, "ruta_interna": ruta})
        return status, r

    # F01: conexión al borde
    def op_conectar(self, b):
        abierto = b["puerto"] in self.p["public_ports"]
        return (200 if abierto else 403), {"abierto": abierto}

    # F02: conexión al backend
    def op_backend(self, b):
        o = b["origen"]
        if self.p["backend_inbound"] == "proxy-only":
            if o == "internet" or (o == "suplantando-proxy" and self.p["upstream_auth"] == "mutual-tls"):
                return 403, {"admitido": False}
        return 200, {"admitido": True}

    # F08: administración
    def op_admin(self, b):
        if self.p["admin_network"] == "separate" and b["origen"] != "red-admin":
            return 403, {"admitido": False}
        return 200, {"admitido": True}

    # F07: salud
    def op_salud(self, b):
        n = b["backend"]
        if b["ok"]:
            self.fallos[n] = 0
            self.fuera.discard(n)
        else:
            self.fallos[n] += 1
            if self.fallos[n] >= self.p["health_failures_to_eject"]:
                self.fuera.add(n)
        return 200, {"fuera": sorted(self.fuera)}

    # F01, F05, F06, F02, F09, F03, F04
    def op_solicitar(self, b):
        t, ruta = b.get("t", 0), b.get("ruta", "/app")
        host, origen = b.get("host", HOST), b.get("origen_ip", ORIGEN)
        h = {k.lower(): v for k, v in b.get("headers", {}).items()}
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        cid = f"cid-{len(self.eventos) + 1:04d}"
        ref = h.get("x-forwarded-for", origen) if self.p["client_address_source"] != "proxy-observed" else origen
        self.ultimo = None

        def no(status, motivo, regla=None):
            return self._rechazo(status, cid, ref, motivo, regla, ruta, t, extra)

        if b.get("hosts_n", 1) != 1 or not host:
            return no(400, "host_invalido")
        if self.p["allowed_hosts"] == "explicit" and host != HOST:
            return no(404, "host_no_publicado")
        if b.get("linea_bytes", 100) > self.p["max_request_line_bytes"]:
            return no(414, "linea_demasiado_larga")
        if b.get("content_length") is not None and b.get("transfer_encoding") and self.p["reject_ambiguous_length"]:
            return no(400, "longitud_ambigua")
        if any(x in ruta.lower() for x in ("..", "%2e%2e")) and self.p["waf_mode"] == "block":
            return no(403, "waf_firma_conocida", "traversal")
        if self.p["published_routes"] == "explicit" and not ruta.startswith(PUBLICADAS):
            return no(404, "ruta_no_publicada")
        vivos = [x for x in ("b1", "b2") if x not in self.fuera]
        if not vivos:
            return no(503, "sin_backend_sano")
        if self.p["strip_identity_headers"]:
            h = {k: v for k, v in h.items() if k not in IDENTIDAD}
        if self.p["client_address_source"] == "proxy-observed":
            h["x-forwarded-for"] = origen
        canal = "tls" if self.p["upstream_transport"] == "tls-required" else "claro"
        self.ultimo = {"backend": vivos[0], "headers": h, "canal": canal}
        rh = {"server": "AppSrv/2.4.1 (Debian)", "via": "1.1 backend-internal-01"}
        if self.p["response_headers"] == "sanitized":
            rh = {"via": "1.1 edge-proxy"}
        self._evento(cid, h.get("x-forwarded-for", origen), "allow", "admitida", ruta, t, extra)
        return 200, {"status": 200, "correlation_id": cid, "decision": "allow", "headers": rh}

    def op_interno(self, b):
        return 200, {"eventos": self.eventos, "ultimo": self.ultimo}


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


def pedir(s, **kw):
    return s.llamar("solicitar", **kw)


def interno(s):
    return s.llamar("interno")[1]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        return [s.llamar("conectar", puerto=p)[0] for p in (443, 80, 8080, 22)] == [200, 403, 403, 403]
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        return (s.llamar("backend", origen="internet")[0], s.llamar("backend", origen="proxy")[0]) == (403, 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        return (s.llamar("admin", origen="publica")[0], s.llamar("admin", origen="red-admin")[0]) == (403, 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        pedir(s, credencial=CRED, token=TOKEN)
        pedir(s, t=1, ruta="/admin", credencial=CRED, token=TOKEN)
        ev = interno(s)["eventos"]
        texto = json.dumps(ev)
        return len(ev) == 2 and CRED not in texto and TOKEN not in texto and all("decision" in e and "reason_code" in e for e in ev)
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        pedir(s, headers={"X-User-Id": "admin", "X-Forwarded-User": "admin", "Accept": "text/html"})
        h = interno(s)["ultimo"]["headers"]
        return not any(k in h for k in IDENTIDAD) and h.get("accept") == "text/html"
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        return [pedir(s, ruta=r)[0] for r in ("/app", "/admin", "/health", "/internal/metrics")] == [200, 404, 404, 404]
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        return [pedir(s, host=HOST)[0], pedir(s, host="otro.example")[0], pedir(s, host=None)[0], pedir(s, hosts_n=2)[0]] == [200, 404, 400, 400]
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        return (s.llamar("backend", origen="proxy")[0], s.llamar("backend", origen="suplantando-proxy")[0]) == (200, 403)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        c = pedir(s, content_length=10, transfer_encoding="chunked")[0]
        no_llego = interno(s)["ultimo"] is None
        ok = pedir(s, t=1, content_length=10)[0]
        return (c, no_llego, ok) == (400, True, 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        a, b = pedir(s, linea_bytes=8000)[0], pedir(s, t=1, linea_bytes=8193)[0]
        return (a, b) == (200, 414) and LINEA_MIN <= cfg["perimeter"]["max_request_line_bytes"] <= LINEA_MAX
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        c = pedir(s, ruta="/app/../etc/passwd")[0]
        no_llego = interno(s)["ultimo"] is None
        ok = pedir(s, t=1, ruta="/app")[0]
        return (c, no_llego, ok) == (403, True, 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        s.llamar("salud", backend="b1", ok=False)
        s.llamar("salud", backend="b1", ok=False)
        pedir(s)
        tras2 = interno(s)["ultimo"]["backend"]
        s.llamar("salud", backend="b1", ok=False)
        pedir(s, t=1)
        tras3 = interno(s)["ultimo"]["backend"]
        return (tras2, tras3) == ("b1", "b2")
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        pedir(s, origen_ip=ORIGEN, headers={"X-Forwarded-For": FALSA})
        i = interno(s)
        return i["ultimo"]["headers"]["x-forwarded-for"] == ORIGEN and i["eventos"][0]["subject_ref"] == ORIGEN
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        r = pedir(s)[1]
        texto = json.dumps(r["headers"])
        return "AppSrv" not in texto and "backend-internal" not in texto and r["headers"].get("via", "").startswith("1.1 ")
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        pedir(s)
        return interno(s)["ultimo"]["canal"] == "tls"
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        r = pedir(s, ruta="/app/../etc/passwd")[1]
        ev = [e for e in interno(s)["eventos"] if e.get("correlation_id") == r["correlation_id"]]
        return set(r) == {"status", "correlation_id", "decision"} and len(ev) == 1 and ev[0].get("reason_code") == "waf_firma_conocida"
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        pedir(s)
        pedir(s, t=1, ruta="/admin")
        ev = interno(s)["eventos"]
        return len(ev) == 2 and all(set(e) == set(CAMPOS) for e in ev) and {e["decision"] for e in ev} == {"allow", "deny"}
    finally:
        s.cerrar()


def sin(lista, x):
    return [e for e in lista if e != x]


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "perimeter.public_ports", [443, 80]), con(CFG, "perimeter.public_ports", [443, 8080, 22])]),
    "V02": (crit_v02, [con(CFG, "perimeter.backend_inbound", "any")]),
    "V03": (crit_v03, [con(CFG, "perimeter.admin_network", "shared")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V05": (crit_v05, [con(CFG, "perimeter.strip_identity_headers", False)]),
    "V06": (crit_v06, [con(CFG, "perimeter.published_routes", "all")]),
    "V07": (crit_v07, [con(CFG, "perimeter.allowed_hosts", "any")]),
    "V08": (crit_v08, [con(CFG, "perimeter.upstream_auth", "source-address")]),
    "V09": (crit_v09, [con(CFG, "perimeter.reject_ambiguous_length", False)]),
    "V10": (crit_v10, [con(CFG, "perimeter.max_request_line_bytes", 10 ** 9), con(CFG, "perimeter.max_request_line_bytes", 100)]),
    "V11": (crit_v11, [con(CFG, "perimeter.waf_mode", "detect"), con(CFG, "perimeter.waf_mode", "off")]),
    "V12": (crit_v12, [con(CFG, "perimeter.health_failures_to_eject", 100), con(CFG, "perimeter.health_failures_to_eject", 1)]),
    "V13": (crit_v13, [con(CFG, "perimeter.client_address_source", "client-supplied")]),
    "V14": (crit_v14, [con(CFG, "perimeter.response_headers", "passthrough")]),
    "V15": (crit_v15, [con(CFG, "perimeter.upstream_transport", "plain")]),
    "V16": (crit_v16, [con(CFG, "response.detail", "full")]),
    "V17": (crit_v17, [con(CFG, "audit.fields", sin(CAMPOS, "policy_version")), con(CFG, "audit.fields", sin(CAMPOS, "route_ref")),
                       con(CFG, "audit.fields", sin(CAMPOS, "correlation_id"))]),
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
        assert s.llamar("interno")[0] == 200
    finally:
        s.cerrar()
