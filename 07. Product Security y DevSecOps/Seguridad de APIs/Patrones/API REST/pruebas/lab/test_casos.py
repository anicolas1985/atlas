"""Casos de Validacion.md con parte automatizable contra un LABORATORIO AUTORIZADO.

Cubre V01–V06, V08, V12, V13, V17–V19 y V24. Estado: escritos, NO ejecutados contra ningún entorno.
Usan solo la biblioteca estándar. Sin las variables de entorno, cada caso se omite (skip) en lugar de fallar.
V07, V09–V11, V14–V16 y V20–V23 siguen en manual o dependen de la infraestructura: ver Validacion.md.
V16 no tiene estímulo HTTP: este contrato no declara cuerpo ni listado.

Variables:
  LAB_BASE_URL          p. ej. https://api.lab.example.invalid   (solo laboratorio autorizado)
  LAB_RESOURCE_A        id de un objeto del tenant A               (p. ej. r-123)
  LAB_RESOURCE_B        id de un objeto del tenant B
  LAB_TOKEN_A           token válido del usuario del tenant A, con scope resources:read
  LAB_TOKEN_EXPIRED     token vencido
  LAB_TOKEN_BAD_AUD     token con audiencia distinta
  LAB_TOKEN_BAD_ALG     token firmado con un algoritmo no permitido
  LAB_TOKEN_UNKNOWN_KID token cuyo kid no está en el JWKS de confianza
  LAB_TOKEN_SIN_SCOPE   token válido sin el scope resources:read
  LAB_RATE_LIMIT        cuota por minuto configurada en el laboratorio (default 60)
Solo para V24 (Authorization Server de laboratorio; los codes son de un solo uso y se obtienen con un cliente de laboratorio):
  LAB_AS_AUTHORIZE_URL  authorization endpoint
  LAB_AS_TOKEN_URL      token endpoint
  LAB_CLIENT_ID         client_id del cliente de laboratorio
  LAB_REDIRECT_URI      redirect_uri registrada
  LAB_CODE_S256_A       code emitido con code_challenge S256 (se canjea con un verifier incorrecto)
  LAB_CODE_S256_B       otro code emitido con S256 (se canjea sin verifier)
  LAB_CODE_NO_CHALLENGE code emitido sin code_challenge (se canjea presentando un verifier)
Ejecutar:  python3 -m pytest pruebas/lab -v
No registrar credenciales reales ni guardar los tokens en el repositorio.
"""
import base64
import hashlib
import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request

import pytest

BASE = os.environ.get("LAB_BASE_URL", "").rstrip("/")


def _necesita(*nombres):
    faltan = [n for n in nombres if not os.environ.get(n)]
    if faltan:
        pytest.skip("faltan variables de entorno: " + ", ".join(faltan))


def get(ruta, token=None):
    req = urllib.request.Request(BASE + ruta)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        cuerpo = e.read()
        try:
            return e.code, json.loads(cuerpo or b"{}")
        except ValueError:
            return e.code, {}


