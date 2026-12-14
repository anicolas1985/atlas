"""Genera una nube 3D autónoma a partir de los embeddings locales de ATLAS."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

import search
import viewer


def render_cloud(cache_dir):
    corpus = search.build()
    nodes = list(corpus.nodes.values())
    _, matrix = search.embeddings(nodes, cache_dir)
    centered = matrix - matrix.mean(axis=0)
    _, _, components = np.linalg.svd(centered, full_matrices=False)
    basis = components[:3]
    basis *= np.sign(basis[np.arange(3), np.abs(basis).argmax(axis=1)])[:, None]
    coordinates = centered @ basis.T
    coordinates *= 410 / np.max(np.abs(coordinates))
    variance = float(np.square(centered @ basis.T).sum() / np.square(centered).sum())
    graph = {
        "revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=search.ROOT, text=True).strip(),
        "nodes": [asdict(node) for node in nodes],
        "edges": sorted(corpus.edges),
        "points": {node.id: point.round(4).tolist() for node, point in zip(nodes, coordinates, strict=True)},
    }
    html = viewer.render(graph)
    start = html.index("  const rows=full?")
    end = html.index("  for(let n of visible){", start)
    html = html[:start] + """  for(const n of visible){
    const [x,y,z]=data.points[n.id]
    Object.assign(n,{x,y,z})
  }
""" + html[end:]
    html = html.replace("Explorador de conocimiento", "Nube semántica")
    html = html.replace(
        '<span id="revision"></span>',
        f'<span>PCA en tres ejes · {variance:.1%} de la varianza · Los colores indican dominios</span><span id="revision"></span>',
    )
    html = html.replace("const hot=selected===a||selected===b", "const hot=selected===a||selected===b\n    if(!hot)continue")
    html = html.replace("const labels=selected?[selected]:domains", "const labels=selected?[selected]:[]")
    return html


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    sys.stdout.buffer.write(render_cloud(parser.parse_args().cache).encode("utf8"))
