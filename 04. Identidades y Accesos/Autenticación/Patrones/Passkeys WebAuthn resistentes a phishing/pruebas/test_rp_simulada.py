"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, credenciales, firmas y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V11 contra una RELYING PARTY SIMULADA que escucha en 127.0.0.1, lee sus
valores de config.yaml y se prueba con variantes defectuosas (un valor relajado de config.yaml o una comprobación omitida). La
«aserción» es un registro JSON con desafío, origen, hash del RP ID, banderas UP y UV, contador y una firma que es un HMAC-SHA256
con una clave sintética compartida (NO es ECDSA ni el formato de WebAuthn; solo permite comprobar que la firma cubre los campos).
La cookie es la cadena que la simulada compone con los atributos de config.yaml y el reloj es un número que la prueba mueve. No
se prueba un navegador, un autenticador, la criptografía de WebAuthn ni el análisis de clientDataJSON y authenticatorData.
Siguen manuales: la ceremonia real con un navegador y un autenticador (V01 a V03 y V08), los atributos de la cookie tal como los
envía el servidor real (V04 y V09), el generador de números aleatorios real (V06) y el registro real (V05 y V10).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_rp_simulada.py -v
"""
import copy
import hashlib
import hmac
import json
import secrets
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
ORIGEN, RP_ID = "https://rp.example.invalid", "rp.example.invalid"
HASH_RP = hashlib.sha256(RP_ID.encode()).hexdigest()
CLAVE = b"clave-sintetica-de-laboratorio"
CAMPOS_MINIMOS = {"timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "auth_method"}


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


def firmar(a):
    msg = "|".join(str(a[k]) for k in ("challenge", "origin", "rp_hash", "up", "uv", "counter"))
    return hmac.new(CLAVE, msg.encode(), hashlib.sha256).hexdigest()


class Mundo:
    """Relying Party simulada. `cfg` es config.yaml o una variante; `omite` son comprobaciones que no hace."""

    def __init__(self, cfg=None, omite=()):
        self.cfg, self.omite, self.ahora = cfg or CFG, set(omite), AHORA
        self.desafios, self.contadores, self.sesiones, self.eventos = {}, {"cred-1": 0}, set(), []
        self.srv = servir(self.atender)
        self.url = f"http://127.0.0.1:{self.srv.server_port}"

    def evento(self, decision, motivo, sid=None):
        a = self.cfg["audit"]
        valores = {"timestamp": self.ahora, "correlation_id": f"c-{len(self.eventos) + 1}", "subject_ref": "usuario-1", "decision": decision,
                   "reason_code": motivo, "policy_version": "p1", "auth_method": "webauthn", "credentials": "firma-sintetica-x7Q",
                   "tokens": "token-sintetico", "session_contents": "contenido sintético", "session_ids": sid or "sid-sintetico"}
        ev = {k: v for k, v in valores.items() if k in a["fields"]}
        if "registra_secretos" in self.omite:
            ev.update(credentials=valores["credentials"], tokens=valores["tokens"], session_ids=valores["session_ids"])
        else:
            ev = {k: v for k, v in ev.items() if k not in a["exclude"]}
        self.eventos.append(ev)

    def rechazo(self, motivo):
        self.evento("deny", motivo)
        return 401, {"error": "autenticacion_fallida"} if self.cfg["webauthn"]["generic_error_to_user"] else {"error": motivo}

    def atender(self, ruta, d):
        w, s = self.cfg["webauthn"], self.cfg["session"]
        if ruta == "/desafio":
            valor = secrets.token_bytes(w["challenge_bytes_min"]).hex()
            self.desafios[valor] = self.ahora
            return 200, {"challenge": valor}
        if ruta != "/aserto":
            return 404, {}
        emitido = self.desafios.get(d["challenge"])
        if emitido is None:
            return self.rechazo("unknown_challenge")
        if w["challenge_single_use"]:
            del self.desafios[d["challenge"]]
        if self.ahora - emitido > w["challenge_ttl_seconds"]:
            return self.rechazo("challenge_expired")
        exacto = d["origin"] == ORIGEN
        if not (exacto or (not w["allowed_origins_explicit"]) or (w["wildcard_origin_allowed"] and d["origin"].endswith("." + RP_ID))):
            return self.rechazo("bad_origin")
        if "no_rpid" not in self.omite and d["rp_hash"] != HASH_RP:
            return self.rechazo("bad_rp_id")
        if not hmac.compare_digest(d["firma"], firmar(d)):
            return self.rechazo("bad_signature")
        if not d["up"]:
            return self.rechazo("no_user_presence")
        if d["accion"] == "sensible" and w["user_verification"] in ("required", "required-if-policy") and not d["uv"]:
            return self.rechazo("no_user_verification")
        previo = self.contadores[d["credencial"]]
        if (d["counter"] or previo) and d["counter"] <= previo and w["signcount_regression"] == "reject-and-log":
            return self.rechazo("signcount_regression")
        self.contadores[d["credencial"]] = d["counter"]
        sid = d.get("sesion_previa") if not s["rotate_on_auth"] and d.get("sesion_previa") else secrets.token_hex(16)
        self.sesiones.add(sid)
        self.evento("allow", "authenticated", sid)
        cookie = f"sid={sid}"
        for flag, texto in (("cookie_secure", "Secure"), ("cookie_httponly", "HttpOnly")):
            if s[flag]:
                cookie += f"; {texto}"
        if s["cookie_samesite"]:
            cookie += f"; SameSite={s['cookie_samesite']}"
        return 200, {"set_cookie": cookie, "sid": sid}

    # ---- conductor (hace de navegador y autenticador) ----
    def desafio(self):
        return http(self.url + "/desafio", {})[1]["challenge"]

    def aserto(self, challenge=None, origin=ORIGEN, rp_hash=HASH_RP, up=True, uv=True, counter=None, accion="normal", sesion_previa=None, firma_mala=False):
        a = dict(challenge=challenge or self.desafio(), origin=origin, rp_hash=rp_hash, up=up, uv=uv,
                 counter=self.contadores["cred-1"] + 1 if counter is None else counter, accion=accion, credencial="cred-1", sesion_previa=sesion_previa)
        a["firma"] = "0" * 64 if firma_mala else firmar(a)
        return a

    def enviar(self, a):
        return http(self.url + "/aserto", a)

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
def v01(m):  # reenviar una aserción usada y presentar un desafío que no se emitió se rechazan; una aserción nueva se acepta
    a = m.aserto(counter=0)  # contador en cero (autenticador sin contador): la repetición solo la detiene el desafío
    primera = m.enviar(a)[0]
    reenvio = m.enviar(a)[0]
    ajeno = m.enviar(m.aserto(challenge="ab" * 16, counter=0))[0]
    return primera == 200 and reenvio == 401 and ajeno == 401 and m.enviar(m.aserto(counter=0))[0] == 200


def v02(m):  # otro origen, un subdominio no esperado y otro rpIdHash se rechazan; el esperado se acepta
    malos = [m.aserto(origin="https://rp-falso.example.invalid"), m.aserto(origin="https://evil." + RP_ID),
             m.aserto(rp_hash=hashlib.sha256(b"otro.example.invalid").hexdigest())]
    return all(m.enviar(a)[0] == 401 for a in malos) and m.enviar(m.aserto())[0] == 200


def v03(m):  # sin UV se rechaza en una acción sensible y se acepta en una normal; sin UP se rechaza siempre
    return (m.enviar(m.aserto(uv=False, accion="sensible"))[0] == 401 and m.enviar(m.aserto(uv=False, accion="normal"))[0] == 200
            and m.enviar(m.aserto(up=False, accion="normal"))[0] == 401 and m.enviar(m.aserto(accion="sensible"))[0] == 200)


def v04(m):  # la cookie lleva Secure, HttpOnly y SameSite explícito
    c = m.enviar(m.aserto())[1]["set_cookie"]
    return "Secure" in c and "HttpOnly" in c and ("SameSite=Strict" in c or "SameSite=Lax" in c)


def v05(m):  # los eventos no llevan credenciales, tokens ni identificadores de sesión
    m.enviar(m.aserto())
    m.enviar(m.aserto(origin="https://rp-falso.example.invalid"))
    texto = json.dumps(m.eventos)
    return len(m.eventos) == 2 and not any(x in texto for x in ("firma-sintetica", "token-sintetico", "sid-sintetico", "contenido sintético")) \
        and not any(e.get("session_ids") for e in m.eventos)


def v06(m):  # los desafíos tienen al menos 16 bytes y no se repiten
    ds = [m.desafio() for _ in range(20)]
    return all(len(bytes.fromhex(d)) >= 16 for d in ds) and len(set(ds)) == 20


def v07(m):  # un desafío vencido se rechaza; uno vigente se acepta
    a = m.aserto()
    m.ahora += CFG["webauthn"]["challenge_ttl_seconds"] + 1
    vencido = m.enviar(a)[0]
    return vencido == 401 and m.enviar(m.aserto())[0] == 200


def v08(m):  # un contador que no crece se rechaza y se registra; uno mayor se acepta
    ceros = m.enviar(m.aserto(counter=0))[0] == 200 and m.enviar(m.aserto(counter=0))[0] == 200  # ambos en cero: autenticador sin contador
    primera = m.enviar(m.aserto(counter=5))[0]
    igual = m.enviar(m.aserto(counter=5))[0]
    menor = m.enviar(m.aserto(counter=3))[0]
    return ceros and primera == 200 and igual == 401 and menor == 401 and sum(e["reason_code"] == "signcount_regression" for e in m.eventos) == 2 \
        and m.enviar(m.aserto(counter=6))[0] == 200


def v09(m):  # el identificador de sesión cambia al autenticar y la sesión anónima previa no se reutiliza
    r = m.enviar(m.aserto(sesion_previa="anonima-1"))[1]
    return r["sid"] != "anonima-1" and "anonima-1" not in m.sesiones


def v10(m):  # una decisión aceptada y una rechazada llevan los campos mínimos
    m.enviar(m.aserto())
    m.enviar(m.aserto(origin="https://rp-falso.example.invalid"))
    return len(m.eventos) == 2 and all(CAMPOS_MINIMOS <= set(e) for e in m.eventos) and {e["decision"] for e in m.eventos} == {"allow", "deny"}


def v11(m):  # origen, desafío y contador malos devuelven el mismo mensaje y el motivo queda en el registro
    m.enviar(m.aserto(counter=5))
    r1 = m.enviar(m.aserto(origin="https://rp-falso.example.invalid"))[1]
    r2 = m.enviar(m.aserto(challenge="ab" * 16))[1]
    r3 = m.enviar(m.aserto(counter=2))[1]
    return r1 == r2 == r3 == {"error": "autenticacion_fallida"} and {e["reason_code"] for e in m.eventos if e["decision"] == "deny"} == {"bad_origin", "unknown_challenge", "signcount_regression"}


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return {"cfg": cfg}


CASOS = [
    ("V01 desafío de un solo uso", v01, [_cfg(("webauthn.challenge_single_use", False))]),
    ("V02 origen y rpId", v02, [_cfg(("webauthn.wildcard_origin_allowed", True)), _cfg(("webauthn.allowed_origins_explicit", False)), {"omite": ["no_rpid"]}]),
    ("V03 verificación de usuario", v03, [_cfg(("webauthn.user_verification", "discouraged"))]),
    ("V04 cookie de sesión", v04, [_cfg(("session.cookie_secure", False)), _cfg(("session.cookie_httponly", False)), _cfg(("session.cookie_samesite", None))]),
    ("V05 registro sin secretos", v05, [{"omite": ["registra_secretos"]}, _cfg(("audit.fields", CFG["audit"]["fields"] + ["credentials", "tokens", "session_ids"]), ("audit.exclude", []))]),
    ("V06 longitud del desafío", v06, [_cfg(("webauthn.challenge_bytes_min", 4))]),
    ("V07 vigencia del desafío", v07, [_cfg(("webauthn.challenge_ttl_seconds", 10 ** 6))]),
    ("V08 contador de firmas", v08, [_cfg(("webauthn.signcount_regression", "ignore"))]),
    ("V09 sesión nueva", v09, [_cfg(("session.rotate_on_auth", False))]),
    ("V10 campos del evento", v10, [_cfg(("audit.fields", ["timestamp", "decision"]))]),
    ("V11 error genérico", v11, [_cfg(("webauthn.generic_error_to_user", False))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante {v.get('omite') or 'de configuración'} debería incumplir el criterio"
