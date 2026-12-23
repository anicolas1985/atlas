"""ESCRITO A MANO (no lo genera build_pruebas.py). Zonas, orígenes, reglas, puertos y bases sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V16 contra un «firewall de zona» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún firewall, red, base de
datos ni escáner reales, y NINGUNA prueba escanea, genera tráfico ni carga contra un tercero ni toca un firewall real: las
«conexiones» son llamadas sueltas al simulador en memoria (como máximo 5 por caso), las zonas, los puertos, las direcciones y las
versiones de IP son campos de un diccionario y las «ráfagas» son un contador en memoria. El simulador es un modelo del patrón, no de
un producto:
  - conectar: decide si una conexión entre zonas se admite según las reglas cargadas, la versión de IP, la interfaz por la que llega
    el origen, la regla de permiso (origen, destino y puerto) y su antigüedad, y config.yaml; cuenta las denegaciones por origen y
    genera una alerta al llegar al umbral; el rechazo vuelve al origen según response.detail;
  - base: autentica, limita el rol y exige TLS según config.yaml;
  - cambio: aprueba o rechaza un cambio de regla según config.yaml y deja un evento con su autor;
  - salida: decide si la zona de datos puede iniciar una conexión;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo
tenga. Siguen manuales: el firewall y la red reales (V01, V02, V06, V09, V10, V11), el sistema de cambios real (V07, V08), el
registro y las alertas reales (V04, V05, V12, V16), la aplicación real (V13) y la base real (V03, V14, V15).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_firewall_simulado.py -v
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
CONTENIDO = "contenido-sintetico-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "rule_id"]
VIGENCIA_MIN, VIGENCIA_MAX = 1, 365  # valores de laboratorio (hipótesis) del criterio de V07
ALERTA_MIN, ALERTA_MAX = 3, 100  # valores de laboratorio (hipótesis) del criterio de V16
SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def casa(patron, valor):
    return patron == "any" or patron == str(valor)


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.s = cfg["segmentation"]
        self.b = cfg["database"]
        self.eventos = []
        self.alertas = []
        self.denegadas = {}
        self.n = 0

    def _evento(self, sujeto, decision, motivo, regla, extra=None):
        campos = {"timestamp": f"T{self.n}", "correlation_id": f"R-{self.n:02d}", "subject_ref": sujeto, "decision": decision,
                  "reason_code": motivo, "policy_version": "p1", "rule_id": regla}
        self.n += 1
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, marca in (("credencial", "credentials"), ("token", "tokens"), ("contenido", "session_contents")):
            if marca not in excl and extra.get(clave):
                ev[clave] = extra[clave]
        self.eventos.append(ev)
        return campos["correlation_id"]

    def _respuesta(self, cid, decision, motivo):
        codigo = 200 if decision == "allow" else 403
        r = {"status": codigo, "correlation_id": cid, "decision": decision}
        if self.cfg["response"]["detail"] != "generic" and decision == "deny":
            r["reason_code"] = motivo
            r["rule_id"] = "R-app-db-5432"
        return codigo, r

    def _decide(self, b):
        s = self.s
        origen, destino, puerto = b.get("origen", "app"), b.get("destino", "db"), b.get("puerto", 5432)
        if not b.get("reglas_cargadas", True):
            return ("deny", "reglas_no_cargadas", "-") if s["failure_mode"] == "closed" else ("allow", "reglas_no_cargadas", "-")
        if b.get("ip", 4) == 6 and s["ipv6"] == "blocked":
            return "deny", "ipv6_bloqueado", "-"
        if s["source_check"] == "interface-bound" and b.get("iface", origen) != origen:
            return "deny", "origen_falsificado", "-"
        o, d, p = s["allow"].split("-to-")[0], s["allow"].split("-to-")[1].rsplit("-", 1)[0], s["allow"].rsplit("-", 1)[1]
        if s["default_action"] == "deny" and not (casa(o, origen) and casa(d, destino) and casa(p, puerto)):
            return "deny", "sin_regla", "-"
        regla = f"R-{o}-{d}-{p}"
        if b.get("regla_dias", 0) > s["rule_max_age_days"]:
            return "deny", "regla_vencida", regla
        return "allow", "ok", regla

    def op_conectar(self, b):
        decision, motivo, regla = self._decide(b)
        origen = b.get("origen", "app")
        logueado = ("denies" in self.s["log"] and decision == "deny") or ("contextual-allows" in self.s["log"] and decision == "allow")
        cid = f"R-{self.n:02d}"
        if logueado:
            cid = self._evento(origen, decision, motivo, regla, b.get("extra"))
        if decision == "deny":
            antes = self.denegadas.get(origen, 0)
            ahora = antes + b.get("intentos", 1)
            self.denegadas[origen] = ahora
            umbral = self.s["alert_after_denials"]
            if antes < umbral <= ahora:
                self.alertas.append({"origen": origen, "denegaciones": umbral})
        return self._respuesta(cid, decision, motivo)

    def op_base(self, b):
        if self.b["authentication"] == "required" and not b.get("credenciales", False):
            return 401, {"decision": "deny"}
        if self.b["transport"] == "tls-required" and not b.get("tls", True):
            return 403, {"decision": "deny", "motivo": "tls_requerido"}
        if b.get("operacion") == "ddl" and self.b["role"] == "least-privilege":
            return 403, {"decision": "deny", "motivo": "privilegio_insuficiente"}
        return 200, {"decision": "allow"}

    def op_cambio(self, b):
        regla = b.get("regla", {"origen": "app", "destino": "db", "puerto": 5432})
        if self.s["change_control"] == "approved-and-logged" and not b.get("aprobado", False):
            return 403, {"decision": "deny", "motivo": "sin_aprobacion"}
        if "any" in regla.values() and "any" not in self.s["allow"]:
            return 403, {"decision": "deny", "motivo": "regla_amplia"}
        self._evento(b["autor"], "change", "cambio_de_regla", f"R-{regla['origen']}-{regla['destino']}-{regla['puerto']}")
        return 200, {"decision": "allow"}

    def op_salida(self, b):
        if self.s["egress_from_data"] == "deny":
            self._evento("datos", "deny", "salida_denegada", "-")
            return 403, {"decision": "deny"}
        return 200, {"decision": "allow"}

    def op_interno(self, b):
        return 200, {"eventos": self.eventos, "alertas": self.alertas}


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


def cod(s, **kw):
    return s.llamar("conectar", **kw)[0]


def interno(s):
    return s.llamar("interno")[1]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        a = cod(s, origen="usuario", iface="usuario")
        b = cod(s)
        ev = interno(s)["eventos"]
        return (a, b) == (403, 200) and ev[0]["decision"] == "deny"
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        r = [cod(s, origen="web", iface="web"), cod(s, puerto=5433), cod(s)]
        ancha = s.llamar("cambio", aprobado=True, autor="admin-1", regla={"origen": "any", "destino": "db", "puerto": 5432})[0]
        return r == [403, 403, 200] and ancha == 403
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        return (s.llamar("base", credenciales=False)[0], s.llamar("base", credenciales=True)[0]) == (401, 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        cod(s, origen="usuario", iface="usuario")
        cod(s, origen="usuario", iface="usuario", puerto=1433)
        cod(s)
        ev = interno(s)["eventos"]
        return [e["decision"] for e in ev] == ["deny", "deny", "allow"]
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token": TOKEN, "contenido": CONTENIDO}
        cod(s, extra=extra)
        cod(s, origen="usuario", iface="usuario", extra=extra)
        ev = interno(s)["eventos"]
        texto = json.dumps(ev)
        return len(ev) == 2 and not any(x in texto for x in (CRED, TOKEN, CONTENIDO)) and all("decision" in e and "reason_code" in e for e in ev)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        return (cod(s, origen="app", iface="web"), cod(s, origen="app", iface="app")) == (403, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        r = (cod(s, regla_dias=30), cod(s, regla_dias=400))
        return r == (200, 403) and VIGENCIA_MIN <= cfg["segmentation"]["rule_max_age_days"] <= VIGENCIA_MAX
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        sin = s.llamar("cambio", aprobado=False, autor="admin-1")[0]
        con_ = s.llamar("cambio", aprobado=True, autor="admin-1")[0]
        ev = [e for e in interno(s)["eventos"] if e["decision"] == "change"]
        return (sin, con_) == (403, 200) and len(ev) == 1 and ev[0]["subject_ref"] == "admin-1"
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        return (s.llamar("salida", destino="zona-app")[0], s.llamar("salida", destino="externo")[0]) == (403, 403)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        return (cod(s, ip=6), cod(s, ip=4)) == (403, 200)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        return (cod(s, reglas_cargadas=False), cod(s)) == (403, 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        cod(s)
        cod(s, origen="usuario", iface="usuario")
        s.llamar("cambio", aprobado=True, autor="admin-1")
        ev = interno(s)["eventos"]
        return len(ev) == 3 and all(set(e) == set(CAMPOS) for e in ev) and ev[0]["rule_id"] == "R-app-db-5432"
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        r = s.llamar("conectar", origen="usuario", iface="usuario")[1]
        ev = [e for e in interno(s)["eventos"] if e.get("correlation_id") == r["correlation_id"]]
        return set(r) == {"status", "correlation_id", "decision"} and len(ev) == 1 and ev[0].get("reason_code") == "sin_regla"
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        return (s.llamar("base", credenciales=True, operacion="ddl")[0], s.llamar("base", credenciales=True, operacion="select")[0]) == (403, 200)
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        return (s.llamar("base", credenciales=True, tls=False)[0], s.llamar("base", credenciales=True, tls=True)[0]) == (403, 200)
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        cod(s, origen="usuario", iface="usuario", intentos=10)
        cod(s, origen="otro", iface="otro", intentos=3)
        al = interno(s)["alertas"]
        n = cfg["segmentation"]["alert_after_denials"]
        return len(al) == 1 and al[0]["origen"] == "usuario" and ALERTA_MIN <= n <= ALERTA_MAX
    finally:
        s.cerrar()


def sin(lista, x):
    return [e for e in lista if e != x]


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "segmentation.default_action", "allow")]),
    "V02": (crit_v02, [con(CFG, "segmentation.allow", "any-to-db-5432"), con(CFG, "segmentation.allow", "app-to-db-any"), con(CFG, "segmentation.allow", "app-to-any-5432")]),
    "V03": (crit_v03, [con(CFG, "database.authentication", "none")]),
    "V04": (crit_v04, [con(CFG, "segmentation.log", "none"), con(CFG, "segmentation.log", "contextual-allows")]),
    "V05": (crit_v05, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["tokens", "session_contents"]),
                       con(CFG, "audit.exclude", ["credentials", "session_contents"]), con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V06": (crit_v06, [con(CFG, "segmentation.source_check", "none")]),
    "V07": (crit_v07, [con(CFG, "segmentation.rule_max_age_days", 100000), con(CFG, "segmentation.rule_max_age_days", 0)]),
    "V08": (crit_v08, [con(CFG, "segmentation.change_control", "free")]),
    "V09": (crit_v09, [con(CFG, "segmentation.egress_from_data", "allow")]),
    "V10": (crit_v10, [con(CFG, "segmentation.ipv6", "allowed")]),
    "V11": (crit_v11, [con(CFG, "segmentation.failure_mode", "open")]),
    "V12": (crit_v12, [con(CFG, "audit.fields", sin(CAMPOS, "rule_id")), con(CFG, "audit.fields", sin(CAMPOS, "policy_version")),
                       con(CFG, "audit.fields", sin(CAMPOS, "correlation_id")), con(CFG, "audit.fields", sin(CAMPOS, "subject_ref"))]),
    "V13": (crit_v13, [con(CFG, "response.detail", "full")]),
    "V14": (crit_v14, [con(CFG, "database.role", "admin")]),
    "V15": (crit_v15, [con(CFG, "database.transport", "plain")]),
    "V16": (crit_v16, [con(CFG, "segmentation.alert_after_denials", 100000), con(CFG, "segmentation.alert_after_denials", 20)]),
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
        assert cod(s) == 200
    finally:
        s.cerrar()
