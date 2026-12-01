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
    def test_vista_en_una_fila(self):
        m = b.construir(DATOS, CARPETA)
        self.assertTrue(m.startswith("flowchart LR"))
        self.assertIn("E1 --> E2", m)
        self.assertIn('E2 -. "mejorar" .-> E1', m)
        self.assertIn("1 control\"]", m)  # singular
        self.assertIn("classDef etapa", m)
        self.assertNotIn("click", m)  # los enlaces van en la tabla, no en clics
        self.assertNotIn("subgraph", m)

    def test_tabla_con_enlaces_relativos(self):
        t = b.tabla_etapas(DATOS)
        self.assertIn("[Baseline.md](Baseline.md)", t)
        self.assertIn("[Validacion.md#caso](Validacion.md#caso)", t)
        self.assertNotIn("https://", t)  # relativos: funcionan en cualquier rama

    def test_vista_completa_incluye_grupos_y_leyenda(self):
        v = b.construir_vista(DATOS, CARPETA)
        self.assertIn("```mermaid", v)
        self.assertIn("_Leyenda:", v)
        self.assertIn("**Grupo:** [X](../../Patrones.md) · Y", v)  # sin enlace queda como texto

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

    def test_ingenieria_es_tabla_con_enlaces_relativos(self):
        m = b.tabla_ingenieria(PARAMS)
        self.assertIn("| Gateway | [Config](config.yaml) | [Token inválido](Validacion.md) |", m)
        self.assertIn("| Backend | Contrato | — |", m)  # sin enlace queda texto; sin pruebas, guion

    def test_relato_y_paso_a_paso_son_opcionales(self):
        self.assertEqual(b.relato(DATOS), "")
        self.assertEqual(b.paso_a_paso(DATOS), "")
        rico = dict(DATOS, historia={"problema": "P", "idea": "I"})
        rico["etapas"] = [dict(DATOS["etapas"][0], pregunta="¿Quién?", si_falla="401"), DATOS["etapas"][1]]
        self.assertIn("**El problema.** P", b.construir_vista(rico, CARPETA))
        self.assertIn("— _¿Quién?_<br>Si falla: 401", b.paso_a_paso(rico))

    def test_marcadores_propios(self):
        txt = "x\n<!-- atlas:parametros -->\nviejo\n<!-- /atlas:parametros -->\ny\n"
        nuevo = b._reemplazar(txt, "TABLA", "<!-- atlas:parametros -->", "<!-- /atlas:parametros -->", "parametros")
        self.assertIn("TABLA", nuevo)
        self.assertNotIn("viejo", nuevo)


if __name__ == "__main__":
    unittest.main()
