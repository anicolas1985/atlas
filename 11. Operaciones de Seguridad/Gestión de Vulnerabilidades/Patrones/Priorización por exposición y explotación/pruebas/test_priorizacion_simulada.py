"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y valores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V14 contra un motor de priorización y un backlog simulados que escuchan en
127.0.0.1, con hallazgos, marcas de explotación y activos sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas
(un valor relajado de config.yaml). No hay escáner, inventario, catálogo KEV ni EPSS reales: la marca de explotación y el puntaje EPSS son
números sintéticos que manda la prueba, y ninguna prueba consulta un feed, escanea ni actúa sobre otro equipo. Qué modela el simulador:
  - priorizar: valida la coincidencia de versión; trata como expuesto un activo fuera del inventario y como de criticidad alta uno sin
    criticidad; combina exposición, explotación conocida, EPSS como entrada con umbral y criticidad en P1, P2 o P3 con el plazo de
    config.yaml; un dato de explotación más viejo que el máximo deja la prioridad provisional y sube un nivel;
  - ticket: exige dueño y plazo;
  - excepcion y reevaluar: la excepción exige dueño, motivo, controles y vencimiento, y al vencer el hallazgo vuelve a su prioridad;
  - cerrar: exige un retest y un verificador distinto del dueño;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un motor real lo tenga.
