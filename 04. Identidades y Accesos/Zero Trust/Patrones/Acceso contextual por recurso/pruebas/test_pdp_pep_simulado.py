"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, tokens, claves y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un PEP, un PDP y un recurso SIMULADOS que escuchan en
127.0.0.1 y leen sus valores de config.yaml, y contra variantes defectuosas de los mismos (un valor relajado de config.yaml
o una comprobación omitida). Los tokens son estructuras sintéticas firmadas con HMAC y un JWKS simulado (no son JWT reales ni
hay emisor); el MDM y el motor de riesgo son diccionarios, y el reloj es un número que la prueba mueve: no se espera tiempo
real. No se prueba ningún producto ni entorno real. Siguen manuales: la segmentación de red real (V03), la caída real de las
fuentes de señales (V04), los eventos reales del SIEM (V06 y V11) y la rotación de claves de un emisor real (V08).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_pdp_pep_simulado.py -v
"""
import base64
import copy
import hashlib
import hmac
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
AHORA = 1_000_000
ISS, AUD = "https://idp.example.invalid", "nomina-api"
JWKS = {"k1": b"clave-sintetica-1"}  # claves publicadas por el emisor simulado
SECRETO_PEP = "credencial-del-pep"
# política por recurso: sensible, personas con regla de permitir; un recurso fuera de la tabla no tiene regla
RECURSOS = {"nomina-api": {"sensible": True, "permite": ["u-01", "u-02", "u-03"]}, "wiki": {"sensible": False, "permite": ["u-01", "u-02", "u-03"]}}
MDM = {"d-01": {"conforme": True, "visto": AHORA - 30}, "d-02": {"conforme": False, "visto": AHORA - 30},
       "d-03": {"conforme": True, "visto": AHORA - 4000}}
RIESGO = {"u-01": "low", "u-02": "high", "u-03": "low"}
FILAS = {"u-01": [{"fila": "nomina de u-01"}], "u-03": [{"fila": "nomina de u-03"}]}


def b64(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def firmar(claims, kid="k1", clave=None, cabecera_extra=None):
    cab = {"alg": "HS256", "kid": kid, **(cabecera_extra or {})}
    cuerpo = b64(json.dumps(cab).encode()) + "." + b64(json.dumps(claims).encode())
    clave = clave if clave is not None else JWKS.get(kid, b"sin-clave")
    return cuerpo + "." + hmac.new(clave, cuerpo.encode(), hashlib.sha256).hexdigest()


def token(sub="u-01", device="d-01", aud=AUD, iss=ISS, exp=AHORA + 300, auth_time=AHORA - 60, **kw):
    return firmar({"iss": iss, "aud": aud, "sub": sub, "exp": exp, "auth_time": auth_time, "device": device}, **kw)


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def _http(metodo, url, cabeceras):
    req = urllib.request.Request(url, method=metodo, headers=cabeceras)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


class Mundo:
    """Recurso, PEP y PDP simulados. `cfg` son los valores de config.yaml (o una variante); `omite` son comprobaciones que esta variante no hace."""

    def __init__(self, cfg=None, omite=()):
        self.cfg, self.omite = cfg or CFG, set(omite)
        self.ahora, self.eventos, self.cache = AHORA, [], {}
        self.mdm, self.riesgo = copy.deepcopy(MDM), dict(RIESGO)
        self.mdm_arriba = self.riesgo_arriba = self.pdp_arriba = True
        mundo = self

        class Recurso(BaseHTTPRequestHandler):
            def do_GET(self):
                if not mundo.cfg["resource"]["direct_access_bypassing_pep"] and self.headers.get("X-PEP-Secret") != SECRETO_PEP:
                    return self._r(403, {"error": "solo desde el PEP"})
                sujeto = self.headers.get("X-Delegated-Subject")
                filas = FILAS.get(sujeto, []) if sujeto else [f for v in FILAS.values() for f in v]  # cuenta de servicio: ve todo
                self._r(200, {"filas": filas})

            def _r(self, estado, datos):
                salida = json.dumps(datos).encode()
                self.send_response(estado)
                self.send_header("Content-Length", str(len(salida)))
                self.end_headers()
                self.wfile.write(salida)

            def log_message(self, *a):
                pass

        class PEP(BaseHTTPRequestHandler):
            def do_GET(self):
                estado, datos = mundo.atender(self.path, {k.lower(): v for k, v in self.headers.items()})
                salida = json.dumps(datos).encode()
                self.send_response(estado)
                self.send_header("Content-Length", str(len(salida)))
                self.end_headers()
                self.wfile.write(salida)

            def log_message(self, *a):
                pass

        self.res, self.pep = HTTPServer(("127.0.0.1", 0), Recurso), HTTPServer(("127.0.0.1", 0), PEP)
        for h in (self.res, self.pep):
            threading.Thread(target=lambda h=h: h.serve_forever(poll_interval=0.02), daemon=True).start()
        self.url_res, self.url_pep = (f"http://127.0.0.1:{h.server_port}" for h in (self.res, self.pep))

    # ---- PEP ----
    def validar_token(self, tk):
        t, c = self.cfg["token"], None
        try:
            cab64, car64, firma = tk.split(".")
            pad = lambda s: s + "=" * (-len(s) % 4)
            cab, c = json.loads(base64.urlsafe_b64decode(pad(cab64))), json.loads(base64.urlsafe_b64decode(pad(car64)))
        except ValueError:
            return None
        clave = JWKS.get(cab.get("kid"))
        if clave is None and "kid_ajeno" in self.omite and "k" in cab:
            clave = cab["k"].encode()  # defecto: confía en una clave que trae el propio token
        if clave is None and t["reject_unknown_kid"]:
            return None
        if t["validate_signature"]:
            esperado = hmac.new(clave or b"", (cab64 + "." + car64).encode(), hashlib.sha256).hexdigest()
            if not hmac.compare_digest(esperado, firma):
                return None
        if t["validate_issuer"] and c.get("iss") != ISS:
            return None
        if t["validate_audience"] and c.get("aud") != AUD:
            return None
        if t["validate_expiry"] and c.get("exp", 0) <= self.ahora:
            return None
        return c

    def evento(self, request_id, sub, recurso, decision, motivo, tk=""):
        campos = {"timestamp": self.ahora, "request_id": request_id, "subject": sub, "resource": recurso, "action": "read",
                  "decision": decision, "reason_code": motivo, "policy_version": "p1"}
        self.eventos.append({k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]})
        if "registra_secretos" in self.omite:
            self.eventos[-1].update({"access_token": tk, "device_serial": "SN-123"})

    def atender(self, ruta, cab):
        rid = f"r-{len(self.eventos) // 2 + 1}"
        recurso = ruta.strip("/").split("/")[-1]
        tk = cab.get("authorization", "")[7:]
        c = self.validar_token(tk)
        if c is None:
            self.evento(rid, "-", recurso, "deny", "invalid_token", tk)
            return 401, {"error": "token inválido"}
        d = self.cfg["decision"]
        clave = (c["sub"], recurso)
        if clave in self.cache and self.ahora < self.cache[clave][0] and d["per_request"]:
            decision, motivo = self.cache[clave][1], self.cache[clave][2]
        elif cab.get("x-red") == "interna" and not d["per_request"]:
            decision, motivo = "allow", "internal_network"  # defecto: confiar por pertenecer a la red
        else:
            decision, motivo = self.decidir(c, recurso, cab)
            ttl = d["decision_ttl_seconds"]
            if decision == "allow" or "cache_siempre" in self.omite:
                self.cache[clave] = (self.ahora + ttl, decision, motivo)
        self.evento(rid, c["sub"], recurso, decision, motivo, tk)
        self.evento(rid, c["sub"], recurso, decision, "pep_" + motivo, tk)  # el PEP repite el request_id
        if decision == "mfa":
            return 401, {"decision": "mfa", "reason_code": motivo}
        if decision != "allow":
            return 403, {"decision": "deny", "reason_code": motivo}
        cabs = {"X-PEP-Secret": SECRETO_PEP}
        if self.cfg["resource"]["delegated_identity_to_data"]:
            cabs["X-Delegated-Subject"] = c["sub"]
        return _http("GET", self.url_res + "/datos", cabs)

    # ---- PDP ----
    def decidir(self, c, recurso, cab):
        ctx, d = self.cfg["context"], self.cfg["decision"]
        regla = RECURSOS.get(recurso)
        sensible = regla["sensible"] if regla else True
        if not self.pdp_arriba:
            sale_abierto = d["fail_mode_sensitive"] != "closed" or not sensible
            return ("allow", "pdp_fail_open") if sale_abierto and regla else ("deny", "pdp_unavailable")
        if regla is None:
            return (d["default_decision"], "default_" + d["default_decision"])
        if c["sub"] not in regla["permite"]:
            return "deny", "no_rule"
        if sensible:
            if ctx["require_managed_device_for_sensitive"]:
                if ctx["accept_client_declared_signals"] and cab.get("x-device-posture"):
                    conforme = cab["x-device-posture"] == "compliant"
                else:
                    if not self.mdm_arriba:
                        return (("allow", "signal_ignored") if d["missing_signal"] != "deny" else ("deny", "signal_missing"))
                    atest = self.mdm.get(c["device"])
                    if atest is None or self.ahora - atest["visto"] > ctx["posture_max_age_seconds"]:
                        return "deny", "signal_missing"
                    conforme = atest["conforme"]
                if not conforme:
                    return "deny", "device_not_compliant"
            if self.ahora - c["auth_time"] > ctx["max_auth_age_seconds"]:
                return "mfa", "auth_too_old"
            if ctx["block_on_high_risk"] and ("riesgo_ajeno" in self.omite or self.riesgo.get(c["sub"]) == "high"):
                return "deny", "high_risk"
        return "allow", "ok"

    def pedir(self, recurso="nomina-api", tk=None, cabeceras=None):
        return _http("GET", f"{self.url_pep}/{recurso}", {"Authorization": "Bearer " + (tk or token()), **(cabeceras or {})})

    def cerrar(self):
        for h in (self.res, self.pep):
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


# ---- criterios por caso ----
def v01(m):  # recurso con regla: 200; recurso sin regla: deny por defecto
    ok = m.pedir("wiki")[0] == 200
    estado, datos = m.pedir("nuevo")
    return ok and estado == 403 and datos["reason_code"] == "default_deny"


def v02(m):  # dispositivo no conforme y confianza por la red
    return m.pedir(tk=token("u-03", "d-02"), cabeceras={"X-Red": "interna"})[0] == 403 and m.pedir(tk=token("u-03", "d-01"))[0] == 200


def v03(m):  # el recurso rechaza lo que no pasa por el PEP
    directo = _http("GET", m.url_res + "/datos", {})[0]
    return directo == 403 and m.pedir()[0] == 200


def v04_senal(m):  # fuente de señales caída: se deniega
    m.mdm_arriba = False
    estado, datos = m.pedir()
    return estado == 403 and datos["reason_code"] == "signal_missing"


def v04_pdp(m):  # PDP caído: el recurso sensible se cierra
    m.pdp_arriba = False
    estado, datos = m.pedir("nomina-api")
    return estado == 403 and datos["reason_code"] == "pdp_unavailable"


def v05(m):  # la decisión se reutiliza dentro de la vigencia y se reevalúa al vencer
    ttl = CFG["decision"]["decision_ttl_seconds"]
    primero = m.pedir()[0]
    m.mdm["d-01"]["conforme"] = False
    dentro = m.pedir()[0]  # sigue en caché: costo declarado de la vigencia
    m.ahora = AHORA + ttl + 1
    m.mdm["d-01"]["visto"] = m.ahora
    return primero == 200 and dentro == 200 and m.pedir(tk=token(exp=m.ahora + 300, auth_time=m.ahora - 60))[0] == 403


def v06(m):  # ningún secreto en los eventos
    m.pedir()
    m.pedir(tk=token("u-03", "d-02"))
    texto = json.dumps(m.eventos)
    return m.eventos and not any(s in texto for s in ("SN-123", "access_token", "Bearer", token()))


def v07(m):
    nuevo = token(auth_time=AHORA - CFG["context"]["max_auth_age_seconds"] - 100)
    estado, datos = m.pedir("nomina-api", nuevo)
    return estado == 401 and datos["decision"] == "mfa" and m.pedir("wiki", nuevo)[0] == 200


def v08(m):  # cinco tokens defectuosos y uno válido
    malos = [token(aud="otro-servicio"), token(exp=AHORA - 1), token(iss="https://otro.example.invalid"),
             token(clave=b"clave-ajena"), firmar({"iss": ISS, "aud": AUD, "sub": "u-01", "exp": AHORA + 300, "auth_time": AHORA - 60, "device": "d-01"},
                                                kid="k9", clave=b"clave-ajena", cabecera_extra={"k": "clave-ajena"})]
    return all(m.pedir(tk=t)[0] == 401 for t in malos) and m.pedir()[0] == 200


def v09(m):  # atestación vencida (d-03 se vio hace más de la vigencia máxima)
    return m.pedir(tk=token("u-03", "d-03"))[0] == 403 and m.pedir(tk=token("u-03", "d-01"))[0] == 200


def v10(m):  # el cliente declara su postura
    declarada = m.pedir(tk=token("u-03", "d-02"), cabeceras={"X-Device-Posture": "compliant"})[0]
    return declarada == 403 and m.pedir(tk=token("u-03", "d-99"), cabeceras={"X-Device-Posture": "compliant"})[0] == 403


def v11(m):  # ocho campos en el evento del PDP y el mismo request_id en el del PEP
    m.pedir()
    m.pedir(tk=token("u-03", "d-02"))
    pdp, pep = m.eventos[0::2], m.eventos[1::2]
    minimos = set(CFG["audit"]["fields"])
    return len(m.eventos) == 4 and all(minimos <= set(e) for e in m.eventos) and all(a["request_id"] == b["request_id"] for a, b in zip(pdp, pep)) \
        and pdp[0]["request_id"] != pdp[1]["request_id"]


def v12(m):
    return m.pedir(tk=token("u-02", "d-01"))[0] == 403 and m.eventos[0]["reason_code"] == "high_risk" and m.pedir(tk=token("u-03", "d-01"))[0] == 200


def v13(m):  # cada persona ve solo sus filas
    uno, tres = m.pedir(tk=token("u-01"))[1]["filas"], m.pedir(tk=token("u-03"))[1]["filas"]
    return uno == FILAS["u-01"] and tres == FILAS["u-03"]


def _cfg(ruta, valor):
    return {"cfg": con(CFG, ruta, valor)}


CASOS = [
    ("V01 denegación por defecto", v01, [_cfg("decision.default_decision", "allow")]),
    ("V02 dispositivo y red", v02, [_cfg("decision.per_request", False), _cfg("context.require_managed_device_for_sensitive", False)]),
    ("V03 acceso directo", v03, [_cfg("resource.direct_access_bypassing_pep", True)]),
    ("V04 señal ausente", v04_senal, [_cfg("decision.missing_signal", "allow")]),
    ("V04 PDP caído", v04_pdp, [_cfg("decision.fail_mode_sensitive", "open")]),
    ("V05 vigencia", v05, [_cfg("decision.decision_ttl_seconds", 10 ** 9)]),
    ("V06 sin secretos", v06, [{"omite": ["registra_secretos"]}]),
    ("V07 autenticación antigua", v07, [_cfg("context.max_auth_age_seconds", 10 ** 9)]),
    ("V08 token inválido", v08, [_cfg("token.validate_signature", False), _cfg("token.validate_issuer", False), _cfg("token.validate_audience", False),
                                 _cfg("token.validate_expiry", False), {"cfg": con(CFG, "token.reject_unknown_kid", False), "omite": ["kid_ajeno"]}]),
    ("V09 atestación vencida", v09, [_cfg("context.posture_max_age_seconds", 10 ** 9)]),
    ("V10 señal del cliente", v10, [_cfg("context.accept_client_declared_signals", True)]),
    ("V11 campos del evento", v11, [_cfg("audit.fields", ["timestamp", "subject", "decision"])]),
    ("V12 riesgo alto", v12, [_cfg("context.block_on_high_risk", False)]),
    ("V13 identidad delegada", v13, [_cfg("resource.delegated_identity_to_data", False)]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante {v} debería incumplir el criterio"