def solicitar(ruta, metodo="GET", token=None, cabeceras=None):
    """Devuelve (estado, cabeceras de la respuesta en minúsculas, cuerpo como texto)."""
    req = urllib.request.Request(BASE + ruta, method=metodo)
    for k, v in (cabeceras or {}).items():
        req.add_header(k, v)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read().decode("utf8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read().decode("utf8", "replace")


def test_v01_objeto_propio_devuelve_solo_id_y_name():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_A")
    estado, cuerpo = get(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}", os.environ["LAB_TOKEN_A"])
    assert estado == 200 and set(cuerpo) == {"id", "name"}


@pytest.mark.parametrize("var", ["LAB_TOKEN_EXPIRED", "LAB_TOKEN_BAD_AUD", "LAB_TOKEN_BAD_ALG"])
def test_v02_token_invalido_da_401(var):
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", var)
    estado, _ = get(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}", os.environ[var])
    assert estado == 401  # además: revisar en el evento de gateway que no hubo consulta al backend


def test_v02_sin_token_da_401():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A")
    assert get(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}")[0] == 401


def test_v03_objeto_de_otro_tenant_da_404_uniforme_sin_datos():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_B", "LAB_TOKEN_A")
    estado, cuerpo = get(f"/v1/resources/{os.environ['LAB_RESOURCE_B']}", os.environ["LAB_TOKEN_A"])
    assert estado == 404 and not ({"id", "name"} & set(cuerpo))
    # 404 uniforme: debe ser idéntico al de un id inexistente (no revelar existencia)
    inexistente = get("/v1/resources/r-no-existe-000", os.environ["LAB_TOKEN_A"])
    assert (estado, cuerpo) == inexistente


def test_v04_no_aparecen_atributos_internos():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_A")
    estado, cuerpo = get(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}", os.environ["LAB_TOKEN_A"])
    assert estado == 200
    assert isinstance(cuerpo, dict) and set(cuerpo) == {"id", "name"}
    assert isinstance(cuerpo["id"], str) and isinstance(cuerpo["name"], str)
    assert len(cuerpo["name"]) <= 120


def test_v05_superar_la_cuota_da_429():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_A")
    limite = int(os.environ.get("LAB_RATE_LIMIT", "60"))
    estados = [get(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}", os.environ["LAB_TOKEN_A"])[0]
               for _ in range(limite + 10)]
    assert 429 in estados


def test_v06_ruta_no_publicada_da_404():
    _necesita("LAB_BASE_URL", "LAB_TOKEN_A")
    assert get("/v1/ruta-no-publicada", os.environ["LAB_TOKEN_A"])[0] == 404


def test_v08_kid_desconocido_da_401_sin_datos():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_UNKNOWN_KID")
    estado, cuerpo = get(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}", os.environ["LAB_TOKEN_UNKNOWN_KID"])
    assert estado == 401 and not ({"id", "name"} & set(cuerpo))
    # además: con el JWKS caído, el gateway no acepta una clave de origen arbitrario (paso manual de V08)


def test_v12_encabezados_sobredimensionados_dan_431():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_A")
    # 8300 bytes: mayor que max_request_header_bytes (8192) de config.yaml
    estado, _, _ = solicitar(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}", token=os.environ["LAB_TOKEN_A"],
                             cabeceras={"X-Relleno": "a" * 8300})
    assert estado == 431


def test_v13_origen_no_permitido_no_recibe_access_control_allow_origin():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_A")
    ruta = f"/v1/resources/{os.environ['LAB_RESOURCE_A']}"
    origen = {"Origin": "https://origen-no-permitido.example.invalid"}
    _, cab, _ = solicitar(ruta, token=os.environ["LAB_TOKEN_A"], cabeceras=origen)
    assert "access-control-allow-origin" not in cab
    _, cab, _ = solicitar(ruta, metodo="OPTIONS", cabeceras={**origen, "Access-Control-Request-Method": "GET"})
    assert "access-control-allow-origin" not in cab


def test_v17_metodo_no_permitido_da_405():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_A")
    estado, _, _ = solicitar(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}", metodo="DELETE", token=os.environ["LAB_TOKEN_A"])
    assert estado == 405


def test_v17_respuesta_correcta_trae_las_cabeceras_de_seguridad_de_config():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_A")
    estado, cab, _ = solicitar(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}", token=os.environ["LAB_TOKEN_A"])
    assert estado == 200
    assert {"strict-transport-security", "x-content-type-options", "cache-control"} <= set(cab)


def test_v18_version_retirada_da_410_sin_traza():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_A")
    estado, _, cuerpo = solicitar(f"/v0/resources/{os.environ['LAB_RESOURCE_A']}", token=os.environ["LAB_TOKEN_A"])
    assert estado == 410
    assert not [x for x in ("Traceback", "Exception", "stacktrace", "/usr/", "/app/") if x in cuerpo]
    # además: el inventario publicado coincide con las rutas expuestas (paso manual de V18)


def test_v19_scope_insuficiente_da_403_sin_datos():
    _necesita("LAB_BASE_URL", "LAB_RESOURCE_A", "LAB_TOKEN_SIN_SCOPE")
    estado, cuerpo = get(f"/v1/resources/{os.environ['LAB_RESOURCE_A']}", os.environ["LAB_TOKEN_SIN_SCOPE"])
    assert estado == 403 and not ({"id", "name"} & set(cuerpo))
    # además: la restricción de un objeto dentro del mismo tenant se correlaciona con la matriz (paso manual de V19)


