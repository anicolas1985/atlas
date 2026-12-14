"""Búsqueda local sobre fuentes versionadas de ATLAS."""
import argparse
from collections import Counter, defaultdict, deque
from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
import sys
import unicodedata

FEATURE = Path(__file__).resolve().parents[1]
ROOT = FEATURE.parents[1]
sys.path.insert(0, str(FEATURE))
import knowledge
import maintain

REST = "PAT-07-API-REST-OAUTH-JWT"
API = "07. Product Security y DevSecOps/Seguridad de APIs/"
POLICY = "01. Gobierno y Riesgo/Políticas/POL-APP-001.md"
MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


@dataclass(frozen=True)
class Fragment:
    id: str
    type: str
    text: str
    path: str
    locator: str
    state: str
    source_sha256: str


class Corpus:
    def __init__(self, root):
        self.root = root
        self.nodes = {}
        self.edges = set()
        self.cross_links = {}
        self.contents = {}

    def source(self, path):
        if path not in self.contents:
            raw = maintain.safe(self.root, path).read_bytes()
            self.contents[path] = raw.decode("utf-8"), hashlib.sha256(raw).hexdigest()
        return self.contents[path]

    def read(self, path):
        return json.loads(self.source(path)[0])

    def add(self, key, kind, text, path, locator, state="propuesto"):
        if key in self.nodes:
            raise ValueError(f"ID duplicado: {key}")
        self.nodes[key] = Fragment(key, kind, text, path, locator, state, self.source(path)[1])

    def link(self, source, relation, target):
        self.edges.add((source, relation, target))

    def check(self):
        missing = sorted({key for a, _, b in self.edges for key in (a, b) if key not in self.nodes})
        if missing:
            raise ValueError("Referencias sin destino: " + ", ".join(missing))

    def neighbors(self, seeds, hops, limit):
        adjacency = defaultdict(list)
        for relation in sorted(self.edges):
            source, _, target = relation
            adjacency[source].append((target, relation))
            adjacency[target].append((source, relation))
        visited = set(seeds)
        frontier = deque((key, 0) for key in seeds)
        hits = []
        while frontier and len(hits) < limit:
            key, distance = frontier.popleft()
            if distance >= hops:
                continue
            for neighbor, relation in adjacency[key]:
                if neighbor in visited:
                    continue
                visited.add(neighbor)
                frontier.append((neighbor, distance + 1))
                hit = {"relation": relation, "fragment": asdict(self.nodes[neighbor])}
                if relation in self.cross_links:
                    hit["traceability"] = self.cross_links[relation]
                hits.append(hit)
                if len(hits) >= limit:
                    break
        return hits


def label_text(*parts):
    return " · ".join(str(p) for p in parts if p not in ("", None))


def add_pattern(c, key, directory):
    case_path, param_path, flow_path = (directory + name for name in
                                       ("casos.json", "parametros.json", "arquitectura.json"))
    params = {}
    pattern = c.nodes[key].text
    for i, case in enumerate(c.read(case_path)["casos"]):
        case_id = f"{key}::{case['id']}"
        pointer = f"/casos/{i}"
        c.add(case_id, "prueba", label_text(case["titulo"], case["criterio"], pattern),
              case_path, pointer, "no_ejecutada")
        c.link(key, "propone_prueba", case_id)
        evidence_id = f"{case_id}::EVIDENCIA"
        if case.get("evidencia"):
            c.add(evidence_id, "evidencia_esperada", case["evidencia"], case_path,
                  f"{pointer}/evidencia", "pendiente")
            c.link(case_id, "requiere_evidencia", evidence_id)
    for i, param in enumerate(c.read(param_path)["parametros"]):
        name = param["nombre"]
        param_id = f"{key}::PARAM::{name}"
        params[name] = param_id
        c.add(param_id, "parametro", label_text(name, param.get("componente"),
              param.get("recomendado"), param.get("valor")), param_path, f"/parametros/{i}")
        c.link(key, "define_parametro", param_id)
        if param.get("prueba"):
            c.link(param_id, "referencia_caso", f"{key}::{param['prueba']}")
    flows = c.read(flow_path)["flujos"]
    counts = Counter(flow["id"] for flow in flows)
    for i, flow in enumerate(flows):
        flow_id = f"{key}::{flow['id']}"
        if counts[flow["id"]] > 1:
            flow_id += f"::{flow['de']}-{flow['a']}"
        c.add(flow_id, "flujo", label_text(flow["etiqueta"], flow.get("validacion")),
              flow_path, f"/flujos/{i}")
        c.link(key, "documenta_flujo", flow_id)
        for j, stride in enumerate(flow.get("stride", [])):
            tid = f"{flow_id}::STRIDE-{j+1}"
            c.add(tid, "amenaza", label_text(stride["amenaza"], stride["mitigacion"]),
                  flow_path, f"/flujos/{i}/stride/{j}")
            c.link(flow_id, "modela_amenaza", tid)
            for name in stride.get("parametros", []):
                c.link(tid, "referencia_parametro", params[name])
            if stride.get("caso"):
                c.link(tid, "referencia_caso", f"{key}::{stride['caso']}")


