"""Derived knowledge artifacts; no external AI, no publication, no hidden writes."""
import json
import re
from pathlib import Path
from urllib.parse import quote
import os

def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

def link(path, target):
    return quote(os.path.relpath(target, path.parent.as_posix()), safe="/.")

def graph(entities):
    nodes = [{"id":k,"type":e["type"],"name":e["name"],"path":e["path"]} for k,e in sorted(entities.items())]
    edges, errors = [], []
    for key,e in sorted(entities.items()):
        parent=e.get("parent")
        if parent:
            if parent not in entities:
                errors.append(f"{key}: missing parent {parent}")
            else:
                relation = "realizes" if e["type"]=="pattern" else "contains"
                edges.append({"source":parent,"relation":relation,"target":key})
        seen={key}
        while parent in entities:
            if parent in seen:
                errors.append(f"{key}: parent cycle")
                break
            seen.add(parent)
            parent=entities[parent].get("parent")
    return {"nodes":nodes,"edges":edges},errors

def coverage(root, entities):
    missing=[]
    for key,e in sorted(entities.items()):
        folder=(root/e["path"]).parent
        if e["type"]=="domain":
            text=(folder/"README.md").read_text(encoding="utf-8")
            for line in text.splitlines():
                if line.startswith("- ") and line.endswith(" — desarrollo pendiente"):
                    missing.append({"id":key,"gap":line[2:].removesuffix(" — desarrollo pendiente"),"kind":"capability"})
        elif e["type"]=="pattern":
            for file in ["Baseline.md","Implementacion.md","Operacion.md","Validacion.md",".engineering/flows.yaml"]:
                if not (folder/file).is_file():
                    missing.append({"id":key,"gap":file,"kind":"artifact"})
    return missing

def report(entities, gaps, audit):
    lines=["# Dashboard de conocimiento", "", "Inventario derivado, no certificación ni evaluación normativa.", "", "| Tipo | Entidades registradas |","|---|---:|"]
    for kind in ["domain","capability","pattern","scenario"]:
        lines.append(f"| {kind} | {sum(e['type']==kind for e in entities.values())} |")
    lines.extend(["",f"Vacíos explícitos detectados: {len(gaps)}. Enlaces locales no resueltos: {len(audit['unresolved_links'])}.", "", "No representa cobertura total: solo se cuentan entidades registradas y pendientes explícitos.", "", "## Vacíos", "", "| Entidad | Tipo | Pendiente |","|---|---|---|"])
    for gap in gaps:
        lines.append("| {id} | {kind} | {gap} |".format(**gap))
    return "\n".join(lines)+"\n"

def read_flows(path):
    # Strict subset of the existing flat YAML flow format; reject unsupported data.
    flows=[]; current=None; in_flows=False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"): continue
        if line=="flows:":
            in_flows=True; continue
        if not in_flows: continue
        match=re.fullmatch(r"  - id: ([A-Za-z0-9-]+)",line)
        if match:
            current={"id":match[1]}; flows.append(current); continue
        match=re.fullmatch(r"    ([a-z_]+): (.+)",line)
        if not match or current is None:
            raise ValueError(f"Unsupported flow YAML: {path}: {line}")
        key,value=match.groups()
        if key in current: raise ValueError("Duplicate flow field: "+key)
        current[key]=json.loads(value) if value.startswith('"') else value
    ids=set()
    for f in flows:
        if not {"id","source","target","payload"} <= f.keys():
            raise ValueError("Incomplete flow: "+str(f))
        if f["id"] in ids: raise ValueError("Duplicate flow: "+f["id"])
        ids.add(f["id"])
        if not all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*",f[k]) for k in ("source","target")):
            raise ValueError("Invalid component ID")
    if not flows: raise ValueError("Empty flow model")
    return flows

def diagram(flows):
    # Plain text payloads only; sanitize Mermaid delimiters.
    def clean(s):
        return re.sub(r'[^a-zA-Z0-9 _.,:/+-]'," ",s)
    components=sorted({f[k] for f in flows for k in ("source","target")})
    lines=["# Secuencia derivada de flujos", "", "Representación generada; no reemplaza la arquitectura revisada ni documenta controles ausentes del modelo.", "", "~~~mermaid","sequenceDiagram"]
    lines.extend(f"    participant {c}" for c in components)
    lines.extend(f"    {f['source']}->>{f['target']}: {clean(f['id'])} {clean(f['payload'])}" for f in flows)
    return "\n".join(lines+["~~~",""])

def execute(root,entities,args,m):
    errors=[]; outputs={}
    command=args.command
    if command=="refresh":
        audit=m.process_links(root,m.renamed(root,args.base),args.apply)
    else:
        audit=m.process_links(root,{})
    g, graph_errors=graph(entities)
    gaps=coverage(root,entities)
    if command in ("graph","refresh"):
        outputs[Path(".atlas/feature-02/derived/graph.json")]=dump(g)
        errors.extend(graph_errors)
    if command in ("dashboard","refresh"):
        outputs[Path(".atlas/feature-02/derived/Dashboard.md")]=report(entities,gaps,audit)
    if command in ("diagrams","refresh"):
        for e in entities.values():
            path=(root/e["path"]).parent/".engineering/flows.yaml"
            if path.is_file():
                try:
                    outputs[(path.parent/"Secuencia-generada.md").relative_to(root)]=diagram(read_flows(path))
                except (ValueError,OSError) as exc:
                    errors.append(str(exc))
    if command=="refresh":
        path=Path("Explorar/Por-ID.md")
        outputs[path]=m.index_text(entities,path)
    if command=="plan":
        observations=m.monitor(root)
        registry=json.loads((root/".atlas/feature-02/sources.json").read_text(encoding="utf-8"))
        by_id={s["id"]:s for s in registry}
        proposals=[]
        for obs in observations:
            if obs["status"]!="unchanged":
                proposals.append({"source":obs,"affected_entities":by_id[obs["id"]].get("related_entities",[]),"action":"Review upstream revision and license; verify impact before drafting changes","status":"review_required"})
        outputs[Path(".atlas/feature-02/derived/review-plan.json")]=dump({"source_proposals":proposals,"coverage_gaps":gaps,"authority":"advisory","automatic_ingestion":False})
    changed=[]
    for path,content in outputs.items():
        target=m.safe(root,path)
        if not target.exists() or target.read_text(encoding="utf-8")!=content:
            changed.append(path.as_posix())
            if args.apply and not errors:
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text(content,encoding="utf-8")
    result={"command":command,"entities":len(entities),"changed_artifacts":changed,"apply_requested":args.apply,"errors":errors,"coverage_gaps":gaps}
    if command=="refresh":
        result.update(audit)
    return result
