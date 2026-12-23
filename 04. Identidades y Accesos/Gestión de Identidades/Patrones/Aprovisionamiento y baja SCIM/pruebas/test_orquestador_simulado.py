"""ESCRITO A MANO (no lo genera build_pruebas.py). Personas, cuentas, tokens, firmas y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un ORQUESTADOR y una APLICACIÓN SCIM SIMULADOS que escuchan
en 127.0.0.1, leen sus valores de config.yaml y se prueban con variantes defectuosas (un valor relajado de config.yaml o una
comprobación omitida). La firma de la fuente es un HMAC-SHA256 con una clave sintética, el token del cliente SCIM es un registro
con vencimiento (sin firma), TLS es un indicador de la petición con su versión y el reloj es un número que la prueba mueve. La
aplicación simulada sigue lo que dice RFC 7643 sobre «active» (su significado lo decide el proveedor): al deshabilitar una cuenta
NO cierra las sesiones; eso lo hace un paso aparte. No se prueba SCIM real (filtros, PATCH con rutas, ETag), ni un proveedor de
identidad, ni TLS real. Siguen manuales: la propagación real a una aplicación SCIM y la lectura de su recurso (V03, V04 y V09), la
firma real de la fuente (V06), TLS real (V08), la fuente de personas y el registro reales (V02, V05 y V11).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_orquestador_simulado.py -v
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
CLAVE_FUENTE = b"clave-sintetica-de-la-fuente"
CAMPOS_MINIMOS = {"timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "event_id", "person_ref"}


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


def firmar(e):
    msg = "|".join(str(e.get(k)) for k in ("event_id", "tipo", "person", "effective_at"))
    return hmac.new(CLAVE_FUENTE, msg.encode(), hashlib.sha256).hexdigest()


class Mundo:
    """Orquestador y aplicación SCIM simulados. `cfg` es config.yaml o una variante; `omite` son comprobaciones que no hace."""

    def __init__(self, cfg=None, omite=()):
        self.cfg, self.omite, self.ahora = cfg or CFG, set(omite), AHORA
        self.cuentas, self.sesiones, self.tokens = {}, {}, {}  # cuentas: person -> active; sesiones: person -> n
        self.aplicados, self.ultimo, self.eventos, self.alertas, self.pendientes = set(), {}, [], [], set()
        self.app_falla, self.app_ignora = False, False
        self.personas_activas, self.ultima_reconciliacion, self.intentos = set(), AHORA, 0
        self.app, self.orq = servir(self.atender_app), servir(self.atender_orq)
        self.url_a, self.url_o = (f"http://127.0.0.1:{s.server_port}" for s in (self.app, self.orq))

    # ---- aplicación SCIM ----
    def atender_app(self, ruta, d):
        s = self.cfg["scim"]
        if s["require_tls"] and (not d.get("tls") or str(d.get("tls_version", "1.2")) < s["min_tls_version"]):
            return 400, {"error": "tls"}
        if ruta == "/token":  # el emisor de tokens es parte de la simulación
            tid = f"tok-{len(self.tokens) + 1}"
            self.tokens[tid] = self.ahora + s["token_ttl_seconds"]
            return 200, {"token": tid}
        if s["require_client_auth"] and (d.get("token") not in self.tokens or self.tokens[d["token"]] <= self.ahora):
            return 401, {"error": "token"}
        if ruta == "/Users/get":
            if d["person"] not in self.cuentas:
                return 404, {}
            return 200, {"active": self.cuentas[d["person"]]}
        if ruta == "/Users/list":
            return 200, {"activas": sorted(p for p, a in self.cuentas.items() if a)}
        if ruta == "/Users/patch":
            if self.app_falla:
                return 500, {"error": "interno"}
            if self.app_ignora:
                return 200, {}  # responde bien y no cambia nada
            self.cuentas[d["person"]] = d["active"]
            return 200, {}
        if ruta == "/Sessions/revoke":
            self.sesiones[d["person"]] = 0
            return 200, {}
        return 404, {}

    def scim(self, ruta, **datos):
        datos.setdefault("tls", True)
        datos.setdefault("tls_version", "1.2")
        if "token" not in datos:
            datos["token"] = self.token_orq
        return http(self.url_a + ruta, datos)

    @property
    def token_orq(self):
        return http(self.url_a + "/token", {"tls": True})[1]["token"]

    # ---- registro ----
    def evento(self, decision, motivo, e):
        a = self.cfg["audit"]
        valores = {"timestamp": self.ahora, "correlation_id": f"c-{len(self.eventos) + 1}", "subject_ref": "orquestador", "decision": decision,
                   "reason_code": motivo, "policy_version": "p1", "event_id": e.get("event_id", "-"), "person_ref": e.get("person", "-"),
                   "credentials": "clave-sintetica-x7Q", "tokens": "token-sintetico", "session_contents": "contenido sintético"}
        ev = {k: v for k, v in valores.items() if k in a["fields"]}
        if "registra_secretos" in self.omite:
            ev.update(credentials=valores["credentials"], tokens=valores["tokens"])
        else:
            ev = {k: v for k, v in ev.items() if k not in a["exclude"]}
        self.eventos.append(ev)

    def rechazo(self, motivo, e, estado=403):
        self.evento("deny", motivo, e)
        return estado, {"error": "evento_rechazado"} if self.cfg["provisioning"]["generic_error_to_source"] else {"error": motivo}

    # ---- orquestador ----
    def baja_o_alta(self, e, activo):
        d = self.cfg["deprovisioning"]
        for _ in range(d["retry_max"]):
            self.intentos += 1
            est, _ = self.scim("/Users/patch", person=e["person"], active=activo)
            if est == 200:
                break
        else:
            self.pendientes.add(e["person"])
            if d["alert_on_failure"]:
                self.alertas.append(dict(person=e["person"], motivo="baja_fallida"))
            self.evento("deny", "provisioning_failed", e)
            return 502, {"estado": "pendiente"}
        if d["confirmation_required"] and not activo:
            est, r = self.scim("/Users/get", person=e["person"])
            if not (est == 404 or r.get("active") is False):
                self.pendientes.add(e["person"])
                self.evento("deny", "not_confirmed", e)
                return 502, {"estado": "pendiente"}
        if not activo and d["revoke_sessions"]:
            self.scim("/Sessions/revoke", person=e["person"])
        self.pendientes.discard(e["person"])
        self.evento("allow", "baja" if not activo else "alta", e)
        return 200, {"estado": "aplicado"}

    def atender_orq(self, ruta, e):
        p, ap = self.cfg["provisioning"], self.cfg["approval"]
        if ruta != "/evento":
            return 404, {}
        if p["authenticate_source"] and not hmac.compare_digest(e.get("firma", ""), firmar(e)):
            return self.rechazo("bad_source", e, 401)
        if p["idempotency_key"] == "event_id" and e["event_id"] in self.aplicados:
            self.evento("allow", "duplicate_ignored", e)
            return 200, {"estado": "duplicado"}
        if p["order_by"] == "effective_at" and e["effective_at"] < self.ultimo.get(e["person"], 0):
            return self.rechazo("out_of_order", e)
        if e["tipo"] == "cambio_sensible":
            if ap["sensitive_change_requires_approval"] and not e.get("aprobador"):
                return self.rechazo("approval_missing", e)
            if ap["approver_differs_from_requester"] and e.get("aprobador") == e.get("solicitante"):
                return self.rechazo("self_approval", e)
            self.evento("allow", "sensitive_change", e)
            return 200, {"estado": "aplicado"}
        self.aplicados.add(e["event_id"])
        self.ultimo[e["person"]] = max(self.ultimo.get(e["person"], 0), e["effective_at"])
        return self.baja_o_alta(e, e["tipo"] == "alta")

    def avanzar(self, segundos):
        self.ahora += segundos
        r = self.cfg["reconciliation"]
        if r["required"] and self.ahora - self.ultima_reconciliacion >= r["interval_hours"] * 3600:
            self.ultima_reconciliacion = self.ahora
            for person in self.scim("/Users/list")[1]["activas"]:
                if person not in self.personas_activas:
                    self.scim("/Users/patch", person=person, active=False)
                    self.evento("allow", "orphan_disabled", dict(person=person))

    # ---- conductor ----
    def evento_fuente(self, event_id, tipo, person="ana", effective_at=10, firma_mala=False, **extra):
        e = dict(event_id=event_id, tipo=tipo, person=person, effective_at=effective_at, **extra)
        e["firma"] = "0" * 64 if firma_mala else firmar(e)
        return http(self.url_o + "/evento", e)

    def cerrar(self):
        for s in (self.app, self.orq):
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
def v01(m):  # un duplicado y un evento con fecha efectiva anterior no reactivan la cuenta
    m.evento_fuente("e1", "alta", person="ana", effective_at=10)
    m.evento_fuente("e2", "baja", person="ana", effective_at=10)
    m.evento_fuente("e1", "alta", person="ana", effective_at=10)  # duplicado: mismo identificador
    m.evento_fuente("e3", "baja", person="bea", effective_at=20)
    m.evento_fuente("e4", "alta", person="bea", effective_at=15)  # llega tarde, con fecha efectiva anterior a la baja
    return m.cuentas["ana"] is False and m.cuentas["bea"] is False


def v02(m):  # una cuenta sin persona activa se detecta y se deshabilita al cumplirse el intervalo
    m.personas_activas = {"ana"}
    m.cuentas.update(ana=True, huerfana=True)
    m.avanzar(CFG["reconciliation"]["interval_hours"] * 3600 + 1)
    return m.cuentas["huerfana"] is False and m.cuentas["ana"] is True


def v03(m):  # tras la baja, la cuenta queda deshabilitada y las sesiones y tokens dejan de servir
    m.cuentas["ana"], m.sesiones["ana"] = True, 2
    m.evento_fuente("e1", "baja")
    return m.cuentas["ana"] is False and m.sesiones["ana"] == 0


def v04(m):  # un error de la aplicación y una respuesta que no cambia nada dejan la baja pendiente
    m.cuentas["ana"] = True
    m.app_falla = True
    uno = m.evento_fuente("e1", "baja")[0]
    m.app_falla, m.app_ignora = False, True
    dos = m.evento_fuente("e2", "baja", effective_at=11)[0]
    return uno == 502 and dos == 502 and m.pendientes == {"ana"}


def v05(m):  # los eventos no llevan credenciales, tokens ni contenido de sesión
    m.cuentas["ana"] = True
    m.evento_fuente("e1", "baja")
    m.evento_fuente("e2", "baja", firma_mala=True)
    texto = json.dumps(m.eventos)
    return len(m.eventos) == 2 and not any(x in texto for x in ("clave-sintetica", "token-sintetico", "contenido sintético"))


def v06(m):  # un evento con firma falsa se rechaza sin efecto; con firma válida se acepta
    m.cuentas["ana"] = True
    falso = m.evento_fuente("e1", "baja", firma_mala=True)[0]
    return falso == 401 and m.cuentas["ana"] is True and m.evento_fuente("e2", "baja")[0] == 200 and m.cuentas["ana"] is False


def v07(m):  # sin token y con token vencido se rechaza; con el vigente se acepta
    m.cuentas["ana"] = True
    sin = m.scim("/Users/patch", person="ana", active=False, token=None)[0]
    token = m.token_orq
    m.ahora += CFG["scim"]["token_ttl_seconds"] + 1
    vencido = m.scim("/Users/patch", person="ana", active=False, token=token)[0]
    return sin == 401 and vencido == 401 and m.scim("/Users/patch", person="ana", active=False)[0] == 200


def v08(m):  # sin TLS y con TLS 1.0 se rechaza; con 1.2 se acepta
    m.cuentas["ana"] = True
    sin = m.scim("/Users/patch", person="ana", active=False, tls=False)[0]
    viejo = m.scim("/Users/patch", person="ana", active=False, tls_version="1.0")[0]
    return sin == 400 and viejo == 400 and m.scim("/Users/patch", person="ana", active=False)[0] == 200


def v09(m):  # si la aplicación falla siempre: reintentos acotados, pendiente y una alerta
    m.cuentas["ana"] = True
    m.app_falla = True
    m.evento_fuente("e1", "baja")
    return m.intentos == CFG["deprovisioning"]["retry_max"] and m.pendientes == {"ana"} and len(m.alertas) == 1


def v10(m):  # un cambio sensible sin aprobador o con el mismo solicitante se rechaza; con otro aprobador se aplica
    sin = m.evento_fuente("e1", "cambio_sensible", solicitante="u1")[0]
    mismo = m.evento_fuente("e2", "cambio_sensible", solicitante="u1", aprobador="u1")[0]
    return sin == 403 and mismo == 403 and m.evento_fuente("e3", "cambio_sensible", solicitante="u1", aprobador="u2")[0] == 200


def v11(m):  # alta, baja, rechazo y reconciliación llevan los campos mínimos
    m.personas_activas = set()
    m.cuentas["ana"] = True
    m.evento_fuente("e1", "alta", person="bea")
    m.evento_fuente("e2", "baja", firma_mala=True)
    m.cuentas["huerfana"] = True
    m.avanzar(CFG["reconciliation"]["interval_hours"] * 3600 + 1)
    return len(m.eventos) >= 4 and all(CAMPOS_MINIMOS <= set(e) for e in m.eventos)


def v12(m):  # firma, aprobación y orden malos devuelven el mismo mensaje y el motivo queda en el registro
    r1 = m.evento_fuente("e1", "baja", firma_mala=True)[1]
    r2 = m.evento_fuente("e2", "cambio_sensible", solicitante="u1", aprobador="u1")[1]
    m.evento_fuente("e3", "alta", person="bea", effective_at=9)
    r3 = m.evento_fuente("e4", "alta", person="bea", effective_at=2)[1]
    motivos = {e["reason_code"] for e in m.eventos if e["decision"] == "deny"}
    return r1 == r2 == r3 == {"error": "evento_rechazado"} and motivos == {"bad_source", "self_approval", "out_of_order"}


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return {"cfg": cfg}


CASOS = [
    ("V01 idempotencia y orden", v01, [_cfg(("provisioning.idempotency_key", "none")), _cfg(("provisioning.order_by", "arrival"))]),
    ("V02 reconciliación", v02, [_cfg(("reconciliation.required", False))]),
    ("V03 sesiones tras la baja", v03, [_cfg(("deprovisioning.revoke_sessions", False))]),
    ("V04 confirmación de la baja", v04, [_cfg(("deprovisioning.confirmation_required", False))]),
    ("V05 registro sin secretos", v05, [{"omite": ["registra_secretos"]},
                                        _cfg(("audit.fields", CFG["audit"]["fields"] + ["credentials", "tokens"]), ("audit.exclude", []))]),
    ("V06 fuente autenticada", v06, [_cfg(("provisioning.authenticate_source", False))]),
    ("V07 cliente SCIM autenticado", v07, [_cfg(("scim.require_client_auth", False)), _cfg(("scim.token_ttl_seconds", 10 ** 7))]),
    ("V08 TLS en SCIM", v08, [_cfg(("scim.require_tls", False)), _cfg(("scim.min_tls_version", "1.0"))]),
    ("V09 reintentos y alerta", v09, [_cfg(("deprovisioning.alert_on_failure", False)), _cfg(("deprovisioning.retry_max", 50))]),
    ("V10 aprobación de cambios sensibles", v10, [_cfg(("approval.approver_differs_from_requester", False)), _cfg(("approval.sensitive_change_requires_approval", False))]),
    ("V11 campos del evento", v11, [_cfg(("audit.fields", ["timestamp", "decision"]))]),
    ("V12 error genérico", v12, [_cfg(("provisioning.generic_error_to_source", False))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante {v.get('omite') or 'de configuración'} debería incumplir el criterio"