def add_governance(c):
    categories = [(POLICY, "requisito", r"(?:POL|BAN)-\d{2}"),
                  (API+"Lineamiento.md", "lineamiento", r"LIN-\d{2}"),
                  (API+"Estandar.md", "criterio", r"STD-API-\d{3}")]
    table_rows = {}
    for path, kind, marker in categories:
        lines = c.source(path)[0].splitlines()
        for i, line in enumerate(lines):
            if kind == "criterio":
                match = re.fullmatch(rf"### ({marker})", line)
                if not match:
                    continue
                end = next((j for j in range(i+1,len(lines)) if lines[j].startswith("### ")), len(lines))
                c.add(match[1], kind, " ".join(s for s in lines[i+1:end] if s), path, f"L{i+1}-L{end}")
                continue
            if not line.startswith("|"):
                continue
            cols = [s.strip() for s in line.strip("|").split("|")]
            match = re.match(rf"^({marker})(?:\b|$)", cols[0])
            if not match:
                continue
            key = match[1]
            c.add(key, kind, label_text(*cols[1:]), path, f"L{i+1}")
            table_rows[key] = cols
    c.add("POL-APP-001", "politica", "Política bancaria de seguridad de aplicaciones y APIs",
          POLICY, "L1", "borrador")
    for key, cols in table_rows.items():
        if key.startswith("LIN-"):
            c.link(cols[3], "se_concreta_en", key)
            c.link(key, "define_criterio", re.search(r"STD-API-\d{3}", cols[4])[0])
        else:
            c.link("POL-APP-001", "declara", key)
            if key.startswith("BAN-"):
                for number in re.findall(r"\d{2}", cols[0].split("·")[-1]):
                    c.link(f"POL-{number}", "se_amplia_con", key)
    trace = API+"Trazabilidad.md"
    for i, line in enumerate(c.source(trace)[0].splitlines()):
        if not re.match(r"^\| POL-\d{2}", line):
            continue
        cols = [s.strip() for s in line.strip("|").split("|")]
        key = re.search(r"STD-API-\d{3}", cols[2])[0]
        gap = key+"::EVIDENCIA"
        c.add(gap, "evidencia_esperada", cols[4], trace, f"L{i+1}", "pendiente")
        c.link(key, "requiere_evidencia", gap)
        for case in re.findall(r"\bV\d+\b", cols[3]):
            c.link(key, "referencia_caso", f"{REST}::{case}")
    bank = API+"Validacion-Bancaria.md"
    for i, line in enumerate(c.source(bank)[0].splitlines()):
        if not re.match(r"^\| BAN-\d{2}", line):
            continue
        req, case, criterion, evidence, _ = [s.strip() for s in line.strip("|").split("|")]
        c.add(case, "prueba", criterion, bank, f"L{i+1}", "no_ejecutada")
        c.add(case+"::EVIDENCIA", "evidencia_esperada", evidence, bank, f"L{i+1}", "pendiente")
        c.link(req, "propone_prueba", case)
        c.link(case, "requiere_evidencia", case+"::EVIDENCIA")