def test_v17_error_por_entrada_invalida_es_generico():
    _necesita("LAB_BASE_URL", "LAB_TOKEN_A")
    estado, _, cuerpo = solicitar("/v1/resources/id-invalido", token=os.environ["LAB_TOKEN_A"])
    assert estado == 400
    assert not [x for x in ("Traceback", "Exception", "stacktrace", "/usr/", "/app/") if x in cuerpo]
    # además: provocar un error interno y revisar el registro (paso manual de V17)


def _canjear(code, verifier=None):
    """POST al token endpoint; devuelve (estado, error OAuth)."""
    campos = {"grant_type": "authorization_code", "code": code, "client_id": os.environ["LAB_CLIENT_ID"],
              "redirect_uri": os.environ["LAB_REDIRECT_URI"]}
    if verifier is not None:
        campos["code_verifier"] = verifier
    req = urllib.request.Request(os.environ["LAB_AS_TOKEN_URL"], data=urllib.parse.urlencode(campos).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, ""
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}").get("error", "")
        except ValueError:
            return e.code, ""


_AS = ("LAB_AS_TOKEN_URL", "LAB_CLIENT_ID", "LAB_REDIRECT_URI")


def test_v24_canje_con_verifier_incorrecto_da_invalid_grant():
    _necesita(*_AS, "LAB_CODE_S256_A")
    assert _canjear(os.environ["LAB_CODE_S256_A"], secrets.token_urlsafe(48)) == (400, "invalid_grant")


def test_v24_canje_sin_verifier_da_invalid_grant():
    _necesita(*_AS, "LAB_CODE_S256_B")
    assert _canjear(os.environ["LAB_CODE_S256_B"]) == (400, "invalid_grant")


def test_v24_canje_de_un_code_sin_challenge_con_verifier_es_rechazado():  # RFC 9700 4.8.2 (degradación de PKCE)
    _necesita(*_AS, "LAB_CODE_NO_CHALLENGE")
    assert _canjear(os.environ["LAB_CODE_NO_CHALLENGE"], secrets.token_urlsafe(48)) == (400, "invalid_grant")


class _SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def test_v24_redirect_uri_con_sufijo_no_recibe_redireccion():  # RFC 9700 2.1 y 4.1.3 (coincidencia exacta)
    _necesita("LAB_AS_AUTHORIZE_URL", "LAB_CLIENT_ID", "LAB_REDIRECT_URI")
    modificada = os.environ["LAB_REDIRECT_URI"].rstrip("/") + "/sufijo"
    desafio = base64.urlsafe_b64encode(hashlib.sha256(secrets.token_urlsafe(48).encode()).digest()).rstrip(b"=").decode()
    consulta = urllib.parse.urlencode({"response_type": "code", "client_id": os.environ["LAB_CLIENT_ID"], "redirect_uri": modificada,
                                       "code_challenge": desafio, "code_challenge_method": "S256", "state": secrets.token_urlsafe(8)})
    try:
        urllib.request.build_opener(_SinRedireccion).open(os.environ["LAB_AS_AUTHORIZE_URL"] + "?" + consulta, timeout=5)
        destino = ""
    except urllib.error.HTTPError as e:
        destino = e.headers.get("Location", "")
    assert not destino.startswith(modificada)


@pytest.mark.parametrize("caso,requisito", [
    ("V07", "interrumpir la fuente F10 y comprobar la alerta de pérdida de cobertura en el SIEM"),
    ("V09", "dejar no disponible el PDP y comprobar que no se concede acceso (requiere control del PDP)"),
    ("V10", "intentar llegar al backend desde una red externa del laboratorio (prueba de conectividad autorizada)"),
])
def test_v07_v09_y_v10_requieren_control_de_la_infraestructura(caso, requisito):
    pytest.skip(f"{caso}: manual o dependiente de la infraestructura del laboratorio: {requisito}")
