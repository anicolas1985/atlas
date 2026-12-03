#!/usr/bin/env python3
"""Export ATLAS review HTML locally; never uploads or grants access."""
import argparse
import base64
import html
import json
import re
import subprocess
import unicodedata
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from markdown_it import MarkdownIt

ROOT=Path(__file__).resolve().parents[2]
STYLE="""*{box-sizing:border-box}body{margin:0;background:#eef3f7;color:#132c40;font:16px/1.65 system-ui,sans-serif}main{max-width:1120px;margin:auto;padding:28px}header{background:linear-gradient(125deg,#071421,#12354c);color:#eafaff;padding:40px 34px;border-radius:18px;border:1px solid #36738a}header img{width:100%;max-width:950px}header h1{font-size:clamp(25px,4vw,43px);margin:8px 0;line-height:1.15}header p{color:#bce4ef}nav{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}nav a,.card{border:1px solid #a9c5d2;border-radius:12px;padding:14px;text-decoration:none;background:white;color:#123d57}a{color:#126081}a:hover{text-decoration:underline}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:15px}.card{display:block;font-weight:700;min-height:90px}.card img{display:block;width:100%;max-width:380px}.card small{display:block;font-weight:400;color:#425c70}.notice{background:#fff5da;border-left:4px solid #bb8b27;padding:13px 18px;margin:18px 0}section.page{background:white;border:1px solid #d8e3eb;border-radius:16px;margin:22px 0;padding:26px;overflow-wrap:anywhere}h2{color:#153e57;border-bottom:2px solid #d5e8ef;padding-bottom:7px}h3{color:#1c586e}table{border-collapse:collapse;width:100%;display:block;overflow:auto}td,th{border:1px solid #d4e1e9;padding:9px;text-align:left}th{background:#e5f0f5}pre{white-space:pre-wrap;background:#edf3f7;padding:16px;border-radius:8px}code{font-size:.9em}img,svg{max-width:100%;height:auto}details{border:1px solid #d8e3eb;border-radius:8px;padding:12px;margin:12px 0}footer{font-size:13px;color:#475e70;margin:30px 0}@media(max-width:600px){main{padding:12px}section.page{padding:16px}header{padding:22px}}"""
STYLE += "nav{position:sticky;top:0;z-index:10;background:#eef3f7;padding:8px 0}.related{padding:14px;background:#edf5f7;border-radius:12px}.related .card{min-height:52px;padding:10px;font-size:14px}.searchbox{background:#0f3045;color:white;padding:16px;border-radius:12px;margin:16px 0}.searchbox input{width:100%;padding:12px;border-radius:8px;font:inherit}.searchbox a{color:#d8f8ff}.searchbox ul{max-height:240px;overflow:auto}.page[hidden]{display:none}pre{max-height:65vh;overflow:auto}section.page{scroll-margin-top:110px}"
def slug(s):
    s=unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+","-",s).strip("-")
def esc(s):return html.escape(str(s),quote=True)
def read(path):
    p=(ROOT/path).resolve()
    if not p.is_relative_to(ROOT.resolve()) or not p.is_file():
        raise ValueError("Missing or outside repository: "+str(path))
    return p.read_text(encoding="utf-8")
def asset(path):
    # Only the versioned ATLAS visual assets. No arbitrary files or remote images.
    if not re.fullmatch(r"\.atlas/visual/(hero|domain-\d\d)\.svg",str(path)):
        return ""
    data=read(path)
    if re.search(r"<\s*script|<\s*foreignObject|\bon\w+\s*=|(?:href|src)\s*=",data,re.I):
        raise ValueError("Unsafe visual asset: "+str(path))
    return "data:image/svg+xml;base64,"+base64.b64encode(data.encode()).decode()
