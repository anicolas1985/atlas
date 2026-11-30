#!/usr/bin/env python3
"""Importa exclusivamente datos públicos OSA; no ejecuta código upstream."""
import json, re, shutil, sys, subprocess, html, os, urllib.request, urllib.parse
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
ROOT=Path.cwd()
UP=Path(sys.argv[1])
CFG=json.loads(Path('_interno/osa-importacion/config-es.json').read_text())
REV='24214adf59806a060ddcef6582089283e5183d42'
SITE='https://www.opensecurityarchitecture.org'
LICENSE='https://creativecommons.org/licenses/by-sa/4.0/'
OUT=Path('osa')
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
def write(p,s):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def jwrite(p,obj):write(p,json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def safe(s):return html.escape(str(s),quote=True)
def rel(a,b):return os.path.relpath(b,Path(a).parent)
def md(s):return str(s).replace('|','\\|').replace('\n',' ')
class Plain(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.parts=[]
    def handle_data(self,data):self.parts.append(data)
    def handle_starttag(self,tag,attrs):
        if tag in ('p','div','h2','h3','h4','li','br','tr'):self.parts.append('\n')
        if tag=='li':self.parts.append('- ')
    def handle_endtag(self,tag):
        if tag in ('p','div','h2','h3','h4','li','tr'):self.parts.append('\n')
def plain(value):
    p=Plain();p.feed(str(value));return ''.join(p.parts).strip()
def source(id):return SITE+'/patterns/'+id.lower()+'/'
def attribution(url):return '\nFuente: [Open Security Architecture]('+url+'), [CC BY-SA 4.0]('+LICENSE+'). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.\n'
# Conservar archivos completos y esquemas, con licencia y procedencia.
snapshot=OUT/'datos-originales'
shutil.copytree(UP/'data',snapshot/'data')
if (UP/'LICENSE').exists():shutil.copyfile(UP/'LICENSE',snapshot/'LICENSE')
write(snapshot/'README.md','# Datos originales OSA\n\nInstantánea íntegra de [osa-data](https://github.com/opensecurityarchitecture/osa-data/tree/'+REV+'), commit '+REV+'. Se mantienen archivos originales, incluidos esquemas, mappings, archivos históricos y manifest. No ejecutar código de terceros.\n\n[Volver](../README.md)\n')
patterns={}
for p in sorted((snapshot/'data/patterns').glob('SP-*.json')):
    d=read(p);i=d.get('id','')
    if re.fullmatch(r'SP-\d{3}',i) and int(i[3:])<=54:patterns[i]=(p,d)
controls={}
for p in sorted((snapshot/'data/controls').glob('*.json')):
    d=read(p);i=d.get('id','') if isinstance(d,dict) else ''
    if re.fullmatch(r'[A-Z]{2}-\d{2}',i):controls[i]=(p,d)
assert len(patterns)==55, len(patterns)
assert len(controls)>=317,len(controls)
titles={i:CFG['titles'][int(i[3:])] for i in patterns}
caps=[]
for id,phase,title,desc,groups in CFG['caps']:
    g=[]
    for n,(name,items) in enumerate(groups,1):
        l2=[]
        for k,part in enumerate(items.split('|'),1):
            label,sep,ps=part.partition('@')
            l2.append({'id':f'{id}.{n}.{k}','titulo':label,'patrones':['SP-'+v for v in ps.split(',')] if sep else []})
        g.append({'id':f'{id}.{n}','titulo':name,'L2':l2})
    caps.append({'id':id,'fase':phase,'titulo':title,'descripcion':desc,'L1':g})
assert len(caps)==13 and sum(len(a['L1']) for a in caps)==52 and sum(len(l['L2']) for a in caps for l in a['L1'])==207
for a in caps:
    for l in a['L1']:
        for x in l['L2']:
            assert all(i in patterns for i in x['patrones'])
jwrite(OUT/'capacidades/modelo.json',caps)
p2c=defaultdict(list)
for a in caps:
    for l in a['L1']:
        for x in l['L2']:
            for i in x['patrones']:p2c[i].append((a,x))
c2p=defaultdict(set)
for i,(_,p) in patterns.items():
    for c in p.get('controls',[]):
        k=c.get('id') if isinstance(c,dict) else c
        if k in controls:c2p[k].add(i)
# Descargar diagramas oficiales de la ruta explícita en cada patrón. No ejecutar SVG.
def diagram(item):
    i,(_,p)=item
    d=p.get('diagram') or {}
    if not isinstance(d,dict):return i,None
    v=d.get('svg') or d.get('png')
    if not isinstance(v,str) or not v:return i,None
    url=urllib.parse.urljoin(SITE+'/',v)
    if urllib.parse.urlparse(url).netloc not in ('www.opensecurityarchitecture.org','opensecurityarchitecture.org'):return i,None
    ext=Path(urllib.parse.urlparse(url).path).suffix.lower()
    if ext not in ('.svg','.png','.jpg','.jpeg'):return i,None
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'ATLAS-OSA-catalogue/1.0'})
        with urllib.request.urlopen(req,timeout=12) as response:
            raw=response.read(5_000_001)
        if len(raw)>5_000_000:raise ValueError('size')
        if ext=='.svg' and b'<svg' not in raw[:10000]:raise ValueError('not svg')
        if ext=='.png' and not raw.startswith(b'\x89PNG'):raise ValueError('not png')
        path=OUT/'patrones'/i/('diagrama'+ext);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        return i,str(path)
    except Exception as e:
        print('Diagrama no disponible',i,str(e));return i,None
