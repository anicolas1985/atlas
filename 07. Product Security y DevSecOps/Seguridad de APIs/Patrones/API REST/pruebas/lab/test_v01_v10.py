"""Casos V01–V10 de Validacion.md contra un endpoint de LABORATORIO AUTORIZADO.

Estado: escritos, NO ejecutados contra ningún entorno. Usan solo la biblioteca estándar.
Sin las variables de entorno, cada caso se omite (skip) en lugar de fallar.

Variables:
  LAB_BASE_URL          p. ej. https://api.lab.example.invalid   (solo laboratorio autorizado)
  LAB_RESOURCE_A        id de un objeto del tenant A               (p. ej. r-123)
  LAB_RESOURCE_B        id de un objeto del tenant B
  LAB_TOKEN_A           token válido del usuario del tenant A
  LAB_TOKEN_EXPIRED     token vencido
  LAB_TOKEN_BAD_AUD     token con audiencia distinta
  LAB_TOKEN_BAD_ALG     token firmado con un algoritmo no permitido
  LAB_RATE_LIMIT        cuota por minuto configurada en el laboratorio (default 60)
Ejecutar:  python3 -m pytest pruebas/lab -v
No registrar credenciales reales ni guardar los tokens en el repositorio.
"""
import json
import os
import urllib.error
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


@pytest.mark.parametrize("caso,requisito", [
    ("V07", "interrumpir la fuente F10 y comprobar la alerta de pérdida de cobertura en el SIEM"),
    ("V08", "presentar un kid desconocido con el JWKS indisponible (requiere cortar el JWKS en el laboratorio)"),
    ("V09", "dejar no disponible el PDP y comprobar que no se concede acceso (requiere control del PDP)"),
    ("V10", "intentar llegar al backend desde una red externa del laboratorio (prueba de conectividad autorizada)"),
])
def test_v07_a_v10_requieren_control_de_la_infraestructura(caso, requisito):
    pytest.skip(f"{caso}: manual o dependiente de la infraestructura del laboratorio: {requisito}")
