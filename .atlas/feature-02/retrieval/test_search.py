"""Regresiones de recuperación y trazabilidad sin red."""
from collections import Counter
from pathlib import Path
import unittest

from search import REST, build, rank

QUERIES = [
    ("segundo débito al perderse confirmación de transferencia", "", "VB-03"),
    ("token válido con scope insuficiente", REST, REST+"::V19"),
    ("exclusión de secretos en telemetría", REST, REST+"::V20"),
    ("cuotas de costo en borde y aplicación", "", "PAT-06-CUOTAS-DE-COSTO-EN-BORDE-Y-APLICACION"),
    ("cadena de custodia con hash y acceso registrado", "", "PAT-12-CADENA-DE-CUSTODIA-CON-HASH-Y-ACCESO-REGISTRADO"),
    ("drift y verificación de cierre", "", "PAT-09-DETECCION-DE-DRIFT-Y-VERIFICACION-DE-CIERRE"),
    ("TLS 1.3 con validación de nombre", "", "PAT-06-TLS-1-3-CON-VALIDACION-DE-NOMBRE"),
    ("guardrail organizacional de creación de recursos", "", "PAT-09-GUARDRAIL-ORGANIZACIONAL-DE-CREACION-DE-RECURSOS"),
    ("passkeys autenticación", "", "PAT-04-PASSKEYS-WEBAUTHN-RESISTENTES-A-PHISHING"),
    ("seguridad de APIs consumo externo", "", "PAT-07-API-CONSUMO-SEGURO-Y-SSRF"),
]


class SearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = build()
        cls.nodes = list(cls.corpus.nodes.values())

    def test_catalog(self):
        counts = Counter(n.type for n in self.nodes)
        catalog = Path(self.corpus.root/".atlas/feature-01/Patrones-por-Capacidad.md")
        self.assertTrue(catalog.is_file())
        self.assertGreaterEqual(counts["pattern"],94)
        self.assertEqual(counts["domain"],13)
        self.assertTrue(all(n.source_sha256 and n.locator for n in self.nodes))

    def test_exact_policy_to_expected_evidence(self):
        top = rank("BAN-03",self.nodes)[0]
        self.assertEqual(top.id,"BAN-03")
        related = {r["fragment"]["id"]:r["fragment"] for r in self.corpus.neighbors([top.id],2,24)}
        self.assertEqual(related["VB-03"]["state"],"no_ejecutada")
        self.assertEqual(related["VB-03::EVIDENCIA"]["state"],"pendiente")

    def test_object_authorization_references(self):
        graph = self.corpus.edges
        for edge in [
            ("POL-03","se_concreta_en","LIN-03"),
            ("LIN-03","define_criterio","STD-API-012"),
            ("STD-API-012","referencia_caso",REST+"::V03"),
            (REST+"::V03","requiere_evidencia",REST+"::V03::EVIDENCIA")
        ]:
            self.assertIn(edge,graph)

    def test_cross_domain_coverage_and_provenance(self):
        graph = self.corpus
        connected = {}
        for source, _, target in graph.cross_links:
            a, b = (graph.nodes[key].path[:2] for key in (source, target))
            connected.setdefault(a, set()).add(b)
            connected.setdefault(b, set()).add(a)
        self.assertEqual(set(connected), {n.path[:2] for n in self.nodes if n.type == "domain"})
        reached = {"07"}
        while True:
            expanded = reached.union(*(connected[key] for key in reached))
            if expanded == reached:
                break
            reached = expanded
        self.assertEqual(reached, set(connected))
        relevant = {item["fragment"]["id"]: item for item in graph.neighbors([REST], 1, 24)}
        for target in ("PAT-04-AUTORIZACION-POR-OBJETO-Y-TENANT",
                       "PAT-08-ROLES-SEPARADOS-Y-CONSULTAS-PARAMETRIZADAS"):
            trace = relevant[target]["traceability"]
            self.assertEqual(trace["state"], "propuesta_documentada")
            self.assertEqual(len(trace["sources"]), 2)

    def test_banking_layers(self):
        expected = {
            ("BAN-03", "se_concreta_en", "LIN-BAN-03"),
            ("LIN-BAN-03", "orienta_proceso", "PROCESO-BAN-03"),
            ("LIN-BAN-03", "define_control", "CONTROL-BAN-03"),
            ("PROCESO-BAN-03", "tiene_procedimiento", "PROCEDIMIENTO-BAN-03"),
            ("PROCEDIMIENTO-BAN-03", "aplica_control", "CONTROL-BAN-03"),
            ("CONTROL-BAN-03", "define_parametro", "PARAM-BAN-03-IDEMPOTENCIA"),
            ("CONTROL-BAN-03", "define_parametro", "PARAM-BAN-03-CONCILIACION"),
            ("CONTROL-BAN-03", "propone_prueba", "VB-03"),
            ("VB-03", "requiere_evidencia", "VB-03::EVIDENCIA"),
        }
        self.assertLessEqual(expected, self.corpus.edges)
        for key in ("PARAM-BAN-03-IDEMPOTENCIA", "PARAM-BAN-03-CONCILIACION"):
            self.assertEqual(self.corpus.nodes[key].state, "pendiente")
        self.assertEqual(self.corpus.nodes["VB-03"].state, "no_ejecutada")

    def test_query_examples(self):
        for query, scope, expected in QUERIES:
            with self.subTest(query=query):
                self.assertIn(expected,[n.id for n in rank(query,self.nodes,scope=scope)[:5]])


if __name__ == "__main__":
    unittest.main()
