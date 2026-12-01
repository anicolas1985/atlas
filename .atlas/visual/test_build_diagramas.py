import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_diagramas as b

DATOS = {
    "etapas": [
        {"nombre": "1 · Primera", "controles": [{"nombre": "Control A", "enlace": "Baseline.md"}]},
        {"nombre": "2 · Segunda", "controles": [{"nombre": 'Con "comillas"', "enlace": "Validacion.md#caso"}]},
    ],
    "ciclo": "mejorar",
    "grupos": [{"titulo": "Grupo", "items": [{"nombre": "X", "enlace": "../../Patrones.md"}, {"nombre": "Y"}]}],
}
CARPETA = "10. Área/Cap/Patrones/Mi patrón"


class Pruebas(unittest.TestCase):
    def test_estructura_y_clics(self):
        m = b.construir(DATOS, CARPETA)
        self.assertTrue(m.startswith("flowchart TB"))
        self.assertIn("E1 --> E2", m)
        self.assertIn('E2 -. "mejorar" .-> E1', m)
        self.assertIn("g1_1 ~~~ g1_2", m)
        self.assertIn(b.BASE + "10.%20%C3%81rea/Cap/Patrones/Mi%20patr%C3%B3n/Baseline.md", m)
        self.assertIn("Validacion.md#caso", m)
        self.assertIn(b.BASE + "10.%20%C3%81rea/Cap/Patrones.md", m)  # sube dos niveles
        self.assertNotIn('"comillas"', m)
        self.assertNotIn("click g1_2", m)  # sin enlace, sin clic

    def test_actualizar_es_idempotente(self):
        readme = f"# T\n{b.INICIO}\nviejo\n{b.FIN}\nresto\n"
        uno = b.actualizar(readme, "flowchart TB")
        self.assertEqual(uno, b.actualizar(uno, "flowchart TB"))
        self.assertIn("```mermaid\nflowchart TB\n```", uno)
        self.assertTrue(uno.endswith("resto\n"))

    def test_sin_marcadores_falla(self):
        with self.assertRaises(ValueError):
            b.actualizar("# T\n", "x")


PARAMS = {
    "componentes": [
        {"nombre": "Gateway", "artefactos": [{"nombre": "Config", "enlace": "config.yaml"}],
         "pruebas": [{"nombre": "Token inválido", "enlace": "Validacion.md"}]},
        {"nombre": "Backend", "artefactos": [{"nombre": "Contrato"}], "pruebas": []},
    ],
    "parametros": [
        {"nombre": "Algoritmos", "valor": "RS256", "componente": "Gateway",
         "fundamento": [{"marco": "RFC 8725", "clausula": "sección 3.1", "enlace": "https://x.invalid/rfc"}],
         "caracter": "advisory", "revision": "identificada", "prueba": "V02"},
        {"nombre": "Timeout", "valor": "2000 ms | lab", "componente": "Gateway", "fundamento": [],
         "caracter": "advisory", "revision": "hipotesis"},
    ],
}


class PruebasParametria(unittest.TestCase):
    def test_tabla_con_y_sin_fundamento(self):
        t = b.tabla_parametros(PARAMS)
        self.assertIn("[RFC 8725](https://x.invalid/rfc) · sección 3.1", t)
        self.assertIn("identificada, sin contrastar con la cláusula", t)
        self.assertIn("Sin fundamento normativo: criterio a resolver", t)
        self.assertIn("hipótesis de laboratorio", t)
        self.assertIn("2000 ms \\| lab", t)  # la barra vertical no rompe la tabla

    def test_ingenieria_enlaza_artefactos_y_pruebas(self):
        m = b.construir_ingenieria(PARAMS, CARPETA)
        self.assertTrue(m.startswith("flowchart LR"))
        self.assertIn('C1 -. "se verifica con" .-> t1_1', m)
        self.assertIn("click a1_1", m)
        self.assertNotIn("click a2_1", m)  # artefacto sin enlace

    def test_marcadores_propios(self):
        txt = "x\n<!-- atlas:parametros -->\nviejo\n<!-- /atlas:parametros -->\ny\n"
        nuevo = b._reemplazar(txt, "TABLA", "<!-- atlas:parametros -->", "<!-- /atlas:parametros -->", "parametros")
        self.assertIn("TABLA", nuevo)
        self.assertNotIn("viejo", nuevo)


if __name__ == "__main__":
    unittest.main()
