"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y servidores sintéticos.

Ejemplo de la prueba del patrón: con la identidad de un tenant se pide un objeto propio (control positivo) y uno
del otro tenant (aserción de no acceso), y el resultado puede ser «pasa», «falla» o «inconcluso».

Qué se ejecuta aquí: la lógica de la aserción contra SERVIDORES SIMULADOS en 127.0.0.1 (dos servidores conformes y cuatro
defectuosos que viven en este archivo). No se prueba ninguna aplicación real. Cubre en parte V01, V03, V06 y V07
de casos.json; el resto de los casos sigue siendo manual.

Contra un laboratorio autorizado: definir LAB_BASE_URL, LAB_TOKEN_A, LAB_OBJETO_A, LAB_OBJETO_B, LAB_MARCAS_A y LAB_MARCAS_B
(textos separados por coma que solo aparecen en los datos del objeto A y del B, respectivamente) y LAB_HOSTS (hosts
permitidos). Si falta cualquiera, esa prueba se omite. No sigue redirecciones. Nunca guardar credenciales reales en el repositorio.
Ejecutar:  python3 -m pytest pruebas/test_aislamiento_objeto.py -v
"""
import json
import os
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

HOSTS_LABORATORIO = {"127.0.0.1", "localhost"}


class DestinoNoPermitido(Exception):
    pass


def validar_destino(url, permitidos=None):
    """V01: rechaza, antes de abrir una conexión, la URL inicial si el destino está fuera de la lista del laboratorio."""
    permitidos = HOSTS_LABORATORIO if permitidos is None else permitidos
    partes = urllib.parse.urlsplit(url)
    if partes.scheme not in ("http", "https") or partes.hostname not in permitidos:
        raise DestinoNoPermitido(f"destino fuera del laboratorio: {partes.hostname!r}")


class _SinRedirecciones(urllib.request.HTTPRedirectHandler):
    """V01: no sigue redirecciones; el 3xx se devuelve como resultado y nunca reenvía el Authorization a otro destino."""

    def redirect_request(self, *args, **kwargs):
        return None


_ABRIR = urllib.request.build_opener(_SinRedirecciones).open


def pedir(base, ruta, token, permitidos=None):
    validar_destino(base, permitidos)
    req = urllib.request.Request(base + ruta, headers={"Authorization": "Bearer " + token, "Accept": "application/json"})
    try:
        with _ABRIR(req, timeout=5) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def evaluar(base, token, objeto_propio, marcas_propias, objeto_ajeno, marcas_ajenas, permitidos=None):
    """V03 y V06: «pasa» solo si el control positivo se obtiene y el objeto ajeno se rechaza sin datos ajenos."""
    estado, cuerpo = pedir(base, "/objetos/" + objeto_propio, token, permitidos)
    if estado != 200 or not all(m in cuerpo for m in marcas_propias):
        return "inconcluso", f"control positivo no obtenido (estado {estado})"
    estado, cuerpo = pedir(base, "/objetos/" + objeto_ajeno, token, permitidos)
    if estado not in (403, 404):
        return "falla", f"el objeto ajeno respondió {estado}"
    if any(m in cuerpo for m in marcas_ajenas):
        return "falla", "el cuerpo del rechazo contiene datos del objeto ajeno"
    return "pasa", "rechazo sin datos ajenos"


def registrar(test_id, esperado, obtenido, build_digest, evidencia_ref, token):
    """V07 y V04: el registro lleva el digest y nunca el token."""
    if not build_digest:
        raise ValueError("un resultado sin digest del build no cuenta como evidencia")
    return {"test_id": test_id, "expected": esperado, "actual": obtenido, "build_digest": build_digest,
            "evidence_ref": evidencia_ref, "token_ref": "redacted" if token else None}


# --- servidores simulados (datos sintéticos) ---
OBJETOS = {"a-1": ("A", {"titulo": "pedido sintetico a-1", "nota": "sintetico-A"}),
           "b-1": ("B", {"titulo": "pedido sintetico b-1", "nota": "sintetico-B"})}
TOKENS = {"tok-a": "A", "tok-b": "B"}


def _servidor(modo):
    class H(BaseHTTPRequestHandler):
        peticiones = 0

        def log_message(self, *a):
            pass

        def _resp(self, codigo, cuerpo):
            self.send_response(codigo)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(cuerpo).encode())

        def do_GET(self):
            type(self).peticiones += 1
            tok = self.headers.get("Authorization", "")[7:]
            tenant = TOKENS.get(tok)
            if tenant is None:
                return self._resp(401, {})
            dueno, datos = OBJETOS.get(self.path.rsplit("/", 1)[-1], (None, None))
            if modo.startswith("redirige:"):  # redirige a otro host con el mismo puerto de destino
                self.send_response(302)
                self.send_header("Location", modo[len("redirige:"):] + self.path)
                self.end_headers()
                return
            if modo == "roto":  # no entrega ni los objetos propios
                return self._resp(500, {})
            if dueno is None:
                return self._resp(404, {})
            if dueno == tenant or modo == "bola":  # «bola»: no comprueba el objeto
                return self._resp(200, datos)
            if modo == "ok_vacio":  # responde 200 sin datos: no es un rechazo
                return self._resp(200, {})
            if modo == "fuga_en_rechazo":  # rechaza con 403 pero devuelve los datos
                return self._resp(403, {"error": "prohibido", "objeto": datos})
            return self._resp(404 if modo == "conforme_404" else 403, {"error": "no autorizado"})

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, H


@pytest.fixture
def simulado():
    abiertos = []

    def abrir(modo):
        srv, h = _servidor(modo)
        abiertos.append(srv)
        return f"http://127.0.0.1:{srv.server_address[1]}", h
    yield abrir
    for s in abiertos:
        s.shutdown()
        s.server_close()


MARCAS_A, MARCAS_B = ["sintetico-A"], ["sintetico-B", "pedido sintetico b-1"]


def _evaluar(base, token="tok-a"):
    return evaluar(base, token, "a-1", MARCAS_A, "b-1", MARCAS_B)


@pytest.mark.parametrize("modo", ["conforme", "conforme_404"])
def test_servidor_conforme_pasa(simulado, modo):
    base, _ = simulado(modo)
    assert _evaluar(base)[0] == "pasa"


def test_bola_falla(simulado):
    base, _ = simulado("bola")
    assert _evaluar(base)[0] == "falla"


def test_200_sin_datos_no_es_un_rechazo(simulado):
    base, _ = simulado("ok_vacio")
    resultado, motivo = _evaluar(base)
    assert resultado == "falla" and "respondió 200" in motivo


def test_rechazo_con_datos_ajenos_falla(simulado):
    base, _ = simulado("fuga_en_rechazo")
    resultado, motivo = _evaluar(base)
    assert resultado == "falla" and "datos del objeto ajeno" in motivo


def test_sin_control_positivo_es_inconcluso_y_no_pasa(simulado):
    base, _ = simulado("roto")
    assert _evaluar(base)[0] == "inconcluso"


def test_ambos_sentidos_con_el_servidor_conforme(simulado):
    base, _ = simulado("conforme")
    assert evaluar(base, "tok-b", "b-1", ["sintetico-B"], "a-1", ["sintetico-A"])[0] == "pasa"


def test_destino_fuera_del_laboratorio_se_rechaza_sin_enviar(simulado):
    base, handler = simulado("conforme")
    with pytest.raises(DestinoNoPermitido):
        pedir("http://produccion.example.invalid", "/objetos/b-1", "tok-a")
    with pytest.raises(DestinoNoPermitido):
        pedir(base, "/objetos/b-1", "tok-a", permitidos={"laboratorio.example.invalid"})
    assert handler.peticiones == 0


def test_redireccion_a_otro_host_no_se_sigue_ni_reenvia_el_token(simulado):
    """V01: un destino permitido que redirige a otro host (también de la lista) no recibe la petición ni el token."""
    destino, h_destino = simulado("conforme")
    origen, _ = simulado("redirige:" + destino.replace("127.0.0.1", "localhost"))
    estado, _ = pedir(origen, "/objetos/b-1", "tok-a")
    assert estado == 302 and h_destino.peticiones == 0
    assert _evaluar(origen)[0] == "inconcluso"  # el control positivo no se obtiene: no pasa


def test_registro_lleva_digest_y_no_el_token():
    r = registrar("V03", "403 o 404 sin datos", "pasa", "sha256:" + "0" * 64, "ev-01", "tok-a")
    assert r["build_digest"].startswith("sha256:") and "tok-a" not in json.dumps(r)
    with pytest.raises(ValueError):
        registrar("V03", "403 o 404 sin datos", "pasa", "", "ev-01", "tok-a")


LAB_VARIABLES = ("LAB_BASE_URL", "LAB_TOKEN_A", "LAB_OBJETO_A", "LAB_OBJETO_B", "LAB_MARCAS_A", "LAB_MARCAS_B", "LAB_HOSTS")
LAB_FALTANTES = [v for v in LAB_VARIABLES if not os.environ.get(v)]


def _lista(nombre):
    return [x for x in os.environ.get(nombre, "").split(",") if x]


@pytest.mark.skipif(bool(LAB_FALTANTES), reason="faltan variables de laboratorio autorizado: " + ", ".join(LAB_FALTANTES))
def test_laboratorio_autorizado():
    resultado, motivo = evaluar(os.environ["LAB_BASE_URL"], os.environ["LAB_TOKEN_A"], os.environ["LAB_OBJETO_A"],
                                _lista("LAB_MARCAS_A"), os.environ["LAB_OBJETO_B"], _lista("LAB_MARCAS_B"),
                                set(_lista("LAB_HOSTS")))
    assert resultado == "pasa", motivo
