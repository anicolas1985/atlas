"""Convierte un grafo de ATLAS al formato de visualización de GraphRAG."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import pyarrow as pa
import pyarrow.parquet as pq

from viewer import validate

ENTITY = pa.schema([
    ("id", pa.string()), ("human_readable_id", pa.int32()), ("title", pa.string()),
    ("type", pa.string()), ("description", pa.string()), ("text_unit_ids", pa.list_(pa.string())),
])
RELATIONSHIP = pa.schema([
    ("id", pa.string()), ("human_readable_id", pa.int32()), ("source", pa.string()),
    ("target", pa.string()), ("description", pa.string()), ("weight", pa.float64()),
    ("combined_degree", pa.int32()), ("text_unit_ids", pa.list_(pa.string())),
])


def export(graph, destination):
    validate(graph)
    # El visor resuelve los extremos por title. Usar el ID preserva la identidad.
    entities = [
        dict(id=node["id"], human_readable_id=number, title=node["id"], type=node["type"],
             description=f'{node["text"]}\n\nEstado: {node["state"]}\nFuente: {node["path"]} · {node["locator"]}',
             text_unit_ids=[])
        for number, node in enumerate(graph["nodes"])
    ]
    degrees = Counter(endpoint for source, _, target in graph["edges"] for endpoint in (source, target))
    context = {tuple(entry["edge"]): entry["reason"] for entry in graph.get("cross_links", [])}
    relationships = [
        dict(id=f"atlas-rel-{number}", human_readable_id=number, source=source, target=target,
             description=relation + (f" · {context[(source, relation, target)]}"
                         if (source, relation, target) in context else ""), weight=1.0, combined_degree=degrees[source]+degrees[target],
             text_unit_ids=[])
        for number, (source, relation, target) in enumerate(graph["edges"])
    ]
    destination.mkdir(parents=True, exist_ok=True)
    for filename, rows, schema in [
        ("entities.parquet", entities, ENTITY),
        ("relationships.parquet", relationships, RELATIONSHIP),
    ]:
        path = destination / filename
        pq.write_table(pa.Table.from_pylist(rows, schema), path, compression="snappy")
        if pq.read_table(path).to_pylist() != rows:
            raise ValueError(f"La lectura no conserva los datos de {filename}")
    info = dict(source_revision=graph["revision"], entities=len(entities), relationships=len(relationships))
    (destination / "revision.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf8")
    manifest = "".join(
        f"{sha256((destination / name).read_bytes()).hexdigest()}  {name}\n"
        for name in ("entities.parquet", "relationships.parquet", "revision.json")
    )
    (destination / "SHA256SUMS").write_text(manifest, encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    export(json.load(sys.stdin), parser.parse_args().destination)
