#!/usr/bin/env python3
"""Mide cuánto se acerca cada patrón al nivel de detalle de referencia (API REST).

Solo lee los JSON de cada patrón; no modifica nada. Uso:
  medir_profundidad.py            # resumen y lista de brechas
  medir_profundidad.py --md RUTA  # además escribe la tabla completa en Markdown
  medir_profundidad.py --brechas RUTA.json  # además mide las brechas de rigor (ver medir_brechas)
Criterios y razones: .atlas/visual/Estandar-de-profundidad.md
"""
import glob, json, os, re, sys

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


def _json(p, n, defecto):
    f = os.path.join(p, n)
    try:
        return json.load(open(f, encoding="utf8"))
    except (OSError, ValueError):
        return defecto


def fuentes_registradas():
    """Prefijos de URL de .atlas/feature-02/sources.json."""
    fuentes = _json(os.path.join(RAIZ, ".atlas", "feature-02"), "sources.json", [])
    return [pref for f in fuentes for pref in f.get("reference_prefixes", [])]


def medir_brechas(p, prefijos=None):
    """Brechas de rigor de un patrón frente a la rúbrica de API REST. Solo lee; no modifica nada.

    Dimensiones (cada una es un conteo, 0 = sin brecha):
      stride_sin_caso: filas STRIDE sin caso, con caso inexistente, y flujos sin ninguna fila STRIDE
        que no estén declarados «sin análisis STRIDE» con razón (campo `sin_stride`, ver ADR-010).
      param_sin_fundamento: parámetros sin fundamento y no declarados «hipotesis».
      hipotesis: parámetros declarados hipótesis (legítimo; candidatos a buscar cláusula).
      param_sin_contrastar: parámetros con fundamento cuya cita no dice «contrastada».
      citas_sospechosas: citas sin enlace, con comillas sin contrastar, comodín repetido (≥3 parámetros
        sin contrastar) u OWASP API Security fuera de Seguridad de APIs.
      casos_manuales: casos con modo manual.
      incoherencias: referencias rotas entre parametros/casos/arquitectura/Validacion/politica/config y archivos ausentes.
      fuentes_no_registradas: citas cuyo enlace no cae bajo un prefijo de sources.json (o sin enlace).
    """
    prefijos = fuentes_registradas() if prefijos is None else prefijos
    pa, ca, ar = _json(p, "parametros.json", {}), _json(p, "casos.json", {}), _json(p, "arquitectura.json", {})
    ps = pa.get("parametros", [])
    cs = ca.get("casos", []) if isinstance(ca, dict) else ca
    ids = {c.get("id") for c in cs}
    nombres = {x.get("nombre") for x in ps}
    en_apis = "Seguridad de APIs" in p.replace(os.sep, "/")

    stride = sin_caso = flujos_sin = declarados = 0
    inco = []
    for f in ar.get("flujos", []):
        filas = f.get("stride", [])
        razon = f.get("sin_stride")
        declarado = isinstance(razon, str) and bool(razon.strip())
        if not filas:
            # Cubierto solo si se declara «sin análisis STRIDE» con razón no vacía (ADR-003, ADR-010).
            if declarado:
                declarados += 1
            else:
                flujos_sin += 1
        elif "sin_stride" in f:
            inco.append(f"flujo {f.get('id')} tiene filas STRIDE y también sin_stride")
        for s in filas:
            stride += 1
            if not s.get("caso") or s["caso"] not in ids:
                sin_caso += 1
            for n in s.get("parametros", []):
                if n not in nombres:
                    inco.append(f"STRIDE {f.get('id')} cita parámetro inexistente: {n}")

    sin_fund = hip = sin_contr = 0
    citas, sosp, no_reg, hosts = [], 0, 0, set()
    for x in ps:
        fu = x.get("fundamento", [])
        if not fu:
            if x.get("revision") == "hipotesis":
                hip += 1
            else:
                sin_fund += 1
        elif not all("contrastada" in c.get("clausula", "") for c in fu):
            sin_contr += 1
        if x.get("prueba") not in ids:
            inco.append(f"parámetro «{x.get('nombre')}» apunta a caso inexistente {x.get('prueba')}")
        for c in fu:
            citas.append((c.get("marco", ""), c.get("clausula", "")))
            cl, url = c.get("clausula", ""), c.get("enlace", "")
            contr = "contrastada" in cl
            if not url:
                sosp += 1
            if not contr and (re.search(r"[«\"]", cl)):
                sosp += 1
            if "API Security" in c.get("marco", "") and not en_apis:
                sosp += 1
            if not url or not any(url.startswith(q) for q in prefijos):
                no_reg += 1
                hosts.add(re.sub(r"^https?://([^/]+).*", r"\1", url) if url else "(sin enlace) " + c.get("marco", ""))
    rep = {}
    for c in citas:
        rep[c] = rep.get(c, 0) + 1
    sosp += sum(1 for c, n in rep.items() if n >= 3 and "contrastada" not in c[1])
    for c in cs:
        for n in c.get("parametros", []):
            if n not in nombres:
                inco.append(f"caso {c.get('id')} cita parámetro inexistente: {n}")
    val = os.path.join(p, "Validacion.md")
    if os.path.exists(val):
        txt = open(val, encoding="utf8").read()
        inco += [f"Validacion.md sin el caso {i}" for i in sorted(ids) if i and f'id="{i.lower()}"' not in txt.lower() and f"{i} " not in txt]
    else:
        inco.append("falta Validacion.md")
    for n in ("config.yaml", "diagrama.json"):
        if not os.path.exists(os.path.join(p, n)):
            inco.append(f"falta {n}")
    if not glob.glob(os.path.join(p, "pruebas", "test_politica*.py")):
        inco.append("falta pruebas/test_politica*.py")
    elif not os.path.exists(os.path.join(p, "politica.json")) and os.path.exists(os.path.join(p, "pruebas", "test_politica.py")):
        inco.append("falta politica.json")
    if pa.get("borrador"):
        inco.append("parametros.json marcado borrador")
    readme = open(os.path.join(p, "README.md"), encoding="utf8").read() if os.path.exists(os.path.join(p, "README.md")) else ""
    if re.search(r"sin caso \(brecha\)", readme):
        sin_caso += len(re.findall(r"sin caso \(brecha\)", readme))
    manual = sum(1 for c in cs if str(c.get("modo", "")).lower() == "manual")
    return dict(
        flujos=len(ar.get("flujos", [])), filas_stride=stride, parametros=len(ps), casos=len(cs),
        stride_sin_caso=sin_caso + flujos_sin, flujos_sin_stride=flujos_sin, flujos_sin_stride_declarados=declarados, param_sin_fundamento=sin_fund, hipotesis=hip,
        param_sin_contrastar=sin_contr, citas_sospechosas=sosp, casos_manuales=manual,
        incoherencias=len(inco), detalle_incoherencias=inco[:10],
        fuentes_no_registradas=no_reg, hosts_no_registrados=sorted(hosts),
        osa_enlazado="osa/patterns/sp-" in readme,
        marcos=sorted({m for m, _ in citas}),
    )


