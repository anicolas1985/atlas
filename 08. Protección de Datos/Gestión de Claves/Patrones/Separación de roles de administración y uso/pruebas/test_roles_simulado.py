"""ESCRITO A MANO (no lo genera build_pruebas.py). Claves, identidades, credenciales y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un «servicio de claves» simulado que escucha en 127.0.0.1 y lee sus
valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún servicio de claves, módulo de
seguridad ni proveedor de identidad reales. Las credenciales y las claves son efímeras: se generan con secrets y os.urandom al crear cada
simulador, viven en memoria y no se guardan en ningún archivo. Qué modela el simulador:
  - usar: autentica a quien pide, separa el rol de administración del de uso, limita cada aplicación a sus claves, exige que la
    asignación esté revisada dentro del plazo y que la clave esté dentro de su plazo de rotación para proteger datos nuevos; la operación
    ocurre «dentro del módulo» y la respuesta no lleva la clave;
  - administrar: exige una cuenta individual con un segundo factor, y solo el rol de administración rota; no se puede dar el rol de uso;
  - cambiar_politica: exige una segunda persona como aprobadora;
  - revisar: renueva la revisión de la asignación de una aplicación (en el modelo, una asignación sin revisar deja de valer: es una
    decisión del simulador y no un hecho de las fuentes);
  - exportar: la clave no sale; borrar_evento: el registro no lo toca nadie por esta vía;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un servicio real lo tenga.
Siguen manuales: quién ocupa cada rol y las cuentas de emergencia (V01), la política real de claves (V02), el calendario real de rotación
(V03), el registro real (V04, V10, V11, V12), el proveedor de identidad y sus factores (V05, V06), el módulo de seguridad y sus copias
(V07), el flujo real de aprobación (V08) y la revisión por los responsables (V09).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_roles_simulado.py -v
"""
import copy
import json
import os
import secrets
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "key_ref", "role_class"]
TOPE_ROTACION_DIAS = 730
TOPE_REVISION_DIAS = 365
ADMINS = {"adm-1", "adm-2"}
COMPARTIDAS = {"adm-compartida"}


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
        self.k = cfg["keys"]
        self.eventos = []
        self.n = 0
        self.dia = 0
        # claves y credenciales efímeras: se generan aquí y no se guardan
        self.claves = {r: {"versiones": [{"clave": os.urandom(32), "dia": 0}]} for r in ("k-01", "k-02")}
        self.creds = {a: secrets.token_hex(16) for a in ("app-a", "app-b", "adm-1", "adm-2", "adm-compartida")}
        self.asign = {"app-a": {"claves": {"k-01"}, "revisada": 0}, "app-b": {"claves": {"k-02"}, "revisada": 0}}

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, operacion, key_ref, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        clase = "administracion" if actor in ADMINS | COMPARTIDAS else "uso"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "key_ref": key_ref, "role_class": clase}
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

    def _rechazo(self, http, b, motivo, detalle, operacion):
        cid = self._evento(b.get("actor"), "deny", motivo, operacion, b.get("key_ref"), self._extra(b))
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, b, motivo, operacion, resp=None):
        cid = self._evento(b.get("actor"), "allow", motivo, operacion, b.get("key_ref"), self._extra(b))
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    # ---- reglas comunes ----
    def _autentica_admin(self, b, op):
        """F05: cuenta individual y segundo factor; la credencial debe ser la de esa cuenta."""
        actor = b.get("actor")
        if self.k["admin_auth"] == "individual-strong":
            if actor in COMPARTIDAS or not b.get("factor"):
                return self._rechazo(401, b, "identidad_insuficiente", "se exige una cuenta individual y un segundo factor", op)
        if self.creds.get(actor) != b.get("secreto"):
            return self._rechazo(401, b, "identidad_no_autenticada", "la credencial no corresponde a la cuenta", op)
        return None

    def _solo_administracion(self, b, op):
        if b.get("actor") not in ADMINS | COMPARTIDAS:
            return self._rechazo(403, b, "rol_no_permitido", "solo el rol de administración hace esta acción", op)
        return None

    # ---- F01, F06, F07: usar la clave ----
    def op_usar(self, b):
        op = b["operacion"]
        actor = b["actor"]
        if self.k["consumer_auth"] == "required" and (actor not in self.creds or self.creds[actor] != b.get("secreto")):
            return self._rechazo(401, b, "identidad_no_autenticada", "la credencial no corresponde a la identidad", op)
        if actor in ADMINS | COMPARTIDAS and self.k["key_admin_role"] == "separate":
            return self._rechazo(403, b, "rol_no_permitido", "el rol de administración no usa la clave", op)
        a = self.asign.get(actor)
        if a is not None:
            if self.k["key_usage"] == "least-privilege" and b["key_ref"] not in a["claves"]:
                return self._rechazo(403, b, "clave_no_asignada", "la clave no está asignada a esta identidad", op)
            if self.dia - a["revisada"] > self.k["role_review_days"]:
                return self._rechazo(403, b, "revision_vencida", "la asignación no se revisó dentro del plazo", op)
        elif self.k["key_usage"] == "least-privilege" and actor not in ADMINS | COMPARTIDAS:
            return self._rechazo(403, b, "clave_no_asignada", "la identidad no tiene claves asignadas", op)
        v = self.claves[b["key_ref"]]["versiones"][-1]
        if op == "cifrar" and self.dia - v["dia"] > self.k["rotation_days"]:
            return self._rechazo(409, b, "rotar_clave", "la clave superó su plazo de rotación", op)
        return self._admitido(b, "operado", op, {"resultado": "ok-sintetico"})  # la clave no sale del módulo

    # ---- F05: administrar ----
    def op_administrar(self, b):
        accion = b["accion"]
        r = self._autentica_admin(b, accion) or self._solo_administracion(b, accion)
        if r:
            return r
        if accion == "asignar_uso":
            if self.k["key_admin_role"] == "separate":
                return self._rechazo(403, b, "rol_no_permitido", "quien administra no recibe el rol de uso", accion)
            self.asign[b["actor"]] = {"claves": {b["key_ref"]}, "revisada": self.dia}
            return self._admitido(b, "asignado", accion)
        k = self.claves[b["key_ref"]]
        k["versiones"].append({"clave": os.urandom(32), "dia": self.dia})
        return self._admitido(b, "rotada", accion, {"version": len(k["versiones"])})

    # ---- F05 y F08: cambiar la política con una segunda persona ----
    def op_cambiar_politica(self, b):
        r = self._autentica_admin(b, "change-policy") or self._solo_administracion(b, "change-policy")
        if r:
            return r
        if self.k["policy_change_approval"] == "second-person":
            ap = b.get("aprobador")
            if ap is None or ap == b["actor"] or ap not in ADMINS or self.creds.get(ap) != b.get("secreto_aprobador"):
                return self._rechazo(403, b, "aprobacion_requerida", "el cambio exige la aprobación de otra persona", "change-policy")
        return self._admitido(b, "cambiada", "change-policy")

    # ---- F06: revisar una asignación ----
    def op_revisar(self, b):
        r = self._autentica_admin(b, "review-role") or self._solo_administracion(b, "review-role")
        if r:
            return r
        self.asign[b["objetivo"]]["revisada"] = self.dia
        return self._admitido(b, "revisada", "review-role")

    # ---- F07: la clave no sale ----
    def op_exportar(self, b):
        if self.creds.get(b["actor"]) != b.get("secreto"):
            return self._rechazo(401, b, "identidad_no_autenticada", "la credencial no corresponde a la identidad", "export-key")
        if self.k["key_export"] == "deny":
            return self._rechazo(403, b, "exportacion_denegada", "la clave no se exporta", "export-key")
        return self._admitido(b, "exportada", "export-key", {"clave": self.claves[b["key_ref"]]["versiones"][-1]["clave"].hex()})

    # ---- F04: el registro ----
    def op_borrar_evento(self, b):
        if self.cfg["audit"]["admin_write_access"] == "deny":
            return self._rechazo(403, b, "registro_protegido", "el registro no se modifica por esta vía", "delete-event")
        self.eventos = [e for e in self.eventos if e.get("correlation_id") != b["correlation_id"]]
        return 200, {"borrado": b["correlation_id"]}

    def op_reloj(self, b):
        self.dia = b["dia"]
        return 200, {"dia": self.dia}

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


