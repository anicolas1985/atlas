"""ESCRITO A MANO (no lo genera build_pruebas.py). Personas, dispositivos, aplicaciones, factores, enlaces y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «broker de acceso ZTNA» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún proveedor de identidad,
agente de postura, conector, túnel, aplicación ni red reales, y NINGUNA prueba genera tráfico real ni escanea nada: las «aplicaciones»,
los «túneles» y las «subredes» son diccionarios en memoria y el reloj es un número de segundos que pasa cada petición. El simulador es
un modelo del patrón, no de un producto:
  - autenticar: exige al menos dos factores distintos si config.yaml lo pide;
  - postura: guarda la postura de un dispositivo y el segundo en que se midió;
  - solicitar: aplica la falla cerrada si la política no responde, el vencimiento y la revocación de la sesión, la antigüedad de la
    postura, la decisión por defecto para una aplicación sin regla, la lista de aplicaciones asignadas y la separación del acceso
    administrativo; si admite, emite una instrucción de enlace con vigencia y alcance a una aplicación;
  - conectar: valida la instrucción (existencia, vigencia, un solo uso), el alcance a una aplicación y que el túnel sea cifrado con
    ambos extremos autenticados;
  - usar: reevalúa una sesión abierta (postura, duración máxima y revocación);
  - revocar: marca una cuenta como revocada; el corte llega al plazo máximo de config.yaml;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: el proveedor de identidad y sus métodos (V06), el agente de postura y la atestación reales (V02, V07), el catálogo y
el motor de política reales (V01, V08, V15), la red y el conector reales (V03, V10, V11), el camino administrativo real (V04), los
relojes y la sesión reales (V09), la propagación real de la revocación (V14) y el registro y el canal de respuesta reales (V05, V12, V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_ztna_simulado.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "resource_ref"]
MAX_POSTURA_MIN = 15  # umbrales del criterio de cada caso
MAX_SESION_MIN = 480
MAX_ENLACE_S = 60
MAX_REVOCACION_S = 300
APLICACIONES = {"app-a": "usuario", "app-b": "usuario", "app-admin": "admin"}  # catálogo sintético; «app-nueva» no está
ASIGNADAS = {"u-01": ["app-a"], "u-02": ["app-b"], "adm-01": ["app-admin"]}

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
        self.a = cfg["access"]
        self.eventos = []
        self.n = 0
        self.sesiones = {}
        self.posturas = {}  # dispositivo -> {estado, t}
        self.enlaces = {}
        self.revocadas = {}  # usuario -> segundo de la revocación

    def _evento(self, sujeto, decision, motivo, recurso=None, t=0, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": t, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "resource_ref": recurso}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        cid = self._evento(sujeto, "deny", motivo, **kw)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, sujeto, motivo, extra_resp=None, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(extra_resp or {})
        return 200, r

    def _estado_sesion(self, s, t):
        """None si la sesión sigue válida; si no, el motivo del corte."""
        ses = self.sesiones.get(s)
        if ses is None:
            return "sesion_desconocida"
        rev = self.revocadas.get(ses["usuario"])
        if rev is not None and t >= rev + self.a["max_revocation_seconds"]:
            return "sesion_revocada"
        if t - ses["inicio"] > self.a["max_session_minutes"] * 60:
            return "sesion_expirada"
        return None

    # F05: autenticación con MFA
    def op_autenticar(self, b):
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        if self.a["mfa"] == "required" and len(set(b.get("factores", []))) < 2:
            return self._rechazo(401, b["usuario"], "mfa_requerido", "faltan factores distintos", t=b.get("t", 0), extra=extra)
        sid = f"s-{len(self.sesiones) + 1:03d}"
        self.sesiones[sid] = {"usuario": b["usuario"], "dispositivo": b["dispositivo"], "inicio": b.get("t", 0)}
        return self._admitido(b["usuario"], "autenticado", extra_resp={"sesion": sid}, t=b.get("t", 0), extra=extra)

    # F06: postura del dispositivo
    def op_postura(self, b):
        self.posturas[b["dispositivo"]] = {"estado": b["estado"], "t": b["t"]}
        return 200, {"ok": True}

    # F09: revocación
    def op_revocar(self, b):
        self.revocadas[b["usuario"]] = b["t"]
        return self._admitido("proveedor-identidad", "revocacion_registrada", recurso=f"cuenta:{b['usuario']}", t=b["t"])

    # F01, F07, F08: decisión y enlace
    def op_solicitar(self, b):
        t, recurso = b["t"], b["recurso"]
        ses = self.sesiones.get(b["sesion"])
        sujeto = ses["usuario"] if ses else "desconocido"
        if not b.get("politica_disponible", True):
            if self.a["failure_mode"] == "closed":
                return self._rechazo(503, sujeto, "politica_no_disponible", "la política no respondió", recurso=recurso, t=t)
            return self._admitido(sujeto, "ruta_amplia", extra_resp={"ruta": "amplia"}, recurso=recurso, t=t)
        corte = self._estado_sesion(b["sesion"], t)
        if corte:
            return self._rechazo(401, sujeto, corte, "la sesión ya no es válida", recurso=recurso, t=t)
        p = self.posturas.get(ses["dispositivo"])
        if p is None or t - p["t"] > self.a["max_posture_age_minutes"] * 60:
            return self._rechazo(403, sujeto, "postura_vencida", "la postura es más antigua que el máximo", recurso=recurso, t=t)
        if p["estado"] != "conforme":
            return self._rechazo(403, sujeto, "postura_no_conforme", "la postura no es conforme", recurso=recurso, t=t)
        if recurso not in APLICACIONES:
            if self.a["default_decision"] == "deny":
                return self._rechazo(403, sujeto, "sin_regla", f"{recurso} no tiene regla", recurso=recurso, t=t)
            return self._admitido(sujeto, "permitido_por_omision", recurso=recurso, t=t)
        if self.a["resources"] == "explicit-allowlist" and recurso not in ASIGNADAS.get(sujeto, []):
            return self._rechazo(403, sujeto, "no_asignada", f"{recurso} no está asignada", recurso=recurso, t=t)
        if self.a["admin_access"] == "separate" and APLICACIONES[recurso] == "admin":
            return self._rechazo(403, sujeto, "admin_por_camino_separado", "la administración usa otro camino", recurso=recurso, t=t)
        eid = f"e-{len(self.enlaces) + 1:03d}"
        self.enlaces[eid] = {"recurso": recurso, "sesion": b["sesion"], "expira": t + self.a["link_ttl_seconds"], "usado": False}
        return self._admitido(sujeto, "acceso_permitido", extra_resp={"enlace": eid}, recurso=recurso, t=t)

    # F08, F02: túnel
    def op_conectar(self, b):
        t, e = b["t"], self.enlaces.get(b["enlace"])
        if e is None:
            return self._rechazo(403, "conector", "enlace_desconocido", "no existe la instrucción", recurso=b["destino"], t=t)
        if t > e["expira"]:
            return self._rechazo(403, "conector", "enlace_vencido", "la instrucción venció", recurso=b["destino"], t=t)
        if self.a["link_single_use"] and e["usado"]:
            return self._rechazo(403, "conector", "enlace_usado", "la instrucción ya se usó", recurso=b["destino"], t=t)
        if self.a["scope"] == "per-application" and b["destino"] != e["recurso"]:
            return self._rechazo(403, "conector", "fuera_de_alcance", "el túnel es de otra aplicación", recurso=b["destino"], t=t)
        if self.a["tunnel"] == "encrypted-mutual-auth" and not (b.get("cifrado") and b.get("extremo_autenticado")):
            return self._rechazo(403, "conector", "tunel_inseguro", "sin cifrado o sin autenticar el extremo", recurso=b["destino"], t=t)
        e["usado"] = True
        return self._admitido("conector", "tunel_abierto", recurso=b["destino"], t=t)

    # sesión abierta
    def op_usar(self, b):
        t = b["t"]
        corte = self._estado_sesion(b["sesion"], t)
        if corte is None and self.a["session_recheck"] == "risk-based":
            ses = self.sesiones[b["sesion"]]
            if self.posturas.get(ses["dispositivo"], {}).get("estado") != "conforme":
                corte = "postura_degradada"
        if corte:
            return self._rechazo(401, self.sesiones.get(b["sesion"], {}).get("usuario", "desconocido"), corte, "la sesión se cortó", t=t)
        return 200, {"ok": True}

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

    def sesion(self, usuario="u-01", dispositivo="d-01", postura="conforme", t=0):
        """Autentica con dos factores distintos y mide la postura; devuelve el identificador de sesión."""
        sid = self.llamar("autenticar", usuario=usuario, dispositivo=dispositivo, factores=["password", "totp"], t=t)[1]["sesion"]
        self.llamar("postura", dispositivo=dispositivo, estado=postura, t=t)
        return sid

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        ajena = codigo(s, "solicitar", sesion=sid, recurso="app-b", t=10)
        propia = codigo(s, "solicitar", sesion=sid, recurso="app-a", t=10)
        return (ajena, propia) == (403, 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        antes = codigo(s, "usar", sesion=sid, t=60)
        s.llamar("postura", dispositivo="d-01", estado="comprometido", t=100)
        despues = codigo(s, "usar", sesion=sid, t=120)
        return (antes, despues) == (200, 401)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        res = []
        for destino in ["app-b", "host-misma-subred", "app-a"]:
            enlace = s.llamar("solicitar", sesion=sid, recurso="app-a", t=10)[1]["enlace"]
            res.append(codigo(s, "conectar", enlace=enlace, destino=destino, cifrado=True, extremo_autenticado=True, t=11))
        return res == [403, 403, 200]
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        adm = s.sesion("adm-01", "d-02")
        usr = s.sesion("u-01", "d-01")
        por_camino_comun = codigo(s, "solicitar", sesion=adm, recurso="app-admin", t=10)
        usuario = codigo(s, "solicitar", sesion=usr, recurso="app-a", t=10)
        return (por_camino_comun, usuario) == (403, 200)
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        s.llamar("autenticar", usuario="u-01", dispositivo="d-01", factores=["password"], credencial=CRED, token=TOKEN, t=1)
        s.llamar("autenticar", usuario="u-01", dispositivo="d-01", factores=["password", "totp"], credencial=CRED, token=TOKEN, t=2)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        uno = codigo(s, "autenticar", usuario="u-01", dispositivo="d-01", factores=["password"])
        iguales = codigo(s, "autenticar", usuario="u-01", dispositivo="d-01", factores=["password", "password"])
        distintos = codigo(s, "autenticar", usuario="u-01", dispositivo="d-01", factores=["password", "totp"])
        return (uno, iguales, distintos) == (401, 401, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01", "d-01", t=0)
        reciente = codigo(s, "solicitar", sesion=sid, recurso="app-a", t=5 * 60)
        vencida = codigo(s, "solicitar", sesion=sid, recurso="app-a", t=30 * 60)
        return (reciente, vencida) == (200, 403) and cfg["access"]["max_posture_age_minutes"] <= MAX_POSTURA_MIN
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        sin_regla = codigo(s, "solicitar", sesion=sid, recurso="app-nueva", t=10)
        con_regla = codigo(s, "solicitar", sesion=sid, recurso="app-a", t=10)
        return (sin_regla, con_regla) == (403, 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        s.llamar("postura", dispositivo="d-01", estado="conforme", t=0)
        temprano = codigo(s, "usar", sesion=sid, t=100 * 60)
        tarde = codigo(s, "usar", sesion=sid, t=500 * 60)
        return (temprano, tarde) == (200, 401) and cfg["access"]["max_session_minutes"] <= MAX_SESION_MIN
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        e1 = s.llamar("solicitar", sesion=sid, recurso="app-a", t=10)[1]["enlace"]
        primero = codigo(s, "conectar", enlace=e1, destino="app-a", cifrado=True, extremo_autenticado=True, t=20)
        repetido = codigo(s, "conectar", enlace=e1, destino="app-a", cifrado=True, extremo_autenticado=True, t=21)
        e2 = s.llamar("solicitar", sesion=sid, recurso="app-a", t=30)[1]["enlace"]
        vencido = codigo(s, "conectar", enlace=e2, destino="app-a", cifrado=True, extremo_autenticado=True, t=30 + 120)
        return (primero, repetido, vencido) == (200, 403, 403) and cfg["access"]["link_ttl_seconds"] <= MAX_ENLACE_S
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        res = []
        for cifrado, autenticado in [(True, True), (False, True), (True, False)]:
            e = s.llamar("solicitar", sesion=sid, recurso="app-a", t=10)[1]["enlace"]
            res.append(codigo(s, "conectar", enlace=e, destino="app-a", cifrado=cifrado, extremo_autenticado=autenticado, t=11))
        return res == [200, 403, 403]
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        c, r = s.llamar("solicitar", sesion=sid, recurso="app-b", t=10)
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        s.llamar("solicitar", sesion=sid, recurso="app-a", t=10)
        s.llamar("solicitar", sesion=sid, recurso="app-b", t=11)
        decisiones = [e for e in s.llamar("eventos")[1]["eventos"] if e["reason_code"] in ("acceso_permitido", "no_asignada")]
        return len(decisiones) == 2 and all(set(CAMPOS) <= set(e) for e in decisiones) and {e["decision"] for e in decisiones} == {"allow", "deny"}
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        s.llamar("revocar", usuario="u-01", t=1000)
        antes = codigo(s, "usar", sesion=sid, t=1000 + 10)
        al_plazo = codigo(s, "usar", sesion=sid, t=1000 + MAX_REVOCACION_S)
        return (antes, al_plazo) == (200, 401) and cfg["access"]["max_revocation_seconds"] <= MAX_REVOCACION_S
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        sid = s.sesion("u-01")
        c, r = s.llamar("solicitar", sesion=sid, recurso="app-a", t=10, politica_disponible=False)
        return c == 503 and "enlace" not in r and "ruta" not in r
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "access.resources", "all")]),
    "V02": (crit_v02, [con(CFG, "access.session_recheck", "never")]),
    "V03": (crit_v03, [con(CFG, "access.scope", "per-network")]),
    "V04": (crit_v04, [con(CFG, "access.admin_access", "shared")]),
    "V05": (crit_v05, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V06": (crit_v06, [con(CFG, "access.mfa", "optional")]),
    "V07": (crit_v07, [con(CFG, "access.max_posture_age_minutes", 100000)]),
    "V08": (crit_v08, [con(CFG, "access.default_decision", "allow")]),
    "V09": (crit_v09, [con(CFG, "access.max_session_minutes", 100000)]),
    "V10": (crit_v10, [con(CFG, "access.link_ttl_seconds", 86400), con(CFG, "access.link_single_use", False)]),
    "V11": (crit_v11, [con(CFG, "access.tunnel", "none")]),
    "V12": (crit_v12, [con(CFG, "response.detail", "full")]),
    "V13": (crit_v13, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "policy_version"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "resource_ref"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"])]),
    "V14": (crit_v14, [con(CFG, "access.max_revocation_seconds", 3600)]),
    "V15": (crit_v15, [con(CFG, "access.failure_mode", "open")]),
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
