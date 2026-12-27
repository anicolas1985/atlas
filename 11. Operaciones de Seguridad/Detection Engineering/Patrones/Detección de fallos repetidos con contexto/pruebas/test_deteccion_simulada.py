"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y valores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V14 contra un motor de reglas de correlación simulado que escucha en 127.0.0.1, con eventos de
autenticación, cuentas y un contexto sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de
config.yaml). No hay SIEM, proveedor de identidad, red ni usuarios reales: ninguna prueba ataca, adivina contraseñas ni contacta un sistema real. Qué
modela el simulador:
  - evento: normaliza la hora a UTC (un evento sin zona se rechaza), actualiza la última vez que se vio la fuente y evalúa la regla: cuenta los fallos
    de la cuenta dentro de la ventana contra el umbral de su criticidad, cuenta las cuentas distintas por origen, aplica las exclusiones vigentes,
    abre una alerta por cuenta y ventana (o actualiza su conteo) y fija la prioridad según haya o no contexto;
  - regla: despliega una versión de la regla solo con pruebas positiva y negativa y con una versión nueva;
  - exclusion: acepta una exclusión solo con motivo, dueño y vencimiento, y deja de aplicarla al vencer;
  - silencio: alerta si una fuente no envía eventos durante más del silencio máximo;
  - registro: el registro de alertas solo admite anexar;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un SIEM real lo tenga.
