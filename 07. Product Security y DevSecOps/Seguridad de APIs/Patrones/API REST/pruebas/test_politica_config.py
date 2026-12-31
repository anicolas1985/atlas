"""Verificación estática de config.yaml contra la regla recomendada de cada parámetro.

No necesita infraestructura: lee los archivos del patrón. Es "política como código":
si alguien relaja un valor (p. ej. agrega HS256 o desactiva verify_peer), la prueba falla.

Ejecutar:  python3 -m pytest pruebas/test_politica_config.py -v
Los umbrales marcados "criterio de ingeniería" no son normativos: ajustarlos es una decisión del dueño del patrón.
"""
import json
import re
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
CFG = yaml.safe_load((RAIZ / "config.yaml").read_text(encoding="utf8"))
PARAMS = json.loads((RAIZ / "parametros.json").read_text(encoding="utf8"))["parametros"]
CASOS = json.loads((RAIZ / "casos.json").read_text(encoding="utf8"))["casos"]
IDS_CASOS = {c["id"] for c in CASOS}

ASIMETRICOS = {"RS256", "RS384", "RS512", "PS256", "PS384", "PS512", "ES256", "ES384", "ES512", "EdDSA"}
PROHIBIDOS_EN_TELEMETRIA = {"authorization_header", "access_token", "code_verifier", "raw_payload"}


def test_oauth_authorization_code_con_pkce_s256_y_redirect_exacta():  # RFC 9700 2.1, 2.1.1 y 4.1.3
    a = CFG["authorization_server"]
    assert a["flow"] == "authorization_code"
    assert a["pkce_method"] == "S256"
    assert a["redirect_uri_match"] == "exact"


def test_token_de_vida_corta():  # criterio de ingeniería, no normativo
    assert 0 < CFG["authorization_server"]["access_token_ttl_seconds"] <= 900


def test_algoritmos_solo_asimetricos_y_sin_none():  # RFC 8725 3.1
    algs = set(CFG["gateway"]["allowed_algorithms"])
    assert algs and algs <= ASIMETRICOS
    assert not {a.lower() for a in algs} & {"none"}


def test_emisor_y_audiencia_definidos_y_jwks_https():  # RFC 8725 3.8 y 3.9
    g = CFG["gateway"]
    assert g["issuer"].startswith("https://") and g["audience"]
    assert g["jwks_uri"].startswith("https://")
    assert g["jwks_unknown_key"] == "reject_if_not_verifiable"


def test_tolerancia_de_reloj_acotada():  # criterio de ingeniería
    assert 0 <= CFG["gateway"]["clock_skew_seconds"] <= 60


def test_cuota_y_timeout_definidos():  # API4:2023 exige que exista cuota; el valor es de cada API
    g = CFG["gateway"]
    assert g["rate_limit_per_subject_per_minute"] > 0
    assert 0 < g["request_timeout_ms"] <= 10000  # criterio de ingeniería


def test_limites_de_cuerpo_y_pagina_y_metodos_y_errores():  # API4:2023 y API8:2023 (criterio de ingeniería en los valores)
    g = CFG["gateway"]
    assert 0 < g["max_request_body_bytes"] <= 10485760
    assert 0 < g["max_page_size"] <= 1000
    assert set(g["allowed_methods"]) <= {"GET", "POST", "PUT", "PATCH", "DELETE"} and "TRACE" not in g["allowed_methods"]
    assert {"Strict-Transport-Security", "X-Content-Type-Options"} <= set(g["security_headers"])
    assert CFG["backend"]["error_detail"] == "generic"


def test_gobierno_de_la_api_inventario_y_retiro():  # API9:2023
    v = CFG["governance"]
    assert v["api_inventory_required"] is True and v["spec_published"] is True
    assert v["retired_version_status"] == 410
    assert 1 <= v["deprecation_review_days"] <= 365


def test_jwks_con_cache_acotada_y_limite_de_encabezados():  # criterio de ingeniería
    g = CFG["gateway"]
    assert 0 < g["jwks_cache_ttl_seconds"] <= 3600
    assert 0 < g["max_request_header_bytes"] <= 16384


def test_cors_sin_comodin():  # API8:2023
    origenes = CFG["gateway"]["cors_allowed_origins"]
    assert isinstance(origenes, list) and "*" not in origenes


def test_retencion_de_eventos_definida():  # el valor lo fija el requisito aplicable
    assert CFG["telemetry"]["retention_days"] > 0


def test_backend_deniega_por_defecto_y_autoriza_objeto():  # API1:2023, AC-3
    b = CFG["backend"]
    assert b["object_authorization"] == "required"
    assert b["tenant_source"] == "verified_identity_context"
    assert b["default_decision"] == "deny"
    assert b["direct_access_from_internet"] == "denied"
    assert b["response_allowlist"] == ["id", "name"]  # API3:2023