with ThreadPoolExecutor(max_workers=8) as ex:diagrams=dict(ex.map(diagram,patterns.items()))
def ppath(i):return OUT/'patrones'/i/'README.md'
def cpath(i):return OUT/'controles'/i.split('-')[0]/i/'README.md'
def apath(i):return OUT/'capacidades'/i/'README.md'
def plink(i,p):return f'[{i} · {titles[i]}]({rel(p,ppath(i))})'
def clink(i,p):return f'[{i} · {controls[i][1].get("name","")}]({rel(p,cpath(i))})' if i in controls else i+' (sin ficha en esta instantánea)'
def mstatus(d):return {'active':'Activo','draft':'Borrador','archived':'Archivado','published':'Publicado'}.get(d.get('metadata',{}).get('status'),str(d.get('metadata',{}).get('status','Sin estado')))
def section(k,v):
    if v is None or v=='' or v==[] or v=={}:return ''
    if isinstance(v,str):return '### '+k+'\n\n'+plain(v)+'\n\n'
    return '### '+k+'\n\n    '+json.dumps(v,ensure_ascii=False,indent=2).replace('\n','\n    ')+'\n\n'
for i,(raw,p) in patterns.items():
    path=ppath(i)
    s=f'# {i} · {titles[i]}\n\n**Estado OSA:** {mstatus(p)} · **Título original:** {p.get("title","")}\n\n[Volver a patrones](../README.md) · [Datos completos originales]({rel(path,raw)}) · [Fuente original]({source(i)})\n\n'
    s+='## Diagrama de arquitectura\n\n'+(f'![Diagrama original OSA]({rel(path,diagrams[i])})\n\n' if diagrams[i] else 'No se obtuvo un archivo gráfico local para este patrón. Consultar la fuente original.\n\n')
    s+='## Capacidades relacionadas\n\n'+('\n'.join(f'- [{a["id"]} · {a["titulo"]}]({rel(path,apath(a["id"]))}) — {x["titulo"]}' for a,x in p2c[i]) or 'Sin relación L2 explícita en el modelo 0.5; no inferir cobertura.')+'\n\n'
    s+='## Descripción y guía de implementación (original en inglés)\n\n'+plain(p.get('description',''))+'\n\n'
    content=p.get('content') or {}
    if isinstance(content,dict):
        for k,v in content.items():s+=section(k,v)
    else:s+=section('Contenido',content)
    s+='## Amenazas y controles\n\n'
    for t in p.get('threats',[]):
        if not isinstance(t,dict):continue
        s+=f'### {t.get("id","")} · {t.get("name","")}\n\n{plain(t.get("description",""))}\n\nControles: '+', '.join(clink(c,path) for c in t.get('mitigatedBy',[]) if isinstance(c,str))+'\n\n'
    s+='## Controles asociados\n\n| Control | Énfasis | Alcance |\n|---|---|---|\n'
    for c in p.get('controls',[]):
        if isinstance(c,dict):s+='| '+clink(c.get('id',''),path)+' | '+md(c.get('emphasis',''))+' | '+md(c.get('scope',''))+' |\n'
    s+='\n## Ejemplos de implementación (original en inglés)\n\n'
    for k,v in (p.get('examples') or {}).items() if isinstance(p.get('examples'),dict) else []:
        s+=f'### {k}\n\n'+'\n'.join('- '+str(x) for x in (v if isinstance(v,list) else [v]))+'\n\n'
    s+='## Patrones relacionados\n\n'+'\n'.join('- '+plink(k,path)+' · '+str((p.get('relatedPatternBoundaries') or {}).get(k,'')) for k in p.get('relatedPatterns',[]) if k in patterns)+'\n\n'
    s+='## Referencias originales\n\n'
    for x in p.get('references',[]):
        if isinstance(x,dict):
            u=x.get('url','');t=x.get('title',u);s+='- '+(f'[{t}]({u})' if u.startswith(('https://','http://')) else str(t))+' — '+str(x.get('note',''))+'\n'
    s+='\n## Extensión interna ATLAS\n\n'
    linked={d for d,areas in CFG['domains'].items() for a,_ in p2c[i] if a['id'] in areas}
    s+='\n'.join('- [Dominio '+d+']('+rel(path,Path(d)/'README.md')+')' for d in sorted(linked)) or 'Sin correspondencia de dominio derivada del modelo L2.'
    s+='\n'+attribution(source(i));write(path,s)
