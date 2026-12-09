#!/usr/bin/env python3
"""Genera el diagrama Mermaid de cada patrón a partir de su `diagrama.json`.

Uso:
    python3 .atlas/visual/build_diagramas.py            # escribe los README
    python3 .atlas/visual/build_diagramas.py --check    # falla si algún README está desactualizado

Cada patrón con un `diagrama.json` junto a su README debe tener, en el README,
un bloque delimitado por los marcadores `<!-- atlas:diagrama -->` y
`<!-- /atlas:diagrama -->` que contiene un bloque ```mermaid.

Formato de `diagrama.json` (los enlaces son rutas relativas a la carpeta del patrón):
{
  "etapas": [{"nombre": "...", "controles": [{"nombre": "...", "enlace": "Baseline.md"}]}],
  "ciclo": "mejorar",                       # opcional: flecha de la última etapa a la primera
  "grupos": [{"titulo": "...", "items": [{"nombre": "...", "enlace": "..."}]}]
}

Si hay un `parametros.json`, el README debe tener además los marcadores
`<!-- atlas:parametros -->` (tabla de parametría fundamentada) y
`<!-- atlas:ingenieria -->` (diagrama componente -> artefacto -> prueba).
Formato de `parametros.json`:
{
  "componentes": [{"nombre": "...", "artefactos": [{"nombre": "...", "enlace": "config.yaml"}],
                   "pruebas": [{"nombre": "...", "enlace": "Validacion.md"}]}],
  "parametros": [{"nombre": "...", "valor": "...", "componente": "...",
                  "fundamento": [{"marco": "...", "clausula": "...", "enlace": "https://..."}],
                  "caracter": "advisory|descriptive|formally_binding",
                  "revision": "identificada|revisada|hipotesis", "prueba": "V02"}]
}
"""
import argparse
import json
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import quote

# Base de los enlaces de los clics. Si cambia la rama de publicación, actualizar aquí.
BASE = "https://github.com/anicolas1985/atlas/blob/main/"
INICIO = "<!-- atlas:diagrama -->"
FIN = "<!-- /atlas:diagrama -->"
TOOLTIP = "Abrir en el repositorio"


def _etiqueta(texto):
    return str(texto).replace('"', "'").replace("\n", " ").strip()


def _url(enlace, carpeta):
    if enlace.startswith(("http://", "https://")):
        return enlace
    ruta, almohadilla, ancla = enlace.partition("#")
    destino = posixpath.normpath(posixpath.join(carpeta, ruta)) if ruta else carpeta
    return BASE + quote(destino, safe="/") + (almohadilla + quote(ancla, safe="-_") if ancla else "")


ESTILO_ETAPA = "fill:#e0f2fe,stroke:#007EA7,color:#1f2937"
INIT = ('%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", '
        '"primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", '
        '"clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, '
        '"flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%')  # colores fijos: legible en tema claro y oscuro
SEP = "classDef sep fill:none,stroke:none,color:none"
CLASES = ("classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459",
          "classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05",
          "classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155")


def construir(datos, carpeta=""):
    """Mermaid de la vista por etapas: una columna por etapa con sus controles adentro.

    El ciclo de mejora continua no se dibuja como flecha de retorno (rompe el orden de lectura): se dice en la leyenda.
    Las etapas se conectan entre sí (no sus nodos internos) para que Mermaid respete la
    dirección vertical dentro de cada columna. Cada control enlaza a su documento en el repo.
    """
    etapas = datos["etapas"]
    lineas = [INIT, "flowchart LR"]
    clics = []
    for i, etapa in enumerate(etapas, 1):
        lineas.append(f' subgraph S{i}["{_etiqueta(etapa["nombre"])}"]')
        lineas.append("  direction TB")
        lineas.append(f'  sp{i}[" "]:::sep')  # separador invisible: deja aire bajo el título de la columna
        ids = [f"sp{i}"]
        for j, c in enumerate(etapa.get("controles", []), 1):
            nodo = f"c{i}_{j}"
            ids.append(nodo)
            lineas.append(f'  {nodo}["{_etiqueta(c["nombre"])}"]:::ctl')
            if c.get("enlace"):
                clics.append((nodo, _url(c["enlace"], carpeta)))
        if len(ids) > 1:
            lineas.append("  " + " ~~~ ".join(ids))
        lineas.append(" end")
    if len(etapas) > 1:
        lineas.append(" " + " --> ".join(f"S{i}" for i in range(1, len(etapas) + 1)))
    for i in range(1, len(etapas) + 1):
        lineas.append(f" style S{i} {ESTILO_ETAPA}")
    lineas.extend(" " + c for c in (CLASES[0], SEP))
    for nodo, url in clics:
        lineas.append(f' click {nodo} "{url}" "{TOOLTIP}" _blank')
    return "\n".join(lineas)


