#!/usr/bin/env python3
"""Mide cuánto se acerca cada patrón al nivel de detalle de referencia (API REST).

Solo lee los JSON de cada patrón; no modifica nada. Uso:
  medir_profundidad.py            # resumen y lista de brechas
  medir_profundidad.py --md RUTA  # además escribe la tabla completa en Markdown
Criterios y razones: .atlas/visual/Estandar-de-profundidad.md
"""
import glob, json, os, sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Umbrales del nivel A. Se fijan por debajo de API REST a propósito: es un caso hecho a mano para un
# protocolo rico, y el umbral debe ser alcanzable por patrones más simples sin inventar relleno.
UMBRAL = dict(zonas=4, nodos=8, flujos=9, vistas=3, parametros=12, casos=12, automatizado=0.20)


def leer(p, n):
    f = os.path.join(p, n)
    return json.load(open(f, encoding="utf8")) if os.path.exists(f) else {}


def medir(p):
    a, pa, ca = leer(p, "arquitectura.json"), leer(p, "parametros.json"), leer(p, "casos.json")
    ps = pa.get("parametros", [])
    cs = ca.get("casos", ca) if isinstance(ca, dict) else ca
    fl = a.get("flujos", [])
    # «parcial» cuenta: parte del caso se verifica con un script y parte a mano.
    auto = sum(1 for c in cs if str(c.get("modo", "")).lower() in ("automatizado", "parcial"))
    readme = open(os.path.join(p, "README.md"), encoding="utf8").read() if os.path.exists(os.path.join(p, "README.md")) else ""
    m = dict(
        zonas=len(a.get("zonas", [])),
        nodos=sum(len(z["nodos"]) for z in a.get("zonas", [])),
        flujos=len(fl),
        vistas=len(a.get("vistas", [])),
        identidad=sum(1 for f in fl if f.get("tipo") == "identidad"),
        telemetria=sum(1 for f in fl if f.get("tipo") == "telemetria"),
        parametros=len(ps),
        # Un parámetro sin cláusula citada es válido si se declara «advisory» (criterio de ingeniería).
        param_completos=sum(1 for x in ps if x.get("riesgo_laxo") and x.get("riesgo_estricto") and x.get("prueba")
                            and (x.get("fundamento") or x.get("caracter") == "advisory")),
        casos=len(cs),
        automatizado=(auto / len(cs)) if cs else 0.0,
        contrato=any(os.path.exists(os.path.join(p, n)) for n in ("openapi.yaml", "asyncapi.yaml")) or bool(glob.glob(os.path.join(p, "*.schema.json"))),
        laboratorio=os.path.isdir(os.path.join(p, "pruebas", "lab")) or os.path.isdir(os.path.join(p, "pruebas", "postman")),
        recorrido="## El recorrido" in readme,
    )
    falta = [k for k in ("zonas", "nodos", "flujos", "vistas", "parametros", "casos") if m[k] < UMBRAL[k]]
    if m["automatizado"] < UMBRAL["automatizado"]:
        falta.append("automatizado")
    if m["parametros"] and m["param_completos"] < m["parametros"]:
        falta.append("param_completos")
    if not m["identidad"] and not m["telemetria"]:
        falta.append("flujos de identidad o telemetría")
    m["falta"], m["nivel"] = falta, ("A" if not falta else "B")
    return m


def main():
    filas = []
    for f in sorted(glob.glob(RAIZ + "/**/Patrones/*/atlas-id.json", recursive=True)):
        p = os.path.dirname(f)
        filas.append((os.path.relpath(p, RAIZ), os.path.basename(p), medir(p)))
    n = len(filas)
    print(f"Patrones: {n}; nivel A: {sum(m['nivel'] == 'A' for _, _, m in filas)}; nivel B: {sum(m['nivel'] == 'B' for _, _, m in filas)}")
    for k in ("zonas", "nodos", "flujos", "parametros", "casos"):
        print(f"  cumplen {k} >= {UMBRAL[k]}: {sum(m[k] >= UMBRAL[k] for _, _, m in filas)}/{n}")
    print(f"  cumplen automatizado >= {UMBRAL['automatizado']:.0%}: {sum(m['automatizado'] >= UMBRAL['automatizado'] for _, _, m in filas)}/{n}")
    if "--md" in sys.argv:
        ruta = sys.argv[sys.argv.index("--md") + 1]
        out = ["| Patrón | Nivel | Zonas | Nodos | Flujos | Param. | Casos | % autom. | Brechas |", "|---|---|---|---|---|---|---|---|---|"]
        for rel, nombre, m in sorted(filas, key=lambda x: (x[2]["nivel"], -len(x[2]["falta"]), x[1])):
            out.append(f"| {nombre} | {m['nivel']} | {m['zonas']} | {m['nodos']} | {m['flujos']} | {m['parametros']} | {m['casos']} | {m['automatizado']:.0%} | {', '.join(m['falta']) or '—'} |")
        open(ruta, "w", encoding="utf8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