def inventory():
    pages={}
    def add(path,title,key,domain=None):
        if key in pages:raise ValueError("Duplicate page "+key)
        read(path)
        pages[key]={"path":str(path),"title":title,"domain":domain}
    add("README.md","ATLAS","index")
    add("Explorar/README.md","Explorar conocimiento","explorar")
    add("Patrones/README.md","Patrones de seguridad","patrones")
    add(".atlas/feature-01/README.md","Modelo transversal","f01")
    add(".atlas/feature-01/Engineering-Hub.md","Architecture & Engineering Hub","engineering-hub")
    add(".atlas/feature-01/Fuentes.md","Estándares y fundamentos técnicos","fuentes-f01")
    add(".atlas/feature-01/Patrones-por-Capacidad.md","Patrones por capacidad","patrones-capacidad")
    for file,title,key in [
        ("Explorar/Por-ID.md","Índice de entidades","indice-entidades"),
        (".atlas/feature-02/README.md","F02 · Gestión continua","f02"),
        (".atlas/feature-02/SharePoint.md","Exportación y SharePoint","f02-sharepoint"),
        (".atlas/feature-02/sources.json","Registro de fuentes","f02-sources"),
        (".atlas/feature-02/derived/Dashboard.md","Dashboard de conocimiento","f02-dashboard"),
        (".atlas/feature-02/derived/coverage.json","Cobertura y brechas","f02-coverage"),
        (".atlas/feature-02/derived/graph.json","Grafo de conocimiento","f02-graph"),
        (".atlas/feature-02/derived/source-index.json","Índice de impacto por fuente","f02-source-index"),
        (".atlas/ontology.yaml","Ontología","f02-ontology"),
        (".atlas/Master-Specification.md","Especificación maestra","f02-master"),
        (".atlas/Vacíos.md","Vacíos documentados","f02-gaps"),
        (".atlas/feature-02/f02.py","Motor de mantenimiento","f02-engine"),
        (".atlas/feature-02/maintain.py","Auditor y reparador","f02-maintain"),
        (".atlas/feature-02/knowledge.py","Generación de conocimiento","f02-knowledge"),
        (".atlas/feature-02/export_html.py","Motor de exportación","f02-export"),
        (".atlas/feature-02/check_export.py","Auditor HTML","f02-check-export"),
        (".atlas/feature-02/test_f02.py","Pruebas del motor","f02-tests"),
        (".atlas/feature-02/test_maintain.py","Pruebas del auditor","f02-tests-maintain"),
        (".github/workflows/atlas-integrity.yml","Workflow de integridad","f02-ci"),
        (".vscode/tasks.json","Tareas de IDE","f02-ide")]:
        if (ROOT/file).is_file():add(file,title,key)
    entities=[]
    for p in sorted(ROOT.glob("*/atlas-id.json")):
        data=json.loads(read(p.relative_to(ROOT)))
        if data.get("type")=="domain":
            key=slug(data["name"])
            add(p.parent.relative_to(ROOT)/"README.md",data["name"],key,data["id"][-2:])
            entities.append((p.parent,key,data["id"][-2:]))
            patterns=p.parent.relative_to(ROOT)/"Patrones.md"
            if (ROOT/patterns).is_file():add(patterns,data["name"]+" · Patrones",key+"-patrones",data["id"][-2:])
            engineering=p.parent.relative_to(ROOT)/"Ingeniería.md"
            if (ROOT/engineering).is_file():add(engineering,data["name"]+" · Ingeniería",key+"-engineering",data["id"][-2:])
    for directory,key,num in entities:
        for marker in sorted(directory.rglob("atlas-id.json")):
            if marker.parent==directory:continue
            data=json.loads(read(marker.relative_to(ROOT)))
            if data.get("type") not in ("capability","pattern"):continue
            folder=marker.parent.relative_to(ROOT)
            k=slug(data["id"])
            add(folder/"README.md",data["name"],k,num)
            if data["type"]=="capability":
                engineering=folder/"Ingeniería.md"
                if (ROOT/engineering).is_file():add(engineering,data["name"]+" · Ingeniería",k+"-engineering",num)
                model=folder/".engineering/atlas-flows.json"
                if (ROOT/model).is_file():add(model,data["name"]+" · Modelo de flujos",k+"-flows",num)
            if data["type"]=="pattern":
                for file,title in [("Baseline.md","Parametría"),("Implementacion.md","Implementación"),("Operacion.md","Operación"),("Validacion.md","Validación"),("contrato.json","Contrato de flujos"),("config.yaml","Configuración"),("openapi.yaml","OpenAPI"),(".engineering/flows.yaml","Modelo YAML de flujos"),(".engineering/security-baseline.yaml","Baseline declarativo")]:
                    if (ROOT/folder/file).is_file():add(folder/file,data["name"]+" · "+title,k+"-"+slug(title),num)
    for e in json.loads(read(".atlas/visual/pattern-catalog.json")):
        add("Patrones/Fichas/"+e["slug"]+".md",e["name"],"referencia-"+e["slug"])
        pages["referencia-"+e["slug"]]["reference"]=e
    return pages
