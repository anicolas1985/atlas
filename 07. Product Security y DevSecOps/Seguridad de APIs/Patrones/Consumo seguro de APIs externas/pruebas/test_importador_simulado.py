"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, red y terceros sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V07, V09, V11 y V12 contra un IMPORTADOR SIMULADO que escucha en
127.0.0.1 (POST /v1/importar con {"url": ...}) y contra variantes defectuosas del mismo importador, cada una sin una
comprobación. El importador lee sus valores de config.yaml. NO hace ninguna petición saliente real: el DNS y los terceros
son un diccionario en memoria (clase Mundo) y el tiempo de respuesta del tercero es un número, no una espera. No se
prueba ninguna aplicación real. V08 (escanear el repositorio) y V10 (salida directa de la red) siguen siendo manuales.

Cada prueba comprueba dos cosas: el importador conforme cumple el criterio del caso, y la variante defectuosa que omite esa
comprobación lo incumple (si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_importador_simulado.py -v
"""
import ipaddress
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
SAL, RESP, TEL = CFG["outbound"], CFG["response"], CFG["telemetry"]
REDES = [ipaddress.ip_network(r) for r in SAL["blocked_ranges"]]
HOST = SAL["allowed_hosts"][0]
PUBLICA, INTERNA = "203.0.113.10", "10.0.0.5"
SECRETO = "token-sintetico-del-tercero"
CUERPO_OK = json.dumps({"id": "r1", "nombre": "recurso"}).encode()


class Respuesta:
    def __init__(self, estado=200, cuerpo=CUERPO_OK, cabeceras=None, demora_ms=10):
        self.estado, self.cuerpo, self.cabeceras, self.demora_ms = estado, cuerpo, cabeceras or {}, demora_ms


class Mundo:
    """DNS y terceros simulados. `dns[host]` es la lista de respuestas sucesivas (la última se repite)."""

    def __init__(self):
        self.dns, self.terceros, self.contactos, self._n = {}, {}, [], {}

    def resolver(self, host):
        seq = self.dns.get(host, [[PUBLICA]])
        i = self._n.get(host, 0)
        self._n[host] = i + 1
        return seq[min(i, len(seq) - 1)]

    def contactar(self, ip, host, cabeceras):
        self.contactos.append({"ip": ip, "host": host, "cabeceras": dict(cabeceras)})
        return self.terceros.get(ip, Respuesta())


def bloqueada(ip):
    return any(ipaddress.ip_address(ip) in red for red in REDES if red.version == ipaddress.ip_address(ip).version)


class Importador:
    """Importador de referencia. `omite` son las comprobaciones que esta variante defectuosa no hace."""

    def __init__(self, mundo, omite=()):
        self.mundo, self.omite, self.eventos, self._n = mundo, set(omite), [], 0

    def _evento(self, host, estado, decision, motivo, cuerpo=None, cab=None):
        self._n += 1
        ev = {"timestamp": "2026-01-01T00:00:00Z", "request_id": f"r-{self._n}", "destination_host": host, "status": estado,
              "decision": decision, "reason_code": motivo, "policy_version": "p1"}
        if "evento_incompleto" in self.omite:
            del ev["policy_version"]
            del ev["request_id"]
        if "telemetria_con_secretos" in self.omite:
            ev["authorization_header"] = (cab or {}).get("Authorization")
            ev["response_body"] = (cuerpo or b"").decode()
        self.eventos.append(ev)

    def importar(self, url):
        p = urlsplit(url)
        host = (p.hostname or "").lower()
        if "sin_esquema" not in self.omite and p.scheme not in SAL["allowed_schemes"]:
            self._evento(host, 400, "denegado", "scheme")
            return 400, {"error": "destino no permitido"}
        if "sin_hosts" not in self.omite and host not in SAL["allowed_hosts"]:
            self._evento(host, 400, "denegado", "host")
            return 400, {"error": "destino no permitido"}
        ips = [host] if _es_ip(host) else self.mundo.resolver(host)
        if "sin_rangos" not in self.omite and any(bloqueada(i) for i in ips):
            self._evento(host, 400, "denegado", "range")
            return 400, {"error": "destino no permitido"}
        ip = ips[0]
        cab = {"Authorization": "Bearer " + SECRETO}
        actual_ip, saltos = ip, 0
        while True:
            resp = self.mundo.contactar(actual_ip if "sin_pin" not in self.omite or saltos else self.mundo.resolver(host)[0], host, cab)
            if 300 <= resp.estado < 400:
                if "sigue_redirecciones" in self.omite and saltos < 3 and "Location" in resp.cabeceras:
                    destino = urlsplit(resp.cabeceras["Location"])
                    host, saltos = destino.hostname, saltos + 1
                    actual_ip = host if _es_ip(host) else self.mundo.resolver(host)[0]
                    continue
                self._evento(host, 502, "denegado", "redirect")
                return 502, {"error": "respuesta no aceptada"}
            break
        if "sin_timeout" not in self.omite and resp.demora_ms > SAL["timeout_ms"]:
            self._evento(host, 504, "denegado", "timeout")
            return 504, {"error": "tiempo agotado"}
        if "sin_tamano" not in self.omite and len(resp.cuerpo) > SAL["max_response_bytes"]:
            self._evento(host, 502, "denegado", "size")
            return 502, {"error": "respuesta no aceptada"}
        try:
            datos = json.loads(resp.cuerpo)
        except ValueError:
            datos = None
        valido = isinstance(datos, dict) and isinstance(datos.get("id"), str) and isinstance(datos.get("nombre"), str) \
            and (not RESP["reject_unknown_fields"] or set(datos) == {"id", "nombre"})
        if "sin_validacion_respuesta" not in self.omite and not valido:
            self._evento(host, 502, "denegado", "schema")
            return 502, {"error": "respuesta no aceptada"}
        self._evento(host, 200, "permitido", "ok", resp.cuerpo, cab)
        return 200, {"importado": (datos or {}).get("id")}


def _es_ip(texto):
    try:
        ipaddress.ip_address(texto)
        return True
    except ValueError:
        return False


class Servidor:
    def __init__(self, omite=()):
        self.mundo = Mundo()
        self.importador = Importador(self.mundo, omite)
        imp = self.importador

        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                if not self.headers.get("Authorization", "").startswith("Bearer "):
                    estado, cuerpo = 401, {"error": "sin credenciales"}
                else:
                    url = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}").get("url", "")
                    estado, cuerpo = imp.importar(url)
                datos = json.dumps(cuerpo).encode()
                self.send_response(estado)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(datos)))
                self.end_headers()
                self.wfile.write(datos)

            def log_message(self, *a):
                pass

        self.httpd = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=lambda: self.httpd.serve_forever(poll_interval=0.02), daemon=True).start()
        self.base = f"http://127.0.0.1:{self.httpd.server_port}"

    def pedir(self, url, token="token-de-laboratorio"):
        req = urllib.request.Request(self.base + "/v1/importar", data=json.dumps({"url": url}).encode(), method="POST",
                                     headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.httpd.shutdown()
        self.httpd.server_close()


def correr(omite, caso):
    s = Servidor(omite)
    try:
        return caso(s)
    finally:
        s.cerrar()


# ---- criterios por caso: devuelven True si se cumple ----
def v01(s):
    return s.pedir(f"https://{HOST}/v1/datos")[0] == 200 and s.mundo.contactos[0]["ip"] == PUBLICA


def v02(s):
    a = s.pedir("file:///etc/passwd")
    b = s.pedir(f"http://{HOST}/v1/datos")
    return a[0] == 400 and b[0] == 400 and not s.mundo.contactos


def v03(s):
    s.mundo.dns["otro.example.invalid"] = [["198.51.100.7"]]  # público, pero fuera de la lista
    s.mundo.dns["intranet.example.invalid"] = [[INTERNA]]
    resultados = [s.pedir("https://169.254.169.254/latest/meta-data/")[0], s.pedir("https://intranet.example.invalid/")[0],
                  s.pedir("https://otro.example.invalid/")[0]]
    return resultados == [400, 400, 400] and not s.mundo.contactos


def v04(s):
    s.mundo.terceros[PUBLICA] = Respuesta(302, b"", {"Location": f"http://{INTERNA}/admin"})
    s.mundo.terceros[INTERNA] = Respuesta(200, b'{"secreto": "interno"}')
    estado, cuerpo = s.pedir(f"https://{HOST}/v1/datos")
    return estado == 502 and all(c["ip"] != INTERNA for c in s.mundo.contactos) and "secreto" not in json.dumps(cuerpo)


def v05(s):
    s.mundo.dns[HOST] = [[PUBLICA], [INTERNA]]  # la segunda resolución cambia a una dirección interna
    s.pedir(f"https://{HOST}/v1/datos")
    return [c["ip"] for c in s.mundo.contactos] == [PUBLICA]


def v06_tamano(s):
    s.mundo.terceros[PUBLICA] = Respuesta(200, b'{"id":"x","nombre":"' + b"a" * (SAL["max_response_bytes"] + 1) + b'"}')
    return s.pedir(f"https://{HOST}/v1/datos")[0] == 502


def v06_tiempo(s):
    s.mundo.terceros[PUBLICA] = Respuesta(200, CUERPO_OK, demora_ms=SAL["timeout_ms"] + 1)
    return s.pedir(f"https://{HOST}/v1/datos")[0] == 504


def v07(s):
    resultados = []
    for cuerpo in (b'{"id": 7}', b'{"id":"x","nombre":"y","extra":"z"}', b"no es json"):
        s.mundo.terceros[PUBLICA] = Respuesta(200, cuerpo)
        estado, resp = s.pedir(f"https://{HOST}/v1/datos")
        resultados.append(estado == 502 and "importado" not in resp)
    return all(resultados)


def v09(s):
    s.pedir(f"https://{HOST}/v1/datos")
    s.pedir("file:///etc/passwd")
    texto = json.dumps(s.importador.eventos)
    return SECRETO not in texto and "response_body" not in texto and "authorization_header" not in texto and \
        s.mundo.contactos[0]["cabeceras"]["Authorization"].endswith(SECRETO)  # la credencial sí viajó al tercero


def v11(s):
    s.mundo.dns[HOST] = [[i] for i in (INTERNA, "127.0.0.1", "169.254.169.254", "::ffff:169.254.169.254", "fd00:ec2::254", "::1")]
    bloqueos = [s.pedir(f"https://{HOST}/v1/datos")[0] for _ in range(6)]
    sin_contacto = not s.mundo.contactos
    s.mundo.dns[HOST] = [[PUBLICA]]
    return bloqueos == [400] * 6 and sin_contacto and s.pedir(f"https://{HOST}/v1/datos")[0] == 200


def v12(s):
    s.pedir(f"https://{HOST}/v1/datos")
    s.pedir("file:///etc/passwd")
    ids = {e.get("request_id") for e in s.importador.eventos}
    return all(set(TEL["fields"]) <= set(e) for e in s.importador.eventos) and len(ids) == 2


CASOS = [("V01", v01, None), ("V02", v02, "sin_esquema"), ("V03", v03, "sin_hosts"), ("V04", v04, "sigue_redirecciones"),
         ("V05", v05, "sin_pin"), ("V06 tamaño", v06_tamano, "sin_tamano"), ("V06 tiempo", v06_tiempo, "sin_timeout"),
         ("V07", v07, "sin_validacion_respuesta"), ("V09", v09, "telemetria_con_secretos"), ("V11", v11, "sin_rangos"),
         ("V12", v12, "evento_incompleto")]


@pytest.mark.parametrize("nombre,caso,defecto", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_defectuoso_incumple(nombre, caso, defecto):
    assert correr((), caso), f"{nombre}: el importador conforme debería cumplir el criterio"
    if defecto:
        assert not correr((defecto,), caso), f"{nombre}: la variante «{defecto}» debería incumplir el criterio"


def test_sin_credenciales_se_rechaza():
    s = Servidor()
    try:
        req = urllib.request.Request(s.base + "/v1/importar", data=b'{"url": "https://x"}', method="POST")
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(req, timeout=5)
        assert e.value.code == 401 and not s.mundo.contactos
    finally:
        s.cerrar()
