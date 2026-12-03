"""GENERADO por .atlas/visual/build_pruebas.py desde casos.json: no editar a mano.

Ejecuta contra un endpoint de LABORATORIO AUTORIZADO los casos con peticiones de casos.json.
Sin variables de entorno, cada caso se omite (skip) en lugar de fallar. Solo biblioteca estándar.

Cada `{{nombre}}` de casos.json se lee de la variable de entorno LAB_NOMBRE (por ejemplo `{{token_a}}` -> LAB_TOKEN_A,
`{{base_url}}` -> LAB_BASE_URL). Nunca guardar credenciales reales en el repositorio.
Ejecutar:  python3 -m pytest pruebas/lab -v
"""
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

import pytest

CASOS = json.loads((Path(__file__).resolve().parents[2] / "casos.json").read_text(encoding="utf8"))["casos"]
AUTOMATIZABLES = [c for c in CASOS if c["peticiones"]]


def _var(m):
    nombre = "LAB_" + m.group(1).upper()
    valor = os.environ.get(nombre)
    if not valor:
        pytest.skip(f"falta la variable de entorno {nombre}")
    return valor


def _sustituir(texto):
    return re.sub(r"\{\{(\w+)\}\}", _var, texto)


def _llamar(p):
    url = _sustituir("{{base_url}}" + p["ruta"])
    cabeceras = {"Accept": "application/json", **{k: _sustituir(v) for k, v in p.get("cabeceras", {}).items()}}
    if p.get("token"):
        cabeceras["Authorization"] = "Bearer " + _sustituir("{{" + p["token"] + "}}")
    cuerpo = None
    if p.get("cuerpo") is not None:
        cuerpo = _sustituir(json.dumps(p["cuerpo"])).encode()
        cabeceras["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=cuerpo, method=p.get("metodo", "GET"), headers=cabeceras)
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            texto = r.read().decode() or "{}"
            codigo = r.status
    except urllib.error.HTTPError as e:
        texto, codigo = (e.read().decode() or "{}"), e.code
    try:
        return codigo, texto, json.loads(texto)
    except ValueError:
        return codigo, texto, {}


@pytest.mark.parametrize("caso", AUTOMATIZABLES, ids=lambda c: c["id"])
def test_caso(caso):
    guardado = {}
    for p in caso["peticiones"]:
        if p.get("rafaga"):
            limite = int(os.environ.get("LAB_LIMITE_CUOTA", "60"))
            assert 429 in [_llamar(p)[0] for _ in range(limite + 10)], "no se observó 429"
            continue
        codigo, texto, cuerpo = _llamar(p)
        if "estado" in p:
            assert codigo == p["estado"], f"{p['nombre']}: esperado {p['estado']}, obtenido {codigo}"
        if p.get("claves_exactas"):
            assert sorted(cuerpo) == sorted(p["claves_exactas"]), p["nombre"]
        if p.get("claves_permitidas"):
            assert set(cuerpo) <= set(p["claves_permitidas"]), p["nombre"]
        if p.get("sin_claves"):
            assert not set(p["sin_claves"]) & set(cuerpo), p["nombre"]
        if p.get("guardar_cuerpo"):
            guardado[p["guardar_cuerpo"]] = texto
        if p.get("igual_a"):
            assert texto == guardado[p["igual_a"]], f"{p['nombre']}: el cuerpo debe ser idéntico al guardado"


@pytest.mark.parametrize("caso", [c for c in CASOS if c.get("pasos_manuales")], ids=lambda c: c["id"])
def test_manual(caso):
    pytest.skip(f"{caso['id']} es manual o depende de la infraestructura: " + " | ".join(caso["pasos_manuales"]))
