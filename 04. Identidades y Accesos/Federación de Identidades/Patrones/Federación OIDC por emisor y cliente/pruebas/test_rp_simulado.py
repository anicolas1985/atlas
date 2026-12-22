"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, tokens, claves y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra una RELYING PARTY y tres EMISORES OIDC SIMULADOS que
escuchan en 127.0.0.1 y leen sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml o una
comprobación omitida). Los tokens son estructuras sintéticas firmadas con HMAC y un JWKS simulado (no son JWT reales, no hay
cifrado ni descubrimiento); la autenticación de la persona se abstrae con un parámetro y el reloj es un número que la prueba
mueve: no se espera tiempo real. No se prueba ningún proveedor de identidad ni producto real. Siguen manuales: el
comportamiento de un emisor real ante cada caso (V02, V03, V09), la rotación de claves y el SIEM real (V06 y V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_rp_simulado.py -v
"""
import base64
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
IDP, IDP2, MAL = "https://idp.lab.example", "https://idp2.lab.example", "https://idp.lab.example.evil.invalid"
RETORNO = "https://rp.example.invalid/cb"
CLIENTES = {IDP: "rp-en-idp", IDP2: "rp-en-idp2", MAL: "rp-en-mal"}  # client_id registrado en cada emisor
CLAVES = {IDP: b"clave-sintetica-idp", IDP2: b"clave-sintetica-idp2", MAL: b"clave-sintetica-mal"}
PERSONAS = {"alicia": {"sub": "s-100", "email": "persona@example.invalid"}, "mallory": {"sub": "s-666", "email": "persona@example.invalid"},
            "bruno": {"sub": "s-200", "email": "bruno@example.invalid"}}


def b64(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def deb64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def firmar(claims, clave, kid="k1", extra=None):
    cuerpo = b64(json.dumps({"alg": "HS256", "kid": kid, **(extra or {})}).encode()) + "." + b64(json.dumps(claims).encode())
    return cuerpo + "." + hmac.new(clave, cuerpo.encode(), hashlib.sha256).hexdigest()


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def http(metodo, url, cabeceras=None, datos=None):
    cuerpo = urllib.parse.urlencode(datos).encode() if datos is not None else None
    req = urllib.request.Request(url, data=cuerpo, method=metodo, headers=cabeceras or {})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read()), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read()), dict(e.headers)


def servir(atender):
    class H(BaseHTTPRequestHandler):
        def _go(self):
            largo = int(self.headers.get("Content-Length", 0))
            datos = dict(urllib.parse.parse_qsl(self.rfile.read(largo).decode())) if largo else {}
            ruta = urllib.parse.urlparse(self.path)
            estado, cuerpo, cab = atender(self.command, ruta.path, dict(urllib.parse.parse_qsl(ruta.query)), datos, {k.lower(): v for k, v in self.headers.items()})
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            for k, v in (cab or {}).items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        do_GET = do_POST = _go

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


class Emisor:
    """Emisor OIDC simulado. `defecto` hace que emita un token defectuoso: aud, exp, iss, nonce, firma, jku o exp_dentro."""

    def __init__(self, mundo, issuer):
        self.mundo, self.issuer, self.codigos, self.defecto = mundo, issuer, {}, None
        self.tokens_recibidos = []  # códigos que llegaron a su token endpoint
        self.srv = servir(self.atender)
        self.url = f"http://127.0.0.1:{self.srv.server_port}"

    def atender(self, metodo, ruta, q, f, cab):
        oidc, ahora = self.mundo.cfg["oidc"], self.mundo.ahora
        if ruta == "/jwks":
            return 200, {"keys": {"k1": CLAVES[self.issuer].decode()}}, {}
        if ruta == "/authorize":
            if q.get("client_id") != CLIENTES[self.issuer]:
                return 400, {"error": "invalid_client"}, {}
            ok = q.get("redirect_uri") == RETORNO if oidc["redirect_match"] == "exact" else q.get("redirect_uri", "").startswith(RETORNO)
            if not ok:
                return 400, {"error": "invalid_redirect_uri"}, {}
            cod = f"cod-{len(self.codigos) + 1}-{self.issuer[8:12]}"
            self.codigos[cod] = dict(challenge=q.get("code_challenge"), metodo=q.get("code_challenge_method"), nonce=q.get("nonce"), usado=False,
                                     emitido=ahora, retorno=q.get("redirect_uri"), persona=PERSONAS[q.get("login_hint", "alicia")])
            return 200, {"code": cod, "state": q.get("state"), "iss": self.issuer}, {}
        if ruta == "/token":
            self.tokens_recibidos.append((f.get("code"), f.get("code_verifier")))
            c = self.codigos.get(f.get("code"))
            if c is None or f.get("client_id") != CLIENTES[self.issuer] or f.get("redirect_uri") != c["retorno"]:
                return 400, {"error": "invalid_grant"}, {}
            if oidc["code_single_use"] and c["usado"]:
                return 400, {"error": "invalid_grant"}, {}
            if ahora - c["emitido"] > oidc["code_max_lifetime_seconds"]:
                return 400, {"error": "invalid_grant"}, {}
            if c["challenge"]:
                v = f.get("code_verifier", "")
                if c["metodo"] != "S256" or b64(hashlib.sha256(v.encode()).digest()) != c["challenge"]:
                    return 400, {"error": "invalid_grant"}, {}
            elif f.get("code_verifier"):
                return 400, {"error": "invalid_grant"}, {}  # degradación: verificador sin code_challenge previo
            c["usado"] = True
            return 200, {"id_token": self.emitir(c)}, {}
        return 404, {}, {}

    def emitir(self, c):
        d, a = self.defecto, self.mundo.ahora
        p = c["persona"]
        claims = {"iss": self.issuer, "aud": CLIENTES[self.issuer], "sub": p["sub"], "email": p["email"], "nonce": c["nonce"], "exp": a + 300}
        extra, clave, kid = None, CLAVES[self.issuer], "k1"
        if d == "aud":
            claims["aud"] = "otro-cliente"
        elif d == "exp":
            claims["exp"] = a - 4000
        elif d == "iss":
            claims["iss"] = "https://otro.lab.example"
        elif d == "nonce":
            claims["nonce"] = "nonce-de-otra-solicitud"
        elif d == "firma":
            clave = b"clave-del-atacante"
        elif d == "exp_dentro":
            claims["exp"] = a - 30
        elif d == "exp_fuera":
            claims["exp"] = a - 200
        elif d == "jku":  # firmado con la clave que publica el servidor del atacante, al que apunta el encabezado
            clave, extra = CLAVES[MAL], {"jku": self.mundo.mal_jwks_url}
        elif d == "kid":
            clave, kid = b"clave-del-atacante", "k9"
        return firmar(claims, clave, kid, extra)


class Mundo:
    """Relying Party (con su estado) y emisores simulados. `cfg` es config.yaml o una variante; `omite` son comprobaciones que no hace."""

    def __init__(self, cfg=None, omite=()):
        self.cfg, self.omite, self.ahora = cfg or CFG, set(omite), AHORA
        self.sesiones, self.eventos, self.cuentas, self.jwks_consultados = {}, [], {}, []
        self.emisores = {i: Emisor(self, i) for i in (IDP, IDP2, MAL)}
        self.mal_jwks_url = f"{self.emisores[MAL].url}/jwks"
        self.rp = servir(self.atender)
        self.url = f"http://127.0.0.1:{self.rp.server_port}"

    # ---- Relying Party ----
    def fallo(self, motivo, sid="-", detalle=None):
        self.evento(sid, "-", "deny", motivo, "-")
        cuerpo = {"error": "login_failed"}
        if not self.cfg["oidc"]["generic_error_to_user"]:
            cuerpo = {"error": motivo, "detalle": detalle or motivo}
        return 400, cuerpo, {}

    def evento(self, sid, sub, decision, motivo, issuer, extra=None):
        campos = {"timestamp": self.ahora, "correlation_id": sid, "subject_ref": sub, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "issuer": issuer}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]}
        if "registra_secretos" in self.omite and extra:
            ev.update(extra)
        self.eventos.append(ev)

    def atender(self, metodo, ruta, q, f, cab):
        oidc = self.cfg["oidc"]
        if ruta == "/login":
            iss = q.get("iss", "")
            if iss not in oidc["issuer_allowlist"] and not oidc["wildcard_issuer_allowed"]:
                return self.fallo("issuer_not_allowed", detalle=iss)
            sid = f"sid-{len(self.sesiones) + 1}"
            s = self.sesiones[sid] = dict(issuer=iss, state=f"st-{sid}", nonce=f"no-{sid}", verificador=f"ver-{sid}-" + "x" * 40, usado=False)
            par = dict(client_id=CLIENTES[iss], redirect_uri=RETORNO, nonce=s["nonce"], login_hint=q.get("user", "alicia"))
            if oidc["require_state"]:
                par["state"] = s["state"]
            if oidc["pkce"] == "S256":
                par["code_challenge"], par["code_challenge_method"] = b64(hashlib.sha256(s["verificador"].encode()).digest()), "S256"
            return 200, {"authorize": self.emisores[iss].url + "/authorize", "params": par}, {"Set-Cookie": f"sid={sid}"}
        if ruta == "/callback":
            sid = cab.get("cookie", "sid=").split("sid=")[-1]
            s = self.sesiones.get(sid)
            if s is None:
                return self.fallo("no_session")
            if oidc["require_state"] and (q.get("state") != s["state"] or s["usado"]):
                return self.fallo("state_mismatch", sid, "state")
            s["usado"] = True
            if oidc["mixup_defense"] == "issuer_in_response" and q.get("iss") != s["issuer"]:
                return self.fallo("issuer_mismatch", sid, "iss")
            iss = s["issuer"] if oidc["mixup_defense"] == "issuer_in_response" else q.get("iss", s["issuer"])
            if iss not in self.emisores:
                return self.fallo("issuer_unknown", sid)
            est, cuerpo, _ = http("POST", self.emisores[iss].url + "/token", datos=dict(
                code=q.get("code"), code_verifier=s["verificador"] if oidc["pkce"] == "S256" else "", client_id=CLIENTES[iss], redirect_uri=RETORNO))
            if est != 200:
                return self.fallo("token_request_failed", sid)
            return self.validar_token(cuerpo["id_token"], s, iss, sid, q)

    def validar_token(self, tk, s, iss, sid, q):
        oidc, val = self.cfg["oidc"], self.cfg["oidc"]["validate"]
        try:
            cab64, car64, firma = tk.split(".")
            cab, c = json.loads(deb64(cab64)), json.loads(deb64(car64))
        except ValueError:
            return self.fallo("malformed_token", sid)
        url_claves = self.emisores[iss].url + "/jwks"
        if oidc["follow_jku_header"] and cab.get("jku"):
            url_claves = cab["jku"]
        self.jwks_consultados.append(url_claves)
        claves = http("GET", url_claves)[1]["keys"]
        clave = claves.get(cab.get("kid"))
        if clave is None:
            return self.fallo("unknown_kid", sid, "kid")
        if "signature" in val and not hmac.compare_digest(hmac.new(clave.encode(), (cab64 + "." + car64).encode(), hashlib.sha256).hexdigest(), firma):
            return self.fallo("bad_signature", sid, "firma")
        if "iss" in val and c.get("iss") != iss:
            return self.fallo("bad_issuer", sid, "iss")
        if "aud" in val and c.get("aud") != CLIENTES[iss]:
            return self.fallo("bad_audience", sid, "aud")
        if "exp" in val and self.ahora >= c.get("exp", 0) + oidc["clock_skew_seconds"]:
            return self.fallo("expired", sid, "exp")
        if oidc["require_nonce"] and "nonce" in val and c.get("nonce") != s["nonce"]:
            return self.fallo("bad_nonce", sid, "nonce")
        al = self.cfg["account_link"]
        datos = {"issuer": c["iss"], "sub": c["sub"], "email": c.get("email")}
        clave_cuenta = (datos["email"],) if al["email_as_identity"] else tuple(datos[k] for k in al["key"])
        cuenta = self.cuentas.setdefault(clave_cuenta, f"cta-{len(self.cuentas) + 1}")
        self.evento(sid, c["sub"], "allow", "ok", c["iss"], {"id_token": tk, "code": q.get("code"), "session": sid})
        return 200, {"cuenta": cuenta}, {}

    # ---- conductor del navegador de laboratorio ----
    def login(self, iss=IDP, user="alicia", defecto=None):
        if iss in self.emisores:
            self.emisores[iss].defecto = defecto
        est, cuerpo, cab = http("GET", f"{self.url}/login?iss={urllib.parse.quote(iss)}&user={user}")
        if est != 200:
            return est, cuerpo, None
        cookie = cab["Set-Cookie"]
        est, aut, _ = http("GET", cuerpo["authorize"] + "?" + urllib.parse.urlencode(cuerpo["params"]))
        return est, aut, cookie

    def callback(self, cookie, code, state, iss, **extra):
        q = urllib.parse.urlencode({"code": code, "state": state, "iss": iss, **extra})
        return http("GET", f"{self.url}/callback?{q}", {"Cookie": cookie})

    def flujo(self, iss=IDP, user="alicia", defecto=None):
        est, aut, cookie = self.login(iss, user, defecto)
        if est != 200:
            return est, aut
        e, cuerpo, _ = self.callback(cookie, aut["code"], aut["state"], aut["iss"])
        return e, cuerpo

    def cerrar(self):
        for h in [self.rp] + [e.srv for e in self.emisores.values()]:
            h.shutdown()
            h.server_close()


def correr(variante, caso):
    cfg, omite = CFG, ()
    if variante:
        cfg, omite = variante.get("cfg", CFG), variante.get("omite", ())
    m = Mundo(cfg, omite)
    try:
        return caso(m)
    finally:
        m.cerrar()


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return {"cfg": cfg}


DOS_EMISORES = ("oidc.issuer_allowlist", [IDP, IDP2])
MIXUP = ("oidc.issuer_allowlist", [IDP, IDP2, MAL])


# ---- criterios por caso ----
def v01(m):  # emisor fuera de la lista, también uno parecido; el de la lista abre la sesión
    fuera = m.flujo(MAL)[0] == 400
    return fuera and m.flujo("https://idp.lab.example/")[0] == 400 and m.flujo(IDP)[0] == 200 and not m.emisores[MAL].tokens_recibidos


def v02(m):  # el emisor rechaza una dirección no registrada y otra con el mismo prefijo
    q = dict(client_id=CLIENTES[IDP], state="s", nonce="n", code_challenge="c", code_challenge_method="S256")
    malas = [http("GET", m.emisores[IDP].url + "/authorize?" + urllib.parse.urlencode({**q, "redirect_uri": r}))[0]
             for r in ("https://atacante.example.invalid/cb", RETORNO + ".evil.invalid")]
    buena = http("GET", m.emisores[IDP].url + "/authorize?" + urllib.parse.urlencode({**q, "redirect_uri": RETORNO}))[0]
    return malas == [400, 400] and buena == 200


def v03_verificador(m):  # canje sin verificador y con verificador incorrecto; la RP envía S256 y el canje correcto funciona
    est, aut, cookie = m.login()
    e = m.emisores[IDP]
    robado = lambda v: http("POST", e.url + "/token", datos=dict(code=aut["code"], code_verifier=v, client_id=CLIENTES[IDP], redirect_uri=RETORNO))[0]
    sin, mal = robado(""), robado("verificador-incorrecto")
    return sin == 400 and mal == 400 and m.callback(cookie, aut["code"], aut["state"], aut["iss"])[0] == 200


def v03_sin_challenge(m):  # la solicitud de la RP lleva code_challenge con S256
    est, cuerpo, _ = http("GET", f"{m.url}/login?iss={urllib.parse.quote(IDP)}")
    return cuerpo["params"].get("code_challenge_method") == "S256" and bool(cuerpo["params"].get("code_challenge"))


def v04_token(m):  # cinco tokens defectuosos
    return all(m.flujo(IDP, defecto=d)[0] == 400 for d in ("exp", "aud", "iss", "nonce", "firma")) and m.flujo(IDP, defecto=None)[0] == 200


def v04_reloj(m):  # vencido dentro de la tolerancia se acepta; fuera, se rechaza
    dentro = m.flujo(IDP, defecto="exp_dentro")[0]
    fuera = m.flujo(IDP, defecto="exp_fuera")[0]
    return dentro == 200 and fuera == 400


def v05(m):  # mismo correo, otro emisor y otro sujeto: cuenta distinta
    a = m.flujo(IDP, "alicia")[1]["cuenta"]
    b = m.flujo(IDP2, "mallory")[1]["cuenta"]
    c = m.flujo(IDP, "bruno")[1]["cuenta"]
    return len({a, b, c}) == 3 and m.flujo(IDP, "alicia")[1]["cuenta"] == a


def v06(m):  # ningún secreto en los eventos
    m.flujo(IDP)
    m.flujo(IDP, defecto="aud")
    texto = json.dumps(m.eventos)
    return len(m.eventos) == 2 and not any(s in texto for s in ("id_token", "cod-", "session", "sid=", "eyJ"))


def v07_state(m):  # state ajeno, sin state, ya usado; la respuesta propia abre la sesión
    est, aut, cookie = m.login()
    ajeno = m.callback(cookie, aut["code"], "state-de-otro", aut["iss"])[0]
    est, aut, cookie = m.login()
    sin = m.callback(cookie, aut["code"], "", aut["iss"])[0]
    est, aut, cookie = m.login()
    primero = m.callback(cookie, aut["code"], aut["state"], aut["iss"])[0]
    repetido = m.callback(cookie, aut["code"], aut["state"], aut["iss"])[0]
    return ajeno == 400 and sin == 400 and primero == 200 and repetido == 400


def v07_nonce(m):  # token con el nonce de otra solicitud
    return m.flujo(IDP, defecto="nonce")[0] == 400


def v08(m):  # la respuesta del emisor A llega diciendo ser de B: B no recibe nada
    est, aut, cookie = m.login(IDP)
    e, _, _ = m.callback(cookie, aut["code"], aut["state"], MAL)
    sin_fuga = not m.emisores[MAL].tokens_recibidos
    return e == 400 and sin_fuga and m.flujo(IDP)[0] == 200


def v09(m):  # canje doble y código vencido
    e = m.emisores[IDP]
    canje = lambda cod, ver: http("POST", e.url + "/token", datos=dict(code=cod, code_verifier=ver, client_id=CLIENTES[IDP], redirect_uri=RETORNO))[0]
    est, cuerpo, _ = http("GET", f"{m.url}/login?iss={urllib.parse.quote(IDP)}")
    ver = m.sesiones["sid-1"]["verificador"]
    a1 = http("GET", e.url + "/authorize?" + urllib.parse.urlencode(cuerpo["params"]))[1]
    primero, segundo = canje(a1["code"], ver), canje(a1["code"], ver)
    a2 = http("GET", e.url + "/authorize?" + urllib.parse.urlencode(cuerpo["params"]))[1]
    m.ahora += CFG["oidc"]["code_max_lifetime_seconds"] + 1
    return primero == 200 and segundo == 400 and canje(a2["code"], ver) == 400


def v10(m):  # token firmado con una clave ajena y un jku del atacante
    r = m.flujo(IDP, defecto="jku")[0]
    k = m.flujo(IDP, defecto="kid")[0]
    return r == 400 and k == 400 and m.mal_jwks_url not in m.jwks_consultados and m.flujo(IDP)[0] == 200


def v11(m):  # el mismo mensaje en tres fallos distintos
    resp = []
    for d in ("aud", "nonce"):
        resp.append(m.flujo(IDP, defecto=d)[1])
    m.emisores[IDP].defecto = None
    est, aut, cookie = m.login()
    resp.append(m.callback(cookie, aut["code"], "state-ajeno", aut["iss"])[1])
    return all(r == {"error": "login_failed"} for r in resp)


def v12(m):  # siete campos en un evento permitido y uno denegado
    m.flujo(IDP)
    m.flujo(IDP, defecto="aud")
    minimos = set(CFG["audit"]["fields"])
    return len(m.eventos) == 2 and all(minimos <= set(e) for e in m.eventos) and {e["decision"] for e in m.eventos} == {"allow", "deny"}


CASOS = [
    ("V01 emisor no configurado", v01, [_cfg(("oidc.wildcard_issuer_allowed", True))]),
    ("V02 dirección de retorno", v02, [_cfg(("oidc.redirect_match", "prefix"))]),
    ("V03 verificador", v03_verificador, [_cfg(("oidc.pkce", "none"))]),
    ("V03 code_challenge S256", v03_sin_challenge, [_cfg(("oidc.pkce", "none"))]),
    ("V04 token inválido", v04_token, [_cfg(("oidc.validate", ["iss", "aud", "exp", "nonce"])), _cfg(("oidc.validate", ["signature", "aud", "exp", "nonce"])),
                                       _cfg(("oidc.validate", ["signature", "iss", "exp", "nonce"])), _cfg(("oidc.validate", ["signature", "iss", "aud", "nonce"])),
                                       _cfg(("oidc.validate", ["signature", "iss", "aud", "exp"]))]),
    ("V04 tolerancia de reloj", v04_reloj, [_cfg(("oidc.clock_skew_seconds", 10 ** 6))]),
    ("V05 vínculo por emisor y sujeto", v05, [_cfg(DOS_EMISORES, ("account_link.email_as_identity", True)), _cfg(DOS_EMISORES, ("account_link.key", ["issuer"]))]),
    ("V06 sin secretos", v06, [{"omite": ["registra_secretos"]}]),
    ("V07 state", v07_state, [_cfg(("oidc.require_state", False))]),
    ("V07 nonce", v07_nonce, [_cfg(("oidc.require_nonce", False))]),
    ("V08 confusión de emisor", v08, [_cfg(MIXUP, ("oidc.mixup_defense", "none"))]),
    ("V09 código de un solo uso", v09, [_cfg(("oidc.code_single_use", False)), _cfg(("oidc.code_max_lifetime_seconds", 10 ** 9))]),
    ("V10 claves del emisor", v10, [_cfg(("oidc.follow_jku_header", True))]),
    ("V11 error genérico", v11, [_cfg(("oidc.generic_error_to_user", False))]),
    ("V12 campos del evento", v12, [_cfg(("audit.fields", ["timestamp", "decision"]))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    base = _cfg(MIXUP) if nombre.startswith(("V05", "V08")) else None
    if nombre.startswith("V05"):
        base = _cfg(DOS_EMISORES)
    assert correr(base, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante {v.get('omite') or [k for k in v['cfg']['oidc']]} debería incumplir el criterio"
