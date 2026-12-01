#!/usr/bin/env python3
"""Derive knowledge and review proposals without altering source knowledge."""
import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote
import maintain as m
import knowledge as k
ROOT=Path(__file__).resolve().parents[2]
DERIVED=Path(".atlas/feature-02/derived")

def dump(x):
    return json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+"\n"

def read(p):
    return json.loads(p.read_text(encoding="utf-8"))

def validate_contract(c):
    if not isinstance(c,dict):return ["contract must be object"]
    errors=[]
    for key,fields in (("flows",("id","from","to","interface","validation")),("tests",("id","stimulus","expected","status"))):
        rows=c.get(key)
        if not isinstance(rows,list) or not rows:
            errors.append("missing "+key);continue
        ids=set()
        for x in rows:
            if not isinstance(x,dict):
                errors.append(key+": invalid record");continue
            i=x.get("id")
            if not isinstance(i,str) or not i or i in ids:
                errors.append(key+": invalid or duplicate ID")
            else:ids.add(i)
            for f in fields:
                if not isinstance(x.get(f),str) or not x[f].strip():
                    errors.append(str(i)+": missing "+f)
            if key=="flows" and (not isinstance(x.get("example"),dict) or not x["example"]):
                errors.append(str(i)+": missing example")
            if key=="tests" and x.get("status")!="not_run" and not x.get("evidence_ref"):
                errors.append(str(i)+": execution claim without evidence_ref")
    if not isinstance(c.get("configuration"),dict) or not c["configuration"].get("parameters"):
        errors.append("missing configuration")
    if not isinstance(c.get("source"),dict) or not c["source"].get("url"):
        errors.append("missing source")
    if c.get("authority")!="advisory":
        errors.append("authority requires separate review")
    return errors

