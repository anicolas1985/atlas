"""GENERADO por .atlas/visual/build_pruebas.py: no editar a mano. Las reglas están en politica.json.

Política como código: verifica config.yaml contra la regla recomendada de cada parámetro, sin infraestructura,
y la coherencia entre parametros.json, casos.json y arquitectura.json. Debe fallar si alguien relaja un valor.
Ejecutar:  python3 -m pytest pruebas/test_politica.py -v
"""
import json
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((RAIZ / "config.yaml").read_text(encoding="utf8"))
REGLAS = json.loads((RAIZ / "politica.json").read_text(encoding="utf8"))["reglas"]
_PJ = json.loads((RAIZ / "parametros.json").read_text(encoding="utf8"))
PARAMS = _PJ["parametros"]
BORRADOR = bool(_PJ.get("borrador"))  # borrador estructural: análisis experto pendiente
CASOS = {c["id"] for c in json.loads((RAIZ / "casos.json").read_text(encoding="utf8"))["casos"]}
ARQ = json.loads((RAIZ / "arquitectura.json").read_text(encoding="utf8"))


def _valor(ruta):
    v = CFG
    for k in ruta.split("."):
        v = v[k]
    return v


OPERADORES = {
    "eq": lambda v, x: v == x,
    "en": lambda v, x: v in x,
    "subconjunto": lambda v, x: bool(v) and set(v) <= set(x),
    "contiene_todos": lambda v, x: set(x) <= set(v),
    "no_contiene": lambda v, x: x not in v,
    "le": lambda v, x: v <= x,
    "ge": lambda v, x: v >= x,
    "entre": lambda v, x: x[0] <= v <= x[1],
    "es_lista": lambda v, x: isinstance(v, list),
    "es_verdadero": lambda v, x: v is True,
    "no_vacio": lambda v, x: isinstance(v, (list, str, dict)) and len(v) > 0,
    "empieza_con": lambda v, x: str(v).startswith(x),
}


@pytest.mark.parametrize("r", REGLAS, ids=lambda r: r["descripcion"])
def test_regla(r):
    assert OPERADORES[r["operador"]](_valor(r["ruta"]), r.get("valor")), (
        f"{r['ruta']} = {_valor(r['ruta'])!r} incumple «{r['descripcion']}» ({r.get('fuente', 'criterio de ingeniería')})")


@pytest.mark.parametrize("p", [p for p in PARAMS if p.get("prueba") and p["prueba"] != "—"], ids=lambda p: p["nombre"])
def test_parametro_apunta_a_un_caso_que_existe(p):
    assert p["prueba"] in CASOS, f"{p['prueba']} no está en casos.json"


@pytest.mark.skipif(BORRADOR, reason="borrador estructural: rangos y riesgos pendientes de análisis")
def test_todo_parametro_tiene_rango_y_riesgos():
    faltan = [p["nombre"] for p in PARAMS if not (p.get("recomendado") and p.get("riesgo_laxo") and p.get("riesgo_estricto"))]
    assert not faltan, f"sin rango o riesgos: {faltan}"


def test_no_hay_parametro_revisado_sin_clausula():
    mal = [p["nombre"] for p in PARAMS if p["revision"] == "revisada" and not all(f.get("clausula") for f in p["fundamento"])]
    assert not mal, f"'revisada' exige cláusula: {mal}"


def test_el_modelo_de_amenazas_solo_cita_parametros_y_casos_que_existen():
    nombres = {p["nombre"] for p in PARAMS}
    for f in ARQ["flujos"]:
        for s in f.get("stride", []):
            assert set(s["parametros"]) <= nombres, f"{f['id']}: parámetro inexistente"
            assert s["caso"] is None or s["caso"] in CASOS, f"{f['id']}: caso inexistente"


@pytest.mark.skipif(BORRADOR, reason="borrador estructural: casos por parámetro pendientes de análisis")
def test_todo_parametro_tiene_caso_de_prueba():
    sin = [p["nombre"] for p in PARAMS if not p.get("prueba") or p["prueba"] == "—"]
    assert not sin, f"sin caso de prueba: {sin}"
