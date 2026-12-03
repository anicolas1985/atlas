#!/usr/bin/env python3
"""ATLAS maintenance: local, read-only by default; explicit writes only."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parents[2]
META = "atlas-id.json"
LINK = re.compile(r'(!?\[[^\]\n]*\]\()([^\s)]+)(\))')
ID = re.compile(r'^[A-Z][A-Z0-9-]+$')

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode("utf-8")

def safe(root, path):
    p = (root / path).resolve()
    if not p.is_relative_to(root.resolve()):
        raise ValueError("Path outside ATLAS: " + str(path))
    return p

def discover(root):
    out = {}
    for p in sorted(root.rglob(META)):
        if p.is_symlink() or ".git" in p.relative_to(root).parts or "osa" in p.relative_to(root).parts:
            continue
        obj = json.loads(p.read_text(encoding="utf-8"))
        key = obj["id"]
        if not ID.fullmatch(key) or key in out:
            raise ValueError("Invalid or duplicate ID: " + key)
        target = p.parent / "README.md"
        if not target.is_file():
            raise ValueError("Missing README: " + str(p.parent))
        out[key] = {**obj, "path": target.relative_to(root).as_posix()}
    return out

def index_text(entities, index_path):
    lines = ["# Índice por identificador", "", "Generado desde atlas-id.json; no editar a mano.", "", "| ID | Tipo | Nombre |", "|---|---|---|"]
    for key, e in sorted(entities.items()):
        path = quote(os.path.relpath(e["path"], index_path.parent.as_posix()), safe="/.")
        name = e["name"].replace("|", "\\|")
        lines.append(f"| {key} | {e['type']} | [{name}]({path}) |")
    return "\n".join(lines) + "\n"

def renamed(root, base):
    # Includes committed and staged/working-tree changes to tracked paths.
    raw = git(root, "diff", "--name-status", "-z", "-M", base, "--")
    fields = iter(raw.rstrip("\0").split("\0")) if raw else iter([])
    result = {}
    for status in fields:
        old = next(fields)
        if status.startswith(("R", "C")):
            new = next(fields)
            if status.startswith("R"):
                result[old] = new
    return result

def read_markdown(root):
    for p in sorted(root.rglob("*.md")):
        rel = p.relative_to(root)
        if any(x in rel.parts for x in (".git", "osa")) or p.is_symlink():
            continue
        yield rel, p.read_text(encoding="utf-8")

def local_path(root, source, raw):
    u = urlsplit(raw)
    if u.scheme or u.netloc or not u.path or u.path.startswith("/"):
        return None, u
    path = safe(root, source.parent / unquote(u.path))
    return path.relative_to(root).as_posix(), u

def process_links(root, mapping, apply=False):
    inverse = {v:k for k,v in mapping.items()}
    issues, changes = [], []
    for source, content in read_markdown(root):
        old_source = Path(inverse.get(source.as_posix(), source.as_posix()))
        fenced = False
        lines = []
        for line in content.splitlines(keepends=True):
            if line.lstrip().startswith(("~~~", chr(96)*3)):
                fenced = not fenced
                lines.append(line)
                continue
            if fenced:
                lines.append(line)
                continue
            def fix(m):
                raw = m.group(2)
                try:
                    current, u = local_path(root, source, raw)
                    if current is None:
                        return m.group(0)
                    old, _ = local_path(root, old_source, raw)
                    target = mapping.get(old)
                    # Directory links can be relocated if their README moved.
                    if not target and old:
                        readme = mapping.get(old.rstrip("/") + "/README.md")
                        if readme:
                            target = str(Path(readme).parent)
                    if not target and old_source != source and old and (root / old).exists() and not (root / current).exists():
                        target = old
                    if target and (root / target).exists() and target != current:
                        if (root / current).exists():
                            issues.append({"file":str(source),"link":raw,"reason":"ambiguous destination"})
                            return m.group(0)
                        new = quote(os.path.relpath(root / target, root / source.parent), safe="/.")
                        if u.query: new += "?" + u.query
                        if u.fragment: new += "#" + u.fragment
                        changes.append({"file":str(source),"old":raw,"new":new})
                        return m.group(1) + new + m.group(3)
                    if not (root / current).exists():
                        issues.append({"file":str(source),"link":raw,"reason":"missing target"})
                except (ValueError, OSError) as e:
                    issues.append({"file":str(source),"link":raw,"reason":str(e)})
                return m.group(0)
            lines.append(LINK.sub(fix, line))
        new_content = "".join(lines)
        if apply and new_content != content:
            safe(root, source).write_text(new_content, encoding="utf-8")
    return {"proposed_link_changes":changes,"unresolved_links":issues}

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Unexpected redirect")

def monitor(root):
    registry = json.loads((root / ".atlas/feature-02/sources.json").read_text(encoding="utf-8"))
    results = []
    for item in registry:
        if not item.get("enabled"):
            continue
        url = item["url"]
        # Explicitly allow only GitHub's public REST API, with no credentials.
        u = urlsplit(url)
        if u.scheme != "https" or u.netloc != "api.github.com" or not re.fullmatch(r"/repos/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/commits", u.path) or u.query != "per_page=1":
            raise ValueError("Unauthorized source endpoint")
        try:
            with build_opener(NoRedirect()).open(Request(url, headers={"User-Agent":"ATLAS-source-monitor","Accept":"application/vnd.github+json"}), timeout=15) as res:
                if res.geturl() != url:
                    raise ValueError("Unexpected redirect")
                obj = json.loads(res.read(2_000_000))
            sha = obj[0]["sha"]
            results.append({"id":item["id"],"observed_sha":sha,"previous_sha":item.get("last_sha"),"status":"baseline_missing" if not item.get("last_sha") else ("unchanged" if sha==item["last_sha"] else "changed"),"review_required":True})
        except Exception as e:
            results.append({"id":item["id"],"status":"unavailable","error":type(e).__name__})
    return results

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command", choices=["audit","index","repair-links","monitor","refresh","dashboard","graph","diagrams","plan"])
    parser.add_argument("--base", default="HEAD")
    parser.add_argument("--apply", action="store_true")
    args=parser.parse_args()
    root=ROOT
    entities=discover(root)
    if args.command in ("dashboard","graph","diagrams","plan","refresh"):
        from knowledge import execute
        result=execute(root,entities,args,sys.modules[__name__])
    elif args.command=="monitor":
        result={"sources":monitor(root)}
    elif args.command=="index":
        path=Path("Explorar/Por-ID.md")
        output=index_text(entities,path)
        if args.apply:
            safe(root,path).write_text(output,encoding="utf-8")
        result={"entities":len(entities),"written":args.apply,"index":output}
    else:
        mapping=renamed(root,args.base) if args.command=="repair-links" else {}
        result=process_links(root,mapping,args.apply and args.command=="repair-links")
        result["registered_entities"]=len(entities)
        result["rename_map"]=mapping
        result["coverage_gaps"]=[{"id":key,"missing":[f for f in ["Baseline.md","Implementacion.md","Operacion.md","Validacion.md"] if not (root / e["path"]).parent.joinpath(f).is_file()]} for key,e in entities.items() if e["type"]=="pattern"]
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(bool(result.get("unresolved_links") or result.get("errors"))) if args.command in ("audit","refresh","graph","diagrams") else 0

if __name__=="__main__":
    sys.exit(main())
