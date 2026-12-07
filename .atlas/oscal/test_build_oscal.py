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

    def test_determinista(self):
        self.assertEqual(json.dumps(b.construir()), json.dumps(b.construir()))


if __name__ == "__main__":
    unittest.main()
