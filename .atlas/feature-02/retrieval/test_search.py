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

    def test_query_examples(self):
        for query, scope, expected in QUERIES:
            with self.subTest(query=query):
                self.assertIn(expected,[n.id for n in rank(query,self.nodes,scope=scope)[:5]])


if __name__ == "__main__":
    unittest.main()