def add_banking_layers(c):
    path = API + "Capas-BAN-03.md"
    for number, line in enumerate(c.source(path)[0].splitlines(), start=1):
        if not line.startswith("| "):
            continue
        columns = [text.strip() for text in line.strip("|").split("|")]
        if not re.fullmatch(r"[A-Z][A-Z0-9-]+", columns[0]):
            continue
        if len(columns) == 5:
            key, kind, title, description, state = columns
            c.add(key, kind, label_text(title, description), path, f"L{number}", state)
        elif len(columns) == 3:
            c.link(*columns)
        else:
            raise ValueError(f"Fila inválida en {path}:{number}")


def add_cross_links(c):
    path = ".atlas/feature-02/retrieval/relaciones-transversales.json"
    for row in c.read(path):
        source, target = (c.nodes[row[key]] for key in ("source", "target"))
        relation = row["relation"]
        edge = source.id, relation, target.id
        if (relation != "complementa" or row["state"] != "propuesta_documentada"
                or not row["reason"].strip() or edge in c.edges
                or source.type != "pattern" or target.type != "pattern"
                or source.path[:2] == target.path[:2]):
            raise ValueError(f"Relación transversal inválida: {edge}")
        references = []
        if sorted(ref["id"] for ref in row["sources"]) != sorted([source.id, target.id]):
            raise ValueError(f"Faltan fuentes de ambos patrones: {edge}")
        for ref in row["sources"]:
            fragment = c.nodes[ref["id"]]
            excerpt = ref["quote"]
            lines = c.source(fragment.path)[0].splitlines()
            if not excerpt or lines.count(excerpt) != 1:
                raise ValueError(f"Extracto sin coincidencia única: {fragment.id}")
            references.append({"id": fragment.id, "path": fragment.path, "quote": excerpt,
                               "locator": f"L{lines.index(excerpt)+1}",
                               "source_sha256": fragment.source_sha256})
        c.link(*edge)
        c.cross_links[edge] = {"state": row["state"], "reason": row["reason"], "sources": references}


def graph_data(c):
    return {
        "nodes": [asdict(n) for n in c.nodes.values()],
        "edges": sorted(c.edges),
        "cross_links": [{"edge": edge, **meta} for edge, meta in sorted(c.cross_links.items())],
    }


def build(root=ROOT):
    c = Corpus(root)
    entities = maintain.discover(root)
    hierarchy, errors = knowledge.graph(entities)
    if errors:
        raise ValueError("; ".join(errors))
    for entity in hierarchy["nodes"]:
        c.add(entity["id"], entity["type"], entity["name"], entity["path"], "L1")
    for edge in hierarchy["edges"]:
        c.link(edge["source"], edge["relation"], edge["target"])
    for key, entity in entities.items():
        if entity["type"] == "pattern":
            add_pattern(c, key, entity["path"].removesuffix("README.md"))
    add_governance(c)
    add_banking_layers(c)
    add_cross_links(c)
    c.check()
    return c


def words(text):
    plain = unicodedata.normalize("NFKD", text.lower())
    return re.findall(r"[a-z0-9]+", "".join(c for c in plain if not unicodedata.combining(c)))


def lexical(query, nodes):
    q = set(words(query))
    docs = [Counter(words(n.id+" "+n.text)) for n in nodes]
    df = Counter(word for doc in docs for word in q.intersection(doc))
    scores = []
    for doc in docs:
        score = sum((1+math.log(doc[word])) * math.log1p(len(docs)/(1+df[word]))
                    for word in q.intersection(doc))
        scores.append(score / math.sqrt(max(10, sum(doc.values()))))
    return scores


