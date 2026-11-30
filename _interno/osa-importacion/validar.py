#!/usr/bin/env python3
"""Verifica navegación estática y cobertura del catálogo OSA."""
import json,re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
root=Path.cwd().resolve()
base=root/'osa'
manifest=json.loads((base/'inventario.json').read_text())
caps=json.loads((base/'capacidades/modelo.json').read_text())
assert (len(caps),sum(len(a['L1']) for a in caps),sum(len(l['L2']) for a in caps for l in a['L1']))==(13,52,207)
patterns=list((base/'patrones').glob('SP-*/README.md'))
controls=list((base/'controles').glob('*/*/README.md'))
assert len(patterns)==manifest['patterns']==55
assert len(controls)==manifest['controls']==317
assert len(list((base/'patrones').glob('SP-*/diagrama.*')))==manifest['local_diagrams']==55
assert len(list((root).glob('*/preguntas-rectoras.md')))==15
assert len(json.loads((root/'_interno/catalogo.json').read_text()))==40
errors=[]
links=0
def check(page,href):
    global links
    parsed=urlsplit(href)
    if parsed.scheme or parsed.netloc or not parsed.path:return
    links+=1
    target=(page.parent/unquote(parsed.path)).resolve()
    if not target.is_relative_to(root) or not target.exists():errors.append(f'{page.relative_to(root)}: {href}')
class Parser(HTMLParser):
    def __init__(self,p):super().__init__();self.p=p
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','src') and v:check(self.p,v)
for page in (base/'portal').rglob('*.html'):
    Parser(page).feed(page.read_text())
for page in [root/'README.md',base/'README.md',*patterns,*controls,*(base/'capacidades').glob('**/README.md'),*(base/'controles').glob('*/README.md'),base/'patrones/README.md',base/'controles/README.md']:
    for raw in re.findall(r'\[[^\]\n]*\]\(([^)\n]+)\)',page.read_text()):
        if raw.startswith(('https://','http://','#')):continue
        # Source prose may include notation that is not a Markdown link. Verify explicit local file and directory references.
        if raw.endswith(('.md','.json','.svg','.png','.html','.jpg','.jpeg')) or raw.startswith(('./','../')):check(page,raw)
assert not errors,'\n'.join(errors[:30])
print(f'Catálogo validado: {len(patterns)} patrones, {len(controls)} controles, 55 diagramas, {links} enlaces estáticos, 40 arquitecturas internas.')