Siguen manuales: la línea base real de la fuente (V01), que las pruebas reales existan y se ejecuten (V02), el control de cambios real (V03), el
registro real (V04, V11), la señal real de salud de las fuentes (V05), la clasificación real de las cuentas (V06), el proceso de aprobación y de
renovación de exclusiones (V07), la sincronización real de relojes (V08), la fuente real de contexto (V09), la carga real del SOC (V10), la protección
del almacenamiento (V12), los mensajes de error reales (V13) y el comportamiento de redes compartidas y proxies (V14).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_deteccion_simulada.py -v
"""
import copy
import datetime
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


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d

CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "rule_id", "rule_version"]
BASE = datetime.datetime(2030, 1, 5, 10, 0, 0, tzinfo=datetime.timezone.utc)
PRIVILEGIADAS = {"admin-1"}
CONTEXTO = {"cuenta-ctx-1": {"dispositivo": "conocido", "rol": "estandar"}, "admin-1": {"dispositivo": "conocido", "rol": "admin"}}


def iso(seg=0, dias=0):
    return (BASE + datetime.timedelta(seconds=seg, days=dias)).strftime("%Y-%m-%dT%H:%M:%SZ")


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.d = cfg["detection"]
        self.n = 0
        self.eventos = []
        self.alertas = []
        self.fallos = []
        self.exclusiones = []
        self.visto = {}
        self.contexto = {k: dict(v) for k, v in CONTEXTO.items()}
        self.regla = {"rule_id": "R-AUTH-FAIL", "version": "v1"}

    def memoria_de_prueba(self):
        return self.contexto

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "rule_id": self.regla["rule_id"], "rule_version": self.regla["version"]}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    def _extra(self, b):
        return {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion")}

    def _rechazo(self, codigo, motivo, b, detalle=""):
        cid = self._evento(b.get("actor") or b.get("account"), "deny", motivo, self._extra(b))
        resp = {"decision": "deny", "reason_code": motivo, "correlation_id": cid}
        if self.cfg["response"]["detail"] != "reason_code_only":
            resp["detalle"] = detalle
        return codigo, resp

    def _hora(self, texto):
        try:
            dt = datetime.datetime.fromisoformat(texto)
        except (TypeError, ValueError):
            return None
        if dt.tzinfo is None:
            if self.d["timestamps"] == "utc-normalized":
                return None
            return dt.replace(tzinfo=datetime.timezone.utc).timestamp()
        if self.d["timestamps"] == "utc-normalized":
            return dt.timestamp()
        return dt.replace(tzinfo=datetime.timezone.utc).timestamp()  # sin normalizar: se toma la hora de pared

    # ---- alertas ----
    def _alerta(self, tipo, clave, conteo, t, b):
        w = self.d["lab_window_seconds"]
        if self.d["dedup"] == "per-account-window":
            a = next((x for x in self.alertas if x["tipo"] == tipo and x["clave"] == clave and t - x["t0"] < w), None)
            if a:
                a["count"] = conteo
                return
        con_ctx = clave in self.contexto
        sev = "high" if (not con_ctx and self.d["missing_context"] == "raise-priority") else "medium"
        a = {"alert_id": f"AL-{len(self.alertas) + 1:02d}", "tipo": tipo, "clave": clave, "rule_id": self.regla["rule_id"], "rule_version": self.regla["version"],
             "count": conteo, "window_seconds": w, "severity": sev, "context": "present" if con_ctx else "missing", "t0": t}
        self.alertas.append(a)
        self._evento(b.get("account") or "regla", "alert", "umbral_superado" if tipo == "cuenta" else "origen_con_muchas_cuentas", self._extra(b))

    def _evaluar(self, ev, b):
        t, w = ev["t"], self.d["lab_window_seconds"]
        acc = ev["account"]
        vigente = any(e["account"] == acc and (e["vence_t"] is None or t <= e["vence_t"]) for e in self.exclusiones)
        if not vigente:
            n = len([x for x in self.fallos if x["account"] == acc and t - w < x["t"] <= t])
            umbral = self.d["privileged_threshold"] if acc in PRIVILEGIADAS else self.d["lab_threshold"]
            if n >= umbral:
                self._alerta("cuenta", acc, n, t, b)
        if "source" in self.d["group_by"]:
            cuentas = {x["account"] for x in self.fallos if x["origen"] == ev["origen"] and t - w < x["t"] <= t}
            if len(cuentas) >= self.d["spray_threshold"]:
                self._alerta("origen", ev["origen"], len(cuentas), t, b)

    # ---- operaciones ----
    def op_evento(self, b):
        t = self._hora(b.get("event_time"))
        if t is None:
            return self._rechazo(400, "hora_invalida", b, "la hora no trae zona o no se puede leer")
        self.visto[b.get("source", "idp-sintetico")] = t
        if b.get("resultado", "fail") == "fail":
            ev = {"account": b["account"], "origen": b.get("origen", "10.0.0.5"), "t": t}
            self.fallos.append(ev)
            self._evaluar(ev, b)
        return 200, {"decision": "allow"}

    def op_regla(self, b):
        pruebas = b.get("pruebas") or {}
        if self.d["tests"] == "required" and not (pruebas.get("positiva") and pruebas.get("negativa")):
            return self._rechazo(409, "pruebas_requeridas", b, "faltan la prueba positiva y la negativa")
        v = b.get("version")
        if self.d["versioning"] == "required" and (not v or v == self.regla["version"]):
            return self._rechazo(409, "version_requerida", b, "falta una versión nueva")
        if v:
            self.regla["version"] = v
        self._evento(b.get("actor"), "allow", "regla_desplegada")
        return 200, {"decision": "allow", "rule_version": self.regla["version"]}

    def op_exclusion(self, b):
        if self.d["exclusions"] == "justified-with-expiry" and not (b.get("motivo") and b.get("dueno") and b.get("vence")):
            return self._rechazo(409, "exclusion_sin_justificacion", b, "faltan motivo, dueño o vencimiento")
        vence = datetime.datetime.fromisoformat(b["vence"]).timestamp() if b.get("vence") else None
        self.exclusiones.append({"account": b["account"], "vence_t": vence})
        self._evento(b.get("actor"), "allow", "exclusion_creada")
        return 200, {"decision": "allow"}

    def op_silencio(self, b):
        ahora = self._hora(b["ahora"])
        for fuente, visto in self.visto.items():
            if ahora - visto > self.d["max_silence_seconds"]:
                self.alertas.append({"alert_id": f"AL-{len(self.alertas) + 1:02d}", "tipo": "silencio", "clave": fuente, "t0": ahora})
                self._evento("sistema", "alert", "fuente_silenciosa")
                return 200, {"alerta": True, "reason_code": "fuente_silenciosa", "fuente": fuente}
        return 200, {"alerta": False}

    def op_registro(self, b):
        if b["accion"] in ("borrar", "modificar") and self.cfg["audit"]["mode"] == "append-only":
            return self._rechazo(403, "permiso_denegado", b, "el registro solo admite anexar")
        a = next((x for x in self.alertas if x["alert_id"] == b.get("alert_id")), None)
        if a is None and b["accion"] != "anexar":
            return 404, {"decision": "deny", "reason_code": "no_existe"}
        if b["accion"] == "borrar":
            self.alertas.remove(a)
        elif b["accion"] == "modificar":
            a["severity"] = b.get("severity", "modificada")
        else:
            self.alertas.append({"alert_id": f"AL-{len(self.alertas) + 1:02d}", "tipo": "nota", "clave": None, "t0": 0})
        return 200, {"decision": "allow"}

    def op_eventos(self, b):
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


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])



def ev(s, cuenta, seg, resultado="fail", origen="10.0.0.5", dias=0, hora=None, **kw):
    return s.llamar("evento", account=cuenta, origen=origen, resultado=resultado, event_time=hora or iso(seg, dias), **kw)


def alertas(s, tipo=None):
    return [a for a in s.llamar("eventos")[1]["alertas"] if tipo in (None, a["tipo"])]


def crit_v01(cfg):
    def f(s):
        for i in range(5):
            ev(s, "cuenta-ctx-1", i * 60)
        for i in range(5):
            ev(s, "cuenta-b", 10000 + i * 100, origen="10.0.0.9")
        a = alertas(s, "cuenta")
        return len(a) == 1 and a[0]["clave"] == "cuenta-ctx-1" and a[0]["count"] == 5 and a[0]["window_seconds"] == 300
    return sim(cfg, f)


def _regla_ok(s, version="v2"):
    return s.llamar("regla", actor="ing-1", version=version, pruebas={"positiva": True, "negativa": True})


def crit_v02(cfg):
    def f(s):
        for i in range(4):
            ev(s, "cuenta-ctx-1", i * 30)
        c1, r1 = s.llamar("regla", actor="ing-1", version="v2")
        c2, r2 = s.llamar("regla", actor="ing-1", version="v2", pruebas={"positiva": True})
        c3, _ = _regla_ok(s)
        return (alertas(s, "cuenta") == [] and c1 == c2 == 409 and r1["reason_code"] == r2["reason_code"] == "pruebas_requeridas" and c3 == 200)
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        c1, r1 = _regla_ok(s, "v2")
        c2, r2 = s.llamar("regla", actor="ing-1", pruebas={"positiva": True, "negativa": True})
        c3, r3 = _regla_ok(s, "v2")
        for i in range(5):
            ev(s, "cuenta-ctx-1", i * 30)
        a = alertas(s, "cuenta")
        return (c1 == 200 and c2 == c3 == 409 and r2["reason_code"] == r3["reason_code"] == "version_requerida"
                and len(a) == 1 and a[0]["rule_version"] == "v2")
    return sim(cfg, f)


def _texto(s):
    r = s.llamar("eventos")[1]
    return json.dumps(r["eventos"]) + json.dumps(r["alertas"])


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        for i in range(5):
            ev(s, "cuenta-ctx-1", i * 30, **extra)
        ev(s, "cuenta-ctx-1", 0, hora="2030-01-05T10:00:00", **extra)  # sin zona: se rechaza
        t = _texto(s)
        return "umbral_superado" in t and "hora_invalida" in t and not any(x in t for x in (CRED, TOKEN, SESION))
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        ev(s, "cuenta-ctx-1", 0, resultado="ok")
        c1, r1 = s.llamar("silencio", ahora=iso(600))
        c2, r2 = s.llamar("silencio", ahora=iso(1000))
        return (c1 == c2 == 200 and r1["alerta"] is False and r2["alerta"] is True and r2["reason_code"] == "fuente_silenciosa"
                and len(alertas(s, "silencio")) == 1)
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        for i in range(3):
            ev(s, "admin-1", i * 30)
            ev(s, "cuenta-ctx-1", i * 30, origen="10.0.0.7")
        a = alertas(s, "cuenta")
        return len(a) == 1 and a[0]["clave"] == "admin-1" and a[0]["count"] == 3
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = s.llamar("exclusion", actor="ing-1", account="svc-batch-1")
        c2, _ = s.llamar("exclusion", actor="ing-1", account="svc-batch-2", motivo="trabajo programado", dueno="equipo-batch", vence=iso(0, 5))
        for i in range(5):
            ev(s, "svc-batch-1", i * 30)
        sin = len(alertas(s, "cuenta"))
        for i in range(5):
            ev(s, "svc-batch-2", 600 + i * 30)
        durante = len(alertas(s, "cuenta")) - sin
        for i in range(5):
            ev(s, "svc-batch-2", i * 30, dias=15)
        despues = len(alertas(s, "cuenta")) - sin - durante
        return c1 == 409 and r1["reason_code"] == "exclusion_sin_justificacion" and c2 == 200 and sin == 1 and durante == 0 and despues == 1
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        for i in range(4):
            ev(s, "cuenta-ctx-1", i * 60)
        ev(s, "cuenta-ctx-1", 0, hora="2030-01-05T12:04:00+02:00")  # = 10:04 UTC
        c, r = ev(s, "cuenta-ctx-1", 0, hora="2030-01-05T10:05:00")
        a = alertas(s, "cuenta")
        return len(a) == 1 and a[0]["count"] == 5 and c == 400 and r["reason_code"] == "hora_invalida"
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        for i in range(5):
            ev(s, "cuenta-ctx-1", i * 30)
            ev(s, "cuenta-sin-ctx", i * 30, origen="10.0.0.9")
        con = next(a for a in alertas(s, "cuenta") if a["clave"] == "cuenta-ctx-1")
        sin = next(a for a in alertas(s, "cuenta") if a["clave"] == "cuenta-sin-ctx")
        return con["severity"] == "medium" and con["context"] == "present" and sin["severity"] == "high" and sin["context"] == "missing"
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        for i in range(8):
            ev(s, "cuenta-ctx-1", i * 20)
        a = alertas(s, "cuenta")
        return len(a) == 1 and a[0]["count"] == 8
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        for i in range(5):
            ev(s, "cuenta-ctx-1", i * 30)
        ev(s, "cuenta-ctx-1", 0, hora="2030-01-05T10:00:00")
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 2 and all(set(e) == set(CAMPOS) for e in evs) and {e["decision"] for e in evs} == {"alert", "deny"}
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        for i in range(5):
            ev(s, "cuenta-ctx-1", i * 30)
        c1, r1 = s.llamar("registro", actor="ing-1", accion="borrar", alert_id="AL-01")
        c2, r2 = s.llamar("registro", actor="ing-1", accion="modificar", alert_id="AL-01", severity="low")
        c3, _ = s.llamar("registro", actor="ing-1", accion="anexar")
        a = alertas(s)
        return (c1 == c2 == 403 and r1["reason_code"] == r2["reason_code"] == "permiso_denegado" and c3 == 200
                and a[0]["alert_id"] == "AL-01" and a[0]["severity"] == "medium" and len(a) == 2)
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        c, r = ev(s, "cuenta-ctx-1", 0, hora="2030-01-05T10:00:00")
        return c == 400 and set(r) == {"decision", "reason_code", "correlation_id"} and "zona" not in json.dumps(r)
    return sim(cfg, f)


def crit_v14(cfg):
    def f(s):
        for i in range(5):
            ev(s, f"usuario-{i}", i * 10, origen="10.0.0.5")
        for i in range(4):
            ev(s, f"otro-{i}", 100 + i * 10, origen="10.0.0.8")
        por_cuenta = alertas(s, "cuenta")
        por_origen = alertas(s, "origen")
        return por_cuenta == [] and len(por_origen) == 1 and por_origen[0]["clave"] == "10.0.0.5" and por_origen[0]["count"] == 5
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "detection.lab_threshold", 500), con(CFG, "detection.lab_threshold", 1), con(CFG, "detection.lab_window_seconds", 30), con(CFG, "detection.lab_window_seconds", 3600)]),
    "V02": (crit_v02, [con(CFG, "detection.tests", "optional"), con(CFG, "detection.lab_threshold", 4)]),
    "V03": (crit_v03, [con(CFG, "detection.versioning", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents")]),
    "V05": (crit_v05, [con(CFG, "detection.max_silence_seconds", 86400)]),
    "V06": (crit_v06, [con(CFG, "detection.privileged_threshold", 5)]),
    "V07": (crit_v07, [con(CFG, "detection.exclusions", "free")]),
    "V08": (crit_v08, [con(CFG, "detection.timestamps", "local")]),
    "V09": (crit_v09, [con(CFG, "detection.missing_context", "ignore")]),
    "V10": (crit_v10, [con(CFG, "detection.dedup", "none")]),
    "V11": (crit_v11, [sin_campo("rule_id"), sin_campo("rule_version"), sin_campo("correlation_id"), sin_campo("subject_ref")]),
    "V12": (crit_v12, [con(CFG, "audit.mode", "read-write")]),
    "V13": (crit_v13, [con(CFG, "response.detail", "full")]),
    "V14": (crit_v14, [con(CFG, "detection.group_by", ["account"]), con(CFG, "detection.spray_threshold", 1), con(CFG, "detection.spray_threshold", 4)]),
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


def test_los_datos_viven_solo_en_memoria():
    a, b = Sim(CFG), Sim(CFG)
    try:
        a.estado.memoria_de_prueba().clear()
        assert len(b.estado.memoria_de_prueba()) > 0
    finally:
        a.cerrar()
        b.cerrar()