def construir_grupos(datos, carpeta=""):
    """Mermaid con los grupos (amenazas, fundamentos...) lado a lado, cada uno en columna."""
    grupos = datos.get("grupos", [])
    if not grupos:
        return ""
    lineas = [INIT, "flowchart LR"]
    clics = []
    clases = ("amen", "fund")
    for k, g in enumerate(grupos, 1):
        lineas.append(f' subgraph G{k}["{_etiqueta(g["titulo"])}"]')
        lineas.append("  direction TB")
        lineas.append(f'  gsp{k}[" "]:::sep')
        ids = [f"gsp{k}"]
        for j, it in enumerate(g["items"], 1):
            nodo = f"g{k}_{j}"
            ids.append(nodo)
            lineas.append(f'  {nodo}["{_etiqueta(it["nombre"])}"]:::{clases[min(k - 1, 1)]}')
            if it.get("enlace"):
                clics.append((nodo, _url(it["enlace"], carpeta)))
        if len(ids) > 1:
            lineas.append("  " + " ~~~ ".join(ids))
        lineas.append(" end")
    if len(grupos) > 1:
        lineas.append(" " + " ~~~ ".join(f"G{k}" for k in range(1, len(grupos) + 1)))
    lineas.extend(" " + c for c in CLASES[1:] + (SEP,))
    for nodo, url in clics:
        lineas.append(f' click {nodo} "{url}" "{TOOLTIP}" _blank')
    return "\n".join(lineas)


def _enlace_md(enlace, carpeta=None):
    """Enlace Markdown relativo al README del patrón (funciona en GitHub aunque `click` esté bloqueado)."""
    if enlace.startswith(("http://", "https://")):
        return enlace
    ruta, almohadilla, ancla = enlace.partition("#")
    return quote(ruta, safe="/.") + (almohadilla + ancla if ancla else "")


def _vinculo(nombre, enlace):
    return f"[{_celda(nombre)}]({_enlace_md(enlace)})" if enlace else _celda(nombre)


def tabla_etapas(datos):
    """Tabla Etapa -> Control -> Dónde se define o se prueba, con enlaces relativos."""
    filas = ["| Etapa | Control | Dónde se define o se prueba |", "|---|---|---|"]
    for etapa in datos["etapas"]:
        for k, c in enumerate(etapa.get("controles", [])):
            destino = _vinculo(c["enlace"], c["enlace"]) if c.get("enlace") else "—"
            filas.append(f"| {_celda(etapa['nombre']) if k == 0 else ''} | {_celda(c['nombre'])} | {destino} |")
    return "\n".join(filas)


def listas_grupos(datos):
    """Un bloque por grupo (amenazas, fundamentos, patrones relacionados) con enlaces relativos."""
    out = []
    for g in datos.get("grupos", []):
        items = " · ".join(_vinculo(i["nombre"], i.get("enlace")) for i in g["items"])
        out.append(f"**{_celda(g['titulo'])}:** {items}")
    return "\n\n".join(out)


def relato(datos):
    """Introducción narrativa opcional: problema, idea y recorrido paso a paso."""
    h = datos.get("historia", {})
    partes = []
    if h.get("problema"):
        partes.append(f"**El problema.** {h['problema']}")
    if h.get("idea"):
        partes.append(f"**La idea.** {h['idea']}")
    return "\n\n".join(partes)


def paso_a_paso(datos):
    """Lista numerada: pregunta que responde cada etapa y qué pasa si falla (campos opcionales)."""
    out = []
    for etapa in datos["etapas"]:
        linea = f"- **{_celda(etapa['nombre'])}**"
        if etapa.get("pregunta"):
            linea += f" — _{_celda(etapa['pregunta'])}_"
        if etapa.get("si_falla"):
            linea += f"<br>Si falla: {_celda(etapa['si_falla'])}"
        out.append(linea)
    return "\n".join(out) if any(e.get("pregunta") for e in datos["etapas"]) else ""


