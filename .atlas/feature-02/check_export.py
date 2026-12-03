#!/usr/bin/env python3
"""Check local HTML navigation and duplicate IDs, not rendering fidelity."""
import argparse
import json
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

class Page(HTMLParser):
    def __init__(self,text):
        super().__init__()
        self.ids=Counter()
        self.links=[]
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        for name,val in attrs:
            if name=="id" and val:self.ids[val]+=1
            if tag=="a" and name=="href" and val:self.links.append(val)

def audit(folder):
    pages={p.resolve():Page(p.read_text(encoding="utf-8")) for p in folder.rglob("*.html")}
    errors=[];excluded=0
    for p,page in pages.items():
        errors.extend(str(p.name)+": duplicate "+i for i,n in page.ids.items() if n>1)
        for href in page.links:
            u=urlsplit(href)
            if u.scheme or u.netloc:continue
            if u.fragment=="excluded":excluded+=1
            target=(p.parent/unquote(u.path)).resolve() if u.path else p
            if target not in pages:
                errors.append(p.name+": missing "+href)
            elif u.fragment and unquote(u.fragment) not in pages[target].ids:
                errors.append(p.name+": missing anchor "+href)
    if not pages:errors.append("No HTML pages")
    return {"html_files":len(pages),"unresolved_links_or_duplicate_ids":errors,"excluded_link_occurrences":excluded,"browser_render_verified":False}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    a=p.parse_args()
    result=audit(a.folder)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    sys.exit(bool(result["unresolved_links_or_duplicate_ids"]))