pidx=OUT/'patrones/README.md'
write(pidx,'# Patrones de seguridad\n\n[Volver al catálogo](../README.md) · [Modelo de capacidades](../capacidades/README.md)\n\n| Patrón | Estado | Controles |\n|---|---|---:|\n'+'\n'.join('| '+plink(i,pidx)+' | '+mstatus(p)+' | '+str(len(p.get('controls',[])))+' |' for i,(_,p) in patterns.items())+'\n'+attribution(SITE+'/patterns/'))
families=defaultdict(list)
for i,(raw,c) in controls.items():families[i.split('-')[0]].append(i)
for i,(raw,c) in controls.items():
    path=cpath(i)
    s=f'# {i} · {c.get("name","")}\n\n**Estado:** '+('Retirado por NIST' if c.get('withdrawn') else 'No marcado como retirado')+'\n\n[Familia](../README.md) · [JSON completo]('+rel(path,raw)+')\n\n## Requisito original (inglés)\n\n'+str(c.get('description',''))+'\n\n## Orientación complementaria\n\n'+str(c.get('supplemental_guidance',''))+'\n\n## Baselines\n\n'
    s+='Bajo: '+str(c.get('baseline_low'))+' · Moderado: '+str(c.get('baseline_moderate'))+' · Alto: '+str(c.get('baseline_high'))+'\n\n## Mejoras de control\n\n'
    for x in c.get('enhancements',[]):
        if isinstance(x,dict):s+=f'- **{x.get("id","")} {x.get("name","")}**: {x.get("statement","")}\n'
    s+='\n## Patrones que referencian este control\n\n'+'\n'.join('- '+plink(k,path) for k in sorted(c2p[i]))+'\n\n## Mapeos a marcos\n\n'
    for k,v in (c.get('compliance_mappings') or {}).items():s+='- **'+k+'**: '+md(', '.join(map(str,v)) if isinstance(v,list) else v)+'\n'
    s+=attribution(SITE+'/controls/');write(path,s)