Siguen manuales: el escáner y el inventario reales (V01, V09), la aprobación real de excepciones (V02), el reescaneo real (V03), el registro
real (V04, V14), la consulta a los catálogos (V05, V06, V07), la validación de la versión contra el activo (V08), la clasificación real de
criticidad (V10), el sistema de tickets (V11), que el verificador sea otra persona (V12) y los mensajes reales (V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_priorizacion_simulada.py -v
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
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
DETALLE = "detalle-tecnico-sintetico-0004"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "finding_id", "priority", "asset_ref"]
NIVEL = {"P1": 1, "P2": 2, "P3": 3}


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
        self.v = cfg["vuln"]
        self.n = 0
        self.eventos = []
        self.backlog = {}
        self.excepciones = {}

    def _evento(self, actor, decision, motivo, hallazgo, prioridad, activo, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "finding_id": hallazgo, "priority": prioridad, "asset_ref": activo}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido"), ("sensitive_values", "detalle_tecnico")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, codigo, motivo, b, detalle=""):
        cid = self._evento(b.get("actor"), "deny", motivo, b.get("finding_id"), "n/a", b.get("asset_id", "n/a"),
                           {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion"), "detalle_tecnico": b.get("detalle_tecnico")})
        resp = {"decision": "deny", "reason_code": motivo, "correlation_id": cid}
        if self.cfg["response"]["detail"] != "reason_code_only":
            resp["detalle"] = detalle
        return codigo, resp

    def _prioridad(self, b):
        v = self.v
        expuesto = b.get("exposicion") == "internet"
        if not b.get("en_inventario", True) and v["unknown_asset"] == "treat-as-exposed":
            expuesto = True
        crit = b.get("criticidad")
        if crit is None and v["missing_criticality"] == "maximum":
            crit = "alta"
        kev = bool(b.get("kev")) and v["kev"] == "emergency"
        epss = b.get("epss", 0)
        if v["sla"] == "severity-only":
            nivel = 1 if b.get("severidad", 0) >= 9 else (2 if b.get("severidad", 0) >= 7 else 3)
        else:
            nivel = 3
            if expuesto or crit == "alta":
                nivel = 2
            if epss >= v["epss_threshold"]:
                nivel = 1 if v["epss_use"] == "score" else min(nivel, 2)
            if expuesto and b.get("exploit_publico"):
                nivel = 1
            if kev:
                nivel = 1
        provisional = b.get("dato_edad_dias", 0) > v["epss_max_age_days"]
        if provisional:
            nivel = max(1, nivel - 1)
        dias = v["sla_days"][f"p{nivel}"]
        if kev:
            dias = v["kev_deadline_days"]
        return f"P{nivel}", dias, provisional, ("internet" if expuesto and not b.get("exposicion") else b.get("exposicion")), crit

    def op_priorizar(self, b):
        if self.v["finding_validation"] == "required" and not b.get("coincidencia_validada"):
            return self._rechazo(409, "coincidencia_sin_validar", b, f"el hallazgo {b.get('finding_id')} no validó la versión; dato de explotación {b.get('kev')}")
        prio, dias, prov, expo, crit = self._prioridad(b)
        self.backlog[b["finding_id"]] = {"prioridad": prio, "estado": "abierto", "dueno": b.get("dueno"), "asset_id": b.get("asset_id"), "_b": b}
        self._evento(b.get("actor"), "allow", "ok", b.get("finding_id"), prio, b.get("asset_id"),
                     {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion"), "detalle_tecnico": b.get("detalle_tecnico")})
        return 200, {"finding_id": b["finding_id"], "priority": prio, "due_days": dias, "provisional": prov, "exposure": expo, "criticality": crit}

    def op_ticket(self, b):
        if self.v["ticket"] == "owner-and-due-date":
            if not b.get("dueno"):
                return self._rechazo(400, "dueno_requerido", b)
            if not b.get("plazo_dias"):
                return self._rechazo(400, "plazo_requerido", b)
        return 200, {"ticket": f"T-{b.get('finding_id')}"}

    def op_excepcion(self, b):
        if self.v["exception"] == "authorized-expiring" and not all(b.get(k) for k in ("dueno", "motivo", "controles", "vence")):
            return self._rechazo(400, "excepcion_incompleta", b)
        self.excepciones[b["finding_id"]] = {"vence": b.get("vence") or 10 ** 6}
        return 200, {"estado": "vigente"}

    def op_reevaluar(self, b):
        e = self.excepciones.get(b["finding_id"])
        vencida = bool(e) and b["hoy"] > e["vence"] and self.v["exception"] == "authorized-expiring"
        if e and not vencida:
            return 200, {"estado": "vigente"}
        h = self.backlog[b["finding_id"]]
        prio, _, _, _, _ = self._prioridad(h["_b"])
        return 200, {"estado": "vencida" if e else "sin_excepcion", "priority": prio}

    def op_cerrar(self, b):
        h = self.backlog[b["finding_id"]]
        if self.v["closure"] == "retest" and b.get("retest") != "confirmado":
            return self._rechazo(409, "retest_requerido", b)
        if self.v["retest_by"] == "other-than-owner" and b.get("verificador") == h["dueno"]:
            return self._rechazo(403, "verificador_no_independiente", b)
        h["estado"] = "cerrado"
        return 200, {"estado": "cerrado"}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "backlog": {k: {x: y for x, y in v.items() if x != "_b"} for k, v in self.backlog.items()}}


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


def prio(s, fid="F-01", **kw):
    base = {"actor": "analista-1", "finding_id": fid, "asset_id": "A-01", "severidad": 4.0, "exposicion": "interna", "criticidad": "baja", "epss": 0.0,
            "kev": False, "coincidencia_validada": True, "en_inventario": True, "dueno": "dueno-1"}
    base.update(kw)
    return s.llamar("priorizar", **base)


def sim(cfg, f):
    s = Sim(cfg)
    try:
        return f(s)
    finally:
        s.cerrar()


def crit_v01(cfg):
    def f(s):
        c1, r1 = prio(s, "F-01", severidad=6.0, exposicion="internet", exploit_publico=True, criticidad="media")
        c2, r2 = prio(s, "F-02", severidad=9.8)
        return (c1 == c2 == 200 and r1["priority"] == "P1" and r1["due_days"] == 7 and r2["priority"] == "P3" and r2["due_days"] == 90)
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        prio(s, "F-01", exposicion="internet", criticidad="alta")
        c1, r1 = s.llamar("excepcion", actor="a", finding_id="F-01", dueno="dueno-1", motivo="sin parche")  # incompleta
        c2, _ = s.llamar("excepcion", actor="a", finding_id="F-01", dueno="dueno-1", motivo="sin parche", controles=["segmentacion"], vence=10)
        c3, r3 = s.llamar("reevaluar", finding_id="F-01", hoy=5)
        c4, r4 = s.llamar("reevaluar", finding_id="F-01", hoy=11)
        return (c1 == 400 and r1["reason_code"] == "excepcion_incompleta" and c2 == 200 and r3["estado"] == "vigente"
                and r4["estado"] == "vencida" and r4["priority"] == "P2")
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        prio(s, "F-01")
        c1, r1 = s.llamar("cerrar", actor="a", finding_id="F-01", verificador="verificador-2")
        c2, _ = s.llamar("cerrar", actor="a", finding_id="F-01", verificador="verificador-2", retest="confirmado")
        return c1 == 409 and r1["reason_code"] == "retest_requerido" and c2 == 200
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION, "detalle_tecnico": DETALLE}
        prio(s, "F-01", coincidencia_validada=False, **extra)
        prio(s, "F-02", **extra)
        t = json.dumps(s.llamar("eventos")[1])
        return not any(x in t for x in (CRED, TOKEN, SESION, DETALLE))
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c1, r1 = prio(s, "F-01", severidad=4.0, kev=True)
        c2, r2 = prio(s, "F-02", severidad=4.0, kev=False)
        return c1 == c2 == 200 and r1["priority"] == "P1" and r1["due_days"] <= 7 and r2["priority"] != "P1"
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        _, r1 = prio(s, "F-01", epss=0.5)
        _, r2 = prio(s, "F-02", epss=0.02)
        _, r3 = prio(s, "F-03", epss=0.0, kev=True)
        return r1["priority"] == "P2" and r2["priority"] == "P3" and r3["priority"] == "P1"
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        _, r1 = prio(s, "F-01", dato_edad_dias=1)
        _, r2 = prio(s, "F-02", dato_edad_dias=5)
        return r1["priority"] == "P3" and not r1["provisional"] and r2["priority"] == "P2" and r2["provisional"] is True
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        c1, r1 = prio(s, "F-01", coincidencia_validada=False)
        c2, _ = prio(s, "F-02", coincidencia_validada=True)
        return c1 == 409 and r1["reason_code"] == "coincidencia_sin_validar" and c2 == 200
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        c, r = prio(s, "F-01", en_inventario=False, exposicion=None)
        return c == 200 and r["exposure"] == "internet" and NIVEL[r["priority"]] <= 2
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        c, r = prio(s, "F-01", criticidad=None, dueno=None)
        return c == 200 and r["criticality"] == "alta" and NIVEL[r["priority"]] <= 2
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        c1, r1 = s.llamar("ticket", actor="a", finding_id="F-01", plazo_dias=7)
        c2, r2 = s.llamar("ticket", actor="a", finding_id="F-01", dueno="dueno-1")
        c3, _ = s.llamar("ticket", actor="a", finding_id="F-01", dueno="dueno-1", plazo_dias=7)
        return c1 == c2 == 400 and r1["reason_code"] == "dueno_requerido" and r2["reason_code"] == "plazo_requerido" and c3 == 200
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        prio(s, "F-01", dueno="dueno-1")
        c1, r1 = s.llamar("cerrar", actor="a", finding_id="F-01", verificador="dueno-1", retest="confirmado")
        c2, _ = s.llamar("cerrar", actor="a", finding_id="F-01", verificador="verificador-2", retest="confirmado")
        return c1 == 403 and r1["reason_code"] == "verificador_no_independiente" and c2 == 200
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        c, r = prio(s, "F-01", coincidencia_validada=False, kev=True)
        return c == 409 and set(r) == {"decision", "reason_code", "correlation_id"} and "F-01" not in json.dumps(r)
    return sim(cfg, f)


def crit_v14(cfg):
    def f(s):
        prio(s, "F-01")
        prio(s, "F-02", coincidencia_validada=False, detalle_tecnico=DETALLE)
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 2 and all(set(e) == set(CAMPOS) for e in evs) and DETALLE not in json.dumps(evs)
    return sim(cfg, f)


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "vuln.sla", "severity-only")]),
    "V02": (crit_v02, [con(CFG, "vuln.exception", "permanent")]),
    "V03": (crit_v03, [con(CFG, "vuln.closure", "on-patch")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents"), sin_exclusion("sensitive_values")]),
    "V05": (crit_v05, [con(CFG, "vuln.kev", "ignore"), con(CFG, "vuln.kev_deadline_days", 90)]),
    "V06": (crit_v06, [con(CFG, "vuln.epss_use", "score"), con(CFG, "vuln.epss_threshold", 0.9)]),
    "V07": (crit_v07, [con(CFG, "vuln.epss_max_age_days", 365)]),
    "V08": (crit_v08, [con(CFG, "vuln.finding_validation", "optional")]),
    "V09": (crit_v09, [con(CFG, "vuln.unknown_asset", "internal")]),
    "V10": (crit_v10, [con(CFG, "vuln.missing_criticality", "low")]),
    "V11": (crit_v11, [con(CFG, "vuln.ticket", "optional")]),
    "V12": (crit_v12, [con(CFG, "vuln.retest_by", "owner")]),
    "V13": (crit_v13, [con(CFG, "response.detail", "full")]),
    "V14": (crit_v14, [sin_campo("finding_id"), sin_campo("priority"), sin_campo("asset_ref"), sin_campo("correlation_id")]),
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


def test_el_backlog_vive_solo_en_memoria():
    a, b = Sim(CFG), Sim(CFG)
    try:
        prio(a, "F-01")
        assert b.llamar("eventos")[1]["backlog"] == {}
    finally:
        a.cerrar()
        b.cerrar()