ZONAS = {  # tipo de zona -> (relleno, borde, leyenda)
    "no_confiable": ("#fdecec", "#dc2626", "🟥 Zona no confiable"),
    "borde": ("#fff4e5", "#f59e0b", "🟧 Borde"),
    "identidad": ("#e0f2fe", "#007EA7", "🟦 Identidad"),
    "aplicacion": ("#ecfdf5", "#22c55e", "🟩 Aplicación"),
    "observabilidad": ("#f1f5f9", "#64748b", "⬜ Observabilidad"),
    "datos": ("#f5f3ff", "#7c3aed", "🟪 Datos"),
    "gobierno": ("#fefce8", "#ca8a04", "🟨 Gobierno y decisión"),
    "terceros": ("#f5f5f4", "#78716c", "🟫 Terceros"),
    "recuperacion": ("#f0fdfa", "#0d9488", "🧪 Aislado / recuperación"),
}
FORMAS = {"": '["{}"]', "actor": '(["{}"])', "datos": '[("{}")]', "decision": '{{{{"{}"}}}}', "doc": '[/"{}"/]'}
INIT_ARQ = ('%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", '
            '"primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", '
            '"clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, '
            '"flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%')
INIT_SEQ = ('%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", '
            '"primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", '
            '"signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", '
            '"noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%')
TRAZOS = {  # tipo de flujo -> (estilo de línea Mermaid, color, leyenda)
    "": ("-->", "#2563eb", "flujo de la petición"),
    "identidad": ("-.->", "#0891b2", "consulta de identidad"),
    "telemetria": ("-.->", "#d97706", "telemetría"),
}


def construir_arquitectura(datos, vista=None):
    """Diagrama de arquitectura de UNA vista: solo los flujos de esa vista y los nodos que tocan.

    Un diagrama con todos los flujos es ilegible; cada vista cuenta una sola idea.
    """
    flujos = [(i, f) for i, f in enumerate(datos["flujos"]) if vista is None or f.get("vista") == vista]
    usados = {f["de"] for _, f in flujos} | {f["a"] for _, f in flujos}
    direccion = next((v.get("dir", "LR") for v in datos.get("vistas", []) if v.get("id") == vista), "LR")
    lineas = [INIT_ARQ, f"flowchart {direccion}"]
    zonas = []
    for z in datos["zonas"]:
        nodos = [n for n in z["nodos"] if n["id"] in usados]
        if not nodos:
            continue
        zonas.append(z)
        lineas.append(f' subgraph {z["id"]}["{_etiqueta(z["nombre"])}<br/>&nbsp;"]')  # línea vacía: aire bajo el título
        for n in nodos:
            forma = FORMAS[n.get("forma", "")].format(n["nombre"].replace('"', "'"))
            lineas.append(f'  {n["id"]}{forma}')
        lineas.append(" end")
    estilos = []
    for k, (_, f) in enumerate(flujos):
        linea, color, _ = TRAZOS[f.get("tipo", "")]
        lineas.append(f' {f["de"]} {linea}|"{f["id"]} · {_etiqueta(f["etiqueta"])}{" 🔒" if f.get("confidencial") else ""}"| {f["a"]}')
        estilos.append(f" linkStyle {k} stroke:{color},stroke-width:1.6px")
    for z in zonas:
        relleno, borde, _ = ZONAS[z["tipo"]]
        lineas.append(f" style {z['id']} fill:{relleno},stroke:{borde},stroke-width:1.5px,color:#1f2937")
    lineas.extend(estilos)
    return "\n".join(lineas)


def tabla_flujos(datos, vista=None):
    """Qué viaja en cada flujo: interfaz, campos del payload, clasificación y validación."""
    filas = ["| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |", "|---|---|---|---|---|---|"]
    nombre = {n["id"]: re.sub(r"<br/>.*|^[^\w]+", "", n["nombre"]).strip() for z in datos["zonas"] for n in z["nodos"]}
    for f in datos["flujos"]:
        if vista is None or f.get("vista") == vista:
            filas.append("| " + " | ".join([f["id"], f"{nombre[f['de']]} → {nombre[f['a']]}", _celda(f.get("interfaz", "—")),
                                           _celda(f.get("campos", "—")), _celda(f.get("clasificacion", "—")),
                                           _celda(f.get("validacion", "—"))]) + " |")
    return "\n".join(filas)