def clean_md(text):
    # Internal details not distributed. Technical code in explicitly selected
    # engineering documents remains, as reference material requiring review.
    text=re.sub(r"<details>\s*<summary>(?:Administraci[oó]n|Referencia t[eé]cnica)[\s\S]*?</details>","",text,flags=re.I)
    text=re.sub(r"^!\[[^\n]*\]\([^\n]*\.svg\)\s*\n","",text,flags=re.M)
    text=re.sub(r"^<[/]?(?:div|sub|details|summary)[^>]*>.*$", "", text, flags=re.M)
    text=re.sub(r"\b(?:SP-\d{3}|CAP-[A-Z0-9-]+|PAT-[A-Z0-9-]+|DOM-\d{2})\b","referencia de origen",text)
    return text
def diagram(code, marker):
    # Render a simple static message/flow table rather than showing Mermaid source.
    rows=[]
    for line in code.splitlines():
        m=re.match(r"\s*(\w+)\s*(?:-->>|->>)\s*(\w+)\s*:\s*(.*)",line)
        if m:rows.append(m.groups());continue
        m=re.match(r"\s*(\w+)(?:\[[^\n]*?\]|\{[^\n]*?\})?\s*-->\|([^|]+)\|\s*(\w+)",line)
        if m:rows.append((m[1],m[3],m[2]));continue
        m=re.match(r"\s*(\w+)(?:\[[^\n]*?\]|\{[^\n]*?\})?\s*-->\s*(\w+)",line)
        if m:rows.append((m[1],m[2],"Flujo"));continue
    if not rows:return '<p class="notice">Diagrama pendiente de representación HTML. Consultar arquitectura en la biblioteca original.</p>'
    labels={}
    for line in code.splitlines():
        m=re.match(r"\s*participant (\w+) as (.*)",line)
        if m:labels[m[1]]=m[2]
        for k,v in re.findall(r"(\w+)\[([^\]]+)\]",line):labels[k]=v
    out=['<div class="notice">Flujos de arquitectura · representación estática</div><table><thead><tr><th>Origen</th><th>Comunicación</th><th>Destino</th></tr></thead><tbody>']
    for a,b,msg in rows:out.append(f"<tr><td>{esc(labels.get(a,a))}</td><td>{esc(msg)}</td><td>{esc(labels.get(b,b))}</td></tr>")
    # Static vector sequence: numbered arrows, component names and payloads.
    import textwrap
    names=list(dict.fromkeys([x for a,b,msg in rows for x in (a,b)]))
    if len(names)>8 or len(rows)>60:return "".join(out)+"</tbody></table>"
    width=max(760,len(names)*160)
    step=76
    height=100+len(rows)*step
    xs={n:80+i*(width-160)/max(1,len(names)-1) for i,n in enumerate(names)}
    svg=[f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Secuencia de arquitectura" style="background:#f1f7fa;border-radius:12px">']
    svg.append(f'<defs><marker id="{marker}" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#177b96"/></marker></defs>')
    for n,x in xs.items():
        svg.append(f'<rect x="{x-65}" y="12" width="130" height="45" rx="7" fill="#12354c"/><text x="{x}" y="39" font-size="12" text-anchor="middle" fill="#fff">{esc(labels.get(n,n)[:22])}</text><path d="M{x} 57V{height-14}" stroke="#a7bdca" stroke-dasharray="4 5"/>')
    for i,(a,b,msg) in enumerate(rows):
        y=89+i*step; x1=xs[a];x2=xs[b]
        if a==b:continue
        svg.append(f'<path d="M{x1} {y}H{x2}" stroke="#177b96" stroke-width="2" marker-end="url(#{marker})"/>')
        for j,line in enumerate(textwrap.wrap(msg, max(18,int(abs(x2-x1)/7)))[:3]):
            svg.append(f'<text x="{(x1+x2)/2}" y="{y-9-j*13}" text-anchor="middle" font-size="12" fill="#12354c">{esc(line)}</text>')
    svg.append("</svg>")
    return "".join(svg)+'<details><summary>Detalle textual de comunicaciones</summary>'+"".join(out)+"</tbody></table></details>"
def make_renderer(pages,key,single):
    md=MarkdownIt("commonmark",{"html":False,"linkify":False}).enable("table")
    path=Path(pages[key]["path"])
    by_path={e["path"]:k for k,e in pages.items()}
    def target(k):return "#"+k if single else k+".html"
    original=md.renderer.rules.get("fence")
    def fence(tokens,idx,options,env):
        t=tokens[idx]
        if t.info.strip()=="mermaid":return diagram(t.content, "arrow-"+key+"-"+str(idx))+'<details><summary>Diagrama original Mermaid</summary><pre><code>'+esc(t.content)+'</code></pre></details>'
        return original(tokens,idx,options,env) if original else "<pre><code>"+esc(t.content)+"</code></pre>"
    md.renderer.rules["fence"]=fence
    def rewrite(tokens):
        for t in tokens:
            if t.children:rewrite(t.children)
            if t.type not in ("link_open","image"):continue
            attr="href" if t.type=="link_open" else "src"
            raw=t.attrGet(attr) or ""
            u=urlsplit(raw)
            if t.type=="image":
                if u.scheme or u.netloc:
                    t.attrSet("src","");continue
                p=(ROOT/path.parent/unquote(u.path)).resolve()
                t.attrSet("src",asset(p.relative_to(ROOT).as_posix()) if p.is_relative_to(ROOT.resolve()) else "")
                continue
            if u.scheme in ("https","http") and u.netloc:
                t.attrSet("rel","noopener noreferrer");continue
            if u.scheme or u.netloc:
                t.attrSet("href","#");continue
            if not u.path:
                t.attrSet("href",target(key));continue
            p=(ROOT/path.parent/unquote(u.path)).resolve()
            rel=p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT.resolve()) else ""
            if rel in by_path:t.attrSet("href",target(by_path[rel]))
            elif rel.startswith("osa/patterns/sp-"):
                # Source attribution rather than copying the internal source mirror.
                e=pages[key].get("reference")
                t.attrSet("href","https://www.opensecurityarchitecture.org/patterns/"+Path(rel).stem+"/" if re.fullmatch(r"sp-\d{3}",Path(rel).stem) else target("patrones"))
            elif rel=="osa/README.md":t.attrSet("href","https://www.opensecurityarchitecture.org/")
            else:t.attrSet("href","#excluded")
    def render(text):
        env={}
        tokens=md.parse(text,env)
        rewrite(tokens)
        return md.renderer.render(tokens,md.options,env)
    return render