cidx=OUT/'controles/README.md'
write(cidx,'# Catálogo de controles NIST 800-53\n\n[Volver](../README.md)\n\nLos controles retirados se conservan por trazabilidad; no son nuevas obligaciones.\n\n'+'\n'.join(f'- [{f} · {controls[ids[0]][1].get("family_name",f)}]({f}/README.md) — {len(ids)} controles' for f,ids in sorted(families.items()))+'\n'+attribution(SITE+'/controls/'))
for f,ids in families.items():
    path=OUT/'controles'/f/'README.md';write(path,'# '+f+' · '+str(controls[ids[0]][1].get('family_name',f))+'\n\n[Volver a controles](../README.md)\n\n'+'\n'.join('- '+clink(i,path)+(' (retirado)' if controls[i][1].get('withdrawn') else '') for i in ids)+'\n')
aidx=OUT/'capacidades/README.md'
s='# Modelo de capacidades OSA 0.5\n\n[Volver](../README.md) · [Patrones](../patrones/README.md)\n\n13 áreas, 52 capacidades L1 y 207 subcapacidades L2. La capacidad describe qué debe poder hacer la organización, no el producto ni el control que lo resuelve.\n\n'
for phase in ['Fundamentos','Protección','Operación']:
    s+='## '+phase+'\n\n'
    for a in caps:
        if a['fase']==phase:s+=f'- [{a["id"]} · {a["titulo"]}]({a["id"]}/README.md) — {a["descripcion"]}\n'
    s+='\n'
write(aidx,s+attribution(SITE+'/foundations/capability-model/'))
for a in caps:
    path=apath(a['id']);s=f'# {a["id"]} · {a["titulo"]}\n\n{a["fase"]} · {a["descripcion"]}\n\n[Volver al modelo](../README.md)\n\n'
    for l in a['L1']:
        s+=f'## {l["id"]} · {l["titulo"]}\n\n| Subcapacidad L2 | Patrones vinculados |\n|---|---|\n'
        for x in l['L2']:s+='| '+x['id']+' · '+md(x['titulo'])+' | '+(', '.join(plink(i,path) for i in x['patrones']) or 'Sin patrón explícito')+' |\n'
        s+='\n'
    s+='## Dominios internos ATLAS\n\n'+'\n'.join('- ['+d+']('+rel(path,Path(d)/'README.md')+')' for d,areas in CFG['domains'].items() if a['id'] in areas)+'\n'
    write(path,s+attribution(SITE+'/foundations/capability-model/'))
# Integrar los accesos desde los dominios existentes sin reemplazar su contenido técnico.
for d,areas in CFG['domains'].items():
    path=Path(d)/'README.md';s=path.read_text()
    block='\n## Conocimiento de referencia OSA\n\n'+'\n'.join('- ['+a['id']+' · '+a['titulo']+']('+rel(path,apath(a['id']))+')' for a in caps if a['id'] in areas)+'\n- [Catálogo completo de patrones]('+rel(path,pidx)+')\n'
    if '## Conocimiento de referencia OSA' not in s:write(path,s+block)
