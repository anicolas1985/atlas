"""Controles de integridad del explorador distribuido."""
from dataclasses import asdict
import json
import re
import unittest

import search
import viewer


class ViewerTest(unittest.TestCase):
    def setUp(self):
        corpus = search.build()
        self.graph = {
            "revision": "0" * 40,
            "nodes": [asdict(n) for n in corpus.nodes.values()],
            "edges": sorted(corpus.edges),
        }

    def test_snapshot_matches_sources_and_template(self):
        saved = (viewer.ROOT / "Explorar/ATLAS.html").read_text(encoding="utf8")
        raw = re.search(r'<script type="application/json" id="graph">(.*?)</script>', saved)
        self.assertIsNotNone(raw)
        self.graph["revision"] = json.loads(raw[1])["revision"]
        if viewer.render(self.graph) != saved:
            self.fail("Regenerar Explorar/ATLAS.html según retrieval/README.md")

    def test_invalid_relations(self):
        for bad in [self.graph["edges"][0], ("BAN-03", "propone_prueba", "ausente"),
                    ("BAN-03", "propone_prueba", "POL-01")]:
            with self.subTest(edge=bad), self.assertRaises(ValueError):
                viewer.validate(dict(self.graph, edges=self.graph["edges"]+[bad]))

    def test_source_integrity(self):
        case = next(n for n in self.graph["nodes"] if n["id"] == "VB-03")
        for key, bad in [("source_sha256", "0"*64), ("path", "../fuera.md"),
                         ("locator", "L9999999"), ("state", "aprobada")]:
            previous = case[key]
            case[key] = bad
            with self.subTest(field=key), self.assertRaises(ValueError):
                viewer.validate(self.graph)
            case[key] = previous

    def test_missing_evidence(self):
        self.graph["edges"].remove(("VB-03", "requiere_evidencia", "VB-03::EVIDENCIA"))
        with self.assertRaises(ValueError):
            viewer.validate(self.graph)

    def test_escaping(self):
        self.graph["nodes"][0]["text"] = "</script><script>alert(1)</script>"
        self.assertNotIn("</script><script>alert", viewer.render(self.graph))


if __name__ == "__main__":
    unittest.main()
