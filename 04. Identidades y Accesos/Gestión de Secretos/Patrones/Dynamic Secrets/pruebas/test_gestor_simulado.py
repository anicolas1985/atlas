"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, identidades, tokens, credenciales y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V10 contra un GESTOR DE SECRETOS y una BASE DE DATOS SIMULADOS que
escuchan en 127.0.0.1 y leen sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml o
una comprobación omitida). El token de la carga es un registro JSON con emisor, audiencia, sujeto y vencimiento (sin firma), la
base guarda sus usuarios, permisos y sesiones en memoria, el canal cifrado es un indicador de la solicitud y el reloj es un
número que la prueba mueve: no se espera tiempo real. La base simulada no valida ventanas de validez, así que la credencial
solo deja de servir si el gestor la revoca (la situación que describe la hoja de Secrets Management de OWASP). No se prueba
Vault, ni una base real, ni la validación de una firma de token. Siguen manuales: la creación y revocación reales de usuarios
en una base (V02, V03 y V04), el TLS real (V06), la validación de una firma de token (V01) y el almacén y el SIEM reales
(V05 y V08).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_gestor_simulado.py -v
"""
import copy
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
EMISOR, AUDIENCIA = "https://idp.example.invalid", "gestor-secretos"
ROLES = {"app-readonly": {"SELECT"}, "app-admin": {"SELECT", "INSERT", "DELETE"}}
ROL_DE = {"app-a": "app-readonly"}  # el rol que corresponde a cada aplicación
CAMPOS_MINIMOS = {"timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"}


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


class Mundo:
    """Gestor de secretos y base de datos simulados. `cfg` es config.yaml o una variante; `omite` son comprobaciones que no hace."""

    def __init__(self, cfg=None, omite=()):
        self.cfg, self.omite, self.ahora = cfg or CFG, set(omite), AHORA
        self.leases, self.usuarios, self.sesiones, self.eventos, self.alertas = {}, {}, [], [], []
        self.base_falla = False
        self.gestor, self.base = servir(self.atender_gestor), servir(self.atender_base)
        self.url_g, self.url_b = (f"http://127.0.0.1:{s.server_port}" for s in (self.gestor, self.base))

    def token(self, sub="app-a", emisor=EMISOR, aud=AUDIENCIA, vence=3600):
        return dict(iss=emisor, aud=aud, sub=sub, exp=self.ahora + vence)

    # ---- base ----
    def atender_base(self, ruta, d):
        if ruta == "/conectar":
            if self.cfg["dynsec"]["require_tls"] and not d.get("tls"):
                return 400, {"error": "tls"}
            u = self.usuarios.get(d["usuario"])
            if u is None or u["clave"] != d["clave"]:
                return 401, {"error": "credencial"}
            self.sesiones.append(dict(usuario=d["usuario"]))
            return 200, {"sesion": len(self.sesiones)}
        if ruta == "/ejecutar":
            u = self.usuarios.get(d["usuario"])
            if u is None:
                return 401, {"error": "credencial"}
            return (200, {}) if d["operacion"] in u["permisos"] else (403, {"error": "permiso"})
        if ruta == "/revocar":
            if self.base_falla:
                return 503, {"error": "no_disponible"}
            self.usuarios.pop(d["usuario"], None)
            self.sesiones = [s for s in self.sesiones if s["usuario"] != d["usuario"]]
            return 200, {}
        return 404, {}

    # ---- registro ----
    def evento(self, decision, motivo, sub="-"):
        a = self.cfg["audit"]
        valores = {"timestamp": self.ahora, "correlation_id": f"c-{len(self.eventos) + 1}", "subject_ref": sub, "decision": decision,
                   "reason_code": motivo, "policy_version": "p1", "credentials": "clave-sintetica-x7Q", "tokens": "token-sintetico",
                   "session_contents": "contenido sintético"}
        ev = {k: v for k, v in valores.items() if k in a["fields"]}
        if "registra_credenciales" in self.omite:
            ev.update(credentials=valores["credentials"], tokens=valores["tokens"])
        else:
            ev = {k: v for k, v in ev.items() if k not in a["exclude"]}
        self.eventos.append(ev)

    # ---- gestor ----
    def rechazo(self, motivo, estado=403, sub="-"):
        self.evento("deny", motivo, sub)
        return estado, {"error": "solicitud_rechazada"} if self.cfg["dynsec"]["generic_error_to_user"] else {"error": motivo}

    def validar(self, t):
        """Devuelve el motivo del rechazo o None. Con `identity_validation` relajado no comprueba nada."""
        if self.cfg["dynsec"]["identity_validation"] != "issuer-audience-expiry-role":
            return None
        if t["iss"] != EMISOR:
            return "bad_issuer"
        if t["aud"] != AUDIENCIA:
            return "bad_audience"
        if t["exp"] <= self.ahora:
            return "expired"
        return None

    def atender_gestor(self, ruta, d):
        ds = self.cfg["dynsec"]
        if ds["require_tls"] and not d.get("tls"):
            return self.rechazo("tls_required", 400)
        if ruta == "/credencial":
            motivo = self.validar(d["token"])
            if motivo:
                return self.rechazo(motivo, 401, d["token"]["sub"])
            sub = d["token"]["sub"]
            if ds["db_role"] == "least-privilege" and d["rol"] != ROL_DE.get(sub):
                return self.rechazo("role_not_allowed", 403, sub)
            rol = ROL_DE[sub] if ds["db_role"] == "least-privilege" else d["rol"]
            lid = f"lease-{len(self.leases) + 1}"
            usuario, clave = f"v-{lid}", f"clave-{lid}-x7Q"
            self.usuarios[usuario] = dict(clave=clave, permisos=set(ROLES[rol]))
            self.leases[lid] = dict(sub=sub, usuario=usuario, expira=self.ahora + ds["lease_seconds"], estado="activo")
            self.evento("allow", "issued", sub)
            return 200, {"lease": lid, "usuario": usuario, "clave": clave}
        if ruta == "/renovar":
            if ds["renew_requires_valid_identity"]:
                motivo = self.validar(d["token"])
                if motivo:
                    return self.rechazo(motivo, 401, d["token"]["sub"])
            l = self.leases[d["lease"]]
            l["expira"] = self.ahora + ds["lease_seconds"]
            self.evento("allow", "renewed", l["sub"])
            return 200, {"expira": l["expira"]}
        return 404, {}

    def avanzar(self, segundos):
        self.ahora += segundos
        for lid, l in self.leases.items():
            if l["estado"] != "activo" or l["expira"] > self.ahora or self.cfg["dynsec"]["revocation"] != "on-expiry":
                continue
            est, _ = http(self.url_b + "/revocar", dict(usuario=l["usuario"]))
            if est == 200:
                l["estado"] = "revocado"
                self.evento("allow", "revoked", l["sub"])
            else:
                l["estado"] = "no_revocado"
                if self.cfg["dynsec"]["alert_on_revocation_failure"]:
                    self.alertas.append(dict(lease=lid, motivo="revocation_failed"))
                self.evento("deny", "revocation_failed", l["sub"])

    # ---- conductor ----
    def pedir(self, token=None, rol="app-readonly", tls=True):
        return http(self.url_g + "/credencial", dict(token=token or self.token(), rol=rol, tls=tls))

    def conectar(self, cred, tls=True):
        return http(self.url_b + "/conectar", dict(usuario=cred["usuario"], clave=cred["clave"], tls=tls))

    def ejecutar(self, cred, operacion):
        return http(self.url_b + "/ejecutar", dict(usuario=cred["usuario"], operacion=operacion))[0]

    def cerrar(self):
        for s in (self.gestor, self.base):
            s.shutdown()
            s.server_close()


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
def v01(m):  # otra audiencia, otro emisor y un token vencido se rechazan; uno válido se acepta
    malos = [m.token(aud="otro-servicio"), m.token(emisor="https://idp-falso.invalid"), m.token(vence=-1)]
    return all(m.pedir(t)[0] == 401 for t in malos) and m.pedir()[0] == 200


def v02(m):  # un rol ajeno se rechaza; con el propio, la base permite lo del rol y rechaza lo que no
    ajeno = m.pedir(rol="app-admin")
    cred = m.pedir()[1]
    return ajeno[0] == 403 and m.ejecutar(cred, "SELECT") == 200 and m.ejecutar(cred, "DELETE") == 403


def v03(m):  # pasado el lease, la credencial ya no conecta
    cred = m.pedir()[1]
    antes = m.conectar(cred)[0]
    m.avanzar(CFG["dynsec"]["lease_seconds"] + 1)
    return antes == 200 and m.conectar(cred)[0] == 401


def v04(m):  # al vencer el lease se revoca la credencial y se cierra la sesión abierta
    cred = m.pedir()[1]
    m.conectar(cred)
    m.avanzar(CFG["dynsec"]["lease_seconds"] + 1)
    return not m.sesiones and cred["usuario"] not in m.usuarios and m.leases["lease-1"]["estado"] == "revocado"


def v05(m):  # los eventos no llevan credenciales, tokens ni contenido de sesión
    cred = m.pedir()[1]
    m.pedir(m.token(aud="otro"))
    m.avanzar(CFG["dynsec"]["lease_seconds"] + 1)
    texto = json.dumps(m.eventos)
    return len(m.eventos) >= 3 and not any(x in texto for x in (cred["clave"], "clave-sintetica", "token-sintetico", "contenido sintético"))


def v06(m):  # sin TLS se rechaza la entrega y la conexión; con TLS se aceptan
    sin_tls = m.pedir(tls=False)
    cred = m.pedir()[1]
    return sin_tls[0] == 400 and m.conectar(cred, tls=False)[0] == 400 and m.conectar(cred)[0] == 200


def v07(m):  # un token vencido no renueva; uno válido sí
    lid = m.pedir()[1]["lease"]
    vencido = http(m.url_g + "/renovar", dict(lease=lid, token=m.token(vence=-1), tls=True))
    valido = http(m.url_g + "/renovar", dict(lease=lid, token=m.token(), tls=True))
    return vencido[0] == 401 and valido[0] == 200


def v08(m):  # emisión, rechazo y revocación llevan los campos mínimos
    m.pedir()
    m.pedir(m.token(aud="otro"))
    m.avanzar(CFG["dynsec"]["lease_seconds"] + 1)
    return len(m.eventos) >= 3 and all(CAMPOS_MINIMOS <= set(e) for e in m.eventos) and {"allow", "deny"} <= {e["decision"] for e in m.eventos}


def v09(m):  # audiencia, emisor y rol ajeno devuelven el mismo mensaje y el motivo queda en el registro
    r1 = m.pedir(m.token(aud="otro"))[1]
    r2 = m.pedir(m.token(emisor="https://idp-falso.invalid"))[1]
    r3 = m.pedir(rol="app-admin")[1]
    return r1 == r2 == r3 == {"error": "solicitud_rechazada"} and len({e["reason_code"] for e in m.eventos}) == 3


def v10(m):  # si la base no confirma la revocación, hay alerta y la credencial queda como no revocada
    m.pedir()
    m.base_falla = True
    m.avanzar(CFG["dynsec"]["lease_seconds"] + 1)
    return m.leases["lease-1"]["estado"] == "no_revocado" and len(m.alertas) == 1


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return {"cfg": cfg}


CASOS = [
    ("V01 identidad de la carga", v01, [_cfg(("dynsec.identity_validation", "none"))]),
    ("V02 rol de mínimo privilegio", v02, [_cfg(("dynsec.db_role", "broad"))]),
    ("V03 lease vencido", v03, [_cfg(("dynsec.revocation", "none")), _cfg(("dynsec.lease_seconds", 10 ** 6))]),
    ("V04 revocación al expirar", v04, [_cfg(("dynsec.revocation", "none"))]),
    ("V05 registro sin credenciales", v05, [{"omite": ["registra_credenciales"]},
                                            _cfg(("audit.fields", CFG["audit"]["fields"] + ["credentials", "tokens"]), ("audit.exclude", []))]),
    ("V06 canal cifrado", v06, [_cfg(("dynsec.require_tls", False))]),
    ("V07 renovación con identidad válida", v07, [_cfg(("dynsec.renew_requires_valid_identity", False))]),
    ("V08 campos del evento", v08, [_cfg(("audit.fields", ["timestamp", "decision"]))]),
    ("V09 error genérico", v09, [_cfg(("dynsec.generic_error_to_user", False))]),
    ("V10 alerta de revocación fallida", v10, [_cfg(("dynsec.alert_on_revocation_failure", False))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante {v.get('omite') or 'de configuración'} debería incumplir el criterio"