write(OUT/'README.md','# Base de conocimiento OSA\n\n[Inicio ATLAS](../README.md) · [Portal local](portal/index.html)\n\n| Vista | Contenido |\n|---|---|\n| [Modelo de capacidades](capacidades/README.md) | 13 áreas, 52 capacidades L1 y 207 L2 |\n| [Patrones de seguridad](patrones/README.md) | '+str(len(patterns))+' fichas, incluyendo archivadas |\n| [Controles](controles/README.md) | '+str(len(controls))+' controles y mapeos |\n| [Datos originales](datos-originales/README.md) | Fuente versionada íntegra |\n\nTraducción de navegación, títulos de patrones y jerarquía de capacidades; las descripciones, amenazas, controles y ejemplos originales permanecen en inglés. Las fichas corporativas ATLAS se mantienen en español. No es una aprobación de seguridad.\n')
# Portal autocontenido: datos de índice embebidos, sin CDN ni telemetría. Fichas HTML propias con datos escapados.
portal=OUT/'portal'
css='''body{margin:0;font:15px system-ui;color:#172b3a;background:#f5f7fa}header{background:#18364c;color:white;padding:26px 5vw}header h1{margin:0;font-size:30px}nav{display:flex;gap:12px;flex-wrap:wrap;padding:16px 5vw;background:white;border-bottom:1px solid #dae1e8}nav a,nav button{color:#164e70;font-weight:650;text-decoration:none;background:white;border:1px solid #d1dce4;padding:9px 15px;border-radius:7px;cursor:pointer}main{max-width:1200px;margin:24px auto;padding:0 24px}input{width:min(95%,750px);padding:12px;border:1px solid #a9bac7;border-radius:8px;font:inherit}h2{margin-top:30px}a{color:#155c83}article,details,.card{background:white;border:1px solid #d9e3ea;border-radius:8px;padding:16px;margin:10px 0}summary{cursor:pointer;font-weight:650}small{color:#526579}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(255px,1fr));gap:12px}.grid .card{margin:0}img{max-width:100%;height:auto;background:white}pre{white-space:pre-wrap;overflow-wrap:anywhere}table{border-collapse:collapse;width:100%}td,th{padding:9px;border:1px solid #d9e3ea;text-align:left}footer{padding:20px;text-align:center;color:#526579}'''
write(portal/'style.css',css)
def page(title,body,depth=''):
    return '<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'self\'; img-src \'self\' data:; script-src \'self\'; base-uri \'none\'; form-action \'none\'"><title>'+safe(title)+'</title><link rel="stylesheet" href="'+depth+'style.css"><header><h1>ATLAS</h1><p>Biblioteca de arquitectura y seguridad</p></header><nav><a href="'+depth+'index.html">Inicio y búsqueda</a><a href="'+depth+'index.html#capacidades">Capacidades</a><a href="'+depth+'index.html#patrones">Patrones</a><a href="'+depth+'index.html#controles">Controles</a><a href="'+depth+'index.html#dominios">Dominios ATLAS</a></nav><main><h1>'+safe(title)+'</h1>'+body+'</main><footer>OSA CC BY-SA 4.0 · Referencia técnica, no aprobación corporativa</footer></html>'
def link_html(i,kind):
    return '<a href="'+kind+'/'+safe(i)+'.html">'+safe(i)+'</a>'
def pdata(v):
    if isinstance(v,str):return '<p>'+safe(plain(v)).replace('\n','<br>')+'</p>'
    if isinstance(v,list):return '<ul>'+''.join('<li>'+pdata(x)+'</li>' for x in v)+'</ul>'
    if isinstance(v,dict):return ''.join('<details><summary>'+safe(k)+'</summary>'+pdata(x)+'</details>' for k,x in v.items())
    return '<p>'+safe(v)+'</p>'
