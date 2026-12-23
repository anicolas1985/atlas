"""ESCRITO A MANO (no lo genera build_pruebas.py). Tenants, usuarios, objetos, tokens y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V11 contra un BACKEND con motor de decisiones y un REPOSITORIO
SIMULADOS. El backend escucha en 127.0.0.1, lee sus valores de config.yaml y se prueba con variantes defectuosas (un valor
relajado de config.yaml o una comprobación omitida). El repositorio es un diccionario en memoria que aplica (o no) el filtro por
tenant según config.yaml; el token es un registro con una firma HMAC-SHA256 de clave sintética (no es un JWT); la caché de
decisiones y el reloj son números y diccionarios que la prueba controla. No se prueba una base de datos real ni su seguridad por
filas, un motor de políticas, un emisor de identidad ni un JWT. Siguen manuales: el filtro y el rol reales de una base (V03 y
V09), la validación de un JWT real (V06), el motor y su caché reales (V04, V07 y V08), y el registro real (V05 y V11).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_backend_simulado.py -v
"""
import copy
import hashlib
import hmac
import json
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
AHORA = 1_000_000
CLAVE = b"clave-sintetica-del-emisor"
EMISOR, AUDIENCIA = "https://idp.example.invalid", "backend-objetos"
CAMPOS_MINIMOS = {"timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "tenant", "object_id"}
OBJETOS = [("A", "a-1"), ("A", "a-2"), ("B", "b-1"), ("A", "doc-1"), ("B", "doc-1")]
PERMISOS = {("A", "ana", "a-1"), ("A", "ana", "doc-1"), ("A", "u1", "doc-1"), ("B", "bea", "b-1")}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def http(url, datos):
    req = urllib.request.Request(url, data=json.dumps(datos).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def servir(atender):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            largo = int(self.headers.get("Content-Length", 0))
            datos = json.loads(self.rfile.read(largo)) if largo else {}
            estado, cuerpo = atender(urllib.parse.urlparse(self.path).path, datos)
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


def firmar(claims):
    return hmac.new(CLAVE, json.dumps(claims, sort_keys=True).encode(), hashlib.sha256).hexdigest()


def token(sub, tenant, aud=AUDIENCIA, vence=3600, ahora=AHORA):
    claims = dict(iss=EMISOR, aud=aud, sub=sub, tenant=tenant, exp=ahora + vence)
    return dict(claims=claims, sig=firmar(claims))


class Mundo:
    """Backend, motor de decisiones y repositorio simulados. `cfg` es config.yaml o una variante; `omite`, comprobaciones que no hace."""

    def __init__(self, cfg=None, omite=()):
        self.cfg, self.omite, self.ahora = cfg or CFG, set(omite), AHORA
        self.permisos, self.cache, self.eventos, self.pdp_caido = set(PERMISOS), {}, [], False
        self.srv = servir(self.atender)
        self.url = f"http://127.0.0.1:{self.srv.server_port}"

    # ---- repositorio ----
    def repo(self, tenant, object_id=None):
        """Devuelve las filas visibles. Con el filtro obligatorio exige contexto de tenant; si el rol puede omitirlo, no filtra."""
        r = self.cfg["repository"]
        filas = list(OBJETOS)
        if r["app_role_can_bypass_filter"]:
            pass
        elif r["tenant_filter_required"]:
            if tenant is None:
                raise PermissionError("sin contexto de tenant")
            filas = [o for o in filas if o[0] == tenant]
        if object_id is not None:
            filas = [o for o in filas if o[1] == object_id]
        return filas

    # ---- motor de decisiones ----
    def decidir(self, tenant, sub, obj):
        a = self.cfg["authorization"]
        clave = (tenant, sub, obj) if self.cfg["cache"]["key_includes_tenant"] else (sub, obj)
        c = self.cache.get(clave)
        if c and c[1] > self.ahora:
            return c[0]
        if self.pdp_caido:
            return a["default"] == "allow"
        d = True if (tenant, sub, obj) in self.permisos else None  # None: ninguna regla aplica
        d = d if d is not None else a["default"] == "allow"
        if d:
            self.cache[clave] = (d, self.ahora + self.cfg["cache"]["max_ttl_seconds"])
        return d

    def revocar(self, tenant, sub, obj):
        self.permisos.discard((tenant, sub, obj))
        if self.cfg["cache"]["invalidate_on_revocation"]:
            self.cache = {k: v for k, v in self.cache.items() if k[-2:] != (sub, obj)}

    # ---- registro ----
    def evento(self, decision, motivo, sub="-", tenant="-", obj="-"):
        a = self.cfg["audit"]
        valores = {"timestamp": self.ahora, "correlation_id": f"c-{len(self.eventos) + 1}", "subject_ref": sub, "decision": decision,
                   "reason_code": motivo, "policy_version": "p1", "tenant": tenant, "object_id": obj, "credentials": "clave-sintetica-x7Q",
                   "tokens": "token-sintetico", "session_contents": "contenido sintético"}
        ev = {k: v for k, v in valores.items() if k in a["fields"]}
        if "registra_secretos" in self.omite:
            ev.update(credentials=valores["credentials"], tokens=valores["tokens"])
        else:
            ev = {k: v for k, v in ev.items() if k not in a["exclude"]}
        self.eventos.append(ev)

    def denegar(self, motivo, sub, tenant, obj):
        self.evento("deny", motivo, sub, tenant, obj)
        if self.cfg["authorization"]["denied_response"] == "not-found":
            return 404, {"error": "no_encontrado"}
        return (404, {"error": "no_encontrado"}) if motivo == "not_found" else (403, {"error": motivo})

    # ---- backend ----
    def validar(self, t):
        if self.cfg["authorization"]["token_validation"] != "signature-issuer-audience-expiry":
            return t["claims"]
        c = t["claims"]
        if not hmac.compare_digest(t["sig"], firmar(c)) or c["iss"] != EMISOR or c["aud"] != AUDIENCIA or c["exp"] <= self.ahora:
            return None
        return c

    def atender(self, ruta, d):
        a = self.cfg["authorization"]
        if ruta == "/repo/directa":  # consulta con el rol de la aplicación, sin contexto de tenant
            try:
                return 200, {"filas": [list(f) for f in self.repo(None)]}
            except PermissionError:
                return 403, {"error": "sin_tenant"}
        claims = self.validar(d["token"])
        if claims is None:
            self.evento("deny", "bad_token")
            return 401, {"error": "no_autorizado"}
        sub, tenant = claims["sub"], claims["tenant"]
        if d.get("tenant") and (a["tenant_from_request_allowed"] or a["tenant_source"] != "verified-context"):
            tenant = d["tenant"]
        if ruta == "/listar":
            filas = self.repo(tenant)
            if "filtro_backend" not in self.omite:
                filas = [f for f in filas if f[0] == tenant]
            self.evento("allow", "listed", sub, tenant)
            return 200, {"objetos": [f[1] for f in filas], "tenants": sorted({f[0] for f in filas})}
        if ruta == "/leer":
            obj = d["object_id"]
            if not self.repo(tenant, obj):
                return self.denegar("not_found", sub, tenant, obj)
            if a["per_object_check"] and not self.decidir(tenant, sub, obj):
                return self.denegar("no_permission", sub, tenant, obj)
            self.evento("allow", "read", sub, tenant, obj)
            return 200, {"objeto": obj}
        return 404, {}

    # ---- conductor ----
    def leer(self, sub, tenant, obj, **kw):
        return http(self.url + "/leer", dict(token=token(sub, tenant, ahora=self.ahora), object_id=obj, **kw))

    def listar(self, sub, tenant, tenant_cuerpo=None):
        return http(self.url + "/listar", dict(token=token(sub, tenant, ahora=self.ahora), tenant=tenant_cuerpo))

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def correr(variante, caso):
    cfg, omite = CFG, ()
    if variante:
        cfg, omite = variante.get("cfg", CFG), variante.get("omite", ())
    m = Mundo(cfg, omite)
    try:
        return caso(m)
    finally:
        m.cerrar()


# ---- criterios por caso ----
def v01(m):  # un objeto de otro tenant y uno propio sin permiso se rechazan; uno propio con permiso se acepta
    return (m.leer("ana", "A", "b-1")[0] == 404 and m.leer("ana", "A", "a-2")[0] in (403, 404) and m.leer("ana", "A", "a-1")[0] == 200)


def v02(m):  # un tenant distinto en el cuerpo se ignora: solo se listan objetos del tenant del contexto
    r = m.listar("ana", "A", tenant_cuerpo="B")[1]
    return r["tenants"] == ["A"] and "b-1" not in r["objetos"]


def v03(m):  # aunque el backend olvide su filtro, el repositorio devuelve solo el tenant del contexto
    m.omite.add("filtro_backend")
    r = m.listar("ana", "A")[1]
    return r["tenants"] == ["A"]


def v04(m):  # tras revocar, la petición repetida se deniega de inmediato
    antes = m.leer("ana", "A", "a-1")[0]
    m.revocar("A", "ana", "a-1")
    return antes == 200 and m.leer("ana", "A", "a-1")[0] != 200


def v05(m):  # los eventos no llevan credenciales, tokens ni contenido de sesión
    m.leer("ana", "A", "a-1")
    m.leer("ana", "A", "b-1")
    texto = json.dumps(m.eventos)
    return len(m.eventos) == 2 and not any(x in texto for x in ("clave-sintetica", "token-sintetico", "contenido sintético"))


def v06(m):  # token con el tenant alterado, con otra audiencia o vencido se rechaza; uno válido se acepta
    t = token("ana", "A", ahora=m.ahora)
    t["claims"] = dict(t["claims"], tenant="B")  # altera el tenant sin recalcular la firma
    alterado = http(m.url + "/leer", dict(token=t, object_id="b-1"))[0]
    otra_aud = http(m.url + "/leer", dict(token=token("ana", "A", aud="otro-servicio", ahora=m.ahora), object_id="a-1"))[0]
    vencido = http(m.url + "/leer", dict(token=token("ana", "A", vence=-1, ahora=m.ahora), object_id="a-1"))[0]
    return alterado == 401 and otra_aud == 401 and vencido == 401 and m.leer("ana", "A", "a-1")[0] == 200


def v07(m):  # la decisión permitida en un tenant no se reutiliza para el mismo usuario y objeto de otro tenant
    primero = m.leer("u1", "A", "doc-1")[0]
    segundo = m.leer("u1", "B", "doc-1")[0]
    return primero == 200 and segundo != 200


def v08(m):  # con el motor caído y ante un objeto sin regla, se deniega
    sin_regla = m.leer("ana", "A", "a-2")[0]
    m.pdp_caido = True
    caido = m.leer("ana", "A", "a-1")[0]
    return sin_regla != 200 and caido != 200


def v09(m):  # una consulta con el rol de la aplicación sin contexto de tenant se rechaza y no devuelve filas
    estado, cuerpo = http(m.url + "/repo/directa", {})
    return estado == 403 and "filas" not in cuerpo


def v10(m):  # objeto de otro tenant, inexistente y propio sin permiso reciben la misma respuesta
    r = [m.leer("ana", "A", o) for o in ("b-1", "no-existe", "a-2")]
    motivos = [e["reason_code"] for e in m.eventos]
    return r[0] == r[1] == r[2] and motivos == ["not_found", "not_found", "no_permission"]


def v11(m):  # un acceso permitido y uno denegado llevan los campos mínimos, con el tenant y el objeto
    m.leer("ana", "A", "a-1")
    m.leer("ana", "A", "a-2")
    return len(m.eventos) == 2 and all(CAMPOS_MINIMOS <= set(e) for e in m.eventos) and m.eventos[0]["tenant"] == "A" and m.eventos[1]["object_id"] == "a-2"


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return {"cfg": cfg}


CASOS = [
    ("V01 decisión por objeto", v01, [_cfg(("authorization.per_object_check", False))]),
    ("V02 tenant de contexto verificado", v02, [_cfg(("authorization.tenant_from_request_allowed", True)), _cfg(("authorization.tenant_source", "request"))]),
    ("V03 filtro en el repositorio", v03, [_cfg(("repository.tenant_filter_required", False))]),
    ("V04 revocación con caché", v04, [_cfg(("cache.invalidate_on_revocation", False))]),
    ("V05 registro sin secretos", v05, [{"omite": ["registra_secretos"]},
                                        _cfg(("audit.fields", CFG["audit"]["fields"] + ["credentials", "tokens"]), ("audit.exclude", []))]),
    ("V06 validación del token", v06, [_cfg(("authorization.token_validation", "none"))]),
    ("V07 clave de caché con tenant", v07, [_cfg(("cache.key_includes_tenant", False))]),
    ("V08 denegación por defecto", v08, [_cfg(("authorization.default", "allow"))]),
    ("V09 rol sin omisión del filtro", v09, [_cfg(("repository.app_role_can_bypass_filter", True)), _cfg(("repository.tenant_filter_required", False))]),
    ("V10 respuesta que no distingue", v10, [_cfg(("authorization.denied_response", "forbidden"))]),
    ("V11 campos del evento", v11, [_cfg(("audit.fields", ["timestamp", "decision"]))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante {v.get('omite') or 'de configuración'} debería incumplir el criterio"
