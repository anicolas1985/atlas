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
    html = html.replace('Explorador de conocimiento', 'Visor de conocimiento')
    html = html.replace('<nav>', """<nav><label for="layout">Vista</label>
<select id="layout"><option value="dominios">Dominios</option><option value="capas">Capas</option>
<option value="semantica">Nube semántica</option><option value="radial">Radial por relaciones</option></select>
""")
    html = html.replace("<aside>", '<aside><p id="layout-help" class="meta"></p>')
    html = html.replace('w=canvas.clientWidth;h=canvas.clientHeight;arrange()',
                        Path(__file__).with_name("layouts.js").read_text(encoding="utf8")
                        + '\nw=canvas.clientWidth;h=canvas.clientHeight;arrange()')
    html = html.replace("    n.color=palette", "    n.domainPosition={x:n.x,y:n.y,z:n.z}\n    n.color=palette")
    html = html.replace("selected=null;focusSet=null;$('q').value", "selected=null;focusSet=null;applyLayout(null);$('q').value")
    html = html.replace("  project(n);panX", "  applyLayout(n);project(n);panX")
    html = html.replace("    if(dist<best&&", "    if(isShown(n)&&dist<best&&")
    html = html.replace("  for(const n of visible){\n    const lit", "  for(const n of visible){\n    if(!isShown(n))continue\n    const lit")
    html = html.replace("  $('info').replaceChildren()", """  if(!selected&&layout==='radial'&&radialNodes){
    radialNodes=null
    for(const n of visible)Object.assign(n,n.domainPosition)
  }
  $('info').replaceChildren()""")
    html = html.replace("input,select,.jump", "nav #layout{width:auto;margin:0}@media(max-width:800px){button,select,input{min-height:44px}}\ninput,select,.jump")
    html = html.replace(
        '<span id="revision"></span>',
        f'<span>PCA en tres ejes · {variance:.1%} de la varianza · Los colores indican dominios</span><span id="revision"></span>',
    )
    html = html.replace("const hot=selected===a||selected===b", "const hot=selected===a||selected===b\n    if(!isShown(a)||!isShown(b)||(layout==='semantica'&&!hot))continue")
    html = html.replace("function draw(){", "let nextLabels=[]\nfunction draw(){")
    start = html.index("  const labels=selected?")
    end = html.index("\n}\nfunction add", start)
    html = html[:start] + """  nextLabels=[]
  if(!selected){
    if(layout==='dominios'){
      ctx.textAlign='center';ctx.fillStyle='#eaf4ff';ctx.font='600 12px system-ui'
      for(const n of domains)ctx.fillText(w<700?n.domain:n.text,n.px,n.py-12)
    }
    return
  }
  ctx.font='600 13px system-ui';ctx.textAlign='left';ctx.textBaseline='middle'
  for(const node of focusSet){
    if(node.px<0||node.py<0||node.px>w||node.py>h)continue
    const compactId=node.id.split('::').at(-1)
    const text=node.text.length>38?node.text.slice(0,37)+'…':node.text
    const title=compactId.length<=16?compactId+' · '+text:text
    const width=Math.min(w-12,ctx.measureText(title).width+16),height=25
    const x=Math.min(w-width-6,Math.max(6,node.px-width/2))
    let y=Math.min(h-height-6,Math.max(42,node.py-node.size-height-8))
    while(y+height<h-50&&nextLabels.some(b=>x<b.x+b.width+4&&x+width+4>b.x&&y<b.y+b.height+3&&y+height+3>b.y)){
      y+=height+4
    }
    if(y+height>h-45||nextLabels.some(b=>x<b.x+b.width&&x+width>b.x&&y<b.y+b.height&&y+height>b.y))continue
    nextLabels.push({node,x,y,width,height})
    ctx.strokeStyle=node===selected?'#eafaff':'#6ea1b9'
    ctx.lineWidth=1
    ctx.beginPath();ctx.moveTo(node.px,node.py);ctx.lineTo(x+width/2,y+height/2);ctx.stroke()
    ctx.fillStyle=node===selected?'#25444d':'#11243a';ctx.fillRect(x,y,width,height)
    ctx.strokeRect(x,y,width,height)
    ctx.fillStyle='#f5faff';ctx.fillText(title,x+8,y+height/2,width-16)
  }
  ctx.textBaseline='alphabetic'""" + html[end:]
    html = html.replace("function hit(e){", """function hit(e){
  const label=nextLabels.find(b=>e.offsetX>=b.x&&e.offsetX<=b.x+b.width&&e.offsetY>=b.y&&e.offsetY<=b.y+b.height)
  if(label)return label.node""")
    return html


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    sys.stdout.buffer.write(render_cloud(parser.parse_args().cache).encode("utf8"))
