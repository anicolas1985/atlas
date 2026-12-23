"""ESCRITO A MANO (no lo genera build_pruebas.py). Sujetos, rutas, costos, tamaños, terceros y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V17 contra un «gateway de cuotas y aplicación» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún gateway,
caché, aplicación, proveedor de terceros ni red reales, y NINGUNA prueba genera tráfico, carga ni gasto reales: las «solicitudes» son
llamadas sueltas al simulador en memoria (como máximo 61 por caso), los tamaños y las duraciones son números declarados (nunca se
envía un cuerpo grande ni se espera) y el reloj es un número de segundos que pasa cada petición. El simulador es un modelo del patrón,
no de un producto:
  - solicitar (gateway): rechaza un cuerpo mayor que el máximo, un lote o una página mayores que el máximo, y lo que supera la cuota por
    minuto de la clave (sujeto autenticado o identificador del cliente, según config.yaml) o el presupuesto de costo por minuto; si el
    almacén de contadores no responde, aplica un límite local o deja pasar, según config.yaml; el rechazo vuelve al origen según
    response.detail;
  - ejecutar (aplicación): limita las ejecuciones simultáneas de una operación cara y corta la que supera el tiempo máximo, también sin
    pasar por el gateway;
  - cache: no comparte entre sujetos las respuestas autenticadas si config.yaml lo pide y sí sirve el contenido público;
  - umbral: acepta un umbral solo si tiene informe de capacidad cuando config.yaml lo exige;
  - tercero: suma el gasto de un servicio de pago por uso (un número, sin llamar a ningún servicio), rechaza al llegar al tope y avisa al
    llegar al porcentaje de alerta;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: el gateway real, su contador y su registro (V01, V02, V05, V08, V10, V16, V17), la prueba de capacidad real (V03,
solo en un entorno propio y autorizado), el servidor de lotes y la aplicación real (V06, V07, V09, V11), el almacén de contadores real
(V12), la caché real (V13), el proveedor real y su facturación (V14) y el canal real de alertas (V15).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_cuotas_simulado.py -v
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
MAX_CUOTA = 1000  # umbrales del criterio de cada caso
MAX_EJECUCION_S = 10
MAX_CONCURRENCIA = 5
MAX_ALERTA_PCT = 80
TOPE_LAB = 1000
COSTO = {"/search": 1, "/export": 50}  # costo estimado por ruta (unidades sintéticas)
CARAS = {"/export"}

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
        self.d = cfg["ddos"]
        self.eventos = []
        self.n = 0
        self.cuenta = {}  # clave -> [segundos]
        self.local = {}  # clave -> [segundos], contador local del gateway
        self.costo = {}  # sujeto -> [(segundo, unidades)]
        self.en_curso = {}  # ruta -> ejecuciones simultáneas
        self.cache = {}  # ruta -> (sujeto, cuerpo)
        self.gasto = 0
        self.alertado = False
        self.umbrales = {}

    def _evento(self, sujeto, decision, motivo, ruta=None, t=0, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": t, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "route_ref": ruta}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, sujeto, motivo, detalle, retry=False, **kw):
        cid = self._evento(sujeto, "deny", motivo, **kw)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if retry:
            r["retry_after"] = self.d["lab_retry_after_seconds"]
        if self.cfg["response"]["detail"] != "reason_code_and_retry_after":
            r["detalle"] = detalle
            r["umbral"] = self.d["lab_quota_per_minute"]
        return http, r

    def _admitido(self, sujeto, motivo, extra_resp=None, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(extra_resp or {})
        return 200, r

    # F01, F05: gateway
    def op_solicitar(self, b):
        t, sujeto, ruta = b["t"], b["sujeto"], b["ruta"]
        kw = {"ruta": ruta, "t": t, "extra": {"credencial": b.get("credencial"), "token": b.get("token")}}
        if b.get("cuerpo_bytes", 0) > self.d["max_body_bytes"]:
            return self._rechazo(413, sujeto, "cuerpo_excesivo", "el cuerpo supera el máximo", **kw)
        if b.get("operaciones", 1) > self.d["max_operations_per_request"]:
            return self._rechazo(422, sujeto, "demasiadas_operaciones", "el lote supera el máximo", **kw)
        if b.get("pagina", 1) > self.d["max_page_size"]:
            return self._rechazo(422, sujeto, "pagina_excesiva", "la página supera el máximo", **kw)
        clave = (sujeto if self.d["quota_key"] == "authenticated-subject-and-route" else b.get("id_cliente", sujeto), ruta)
        if b.get("contadores_disponibles", True):
            usados, limite = self.cuenta.setdefault(clave, []), self.d["lab_quota_per_minute"]
        elif self.d["counter_failure"] == "local-limit":
            usados, limite = self.local.setdefault(clave, []), max(1, self.d["lab_quota_per_minute"] // 2)
        else:
            usados, limite = [], 10 ** 9
        usados[:] = [s for s in usados if s > t - 60]
        if len(usados) >= limite:
            return self._rechazo(429, sujeto, "cuota_excedida", "se superó la cuota por minuto", retry=True, **kw)
        gastos = self.costo.setdefault(sujeto, [])
        gastos[:] = [(s, u) for s, u in gastos if s > t - 60]
        c = COSTO.get(ruta, 1)
        if sum(u for _, u in gastos) + c > self.d["cost_quota_per_minute"]:
            return self._rechazo(429, sujeto, "cuota_de_costo", "se superó el presupuesto de costo", retry=True, **kw)
        usados.append(t)
        gastos.append((t, c))
        return self._admitido(sujeto, "admitida", **kw)

    # F02, F07: aplicación, también sin pasar por el gateway
    def op_ejecutar(self, b):
        ruta, sujeto = b["ruta"], b.get("sujeto", "app")
        if ruta in CARAS and self.en_curso.get(ruta, 0) >= self.d["max_concurrent_expensive"]:
            return self._rechazo(503, sujeto, "concurrencia_excedida", "demasiadas ejecuciones simultáneas", ruta=ruta, t=b.get("t", 0))
        if b.get("duracion", 0) > self.d["max_execution_seconds"]:
            return self._rechazo(504, sujeto, "tiempo_excedido", "la operación superó el tiempo máximo", ruta=ruta, t=b.get("t", 0))
        if b.get("mantener"):
            self.en_curso[ruta] = self.en_curso.get(ruta, 0) + 1
        return self._admitido(sujeto, "ejecutada", ruta=ruta, t=b.get("t", 0))

    # F06: caché
    def op_cache(self, b):
        ruta, sujeto, auth = b["ruta"], b["sujeto"], b["autenticada"]
        previo = self.cache.get(ruta)
        if previo and (not auth or self.d["cache_authenticated"] != "private-only"):
            return 200, {"cuerpo": previo[1], "desde_cache": True}
        cuerpo = f"datos-de-{sujeto}" if auth else "catalogo-publico"
        if not auth or self.d["cache_authenticated"] != "private-only":
            self.cache[ruta] = (sujeto, cuerpo)
        return 200, {"cuerpo": cuerpo, "desde_cache": False}

    def op_umbral(self, b):
        if self.d["threshold"] == "capacity-tested" and not b.get("informe"):
            return self._rechazo(422, "operador", "sin_prueba_de_capacidad", "el umbral no tiene informe", ruta=b["nombre"], t=b.get("t", 0))
        self.umbrales[b["nombre"]] = b["valor"]
        return self._admitido("operador", "umbral_registrado", ruta=b["nombre"], t=b.get("t", 0))

    # F09, F08: tercero de pago por uso (solo números)
    def op_tercero(self, b):
        u, tope = b["unidades"], self.d["third_party_spend_cap_units"]
        if self.gasto + u > tope:
            return self._rechazo(429, "app", "tope_de_gasto", "se llegó al tope diario", ruta="tercero", t=b.get("t", 0))
        self.gasto += u
        alerta = False
        if not self.alertado and self.gasto * 100 >= tope * self.d["spend_alert_percent"]:
            self.alertado = alerta = True
            self._evento("app", "allow", "alerta_de_gasto", ruta="tercero", t=b.get("t", 0))
        return 200, {"gasto": self.gasto, "alerta": alerta}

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


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


def rafaga(s, n, **kw):
    """n solicitudes sueltas, una cada medio segundo sintético, al simulador en memoria; devuelve los códigos."""
    return [codigo(s, "solicitar", t=i * 0.5, **kw) for i in range(n)]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        a = rafaga(s, 61, sujeto="u-01", ruta="/search")
        otro = codigo(s, "solicitar", sujeto="u-02", ruta="/search", t=30)
        return a[:60] == [200] * 60 and a[60] == 429 and otro == 200 and cfg["ddos"]["lab_quota_per_minute"] <= MAX_CUOTA
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        rafaga(s, 60, sujeto="u-01", ruta="/search")
        c, r = s.llamar("solicitar", sujeto="u-01", ruta="/search", t=30)
        return c == 429 and r.get("retry_after") == cfg["ddos"]["lab_retry_after_seconds"] and 1 <= r["retry_after"] <= 3600
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        con_informe = codigo(s, "umbral", nombre="cuota_search", valor=60, informe="cap-2030-01")
        sin_informe = codigo(s, "umbral", nombre="cuota_export", valor=10)
        return (con_informe, sin_informe) == (200, 422)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        s.llamar("solicitar", sujeto="u-01", ruta="/search", t=0, credencial=CRED, token=TOKEN)
        s.llamar("solicitar", sujeto="u-01", ruta="/search", t=1, credencial=CRED, token=TOKEN, cuerpo_bytes=10 ** 9)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        cods = [codigo(s, "solicitar", sujeto="u-01", ruta="/search", t=i * 0.5, id_cliente=f"c-{i}") for i in range(61)]
        return cods[60] == 429
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        return (codigo(s, "solicitar", sujeto="u-01", ruta="/search", t=0, operaciones=10),
                codigo(s, "solicitar", sujeto="u-01", ruta="/search", t=1, operaciones=11)) == (200, 422)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        return (codigo(s, "solicitar", sujeto="u-01", ruta="/search", t=0, pagina=100),
                codigo(s, "solicitar", sujeto="u-01", ruta="/search", t=1, pagina=101)) == (200, 422)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        return (codigo(s, "solicitar", sujeto="u-01", ruta="/search", t=0, cuerpo_bytes=1000),
                codigo(s, "solicitar", sujeto="u-01", ruta="/search", t=1, cuerpo_bytes=2 * 1024 * 1024)) == (200, 413)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        corta = codigo(s, "ejecutar", ruta="/export", duracion=2)
        larga = codigo(s, "ejecutar", ruta="/export", duracion=30)
        return (corta, larga) == (200, 504) and cfg["ddos"]["max_execution_seconds"] <= MAX_EJECUCION_S
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        caras = [codigo(s, "solicitar", sujeto="u-01", ruta="/export", t=i) for i in range(11)]
        baratas = [codigo(s, "solicitar", sujeto="u-02", ruta="/search", t=i) for i in range(60)]
        return caras[:10] == [200] * 10 and caras[10] == 429 and baratas == [200] * 60
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        cinco = [codigo(s, "ejecutar", ruta="/export", mantener=True) for _ in range(5)]
        sexta = codigo(s, "ejecutar", ruta="/export", mantener=True)
        return cinco == [200] * 5 and sexta == 503 and cfg["ddos"]["max_concurrent_expensive"] <= MAX_CONCURRENCIA
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        cods = [codigo(s, "solicitar", sujeto="u-01", ruta="/search", t=i, contadores_disponibles=False) for i in range(31)]
        return cods[:30] == [200] * 30 and cods[30] == 429
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        s.llamar("cache", ruta="/perfil", sujeto="u-01", autenticada=True)
        otro = s.llamar("cache", ruta="/perfil", sujeto="u-02", autenticada=True)[1]
        s.llamar("cache", ruta="/catalogo", sujeto="u-01", autenticada=False)
        publico = s.llamar("cache", ruta="/catalogo", sujeto="u-02", autenticada=False)[1]
        return otro["cuerpo"] == "datos-de-u-02" and publico["desde_cache"] is True
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        dentro = codigo(s, "tercero", unidades=TOPE_LAB)
        fuera = codigo(s, "tercero", unidades=1)
        return (dentro, fuera) == (200, 429)
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        antes = s.llamar("tercero", unidades=790)[1]["alerta"]
        al_80 = s.llamar("tercero", unidades=10)[1]["alerta"]
        evs = s.llamar("eventos")[1]["eventos"]
        return (antes, al_80) == (False, True) and any(e["reason_code"] == "alerta_de_gasto" for e in evs) \
            and cfg["ddos"]["spend_alert_percent"] <= MAX_ALERTA_PCT
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        rafaga(s, 60, sujeto="u-01", ruta="/search")
        c, r = s.llamar("solicitar", sujeto="u-01", ruta="/search", t=30)
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 429 and set(r) == {"correlation_id", "decision", "reason_code", "retry_after"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        s.llamar("solicitar", sujeto="u-01", ruta="/search", t=1)
        s.llamar("solicitar", sujeto="u-01", ruta="/search", t=2, operaciones=11)
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 2 and all(set(CAMPOS) <= set(e) for e in evs) and {e["decision"] for e in evs} == {"allow", "deny"}
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "ddos.lab_quota_per_minute", 100000)]),
    "V02": (crit_v02, [con(CFG, "ddos.lab_retry_after_seconds", 0), con(CFG, "ddos.lab_retry_after_seconds", 86400)]),
    "V03": (crit_v03, [con(CFG, "ddos.threshold", "estimated")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V05": (crit_v05, [con(CFG, "ddos.quota_key", "client-header")]),
    "V06": (crit_v06, [con(CFG, "ddos.max_operations_per_request", 100000)]),
    "V07": (crit_v07, [con(CFG, "ddos.max_page_size", 100000)]),
    "V08": (crit_v08, [con(CFG, "ddos.max_body_bytes", 10 ** 12)]),
    "V09": (crit_v09, [con(CFG, "ddos.max_execution_seconds", 100000)]),
    "V10": (crit_v10, [con(CFG, "ddos.cost_quota_per_minute", 10 ** 9)]),
    "V11": (crit_v11, [con(CFG, "ddos.max_concurrent_expensive", 1000)]),
    "V12": (crit_v12, [con(CFG, "ddos.counter_failure", "open")]),
    "V13": (crit_v13, [con(CFG, "ddos.cache_authenticated", "shared")]),
    "V14": (crit_v14, [con(CFG, "ddos.third_party_spend_cap_units", 10 ** 9)]),
    "V15": (crit_v15, [con(CFG, "ddos.spend_alert_percent", 100)]),
    "V16": (crit_v16, [con(CFG, "response.detail", "full")]),
    "V17": (crit_v17, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "policy_version"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "route_ref"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"])]),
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