for i,(raw,p) in patterns.items():
    body='<p><b>'+safe(mstatus(p))+'</b> · Original: '+safe(p.get('title',''))+'</p><p><a href="'+source(i)+'">Fuente OSA</a> · <a href="../../patrones/'+i+'/README.md">Ficha Markdown</a></p>'
    if diagrams[i]:body+='<h2>Diagrama original</h2><img alt="Diagrama OSA" src="'+safe(rel(portal/'patrones'/f'{i}.html',diagrams[i]))+'">'
    body+='<h2>Capacidades</h2><ul>'+''.join('<li><a href="../capacidades/'+a['id']+'.html">'+safe(a['titulo'])+'</a> · '+safe(x['titulo'])+'</li>' for a,x in p2c[i])+'</ul>'
    body+='<h2>Descripción y guía (original en inglés)</h2>'+pdata(p.get('description',''))+pdata(p.get('content',{}))
    body+='<h2>Amenazas</h2>'
    for t in p.get('threats',[]):
        if isinstance(t,dict):body+='<details><summary>'+safe(t.get('id','')+' '+t.get('name',''))+'</summary>'+pdata(t.get('description',''))+'<p>Controles: '+', '.join('<a href="../controles/'+safe(c)+'.html">'+safe(c)+'</a>' if c in controls else safe(c) for c in t.get('mitigatedBy',[]) if isinstance(c,str))+'</p></details>'
    body+='<h2>Controles relacionados</h2><p>'+', '.join('<a href="../controles/'+safe(c['id'])+'.html">'+safe(c['id'])+'</a>' for c in p.get('controls',[]) if isinstance(c,dict) and c.get('id') in controls)+'</p>'
    body+='<h2>Ejemplos, referencias y relaciones</h2>'+pdata(p.get('examples',{}))+pdata(p.get('references',[]))+'<p>'+', '.join('<a href="../patrones/'+safe(k)+'.html">'+safe(k)+'</a>' for k in p.get('relatedPatterns',[]) if k in patterns)+'</p><details><summary>Todos los datos originales</summary>'+pdata(p)+'</details>'
    write(portal/'patrones'/f'{i}.html',page(i+' · '+titles[i],body,'../'))
for i,(_,c) in controls.items():
    body='<p>'+('Retirado por NIST' if c.get('withdrawn') else 'Control de referencia')+'</p><h2>Requisito original (inglés)</h2>'+pdata(c.get('description',''))+'<h2>Orientación y mejoras</h2>'+pdata(c.get('supplemental_guidance',''))+pdata(c.get('enhancements',[]))+'<h2>Patrones asociados</h2><p>'+', '.join('<a href="../patrones/'+k+'.html">'+k+'</a>' for k in sorted(c2p[i]))+'</p><h2>Mapeos a marcos</h2>'+pdata(c.get('compliance_mappings',{}))+'<details><summary>Todos los datos originales</summary>'+pdata(c)+'</details>'
    write(portal/'controles'/f'{i}.html',page(i+' · '+str(c.get('name','')),body,'../'))
for a in caps:
    body='<p>'+safe(a['fase']+' · '+a['descripcion'])+'</p>'
    for l in a['L1']:
        body+='<article><h2>'+safe(l['id']+' · '+l['titulo'])+'</h2><ul>'+''.join('<li>'+safe(x['titulo'])+' '+', '.join('<a href="../patrones/'+i+'.html">'+i+' · '+safe(titles[i])+'</a>' for i in x['patrones'])+'</li>' for x in l['L2'])+'</ul></article>'
    body+='<h2>Dominios internos</h2><ul>'+''.join('<li><a href="../../../'+d+'/README.md">'+safe(d)+'</a></li>' for d,areas in CFG['domains'].items() if a['id'] in areas)+'</ul>'
    write(portal/'capacidades'/f'{a["id"]}.html',page(a['id']+' · '+a['titulo'],body,'../'))
entries=[]
def card(kind,id,title,detail,extra=''):
    entries.append({'kind':kind,'id':id,'title':title,'detail':detail,'extra':extra})
