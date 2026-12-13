#!/usr/bin/env python3
"""Valida la exportación OSCAL contra el esquema oficial 1.1.2 y los control-id contra el catálogo NIST 800-53 Rev.5.
Necesita red y `jsonschema`. No corre en CI. Uso: python3 -I validar.py"""
import json, os, urllib.request
import jsonschema

AQUI = os.path.dirname(os.path.abspath(__file__))
ESQUEMA = "https://github.com/usnistgov/OSCAL/releases/download/v1.1.2/oscal_component_schema.json"
CATALOGO = "https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json"


def bajar(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read().decode("utf8")


def main():
    t = bajar(ESQUEMA)
    # El esquema usa clases Unicode de ECMAScript que `re` de Python no entiende.
    t = t.replace("\\\\p{L}", "[^\\\\W\\\\d_]").replace("\\\\p{N}", "\\\\d")
    doc = json.load(open(os.path.join(AQUI, "atlas-component-definition.json"), encoding="utf8"))
    errores = list(jsonschema.Draft7Validator(json.loads(t)).iter_errors(doc))
    cat = json.loads(bajar(CATALOGO))["catalog"]
    ids = set()

    def rec(cs):
        for c in cs:
            ids.add(c["id"]); rec(c.get("controls", []))
    for g in cat["groups"]:
        rec(g.get("controls", []))
    usados = {r["control-id"] for c in doc["component-definition"]["components"]
              for i in c.get("control-implementations", []) for r in i["implemented-requirements"]}
    faltan = sorted(usados - ids)
    print(f"Errores de esquema: {len(errores)}; control-id usados: {len(usados)}; inexistentes en el catálogo: {faltan}")
    raise SystemExit(1 if errores or faltan else 0)


if __name__ == "__main__":
    main()
