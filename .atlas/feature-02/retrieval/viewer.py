"""Empaqueta el JSON de search.py --graph en un visor autónomo."""
import json
import sys
from pathlib import Path

def render(graph):
    ids = {node["id"] for node in graph["nodes"]}
    if len(ids) != len(graph["nodes"]) or any(
        a not in ids or b not in ids for a, _, b in graph["edges"]
    ):
        raise ValueError("ID duplicado o relación sin destino")
    template = Path(__file__).with_name("viewer.html").read_text(encoding="utf8")
    raw = json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return template.replace("/*GRAPH*/", raw)

if __name__ == "__main__":
    sys.stdout.buffer.write(render(json.load(sys.stdin)).encode("utf8"))