def card(key,page,single):
    href="#"+key if single else key+".html"
    return f'<a class="card" aria-label="{esc(page["title"])}" href="{esc(href)}">' + (f'<img alt="" src="{asset(".atlas/visual/domain-"+page["domain"]+".svg")}">' if page.get("domain") and re.fullmatch(r"\d\d\. [^/]+/README\.md",page["path"]) else esc(page["title"])) + '</a>'
def section(pages,key,single):
    p=pages[key];title=p["title"];render=make_renderer(pages,key,single)
    body=""
    if key=="index":
        body='<h2>Mapa de capacidades</h2><div class="grid">'+''.join(card(k,e,single) for k,e in pages.items() if e.get("domain") and re.fullmatch(r"\d\d\. [^/]+/README\.md",e["path"]))+'</div><h2>F01 · Arquitectura e ingeniería</h2><div class="grid">'+''.join(card(k,e,single) for k,e in pages.items() if k in ("explorar","patrones","engineering-hub","fuentes-f01","patrones-capacidad","pat-iam-dynamic-secrets","pat-07-api-rest-oauth-jwt"))+'</div><h2>F02 · Gestión continua del conocimiento</h2><div class="grid">'+''.join(card(k,e,single) for k,e in pages.items() if k in ("f02","f02-dashboard","f02-sources","f02-graph","f02-ci","indice-entidades"))+'</div><p>Biblioteca de referencia, en construcción. El conocimiento no constituye normativa autónoma.</p>'
    elif key=="f02":
        body='<h3>Operación, trazabilidad y automatización</h3><div class="grid">'+''.join(card(k,e,single) for k,e in pages.items() if k.startswith("f02-"))+'</div>'+render(clean_md(read(p["path"])))
    elif "reference" in p:
        e=p["reference"]
        # Explicitly include only the 55 registered external references, not internal files.
        source=e["source"]
        if not re.fullmatch(r"osa/patterns/sp-\d{3}\.md",source):
            raise ValueError("Unexpected reference path")
        original=read(source)
        original=re.sub(r"^# [^\n]+\n","",original,count=1)
        # Preserve technical control mappings in a collapsed source section.
        body=render(clean_md(read(p["path"])))+'<details><summary>Fundamento técnico OSA · documentación original (idioma de origen)</summary>'+render(original)+'</details>'+'<p>Licencia de la fuente: <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. La clasificación y los títulos traducidos son propuestas de ATLAS.</p>'
    elif p["path"].endswith((".yaml",".yml",".json",".py")):
        body="<p>Ejemplo sintético sujeto a revisión; no configuración corporativa.</p><pre><code>"+esc(read(p["path"]))+"</code></pre>"
    else:body=render(clean_md(read(p["path"])))
    if p["path"].endswith("/README.md") and p.get("domain"):
        folder=Path(p["path"]).parent
        related=[(k,v) for k,v in pages.items() if k!=key and (Path(v["path"]).parent==folder or (Path(v["path"]).name=="README.md" and Path(v["path"]).parent.parent==folder/"Patrones"))]
        if related:
            body='<div class="related"><strong>Explorar esta sección</strong><div class="grid">'+''.join(card(k,v,single) for k,v in related)+'</div></div>'+body
    return f'<section class="page" id="{esc(key)}"><h2>{esc(title)}</h2>{body}</section>'
