import json, re, unittest
import build_oscal as b


class PruebasOscal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = b.construir()["component-definition"]

    def test_un_componente_por_patron(self):
        self.assertEqual(len(self.d["components"]), 94)

    def test_uuids_unicos_y_validos(self):
        todos = [self.d["uuid"]]
        for c in self.d["components"]:
            todos.append(c["uuid"])
            for i in c.get("control-implementations", []):
                todos.append(i["uuid"]); todos += [r["uuid"] for r in i["implemented-requirements"]]
        self.assertEqual(len(todos), len(set(todos)))
        self.assertTrue(all(re.fullmatch(r"[0-9a-f-]{36}", u) for u in todos))

    def test_control_id_oscal(self):
        self.assertEqual(b.control_id("SA-11"), "sa-11")
        self.assertEqual(b.control_id("AC-6(1)"), "ac-6.1")

    def test_controles_con_forma_oscal(self):
        for c in self.d["components"]:
            for i in c.get("control-implementations", []):
                for r in i["implemented-requirements"]:
                    self.assertRegex(r["control-id"], r"^[a-z]{2}-\d+(\.\d+)?$")

    def test_etiqueta_formato_original(self):
        self.assertEqual(b.controles_en_texto("NIST SP 800-53 Rev.5 · AC-6(1)"), {"AC-6(1)"})

    def test_etiqueta_formato_nuevo_en_lista(self):
        self.assertEqual(b.controles_en_texto("NIST SP 800-53 · IA-2(8), SC-23, AU-3"), {"IA-2(8)", "SC-23", "AU-3"})
        self.assertEqual(b.controles_en_texto("NIST SP 800-53 Rev.5 · AC-2, AC-5 y PS-4"), {"AC-2", "AC-5", "PS-4"})

    def test_etiqueta_sin_controles(self):
        self.assertEqual(b.controles_en_texto("NIST SP 800-53 · PM y CA"), set())
        self.assertEqual(b.controles_en_texto("RFC 8725 · AC-3 sin prefijo NIST"), set())
        self.assertEqual(b.controles_en_texto("NIST SP 800-53, RFC 8725 y hoja de Logging"), set())

    def test_controles_de_lee_ambos_formatos_en_diagrama(self):
        import json, os, tempfile
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "diagrama.json"), "w", encoding="utf8") as f:
                json.dump({"g": [{"items": [{"nombre": "NIST SP 800-53 Rev.5 · AC-3"},
                                            {"nombre": "NIST SP 800-53 · IA-5, AU-3"}]}]}, f)
            self.assertEqual(list(b.controles_de(d)), ["AC-3", "AU-3", "IA-5"])
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(b.controles_de(d), {})

    def test_patrones_del_dominio_04_con_controles(self):
        for t in ("Passkeys WebAuthn resistentes a phishing", "Aprovisionamiento y baja SCIM"):
            c = next(c for c in self.d["components"] if c["title"] == t)
            self.assertIn("control-implementations", c)

    def test_determinista(self):
        self.assertEqual(json.dumps(b.construir()), json.dumps(b.construir()))


if __name__ == "__main__":
    unittest.main()