def build(root):
    entities=m.discover(root)
    graph,errors=k.graph(entities)
    nodes,edges=graph["nodes"],graph["edges"]
    records=[];gaps=[];sources=defaultdict(set);controls=defaultdict(set);children=defaultdict(list)
    for eid,e in sorted(entities.items()):
        parent=e.get("parent")
        if parent:
            children[parent].append(eid)
            expected={"pattern":"capability","capability":"domain"}.get(e["type"])
            if expected and parent in entities and entities[parent]["type"]!=expected:
                errors.append(eid+": wrong parent type")
        folder=(root/e["path"]).parent
        if e["type"]=="capability":
            for name in ("Ingeniería.md",".engineering/atlas-flows.json"):
                if not (folder/name).is_file():gaps.append({"id":eid,"missing":name})
            path=folder/".engineering/atlas-flows.json"
            if path.is_file():
                try:
                    for control in read(path).get("mapping",{}).get("nist_800_53_rev5_candidates",[]):
                        if re.fullmatch(r"[A-Z]{2}-\d+",control):controls[control].add(eid)
                        else:errors.append(eid+": invalid control ID")
                except (ValueError,OSError,TypeError) as ex:errors.append(eid+": "+str(ex))
        if e["type"]!="pattern":continue
        path=folder/"contrato.json"
        row={"id":eid,"name":e["name"],"path":e["path"],"model":"unknown","flows":None,"tests":None,"evidence_refs":0,"state":"reference_not_validated"}
        text=(folder/"README.md").read_text(encoding="utf-8")
        row["diagram_blocks"]=len(re.findall(r"(?m)^\s*(?:\x60\x60\x60|~~~)mermaid\s*$",text))
        if not row["diagram_blocks"]:gaps.append({"id":eid,"missing":"Mermaid diagram"})
        if path.is_file():
            row["model"]="contract_json"
            try:
                obj=read(path)
                errors.extend(eid+": "+x for x in validate_contract(obj))
                row["sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
                row["flows"]=len(obj.get("flows",[]))
                row["tests"]=len(obj.get("tests",[]))
                row["evidence_refs"]=sum(bool(x.get("evidence_ref")) for x in obj.get("tests",[]) if isinstance(x,dict))
                url=obj.get("source",{}).get("url")
                if url:sources[url].add(eid)
                for key,typ,relation in (("flows","flow","documents_flow"),("tests","test","proposes_test")):
                    for x in obj.get(key,[]):
                        if not isinstance(x,dict) or not x.get("id"):continue
                        nid=eid+"::"+x["id"]
                        nodes.append({"id":nid,"type":typ,"name":x["id"],"path":path.relative_to(root).as_posix()})
                        edges.append({"source":eid,"relation":relation,"target":nid})
            except (OSError,ValueError,TypeError,AttributeError) as ex:errors.append(eid+": "+str(ex))
            for name in ("Baseline.md","Validacion.md"):
                if not (folder/name).is_file():gaps.append({"id":eid,"missing":name})
        elif all((folder/x).is_file() for x in ("openapi.yaml","config.yaml","Validacion.md")):
            row["model"]="openapi_specialized"
        elif (folder/".engineering/flows.yaml").is_file():
            row["model"]="legacy_yaml_specialized"
            try:row["flows"]=len(k.read_flows(folder/".engineering/flows.yaml"))
            except (ValueError,OSError) as ex:errors.append(eid+": "+str(ex))
        else:gaps.append({"id":eid,"missing":"flow model"})
        gaps.append({"id":eid,"missing":"revisión de profundidad, configuración ejecutable y evidencia empírica"})
        records.append(row)
    for eid,e in entities.items():
        if e["type"]=="capability" and not any(entities[x]["type"]=="pattern" for x in children[eid]):
            gaps.append({"id":eid,"missing":"registered pattern"})
    for control,ids in sorted(controls.items()):
        cid="NIST-800-53R5::"+control
        nodes.append({"id":cid,"name":control,"type":"control_reference"})
        edges.extend({"source":eid,"relation":"candidate_control_mapping","target":cid,"authority":"advisory"} for eid in sorted(ids))
    for url,ids in sorted(sources.items()):
        sid="SOURCE::"+hashlib.sha256(url.encode()).hexdigest()[:16]
        nodes.append({"id":sid,"name":url,"type":"source_reference"})
        edges.extend({"source":sid,"relation":"referenced_by","target":eid,"authority":"advisory"} for eid in sorted(ids))
    counts=Counter(e["type"] for e in entities.values())
    report={"counts":dict(counts),"patterns":records,"gaps":gaps,"errors":errors,
        "coverage":{"capabilities_with_patterns":sum(any(entities[x]["type"]=="pattern" for x in children[eid]) for eid,e in entities.items() if e["type"]=="capability"),
        "structured_contracts":sum(x["model"]=="contract_json" for x in records),
        "declared_test_evidence_refs":sum(x["evidence_refs"] for x in records),
        "empirical_validation":"not_established"},"authority":"advisory"}
    return entities,graph,report,{url:sorted(ids) for url,ids in sources.items()}

def dashboard(report):
    lines=["# Estado del conocimiento ATLAS","","Inventario documental. No certifica calidad, adopción, cumplimiento ni eficacia.","","| Indicador | Cantidad |","|---|---:|"]
    lines.extend(f"| {key} | {val} |" for key,val in report["counts"].items())
    lines.extend(f"| {key} | {val} |" for key,val in report["coverage"].items())
    lines.extend(["","## Patrones","","| Patrón | Modelo | Flujos | Pruebas |","|---|---|---:|---:|"])
    for p in report["patterns"]:
        href=quote(os.path.relpath(p["path"],DERIVED.as_posix()),safe="/.")
        lines.append(f"| [{p['name']}]({href}) | {p['model']} | {p['flows'] if p['flows'] is not None else 'No medido'} | {p['tests'] if p['tests'] is not None else 'No medido'} |")
    lines.extend(["","## Vacíos",""])
    lines.extend("- "+g["id"]+": "+g["missing"] for g in report["gaps"])
    return "\n".join(lines)+"\n"

def impact(root,entities,base):
    changed=[x for x in m.git(root,"diff","--name-only","-z",base,"--").split("\0") if x]
    folders=sorted(((str(Path(e["path"]).parent),eid) for eid,e in entities.items()),key=lambda x:-len(x[0]))
    touched=set()
    for p in changed:
        for folder,eid in folders:
            if p.startswith(folder+"/"):touched.add(eid);break
    descendants=set(touched)
    while True:
        new={eid for eid,e in entities.items() if e.get("parent") in descendants}
        if new<=descendants:break
        descendants|=new
    affected=set(descendants)
    for eid in descendants:
        parent=entities[eid].get("parent")
        seen={eid}
        while parent in entities and parent not in seen:
            affected.add(parent);seen.add(parent);parent=entities[parent].get("parent")
    return {"base":base,"tracked_changed_paths":changed,"affected_entities":sorted(affected),"scope":"hierarchy only; untracked files and semantic dependencies require manual review"}

def plan(root,index):
    registry={s["id"]:s for s in read(root/".atlas/feature-02/sources.json")}
    observations=m.monitor(root)
    proposals=[]
    for obs in observations:
        if obs["status"]=="unchanged":continue
        prefixes=registry[obs["id"]].get("reference_prefixes",[])
        candidates=sorted({eid for url,ids in index.items() if any(url.startswith(p) for p in prefixes) for eid in ids})
        proposals.append({"observation":obs,"candidate_affected_patterns":candidates,"status":"review_required","action":"review upstream version, license, clauses, architecture and tests; no automatic ingestion"})
    return {"observations":observations,"proposals":proposals,"automatic_ingestion":False}

def write_outputs(root,outputs,apply):
    changes=[]
    for path,content in outputs.items():
        target=m.safe(root,path)
        if not target.exists() or target.read_text(encoding="utf-8")!=content:
            changes.append(str(path))
            if apply:
                target.parent.mkdir(parents=True,exist_ok=True)
                tmp=target.with_name(target.name+".tmp")
                if tmp.exists() or tmp.is_symlink():raise ValueError("temporary path exists")
                tmp.write_text(content,encoding="utf-8");tmp.replace(target)
    return changes

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["audit","refresh","impact","plan"])
    parser.add_argument("--base",default="HEAD")
    parser.add_argument("--apply",action="store_true")
    a=parser.parse_args()
    entities,graph,report,index=build(ROOT)
    links=m.process_links(ROOT,{})
    out={"command":a.command,"counts":report["counts"],"coverage":report["coverage"],"structural_errors":report["errors"],"unresolved_links":links["unresolved_links"],"gap_count":len(report["gaps"])}
    outputs={}
    if a.command=="refresh":
        outputs={DERIVED/"graph.json":dump(graph),DERIVED/"coverage.json":dump(report),DERIVED/"Dashboard.md":dashboard(report),DERIVED/"source-index.json":dump(index),Path("Explorar/Por-ID.md"):m.index_text(entities,Path("Explorar/Por-ID.md"))}
    if a.command=="impact":
        out["impact"]=impact(ROOT,entities,a.base);outputs[DERIVED/"impact.json"]=dump(out["impact"])
    if a.command=="plan":
        out["plan"]=plan(ROOT,index);outputs[DERIVED/"review-plan.json"]=dump(out["plan"])
    blocked=bool(report["errors"] or links["unresolved_links"])
    out["changed_artifacts"]=write_outputs(ROOT,outputs,a.apply and not blocked)
    out["applied"]=a.apply and not blocked
    print(dump(out))
    return int(blocked)
if __name__=="__main__":sys.exit(main())