STRIDE = {"S": "Suplantación", "T": "Manipulación", "R": "Repudio", "I": "Divulgación de información",
          "D": "Denegación de servicio", "E": "Elevación de privilegios"}


def validar_referencias(arq, params, casos):
    """Cada parámetro y caso citado por el modelo de amenazas debe existir; si no, falla con la lista."""
    nombres = {x["nombre"] for x in params["parametros"]}
    ids = {c["id"] for c in casos["casos"]}
    mal = []
    for f in arq["flujos"]:
        for t in f.get("stride", []):
            mal += [f'{f["id"]}: parámetro desconocido «{n}»' for n in t["parametros"] if n not in nombres]
            if t.get("caso") and t["caso"] not in ids:
                mal.append(f'{f["id"]}: caso desconocido {t["caso"]}')
    if mal:
        raise ValueError("referencias rotas en el modelo de amenazas:\n  " + "\n  ".join(mal))


def tabla_stride(arq, casos):
    """Modelo de amenazas STRIDE por flujo con trazabilidad: amenaza -> mitigación -> parámetros -> caso -> estado."""
    modo = {c["id"]: c["modo"] for c in casos["casos"]}
    estado = {"automatizado": "escrito, no ejecutado", "parcial": "escrito en parte, no ejecutado", "manual": "guía manual, no ejecutado"}
    filas = ["| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |", "|---|---|---|---|---|---|---|"]
    for f in arq["flujos"]:
        for t in f.get("stride", []):
            caso = f"[{t['caso']}](Validacion.md#{t['caso'].lower()})" if t.get("caso") else "—"
            est = estado[modo[t["caso"]]] if t.get("caso") else "**sin caso (brecha)**"
            filas.append("| " + " | ".join([f["id"], f"{t['categoria']} · {STRIDE[t['categoria']]}", _celda(t["amenaza"]), _celda(t["mitigacion"]),
                                           "; ".join(_celda(n) for n in t["parametros"]) or "—", caso, est]) + " |")
    return "\n".join(filas)


def vistas_arquitectura(datos):
    """Markdown con una sección por vista (título, frase que dice qué leer y diagrama) y la leyenda."""
    out = []
    for v in datos.get("vistas", [{"id": None, "titulo": "", "texto": ""}]):
        cab = f"**{v['titulo']}**\n\n{v['texto']}\n\n" if v["titulo"] else ""
        out.append(f"{cab}```mermaid\n{construir_arquitectura(datos, v['id'])}\n```\n\n**Qué viaja en estos flujos**\n\n{tabla_flujos(datos, v['id'])}")
    out.append(leyenda_arquitectura(datos))
    return "\n\n".join(out)


def construir_secuencia(datos):
    """Diagrama de secuencia derivado de los flujos: un bloque por vista, en el orden de las vistas y de los flujos."""
    nodos = {n["id"]: n for z in datos["zonas"] for n in z["nodos"]}
    orden = [n["id"] for z in datos["zonas"] for n in z["nodos"]]
    usados = {f["de"] for f in datos["flujos"]} | {f["a"] for f in datos["flujos"]}
    lineas = [INIT_SEQ, "sequenceDiagram", " autonumber"]
    for i in orden:
        if i in usados:
            n = nodos[i]
            clase = "actor" if n.get("forma") == "actor" else "participant"
            lineas.append(f" {clase} n_{i} as {_etiqueta(n['nombre']).replace(';', ',')}")
    fondos = ["rgb(224,242,254)", "rgb(236,253,245)", "rgb(255,244,229)", "rgb(245,243,255)", "rgb(241,245,249)"]
    vistas = datos.get("vistas") or [{"id": None, "titulo": ""}]
    for k, v in enumerate(vistas):
        fl = [f for f in datos["flujos"] if v["id"] is None or f.get("vista") == v["id"]]
        if not fl:
            continue
        ids = [orden.index(x) for f in fl for x in (f["de"], f["a"])]
        izq, der = orden[min(ids)], orden[max(ids)]
        lineas.append(f" rect {fondos[k % len(fondos)]}")
        if v.get("titulo"):
            lineas.append(f" Note over n_{izq},n_{der}: {_etiqueta(v['titulo']).replace(';', ',')}")
        for f in fl:
            flecha = "-->>" if f.get("tipo") in ("identidad", "telemetria") else "->>"
            texto = f"{f['id']} · {_etiqueta(f['etiqueta'])}{' 🔒' if f.get('confidencial') else ''}".replace(";", ",")
            lineas.append(f" n_{f['de']}{flecha}n_{f['a']}: {texto}")
        lineas.append(" end")
    return "\n".join(lineas)


