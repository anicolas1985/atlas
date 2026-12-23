#!/usr/bin/env python3
"""Genera la definición de componentes OSCAL de ATLAS a partir de los patrones.

Cada patrón es un componente (tipo `guidance`) que implementa controles NIST SP 800-53 Rev.5.
Los controles salen de diagrama.json (grupo «Fundamentos») y de politica.json (campo `fuente`).
Salida determinista: `.atlas/oscal/atlas-component-definition.json`. Uso: build_oscal.py [--check]
"""
import glob, json, os, re, sys, uuid

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SALIDA = os.path.join(RAIZ, ".atlas", "oscal", "atlas-component-definition.json")
NS = uuid.UUID("6f1c2d3e-0a1b-4c5d-8e9f-a0b1c2d3e4f5")
CATALOGO = "https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json"
CTRL = re.compile(r"\b([A-Z]{2}-\d+(?:\(\d+\))?)\b")
ID = r"[A-Z]{2}-\d+(?:\(\d+\))?"
# «NIST SP 800-53 [Rev.5] · AC-6» o una lista «· IA-2(8), SC-23 y AU-3». Se acepta con o sin «Rev.5».
LISTA = re.compile(r"800-53(?:\s+Rev\.\s?5)?\s*·\s*(" + ID + r"(?:\s*(?:,|;|\sy\s|\se\s|\so\s)\s*" + ID + r")*)")
FIJA = "2026-12-07T00:00:00Z"  # fecha fija: la salida no depende del reloj


def uid(*partes):
    return str(uuid.uuid5(NS, "|".join(partes)))


def control_id(c):
    """AC-6(1) -> ac-6.1 (forma de identificador OSCAL)."""
    m = re.fullmatch(r"([A-Z]{2})-(\d+)(?:\((\d+)\))?", c)
    return f"{m[1].lower()}-{m[2]}" + (f".{m[3]}" if m[3] else "")


def cadenas(nodo):
    """Todas las cadenas de un JSON, recursivamente."""
    if isinstance(nodo, str):
        yield nodo
    elif isinstance(nodo, dict):
        for v in nodo.values():
            yield from cadenas(v)
    elif isinstance(nodo, list):
        for v in nodo:
            yield from cadenas(v)


def controles_en_texto(texto):
    """Controles NIST de una etiqueta de diagrama, en el formato con o sin «Rev.5» y en listas."""
    return {c for m in LISTA.finditer(texto) for c in re.findall(ID, m[1])}


def leer(ruta):
    with open(ruta, encoding="utf8") as f:
        return json.load(f)


def controles_de(carpeta):
    """Controles NIST con la regla de política que los usa, si existe."""
    reglas = {}
    ruta = os.path.join(carpeta, "politica.json")
    if os.path.exists(ruta):
        for r in leer(ruta).get("reglas", []):
            if r.get("fuente") and CTRL.fullmatch(r["fuente"]):
                reglas.setdefault(r["fuente"], []).append(r["descripcion"])
    ids = set(reglas)
    ruta = os.path.join(carpeta, "diagrama.json")
    if os.path.exists(ruta):
        for t in cadenas(leer(ruta)):
            ids |= controles_en_texto(t)
    return {c: reglas.get(c, []) for c in sorted(ids)}


def construir():
    comps = []
    for f in sorted(glob.glob(RAIZ + "/**/Patrones/*/atlas-id.json", recursive=True)):
        carpeta = os.path.dirname(f)
        ident = leer(f)
        ctrls = controles_de(carpeta)
        comp = {
            "uuid": uid("comp", ident["id"]),
            "type": "guidance",
            "title": ident["name"],
            "description": f"Patrón ATLAS {ident['id']}. Estado: {ident['status']}, sin pruebas ejecutadas; contenido sintético.",
            "props": [
                {"name": "atlas-id", "value": ident["id"]},
                {"name": "atlas-capability", "value": ident["parent"]},
                {"name": "atlas-status", "value": ident["status"]},
                {"name": "atlas-path", "value": os.path.relpath(carpeta, RAIZ).replace(os.sep, "/")},
            ],
        }
        if ctrls:
            comp["control-implementations"] = [{
                "uuid": uid("impl", ident["id"]),
                "source": CATALOGO,
                "description": "Controles NIST SP 800-53 Rev.5 a los que el patrón referencia. Es un mapeo propuesto; no implica equivalencia ni cumplimiento.",
                "implemented-requirements": [{
                    "uuid": uid("req", ident["id"], c),
                    "control-id": control_id(c),
                    "description": ("; ".join(d) if d else "Fundamento citado por el patrón; sin regla de política asociada."),
                } for c, d in ctrls.items()],
            }]
        comps.append(comp)
    return {"component-definition": {
        "uuid": uid("doc"),
        "metadata": {"title": "ATLAS: patrones de arquitectura de seguridad", "last-modified": FIJA, "version": "0.1.0",
                     "oscal-version": "1.1.2",
                     "remarks": "Generado por .atlas/oscal/build_oscal.py. Propuesto, sintético, sin pruebas ejecutadas."},
        "components": comps}}


def main():
    texto = json.dumps(construir(), ensure_ascii=False, indent=2, sort_keys=False) + "\n"
    if "--check" in sys.argv:
        actual = open(SALIDA, encoding="utf8").read() if os.path.exists(SALIDA) else ""
        print("Desactualizados:", 0 if actual == texto else 1)
        sys.exit(0 if actual == texto else 1)
    with open(SALIDA, "w", encoding="utf8") as f:
        f.write(texto)
    d = json.loads(texto)["component-definition"]["components"]
    print(f"Componentes: {len(d)}; con controles: {sum('control-implementations' in c for c in d)}")


if __name__ == "__main__":
    main()