def shell(pages,keys,single,rev):
    title="ATLAS · Biblioteca de seguridad" if single else pages[keys[0]]["title"]
    nav=''.join(f'<a href="{("#" if single else "")+k+("" if single else ".html")}">{esc(pages[k]["title"])}</a>' for k in ("index","explorar","patrones","engineering-hub","patrones-capacidad","f02"))
    search='<div class="searchbox"><label for="atlas-search">Buscar dominio, capacidad, patrón o artefacto</label><input id="atlas-search" type="search" placeholder="Ej.: certificados, WebAuthn, Kubernetes, flujos..."><ul id="atlas-results"></ul></div>' if single else ""
    script="<script>(()=>{const pages=[...document.querySelectorAll('section.page')];if(pages.length<2)return;const index=new Map(pages.map(p=>[p.id,p]));const normalize=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();const labels=pages.map(p=>[p.id,p.querySelector('h2').textContent]);function route(){const key=location.hash.slice(1)||'index';const selected=index.get(key);for(const p of pages)p.hidden=!!selected&&p!==selected;if(selected)window.scrollTo(0,0)}window.addEventListener('hashchange',route);const input=document.querySelector('#atlas-search');const results=document.querySelector('#atlas-results');if(input)input.addEventListener('input',()=>{results.replaceChildren();const q=normalize(input.value.trim());if(!q)return;for(const [key,label] of labels.filter(x=>normalize(x[1]).includes(q)).slice(0,60)){const li=document.createElement('li');const a=document.createElement('a');a.href='#'+key;a.textContent=label;li.append(a);results.append(li)}});route()})();</script>" if single else ""
    return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>{STYLE}</style></head><body><main><header><img alt="ATLAS" src="{asset(".atlas/visual/hero.svg")}"><h1>{esc(title)}</h1><p>Architecture · Security Engineering · Knowledge as Code</p></header><nav>{nav}</nav>{search}<aside class="notice"><strong>Borrador SAE · revisión previa a distribución.</strong> No constituye normativa autónoma ni aprobación de publicación.</aside><div id="excluded" class="notice">Esta revisión incluye modelos de ingeniería seleccionados y F02. Los metadatos administrativos no seleccionados se conservan en Git. Revisar sensibilidad antes de distribuir.</div>{"".join(section(pages,k,single) for k in keys)}<footer>ATLAS · revisión Git {esc(rev)} · Material de referencia sujeto a revisión técnica y de sensibilidad.</footer></main>{script}</body></html>'
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",default="dist/atlas-sharepoint")
    parser.add_argument("--draft-review",action="store_true",required=True,help="Explicitly acknowledge that this is a review package, not publication")
    args=parser.parse_args()
    out=(ROOT/args.output).resolve()
    if not out.is_relative_to((ROOT/"dist").resolve()) or out==(ROOT/"dist").resolve():
        raise ValueError("Output must be a dedicated subfolder of dist/")
    if out.exists():raise ValueError("Output already exists; use a new directory to avoid stale or overwritten files")
    pages=inventory()
    rev=subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()[:12]
    if subprocess.check_output(["git","-C",str(ROOT),"status","--porcelain","--untracked-files=no"],text=True).strip():rev+=" (cambios locales)"
    out.mkdir(parents=True)
    allpage=shell(pages,list(pages),True,rev)
    if len(allpage.encode())<=40_000_000:
        (out/"ATLAS.html").write_text(allpage,encoding="utf-8")
    else:
        print("Single HTML exceeds 40 MB; producing complete multipage package.",file=__import__("sys").stderr)
    folder=out/"paginas";folder.mkdir()
    for key in pages:
        data=shell(pages,[key],False,rev)
        if len(data.encode())>40_000_000:raise ValueError("Page too large: "+key)
        (folder/(key+".html")).write_text(data,encoding="utf-8")
    with zipfile.ZipFile(out/"ATLAS-paginas.zip","w",zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.glob("*.html")):z.write(p,p.name)
    print(json.dumps({"status":"draft_review","pages":len(pages),"output":str(out),"published":False},ensure_ascii=False))
if __name__=="__main__":main()
