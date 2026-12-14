"""Empaqueta el grafo de ATLAS y comprueba las fuentes locales."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
RELATIONS = {
    "orienta_proceso": ({"lineamiento"}, "proceso"),
    "define_control": ({"lineamiento"}, "control"),
    "tiene_procedimiento": ({"proceso"}, "procedimiento"),
    "aplica_control": ({"procedimiento"}, "control"),
    "complementa": ({"pattern"}, "pattern"),
    "contains": ({"domain"}, "capability"),
    "realizes": ({"capability"}, "pattern"),
    "documenta_flujo": ({"pattern"}, "flujo"),
    "modela_amenaza": ({"flujo"}, "amenaza"),
    "define_parametro": ({"pattern", "control"}, "parametro"),
    "referencia_parametro": ({"amenaza"}, "parametro"),
    "referencia_caso": ({"amenaza", "parametro", "criterio"}, "prueba"),
    "propone_prueba": ({"pattern", "requisito", "control"}, "prueba"),
    "requiere_evidencia": ({"prueba", "criterio"}, "evidencia_esperada"),
    "declara": ({"politica"}, "requisito"),
    "se_amplia_con": ({"requisito"}, "requisito"),
    "se_concreta_en": ({"requisito"}, "lineamiento"),
    "define_criterio": ({"lineamiento"}, "criterio"),
}


def validate(graph):
    if not re.fullmatch(r"[a-f0-9]{40}", graph["revision"]):
        raise ValueError("Revisión Git inválida")
    nodes = {n["id"]: n for n in graph["nodes"]}
    if not nodes or len(nodes) != len(graph["nodes"]):
        raise ValueError("Grafo vacío o ID duplicado")
    sources = {}
    for key, node in nodes.items():
        path = node["path"]
        if path not in sources:
            source = (ROOT / path).resolve()
            if not source.is_relative_to(ROOT) or not re.match(r"^\d{2}\. ", path):
                raise ValueError(f"Ruta de fuente inválida en {key}")
            raw = source.read_bytes()
            parsed = json.loads(raw) if path.endswith(".json") else raw.decode().splitlines()
            sources[path] = hashlib.sha256(raw).hexdigest(), parsed
        digest, parsed = sources[path]
        if digest != node["source_sha256"]:
            raise ValueError(f"Fuente desactualizada en {key}")
        loc = node["locator"]
        if path.endswith(".json"):
            if not loc.startswith("/"):
                raise ValueError(f"Puntero inválido en {key}")
            try:
                for part in loc[1:].split("/"):
                    parsed = parsed[int(part)] if isinstance(parsed, list) and part.isdecimal() else parsed[part]
            except (KeyError, IndexError, TypeError) as exc:
                raise ValueError(f"Puntero inválido en {key}") from exc
        else:
            match = re.fullmatch(r"L(\d+)(?:-L(\d+))?", loc)
            if not match or not 1 <= int(match[1]) <= int(match[2] or match[1]) <= len(parsed):
                raise ValueError(f"Líneas inválidas en {key}")
        expected = {"prueba": "no_ejecutada", "evidencia_esperada": "pendiente"}
        if node["type"] in expected and node["state"] != expected[node["type"]]:
            raise ValueError(f"Resultado sin respaldo en el modelo de propuestas para {key}")

    seen = set()
    incoming = Counter()
    hierarchy = Counter()
    outgoing = defaultdict(set)
    for a, relation, b in graph["edges"]:
        edge = a, relation, b
        if edge in seen or a == b or a not in nodes or b not in nodes:
            raise ValueError(f"Relación duplicada, circular o sin extremo válido: {edge}")
        seen.add(edge)
        origin, target = RELATIONS.get(relation, (set(), None))
        if nodes[a]["type"] not in origin or nodes[b]["type"] != target:
            raise ValueError(f"Tipos incompatibles: {edge}")
        incoming[b] += 1
        if relation in ("contains", "realizes"):
            hierarchy[b] += 1
        outgoing[a].add(relation)
    for key, node in nodes.items():
        if node["type"] not in ("domain", "politica") and not incoming[key]:
            raise ValueError(f"Nodo huérfano: {key}")
        if node["type"] in ("capability", "pattern") and hierarchy[key] != 1:
            raise ValueError(f"Jerarquía ambigua: {key}")
        if node["type"] in ("criterio", "prueba") and "requiere_evidencia" not in outgoing[key]:
            raise ValueError(f"Falta evidencia esperada para {key}")


def render(graph):
    validate(graph)
    template = Path(__file__).with_name("viewer.html").read_text(encoding="utf8")
    raw = json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return template.replace("/*GRAPH*/", raw)


if __name__ == "__main__":
    sys.stdout.buffer.write(render(json.load(sys.stdin)).encode("utf8"))