def test_base_de_datos_parametrizada_con_filtro_de_tenant_y_minimo_privilegio():  # AC-6
    d = CFG["database"]
    assert d["parameterized_queries"] is True
    assert d["tenant_filter"] == "required"
    assert "read_only" in d["role"]


def test_transporte_tls13_con_verificacion_de_pares():  # SC-8 + NIST SP 800-52r2
    t = CFG["transport"]
    assert str(t["preferred_tls"]) == "1.3"
    assert t["verify_peer"] is True


def test_telemetria_excluye_secretos_y_no_los_registra():
    tel = CFG["telemetry"]
    assert PROHIBIDOS_EN_TELEMETRIA <= set(tel["exclude"])
    assert not PROHIBIDOS_EN_TELEMETRIA & set(tel["fields"])


@pytest.mark.parametrize("p", [p for p in PARAMS if re.fullmatch(r"V\d+", p.get("prueba", ""))], ids=lambda p: p["nombre"])
def test_cada_parametro_apunta_a_un_caso_que_existe(p):
    assert p["prueba"] in IDS_CASOS, f"{p['prueba']} no está en casos.json"


def test_cada_caso_automatizable_tiene_su_prueba_pytest_de_laboratorio():
    lab = (RAIZ / "pruebas" / "lab" / "test_casos.py").read_text(encoding="utf8").lower()
    faltan = [c["id"] for c in CASOS if c["modo"] != "manual" and f"test_{c['id'].lower()}_" not in lab]
    assert not faltan, f"sin prueba pytest: {faltan}"


def test_todo_parametro_tiene_riesgo_en_ambos_sentidos():
    faltan = [p["nombre"] for p in PARAMS if not (p.get("riesgo_laxo") and p.get("riesgo_estricto") and p.get("recomendado"))]
    assert not faltan, f"sin rango o riesgos: {faltan}"


def test_no_hay_parametro_marcado_revisado_sin_clausula():
    mal = [p["nombre"] for p in PARAMS if p["revision"] == "revisada" and not all(f.get("clausula") for f in p["fundamento"])]
    assert not mal, f"'revisada' exige cláusula: {mal}"


def test_el_modelo_de_amenazas_solo_cita_parametros_y_casos_que_existen():
    arq = json.loads((RAIZ / "arquitectura.json").read_text(encoding="utf8"))
    nombres = {p["nombre"] for p in PARAMS}
    for f in arq["flujos"]:
        for s in f.get("stride", []):
            assert set(s["parametros"]) <= nombres, f"{f['id']}: parámetro inexistente"
            assert s["caso"] is None or s["caso"] in IDS_CASOS, f"{f['id']}: caso inexistente"


def test_toda_amenaza_stride_tiene_caso():
    arq = json.loads((RAIZ / "arquitectura.json").read_text(encoding="utf8"))
    sin = [f"{f['id']}: {s['amenaza']}" for f in arq["flujos"] for s in f.get("stride", []) if not s["caso"]]
    assert not sin, f"amenazas sin caso: {sin}"


def test_todo_parametro_tiene_caso_de_prueba():
    sin = [p["nombre"] for p in PARAMS if not re.fullmatch(r"V\d+", p.get("prueba", ""))]
    assert not sin, f"sin caso de prueba: {sin}"


def test_cada_fila_stride_cita_un_caso_que_cubre_sus_parametros():
    """La referencia no admite una fila cuya mitigación la observe otro caso."""
    arq = json.loads((RAIZ / "arquitectura.json").read_text(encoding="utf8"))
    por_caso = {c["id"]: set(c.get("parametros") or []) for c in CASOS}
    mal = []
    for f in arq["flujos"]:
        for s in f.get("stride", []):
            fuera = [n for n in s.get("parametros", []) if n not in por_caso[s["caso"]]]
            if fuera:
                mal.append(f"{f['id']} {s['caso']}: {fuera}")
    assert not mal, "parámetros que el caso citado no cubre:\n  " + "\n  ".join(mal)


def test_el_contrato_declara_los_estados_que_afirman_los_casos_y_no_tiene_cuerpo():
    spec = yaml.safe_load((RAIZ / "openapi.yaml").read_text(encoding="utf8"))
    texto = json.dumps(spec)
    for codigo in ("400", "401", "403", "404", "405", "410", "413", "429", "431", "503"):
        assert codigo in texto, codigo
    recurso = spec["paths"]["/v1/resources/{resource_id}"]
    assert "requestBody" not in recurso["get"]
    assert "requestBody" not in json.dumps(recurso["get"].get("parameters", []))
    assert "/v0/resources/{resource_id}" in spec["paths"]
    assert spec["info"]["version"] == "0.4.0"