def leyenda_arquitectura(datos):
    zonas = " · ".join(ZONAS[t][2] for t in dict.fromkeys(z["tipo"] for z in datos["zonas"]))
    trazos = " · ".join(("línea continua" if t == "" else "línea punteada azul" if t == "identidad" else "línea punteada naranja")
                        + f" = {TRAZOS[t][2]}" for t in dict.fromkeys(f.get("tipo", "") for f in datos["flujos"]))
    ids = sorted(f["id"] for f in datos["flujos"])
    rango = f"{ids[0]}–{ids[-1]}" if len(ids) > 1 else ids[0]
    return f"_Zonas: {zonas}. Flechas: {trazos}; 🔒 = el flujo transporta algo confidencial. Los códigos {rango} se detallan en «Detalle de interfaces y datos»._"


def construir_vista(datos, carpeta="", con_relato=True):
    """Contenido del bloque `atlas:diagrama`: relato, diagrama, grupos, paso a paso y enlaces."""
    leyenda = ("_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia"
               + (f"; después de la última etapa se vuelve a la primera («{_etiqueta(datos['ciclo'])}»)" if datos.get("ciclo") else "")
               + ". Los recuadros son enlaces al documento donde se define o se prueba el control._")
    grupos = construir_grupos(datos, carpeta)
    enlaces = ("<details>\n<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>\n\n"
               + tabla_etapas(datos) + ("\n\n" + listas_grupos(datos) if datos.get("grupos") else "") + "\n\n</details>")
    partes = [relato(datos) if con_relato else "",
              f"```mermaid\n{construir(datos, carpeta)}\n```", leyenda,
              f"```mermaid\n{grupos}\n```" if grupos else "",
              paso_a_paso(datos), enlaces]
    return "\n\n".join(p for p in partes if p)


def actualizar(readme, mermaid, nombre="diagrama"):
    """Reemplaza el bloque Mermaid entre marcadores; falla si faltan."""
    inicio, fin = f"<!-- atlas:{nombre} -->", f"<!-- /atlas:{nombre} -->"
    return _reemplazar(readme, f"```mermaid\n{mermaid}\n```", inicio, fin, nombre)


def _reemplazar(readme, contenido, inicio, fin, nombre):
    patron = re.compile(re.escape(inicio) + r".*?" + re.escape(fin), re.S)
    if not patron.search(readme):
        raise ValueError(f"el README no tiene los marcadores atlas:{nombre}")
    return patron.sub(lambda _: f"{inicio}\n{contenido}\n{fin}", readme, count=1)


CARACTER = {"advisory": "sugerido", "descriptive": "descriptivo", "formally_binding": "obligatorio por instrumento formal"}
REVISION = {"identificada": "identificada, sin contrastar con la cláusula", "revisada": "cláusula contrastada con la fuente (el valor sigue siendo criterio)",
            "hipotesis": "hipótesis de laboratorio, sin fundamento normativo"}


def _celda(texto):
    return str(texto).replace("|", "\\|").replace("\n", " ").strip()


def tabla_parametros(datos):
    """Tabla Markdown de parametría fundamentada. Sin fundamento no se afirma ninguno."""
    filas = ["| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |",
             "|---|---|---|---|---|---|---|"]
    for p in datos["parametros"]:
        fund = "; ".join(
            (f"[{_celda(f['marco'])}]({f['enlace']})" if f.get("enlace") else _celda(f["marco"]))
            + (f" · {_celda(f['clausula'])}" if f.get("clausula") else "")
            for f in p.get("fundamento", [])) or "Sin fundamento normativo: criterio a resolver"
        filas.append("| " + " | ".join([
            _celda(p["nombre"]), f"`{_celda(p['valor'])}`", _celda(p["componente"]), fund,
            CARACTER[p["caracter"]], REVISION[p["revision"]], _celda(p.get("prueba", "—"))]) + " |")
    return "\n".join(filas)