def embeddings(nodes, cache_dir):
    # El motor puede descargar los pesos públicos. Los fragmentos se procesan localmente.
    import numpy as np
    from fastembed import TextEmbedding

    cache_dir.mkdir(parents=True, exist_ok=True)
    texts = [n.text for n in nodes]
    digest = hashlib.sha256(json.dumps([MODEL, texts], ensure_ascii=False).encode()).hexdigest()
    matrix_path = cache_dir / f"{digest}.npy"
    model = TextEmbedding(MODEL, cache_dir=str(cache_dir/"model"), threads=2)
    if matrix_path.is_file():
        matrix = np.load(matrix_path, allow_pickle=False)
    else:
        matrix = np.array(list(model.embed(texts, batch_size=32)))
        with tempfile.TemporaryDirectory(dir=cache_dir) as directory:
            temp = Path(directory)/"index.npy"
            np.save(temp, matrix, allow_pickle=False)
            temp.replace(matrix_path)
    return model, matrix


def semantic(query, model, matrix):
    import numpy as np
    vector = next(model.embed([query]))
    return (matrix @ vector / np.maximum(np.linalg.norm(matrix, axis=1)*np.linalg.norm(vector), 1e-12)).tolist()


def project_2d(nodes, matrix):
    import numpy as np
    centered = matrix - matrix.mean(axis=0)
    _, _, directions = np.linalg.svd(centered, full_matrices=False)
    basis = directions[:2]
    # Fija el signo de cada eje para conservar la orientación entre ejecuciones.
    sources = np.argmax(np.abs(basis), axis=1)
    basis *= np.sign(basis[np.arange(len(basis)), sources])[:, None]
    coords = centered @ basis.T
    return [{"id": n.id, "x": round(float(point[0]),6), "y": round(float(point[1]),6)}
            for n, point in zip(nodes, coords)]


def rank(query, nodes, dense=None, scope=""):
    scores = lexical(query,nodes)
    lexical_order = sorted((i for i in range(len(nodes)) if scores[i]>0),key=lambda i:-scores[i])
    ranks = defaultdict(float)
    semantic_order = [] if dense is None else sorted(range(len(nodes)), key=lambda i: -dense[i])
    # Prioriza coincidencias léxicas para conservar términos técnicos e IDs.
    for signal, weight in ((lexical_order, 1.5), (semantic_order, 1.0)):
        for position, index in enumerate(signal):
            ranks[index] += weight / (40 + position)
    identifiers = set(re.findall(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+(?:::[A-Z0-9-]+)*",query.upper()))
    for i,n in enumerate(nodes):
        if n.id.upper() in identifiers:
            ranks[i] += 1
    return [nodes[i] for i in sorted(ranks,key=lambda i:(-ranks[i], nodes[i].id))
            if not scope or nodes[i].id.startswith(scope)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?")
    parser.add_argument("--stats", action="store_true")
    parser.add_argument("--graph", action="store_true")
    parser.add_argument("--semantic", action="store_true")
    parser.add_argument("--map2d", action="store_true", help="Proyección PCA de los vectores completos")
    parser.add_argument("--cache", type=Path, default=Path.home()/".cache/atlas-retrieval")
    parser.add_argument("--scope", default="")
    parser.add_argument("--limit", type=int, default=4, choices=range(1,11))
    parser.add_argument("--hops", type=int, default=2, choices=range(0,4))
    args = parser.parse_args()
    if not (args.query or args.stats or args.graph or args.map2d):
        parser.error("Indicar una consulta, --stats, --graph o --map2d")
    try:
        c = build()
        revision = subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
        result = {"revision": revision}
        if args.stats:
            result.update(types=dict(Counter(n.type for n in c.nodes.values())), relations=len(c.edges))
        if args.graph:
            result.update(graph_data(c))
        nodes=list(c.nodes.values())
        if args.semantic or args.map2d:
            model, matrix=embeddings(nodes,args.cache)
            result["embedding_model"]=MODEL
        if args.map2d:
            result["projection"]="PCA"
            result["points"]=project_2d(nodes,matrix)
        if args.query:
            dense=semantic(args.query,model,matrix) if args.semantic else None
            hits=rank(args.query,nodes,dense,args.scope)[:args.limit]
            result.update(mode="hibrido_local" if args.semantic else "lexico", hits=[asdict(n) for n in hits],
                          related=c.neighbors([n.id for n in hits],args.hops,24))
    except (OSError, ValueError, KeyError, ImportError) as error:
        parser.exit(1, f"ATLAS: {error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