# Pesos del puntaje de brechas: lo que rompe trazabilidad pesa más que lo que es hipótesis declarada.
PESOS = dict(stride_sin_caso=3, param_sin_fundamento=3, incoherencias=3, param_sin_contrastar=2,
             citas_sospechosas=1.5, fuentes_no_registradas=1, hipotesis=1, casos_manuales=0.5)


def puntaje(b):
    return sum(PESOS[k] * b[k] for k in PESOS)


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
    if "--brechas" in sys.argv:
        pref = fuentes_registradas()
        out = {}
        for rel, nombre, _ in filas:
            b = medir_brechas(os.path.join(RAIZ, rel), pref)
            b["puntaje"] = puntaje(b)
            out[rel] = b
        json.dump(out, open(sys.argv[sys.argv.index("--brechas") + 1], "w", encoding="utf8"), ensure_ascii=False, indent=1)
    if "--md" in sys.argv:
        ruta = sys.argv[sys.argv.index("--md") + 1]
        out = ["| Patrón | Nivel | Zonas | Nodos | Flujos | Param. | Casos | % autom. | Brechas |", "|---|---|---|---|---|---|---|---|---|"]
        for rel, nombre, m in sorted(filas, key=lambda x: (x[2]["nivel"], -len(x[2]["falta"]), x[1])):
            out.append(f"| {nombre} | {m['nivel']} | {m['zonas']} | {m['nodos']} | {m['flujos']} | {m['parametros']} | {m['casos']} | {m['automatizado']:.0%} | {', '.join(m['falta']) or '—'} |")
        open(ruta, "w", encoding="utf8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