for a in caps:card('capacidades',a['id'],a['titulo'],a['fase'], ' '.join(l['titulo']+' '+' '.join(x['titulo'] for x in l['L2']) for l in a['L1']))
for i,(_,p) in patterns.items():card('patrones',i,titles[i],mstatus(p)+' · '+str(len(p.get('controls',[])))+' controles',p.get('title','')+' '+plain(p.get('description','')))
for i,(_,c) in controls.items():card('controles',i,c.get('name',''),('Retirado · ' if c.get('withdrawn') else '')+str(c.get('family_name','')),str(c.get('description','')))
for d,areas in CFG['domains'].items():card('dominios',d,d.replace('-',' ').capitalize(),', '.join(areas))
write(portal/'index-data.js','const ENTRIES = '+json.dumps(entries,ensure_ascii=False)+';\n')
write(portal/'app.js',"""const q=document.getElementById('q'),grid=document.getElementById('grid'),count=document.getElementById('count');let kind='';function norm(s){return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase()}function render(){let terms=norm(q.value).trim().split(/\\s+/).filter(Boolean);let a=ENTRIES.filter(x=>(!kind||x.kind===kind)&&terms.every(t=>norm(x.id+' '+x.title+' '+x.detail+' '+x.extra).includes(t)));grid.replaceChildren();count.textContent=a.length+' resultados';for(const x of a){let el=document.createElement('article');el.className='card';let h=document.createElement('a');h.href=x.kind==='dominios'?'../../'+x.id+'/README.md':x.kind+'/'+x.id+'.html';h.textContent=x.id+' · '+x.title;let p=document.createElement('p');p.textContent=x.detail;el.append(h,p);grid.append(el)}}function route(){kind=location.hash.slice(1);if(!['capacidades','patrones','controles','dominios'].includes(kind))kind='';render()}q.addEventListener('input',render);window.addEventListener('hashchange',route);route();""")
body='<p>Explorá capacidades, patrones, controles y dominios propios desde un único buscador.</p><div class="grid"><a class="card" href="#capacidades">13 áreas · 52 L1 · 207 L2</a><a class="card" href="#patrones">'+str(len(patterns))+' patrones</a><a class="card" href="#controles">'+str(len(controls))+' controles</a><a class="card" href="#dominios">15 dominios internos</a></div><h2>Buscador</h2><input id="q" placeholder="Buscar por ID, tema, tecnología o palabra clave" aria-label="Buscar"><p id="count"></p><div id="grid" class="grid"></div><script src="index-data.js" defer></script><script src="app.js" defer></script>'
write(portal/'index.html',page('Explorar el conocimiento',body))
# Portada: nueva navegación y accesos a extensiones corporativas, no duplicar documentos.
old=Path('README.md').read_text()
if '## Explorá por tema' in old:local=old[old.index('## Explorá por tema'):]
else:local='## Dominios propios\n\n'+'\n'.join('- ['+d+']('+d+'/README.md)' for d in CFG['domains'])
write('README.md','# ATLAS\n\n*Advanced Technical Library for Architecture and Security*\n\nBase de conocimiento de seguridad basada en OSA, extendida con arquitecturas e ingenierías internas.\n\n| Explorá | Qué encontrás |\n|---|---|\n| **[Modelo de capacidades](osa/capacidades/README.md)** | 13 áreas, 52 capacidades L1, 207 subcapacidades L2 |\n| **[Patrones de seguridad](osa/patrones/README.md)** | Fichas, diagramas, amenazas, controles y ejemplos |\n| **[Catálogo de controles](osa/controles/README.md)** | NIST y relaciones con frameworks y patrones |\n| **[Portal local con buscador](osa/portal/index.html)** | Descargar o clonar TST y abrir el HTML localmente; GitHub muestra el código HTML, no un sitio desplegado |\n| [Fuente OSA y trazabilidad](osa/README.md) | Versionado y datos originales |\n\n'+local+'\n')
manifest={'upstream_commit':REV,'capability_model':'0.5','areas':len(caps),'l1':sum(len(a['L1']) for a in caps),'l2':sum(len(l['L2']) for a in caps for l in a['L1']),'patterns':len(patterns),'controls':len(controls),'local_diagrams':sum(bool(v) for v in diagrams.values()),'missing_diagrams':[i for i,v in diagrams.items() if not v],'translation':'Navegación, títulos y capacidades ES; cuerpo original EN','portal':'local, no publicado'}
jwrite(OUT/'inventario.json',manifest)
# Verificar existencia de todas las fichas y relaciones HTML explícitas; no aceptar importación parcial de datos.
assert all(ppath(i).is_file() and (portal/'patrones'/f'{i}.html').is_file() for i in patterns)
assert all(cpath(i).is_file() and (portal/'controles'/f'{i}.html').is_file() for i in controls)
print(json.dumps(manifest,ensure_ascii=False))