def usar(s, actor="app-a", key="k-01", operacion="descifrar", **kw):
    base = {"actor": actor, "secreto": s.estado.creds.get(actor), "key_ref": key, "operacion": operacion}
    base.update(kw)
    return s.llamar("usar", **base)


def admin(s, op, actor="adm-1", factor=True, **kw):
    base = {"actor": actor, "secreto": s.estado.creds.get(actor), "factor": factor, "key_ref": "k-01"}
    base.update(kw)
    return s.llamar(op, **base)


def material(s):
    """Material de claves efímero del simulador, para buscarlo en respuestas y eventos."""
    return [v["clave"].hex() for k in s.estado.claves.values() for v in k["versiones"]]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        usa = usar(s, actor="adm-1")
        asigna = admin(s, "administrar", accion="asignar_uso")
        app = usar(s)
        return (usa[0], usa[1]["reason_code"], asigna[0], asigna[1]["reason_code"], app[0]) == (403, "rol_no_permitido", 403, "rol_no_permitido", 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        ajena = usar(s, key="k-02")
        propia = usar(s, key="k-01")
        return (ajena[0], ajena[1]["reason_code"], propia[0]) == (403, "clave_no_asignada", 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        s.llamar("reloj", dia=400)
        admin(s, "revisar", objetivo="app-a")  # la revisión de la asignación no es lo que se prueba aquí
        vencida = usar(s, operacion="cifrar")
        antes = usar(s, operacion="descifrar")[0]  # lo protegido antes se sigue leyendo
        rota = admin(s, "administrar", accion="rotar")[0]
        nueva = usar(s, operacion="cifrar")[0]
        evento = [e for e in s.estado.eventos if e["correlation_id"] == vencida[1]["correlation_id"]]
        return (vencida[0], vencida[1]["reason_code"], antes, rota, nueva) == (409, "rotar_clave", 200, 200, 200) and \
            len(evento) == 1 and evento[0]["reason_code"] == "rotar_clave" and cfg["keys"]["rotation_days"] <= TOPE_ROTACION_DIAS
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token": TOKEN, "sesion_contenido": SESION}
        usar(s, actor="app-x", **extra)
        usar(s, key="k-02", **extra)
        volcado = json.dumps(s.estado.eventos)
        return CRED not in volcado and TOKEN not in volcado and SESION not in volcado and all(e["decision"] == "deny" for e in s.estado.eventos)
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        compartida = admin(s, "administrar", actor="adm-compartida", accion="rotar")
        sin_factor = admin(s, "administrar", factor=False, accion="rotar")
        individual = admin(s, "administrar", accion="rotar")
        return (compartida[0], compartida[1]["reason_code"], sin_factor[0], sin_factor[1]["reason_code"], individual[0]) == \
            (401, "identidad_insuficiente", 401, "identidad_insuficiente", 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        ajena = usar(s, secreto=s.estado.creds["app-b"])  # la credencial de otra identidad
        propia = usar(s)
        return (ajena[0], ajena[1]["reason_code"], propia[0]) == (401, "identidad_no_autenticada", 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        r1 = s.llamar("exportar", actor="app-a", secreto=s.estado.creds["app-a"], key_ref="k-01")
        r2 = s.llamar("exportar", actor="adm-1", secreto=s.estado.creds["adm-1"], key_ref="k-01")
        volcado = json.dumps([r1[1], r2[1]])
        return (r1[0], r1[1]["reason_code"], r2[0], r2[1]["reason_code"]) == (403, "exportacion_denegada", 403, "exportacion_denegada") and \
            not any(m in volcado for m in material(s))
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        s2 = s.estado.creds["adm-2"]
        mismo = admin(s, "cambiar_politica", aprobador="adm-1", secreto_aprobador=s.estado.creds["adm-1"])
        sin = admin(s, "cambiar_politica")
        otro = admin(s, "cambiar_politica", aprobador="adm-2", secreto_aprobador=s2)
        return (mismo[0], mismo[1]["reason_code"], sin[0], sin[1]["reason_code"], otro[0]) == (403, "aprobacion_requerida", 403, "aprobacion_requerida", 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        s.llamar("reloj", dia=50)
        a50 = usar(s)[0]
        s.llamar("reloj", dia=100)
        a100 = usar(s)
        revisada = admin(s, "revisar", objetivo="app-a")[0]
        despues = usar(s)[0]
        return (a50, a100[0], a100[1]["reason_code"], revisada, despues) == (200, 403, "revision_vencida", 200, 200) and \
            cfg["keys"]["role_review_days"] <= TOPE_REVISION_DIAS
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        admin(s, "administrar", accion="rotar")
        propio = s.estado.eventos[0]["correlation_id"]
        del_admin = s.llamar("borrar_evento", actor="adm-1", correlation_id=propio)
        del_app = s.llamar("borrar_evento", actor="app-a", correlation_id=propio)
        sigue = any(e["correlation_id"] == propio for e in s.estado.eventos)
        return (del_admin[0], del_admin[1].get("reason_code"), del_app[0], sigue) == (403, "registro_protegido", 403, True)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        r = usar(s, actor="app-x")
        ev = [e for e in s.estado.eventos if e["correlation_id"] == r[1]["correlation_id"]]
        return set(r[1]) == {"correlation_id", "decision", "reason_code"} and len(ev) == 1 and ev[0]["reason_code"] == "identidad_no_autenticada"
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        admin(s, "administrar", accion="rotar")
        usar(s)
        usar(s, key="k-02")
        ev = s.estado.eventos
        return len(ev) == 3 and all(set(CAMPOS) <= set(e) for e in ev) and \
            [e["role_class"] for e in ev] == ["administracion", "uso", "uso"] and [e["decision"] for e in ev] == ["allow", "allow", "deny"]
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "keys.key_admin_role", "shared")]),
    "V02": (crit_v02, [con(CFG, "keys.key_usage", "any")]),
    "V03": (crit_v03, [con(CFG, "keys.rotation_days", 3650)]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "keys.admin_auth", "shared-account")]),
    "V06": (crit_v06, [con(CFG, "keys.consumer_auth", "none")]),
    "V07": (crit_v07, [con(CFG, "keys.key_export", "allow")]),
    "V08": (crit_v08, [con(CFG, "keys.policy_change_approval", "none")]),
    "V09": (crit_v09, [con(CFG, "keys.role_review_days", 3650)]),
    "V10": (crit_v10, [con(CFG, "audit.admin_write_access", "allow")]),
    "V11": (crit_v11, [con(CFG, "response.detail", "full")]),
    "V12": (crit_v12, [sin_campo("role_class"), sin_campo("operation"), sin_campo("correlation_id")]),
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


def test_las_credenciales_y_claves_son_efimeras_y_distintas_en_cada_simulador():
    a, b = Sim(CFG), Sim(CFG)
    try:
        assert material(a) != material(b)
        assert a.estado.creds != b.estado.creds
    finally:
        a.cerrar()
        b.cerrar()
