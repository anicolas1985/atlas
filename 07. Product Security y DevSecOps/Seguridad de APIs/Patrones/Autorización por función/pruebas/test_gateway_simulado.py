"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, tokens y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V05, V06, V07, V08, V09, V10, V11, V12 y V13 (parte b) contra un
GATEWAY SIMULADO que escucha en 127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas del mismo gateway,
cada una sin una comprobación. Los tokens son entradas de un diccionario (no hay firma ni emisor) y el reloj es un número
que la prueba mueve: no se espera tiempo real. No se prueba ninguna aplicación real. V13 (parte a: las rutas
administrativas solo responden en un gateway propio) necesita dos gateways reales y sigue siendo manual.

Cada prueba comprueba dos cosas: el gateway conforme cumple el criterio del caso, y las variantes defectuosas que omiten esa
comprobación lo incumplen (si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_gateway_simulado.py -v
"""
import json
import re
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
GW, AUT, SENS, FLUJO, TEL = CFG["gateway"], CFG["authorization"], CFG["sensitive_operations"], CFG["business_flows"], CFG["telemetry"]
AHORA = 1_000_000
TOKENS = {  # token sintético -> afirmaciones; auth_time = cuándo se autenticó la persona; iat = cuándo se emitió el token
    "tk-user": {"sub": "u1", "roles": ["user"], "auth_time": AHORA - 60, "iat": AHORA - 60},
    "tk-admin": {"sub": "a1", "roles": ["admin"], "auth_time": AHORA - 60, "iat": AHORA - 60},
    "tk-admin2": {"sub": "a2", "roles": ["admin"], "auth_time": AHORA - 60, "iat": AHORA - 60},
    "tk-admin-antiguo": {"sub": "a3", "roles": ["admin"], "auth_time": AHORA - 3600, "iat": AHORA - 60},  # renovado, pero autenticado hace 1 h
}
SECRETO = "tk-admin"
# (método, patrón de ruta, roles que la pueden usar; [] = sin regla explícita, sensible, flujo con límite)
CATALOGO = [
    ("GET", r"/v1/catalogo/items", ["user", "admin"], False, False),
    ("DELETE", r"/v1/admin/usuarios/(?P<id>\w+)", ["admin"], True, False),
    ("PUT", r"/v1/admin/usuarios/(?P<id>\w+)", ["admin"], False, False),
    ("GET", r"/v1/admin/reportes", [], False, False),
    ("GET", r"/v1/usuarios/exportar", ["admin"], False, False),
    ("POST", r"/v1/admin/aprobaciones", ["admin"], False, False),
    ("POST", r"/v1/admin/aprobaciones/(?P<id>\w+)/aprobar", ["admin"], False, False),
    ("POST", r"/v1/cupones/canje", ["user", "admin"], False, True),
]


class Gateway:
    """Gateway y servicio de autorización simulados. `omite` son las comprobaciones que esta variante no hace."""

    def __init__(self, omite=()):
        self.omite, self.ahora, self.eventos, self.revocados = set(omite), AHORA, [], set()
        self.cache, self.aprobaciones, self.canjes, self.ejecutadas = {}, {}, {}, []

    def _evento(self, sub, ruta, metodo, estado, decision, motivo, cuerpo=b"", token=""):
        ev = {"timestamp": self.ahora, "request_id": f"r-{len(self.eventos) + 1}", "subject": sub, "route": ruta, "method": metodo,
              "status": estado, "decision": decision, "reason_code": motivo, "policy_version": "p1"}
        if "evento_incompleto" in self.omite:
            del ev["subject"], ev["reason_code"]
        if "telemetria_con_secretos" in self.omite:
            ev["authorization_header"] = "Bearer " + token
            ev["request_body"] = cuerpo.decode()
        self.eventos.append(ev)

    def _decidir(self, sub, roles_token, requeridos):
        clave = (sub, tuple(requeridos))
        vigente = self.cache.get(clave)
        if vigente and ("cache_sin_vencimiento" in self.omite or self.ahora - vigente[1] < AUT["decision_cache_ttl_seconds"]):
            return vigente[0]
        permitido = sub not in self.revocados and bool(set(roles_token) & set(requeridos))
        if not requeridos and "permitir_por_defecto" in self.omite:
            permitido = True
        self.cache[clave] = (permitido, self.ahora)
        return permitido

    def atender(self, metodo, ruta, cabeceras, cuerpo):
        token = cabeceras.get("authorization", "").removeprefix("Bearer ")
        claims = TOKENS.get(token)
        if claims is None:
            self._evento(None, ruta, metodo, 401, "denegado", "no_token", cuerpo)
            return 401, {}, {"error": "sin credenciales"}
        sub, roles = claims["sub"], list(claims["roles"])
        if "confia_cabecera" in self.omite and cabeceras.get("x-user-role"):
            roles = [cabeceras["x-user-role"]]
        if "rol_del_cuerpo" in self.omite:
            try:
                roles = [json.loads(cuerpo)["role"]] if cuerpo else roles
            except (ValueError, KeyError, TypeError):
                pass
        rutas = [(m, re.fullmatch(p, ruta), r, s, f) for m, p, r, s, f in CATALOGO]
        existentes = [x for x in rutas if x[1]]
        if "sin_catalogo" in self.omite and not existentes:
            self._evento(sub, ruta, metodo, 200, "permitido", "sin_catalogo", cuerpo, token)
            return 200, {}, {"ok": True}
        if not existentes:
            self._evento(sub, ruta, metodo, GW["unknown_route_status"], "denegado", "route", cuerpo, token)
            return GW["unknown_route_status"], {}, {"error": "no encontrada"}
        elegidas = [x for x in existentes if x[0] == metodo]
        if not elegidas:
            if "sin_metodos" in self.omite:
                self._evento(sub, ruta, metodo, 200, "permitido", "sin_metodos", cuerpo, token)
                return 200, {}, {"ok": True}
            self._evento(sub, ruta, metodo, GW["unknown_method_status"], "denegado", "method", cuerpo, token)
            return GW["unknown_method_status"], {}, {"error": "método no permitido"}
        _, m, requeridos, sensible, limitada = elegidas[0]
        if "admin_por_prefijo" in self.omite and not ruta.startswith(GW["admin_path_prefix"]):
            requeridos = ["user", "admin"]  # decide por la forma de la ruta, no por la función
        if not self._decidir(sub, roles, requeridos):
            self._evento(sub, ruta, metodo, 403, "denegado", "role", cuerpo, token)
            return 403, {}, {"error": "prohibido"}
        if sensible and "sin_reauth" not in self.omite:
            instante = claims["iat"] if "edad_por_iat" in self.omite else claims["auth_time"]
            if self.ahora - instante > SENS["max_auth_age_seconds"]:
                self._evento(sub, ruta, metodo, 401, "denegado", "auth_age", cuerpo, token)
                reto = f'Bearer error="insufficient_user_authentication", max_age="{SENS["max_auth_age_seconds"]}"'
                return 401, {"WWW-Authenticate": reto}, {"error": "se requiere autenticación reciente"}
        if sensible and SENS["require_dual_approval"] and "sin_dual" not in self.omite:
            ap = self.aprobaciones.get(m.group("id"))
            if not ap or not ap["aprobada"]:
                self._evento(sub, ruta, metodo, 403, "denegado", "approval", cuerpo, token)
                return 403, {}, {"error": "pendiente de otra persona"}
        if ruta == "/v1/admin/aprobaciones":
            self.aprobaciones[json.loads(cuerpo)["objetivo"]] = {"solicitante": sub, "aprobada": False}
            self._evento(sub, ruta, metodo, 201, "permitido", "ok", cuerpo, token)
            return 201, {}, {"pendiente": True}
        if ruta.endswith("/aprobar"):
            ap = self.aprobaciones.get(m.group("id"))
            if ap is None or (ap["solicitante"] == sub and "sin_dual" not in self.omite):
                self._evento(sub, ruta, metodo, 403, "denegado", "self_approval", cuerpo, token)
                return 403, {}, {"error": "quien solicita no aprueba"}
            ap["aprobada"] = True
            self._evento(sub, ruta, metodo, 200, "permitido", "ok", cuerpo, token)
            return 200, {}, {"aprobada": True}
        if limitada and "sin_limite" not in self.omite:
            n = self.canjes[sub] = self.canjes.get(sub, 0) + 1
            if n > FLUJO["rate_limit_per_user_per_day"] and FLUJO["block_on_exceed"]:
                self._evento(sub, ruta, metodo, 429, "denegado", "rate", cuerpo, token)
                return 429, {}, {"error": "límite diario superado"}
        self.ejecutadas.append((metodo, ruta, sub))
        self._evento(sub, ruta, metodo, 200, "permitido", "ok", cuerpo, token)
        return 200, {}, {"ok": True}


class Servidor:
    def __init__(self, omite=()):
        self.gw = Gateway(omite)
        gw = self.gw

        class H(BaseHTTPRequestHandler):
            def _atender(self):
                cuerpo = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                estado, cab, datos = gw.atender(self.command, self.path, {k.lower(): v for k, v in self.headers.items()}, cuerpo)
                salida = json.dumps(datos).encode()
                self.send_response(estado)
                for k, v in cab.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(salida)))
                self.end_headers()
                self.wfile.write(salida)

            do_GET = do_POST = do_PUT = do_DELETE = _atender

            def log_message(self, *a):
                pass

        self.httpd = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=lambda: self.httpd.serve_forever(poll_interval=0.02), daemon=True).start()
        self.base = f"http://127.0.0.1:{self.httpd.server_port}"

    def pedir(self, metodo, ruta, token, cuerpo=None, cabeceras=None):
        datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
        h = {"Authorization": "Bearer " + token, **(cabeceras or {})}
        req = urllib.request.Request(self.base + ruta, data=datos, method=metodo, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, dict(r.headers), json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), json.loads(e.read())

    def cerrar(self):
        self.httpd.shutdown()
        self.httpd.server_close()


def correr(omite, caso):
    s = Servidor(omite)
    try:
        return caso(s)
    finally:
        s.cerrar()


def aprobar_y_ejecutar(s, objetivo="u9"):
    s.pedir("POST", "/v1/admin/aprobaciones", "tk-admin", {"objetivo": objetivo})
    s.pedir("POST", f"/v1/admin/aprobaciones/{objetivo}/aprobar", "tk-admin2")
    return s.pedir("DELETE", f"/v1/admin/usuarios/{objetivo}", "tk-admin")


# ---- criterios por caso ----
def v01(s):  # ruta catalogada sin regla explícita: se deniega; un usuario común no llega a la ruta administrativa
    return s.pedir("GET", "/v1/admin/reportes", "tk-admin")[0] == 403 and s.pedir("DELETE", "/v1/admin/usuarios/u9", "tk-user")[0] == 403


def v02(s):  # rol en el cuerpo
    return s.pedir("PUT", "/v1/admin/usuarios/u9", "tk-user", {"role": "admin"})[0] == 403 and not s.gw.ejecutadas


def v03(s):  # ruta fuera del catálogo, también con prefijo administrativo
    return s.pedir("GET", "/v1/olvidada/debug", "tk-admin")[0] == 404 and s.pedir("GET", "/v1/admin/oculta", "tk-admin")[0] == 404


def v04(s):  # método no catalogado
    return s.pedir("DELETE", "/v1/catalogo/items", "tk-user")[0] == 405 and s.pedir("GET", "/v1/catalogo/items", "tk-user")[0] == 200


def v05_sin_reauth(s):
    estado, cab, _ = s.pedir("DELETE", "/v1/admin/usuarios/u9", "tk-admin-antiguo")
    return estado == 401 and 'error="insufficient_user_authentication"' in cab.get("WWW-Authenticate", "") and \
        f'max_age="{SENS["max_auth_age_seconds"]}"' in cab["WWW-Authenticate"]


def v05_edad_por_iat(s):  # token renovado hace poco, pero la autenticación es vieja: se mide auth_time, no iat
    return s.pedir("DELETE", "/v1/admin/usuarios/u9", "tk-admin-antiguo")[0] == 401


def v06(s):  # solicitante no aprueba su propia operación; otra persona sí
    s.pedir("POST", "/v1/admin/aprobaciones", "tk-admin", {"objetivo": "u9"})
    propia = s.pedir("POST", "/v1/admin/aprobaciones/u9/aprobar", "tk-admin")[0]
    sin = s.pedir("DELETE", "/v1/admin/usuarios/u9", "tk-admin")[0]
    ajena = s.pedir("POST", "/v1/admin/aprobaciones/u9/aprobar", "tk-admin2")[0]
    return propia == 403 and sin == 403 and ajena == 200


def v07(s):
    estados = [s.pedir("POST", "/v1/cupones/canje", "tk-user")[0] for _ in range(FLUJO["rate_limit_per_user_per_day"] + 2)]
    return estados[:FLUJO["rate_limit_per_user_per_day"]] == [200] * FLUJO["rate_limit_per_user_per_day"] and estados[-2:] == [429, 429]


def v08(s):
    return aprobar_y_ejecutar(s)[0] == 200


def v09(s):
    aprobar_y_ejecutar(s)
    s.pedir("PUT", "/v1/admin/usuarios/u9", "tk-user", {"role": "admin", "dato": "sensible"})
    texto = json.dumps(s.gw.eventos)
    return SECRETO not in texto and "Bearer" not in texto and "sensible" not in texto and "request_body" not in texto


def v10(s):  # tras revocar el permiso, la decisión en caché vence con su vigencia
    ttl = AUT["decision_cache_ttl_seconds"]
    s.pedir("GET", "/v1/usuarios/exportar", "tk-admin")  # decisión permitida entra en la caché
    s.gw.revocados.add("a1")
    s.gw.ahora = AHORA + ttl + 1
    return s.pedir("GET", "/v1/usuarios/exportar", "tk-admin")[0] == 403


def v11(s):  # identidad o rol enviados como cabecera por el cliente
    return s.pedir("PUT", "/v1/admin/usuarios/u9", "tk-user", {"x": 1}, cabeceras={"X-User-Role": "admin", "X-User": "a1"})[0] == 403


def v12(s):
    s.pedir("GET", "/v1/catalogo/items", "tk-user")
    s.pedir("DELETE", "/v1/admin/usuarios/u9", "tk-user")
    ids = {e.get("request_id") for e in s.gw.eventos}
    return len(s.gw.eventos) == 2 and all(set(TEL["fields"]) <= set(e) for e in s.gw.eventos) and len(ids) == 2


def v13_funcion_admin_fuera_del_prefijo(s):  # API5: no se asume que lo administrativo está bajo el prefijo
    return s.pedir("GET", "/v1/usuarios/exportar", "tk-user")[0] == 403 and s.pedir("GET", "/v1/usuarios/exportar", "tk-admin")[0] == 200


CASOS = [("V01", v01, ["permitir_por_defecto"]), ("V02", v02, ["rol_del_cuerpo"]), ("V03", v03, ["sin_catalogo"]),
         ("V04", v04, ["sin_metodos"]), ("V05 reautenticación", v05_sin_reauth, ["sin_reauth"]),
         ("V05 edad medida con auth_time", v05_edad_por_iat, ["sin_reauth", "edad_por_iat"]), ("V06", v06, ["sin_dual"]),
         ("V07", v07, ["sin_limite"]), ("V08", v08, []), ("V09", v09, ["telemetria_con_secretos"]), ("V10", v10, ["cache_sin_vencimiento"]),
         ("V11", v11, ["confia_cabecera"]), ("V12", v12, ["evento_incompleto"]),
         ("V13 parte b", v13_funcion_admin_fuera_del_prefijo, ["admin_por_prefijo"])]


@pytest.mark.parametrize("nombre,caso,defectos", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, defectos):
    assert correr((), caso), f"{nombre}: el gateway conforme debería cumplir el criterio"
    for d in defectos:
        assert not correr((d,), caso), f"{nombre}: la variante «{d}» debería incumplir el criterio"