def tabla_riesgos(datos):
    """Riesgos de la parametría: qué se rompe si el valor queda demasiado laxo o demasiado estricto."""
    filas = ["| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |",
             "|---|---|---|---|---|---|"]
    for x in datos["parametros"]:
        if x.get("riesgo_laxo"):
            filas.append("| " + " | ".join([_celda(x["nombre"]), f"`{_celda(x['valor'])}`", _celda(x.get("recomendado", "—")),
                                            _celda(x["riesgo_laxo"]), _celda(x.get("riesgo_estricto", "—")),
                                            _celda(x.get("prueba", "—"))]) + " |")
    return "\n".join(filas)


def tabla_ingenieria(datos):
    """Tabla Componente -> Artefactos -> Pruebas (con enlaces relativos)."""
    filas = ["| Componente | Artefactos de ingeniería | Se verifica con |", "|---|---|---|"]
    for comp in datos["componentes"]:
        arts = "<br>".join(_vinculo(x["nombre"], x.get("enlace")) for x in comp.get("artefactos", [])) or "—"
        pruebas = "<br>".join(_vinculo(x["nombre"], x.get("enlace")) for x in comp.get("pruebas", [])) or "—"
        filas.append(f"| {_celda(comp['nombre'])} | {arts} | {pruebas} |")
    return "\n".join(filas)


def _carpetas(raiz):
    return sorted({a.parent for n in ("diagrama.json", "parametros.json", "arquitectura.json") for a in raiz.rglob(n)})


def main(raiz, solo_comprobar):
    pendientes = []
    for carpeta in _carpetas(raiz):
        readme = carpeta / "README.md"
        rel = carpeta.relative_to(raiz).as_posix()
        original = texto = readme.read_text(encoding="utf8")
        if (carpeta / "diagrama.json").exists():
            datos = json.loads((carpeta / "diagrama.json").read_text(encoding="utf8"))
            sep = "<!-- atlas:relato -->" in texto
            texto = _reemplazar(texto, construir_vista(datos, rel, con_relato=not sep), INICIO, FIN, "diagrama")
            if sep:
                texto = _reemplazar(texto, relato(datos), "<!-- atlas:relato -->", "<!-- /atlas:relato -->", "relato")
        if (carpeta / "arquitectura.json").exists():
            datos = json.loads((carpeta / "arquitectura.json").read_text(encoding="utf8"))
            texto = _reemplazar(texto, vistas_arquitectura(datos),
                                "<!-- atlas:arquitectura -->", "<!-- /atlas:arquitectura -->", "arquitectura")
            if "<!-- atlas:secuencia -->" in texto:
                texto = _reemplazar(texto, f"```mermaid\n{construir_secuencia(datos)}\n```", "<!-- atlas:secuencia -->",
                                    "<!-- /atlas:secuencia -->", "secuencia")
            if "<!-- atlas:interfaces -->" in texto:
                texto = _reemplazar(texto, tabla_flujos(datos), "<!-- atlas:interfaces -->",
                                    "<!-- /atlas:interfaces -->", "interfaces")
            if (carpeta / "parametros.json").exists() and (carpeta / "casos.json").exists() and "<!-- atlas:stride -->" in texto:
                params = json.loads((carpeta / "parametros.json").read_text(encoding="utf8"))
                casos = json.loads((carpeta / "casos.json").read_text(encoding="utf8"))
                validar_referencias(datos, params, casos)
                texto = _reemplazar(texto, tabla_stride(datos, casos), "<!-- atlas:stride -->", "<!-- /atlas:stride -->", "stride")
        if (carpeta / "parametros.json").exists():
            datos = json.loads((carpeta / "parametros.json").read_text(encoding="utf8"))
            texto = _reemplazar(texto, tabla_parametros(datos), "<!-- atlas:parametros -->",
                                "<!-- /atlas:parametros -->", "parametros")
            if any(x.get("riesgo_laxo") for x in datos["parametros"]):
                texto = _reemplazar(texto, tabla_riesgos(datos), "<!-- atlas:riesgos -->",
                                    "<!-- /atlas:riesgos -->", "riesgos")
            texto = _reemplazar(texto, tabla_ingenieria(datos), "<!-- atlas:ingenieria -->", "<!-- /atlas:ingenieria -->", "ingenieria")
        if texto != original:
            pendientes.append(rel)
            if not solo_comprobar:
                readme.write_text(texto, encoding="utf8")
    if solo_comprobar and pendientes:
        print("README desactualizados:", *pendientes, sep="\n  ")
        return 1
    print(("Desactualizados: " if solo_comprobar else "Actualizados: ") + str(len(pendientes)))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    a = ap.parse_args()
    sys.exit(main(Path(a.root), a.check))
