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
"""
import argparse
import json
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import quote

# Base de los enlaces de los clics. Si cambia la rama de publicación, actualizar aquí.
BASE = "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/"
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


def construir(datos, carpeta):
    """Devuelve el texto Mermaid (sin las vallas ```) para los datos de un patrón."""
    lineas = ["flowchart TB"]
    clics = []
    etapas = datos["etapas"]
    for i, etapa in enumerate(etapas, 1):
        lineas.append(f' subgraph S{i}["Etapa {_etiqueta(etapa["nombre"])}"]')
        lineas.append("  direction TB")
        lineas.append(f'  E{i}["{_etiqueta(etapa["nombre"])}"]')
        for j, control in enumerate(etapa.get("controles", []), 1):
            nodo = f"c{i}_{j}"
            lineas.append(f'  E{i} --> {nodo}["{_etiqueta(control["nombre"])}"]')
            if control.get("enlace"):
                clics.append((nodo, _url(control["enlace"], carpeta)))
        lineas.append(" end")
    if len(etapas) > 1:
        lineas.append(" " + " --> ".join(f"E{i}" for i in range(1, len(etapas) + 1)))
    if datos.get("ciclo") and len(etapas) > 1:
        lineas.append(f' E{len(etapas)} -. "{_etiqueta(datos["ciclo"])}" .-> E1')
    ids_grupo = []
    for k, grupo in enumerate(datos.get("grupos", []), 1):
        gid = f"G{k}"
        ids_grupo.append(gid)
        lineas.append(f' subgraph {gid}["{_etiqueta(grupo["titulo"])}"]')
        lineas.append("  direction LR")
        items = []
        for j, item in enumerate(grupo["items"], 1):
            nodo = f"g{k}_{j}"
            items.append(nodo)
            lineas.append(f'  {nodo}["{_etiqueta(item["nombre"])}"]')
            if item.get("enlace"):
                clics.append((nodo, _url(item["enlace"], carpeta)))
        if len(items) > 1:
            lineas.append("  " + " ~~~ ".join(items))
        lineas.append(" end")
    if ids_grupo:
        lineas.append(" " + " ~~~ ".join([f"E{len(etapas)}"] + ids_grupo))
    for nodo, url in clics:
        lineas.append(f' click {nodo} "{url}" "{TOOLTIP}" _blank')
    return "\n".join(lineas)


def actualizar(readme, mermaid):
    """Reemplaza el bloque entre marcadores; falla si faltan los marcadores."""
    patron = re.compile(re.escape(INICIO) + r".*?" + re.escape(FIN), re.S)
    if not patron.search(readme):
        raise ValueError("el README no tiene los marcadores atlas:diagrama")
    bloque = f"{INICIO}\n```mermaid\n{mermaid}\n```\n{FIN}"
    return patron.sub(lambda _: bloque, readme, count=1)


def main(raiz, solo_comprobar):
    pendientes = []
    for archivo in sorted(raiz.rglob("diagrama.json")):
        carpeta = archivo.parent
        readme = carpeta / "README.md"
        rel = carpeta.relative_to(raiz).as_posix()
        datos = json.loads(archivo.read_text(encoding="utf8"))
        nuevo = actualizar(readme.read_text(encoding="utf8"), construir(datos, rel))
        if nuevo != readme.read_text(encoding="utf8"):
            pendientes.append(rel)
            if not solo_comprobar:
                readme.write_text(nuevo, encoding="utf8")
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
