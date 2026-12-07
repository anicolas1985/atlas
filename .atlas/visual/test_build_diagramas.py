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
    def test_columnas_por_etapa_con_controles_y_clics(self):
        m = b.construir(DATOS, CARPETA)
        self.assertIn("flowchart LR", m)
        self.assertIn('subgraph S1["1 · Primera"]', m)
        self.assertIn("S1 --> S2", m)  # se conectan las etapas, no los nodos internos
        self.assertNotIn(".->", m)  # sin flecha de retorno: rompe el orden de lectura
        self.assertIn("«mejorar»", b.construir_vista(DATOS, CARPETA))
        self.assertIn('c1_1["Control A"]:::ctl', m)
        self.assertIn(b.BASE + "10.%20%C3%81rea/Cap/Patrones/Mi%20patr%C3%B3n/Baseline.md", m)
        self.assertNotIn('"comillas"', m)  # las comillas se neutralizan

    def test_grupos_lado_a_lado(self):
        datos = dict(DATOS, grupos=[DATOS["grupos"][0], {"titulo": "Otro", "items": [{"nombre": "Z"}]}])
        g = b.construir_grupos(datos, CARPETA)
        self.assertIn("G1 ~~~ G2", g)
        self.assertIn("g1_1 ~~~ g1_2", g)
        self.assertNotIn("click g1_2", g)  # sin enlace, sin clic
        self.assertEqual(b.construir_grupos({"etapas": []}, CARPETA), "")

    def test_tabla_con_enlaces_relativos(self):
        t = b.tabla_etapas(DATOS)
        self.assertIn("[Baseline.md](Baseline.md)", t)
        self.assertIn("[Validacion.md#caso](Validacion.md#caso)", t)
        self.assertNotIn("https://", t)  # relativos: funcionan en cualquier rama

    def test_vista_completa_incluye_grupos_y_leyenda(self):
        v = b.construir_vista(DATOS, CARPETA)
        self.assertIn("```mermaid", v)
        self.assertIn("<details>", v)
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


ARQ = {
    "zonas": [{"id": "A", "nombre": "Zona A", "tipo": "borde", "nodos": [{"id": "X", "nombre": "X"}, {"id": "Y", "nombre": "Y", "forma": "datos"}]},
              {"id": "B", "nombre": "Zona B", "tipo": "aplicacion", "nodos": [{"id": "Z", "nombre": "Z"}]}],
    "flujos": [{"id": "F01", "de": "X", "a": "Z", "etiqueta": "pide", "vista": "uno"},
               {"id": "F02", "de": "Y", "a": "Z", "etiqueta": "avisa", "vista": "dos", "tipo": "telemetria"}],
    "vistas": [{"id": "uno", "titulo": "Uno", "texto": "t1"}, {"id": "dos", "titulo": "Dos", "texto": "t2"}],
}


class PruebasArquitectura(unittest.TestCase):
    def test_cada_vista_solo_trae_sus_flujos_y_nodos(self):
        uno = b.construir_arquitectura(ARQ, "uno")
        self.assertIn('X -->|"F01 · pide"| Z', uno)
        self.assertNotIn("F02", uno)
        self.assertNotIn("Y[", uno)  # nodo que no participa en la vista
        self.assertIn("linkStyle 0", uno)  # el índice se recalcula por vista
        dos = b.construir_arquitectura(ARQ, "dos")
        self.assertIn('Y -.->|"F02 · avisa"| Z', dos)
        self.assertIn("[(", dos)  # forma de datos

    def test_payload_en_tabla_y_candado_en_flujos_confidenciales(self):
        datos = {**ARQ, "flujos": [dict(ARQ["flujos"][0], campos="client_id, state", clasificacion="🔒 confidencial",
                                       validacion="valida state", confidencial=True), ARQ["flujos"][1]]}
        self.assertIn("🔒", b.construir_arquitectura(datos, "uno"))
        self.assertNotIn("🔒", b.construir_arquitectura(datos, "dos"))
        tabla = b.tabla_flujos(datos, "uno")
        self.assertIn("| F01 | X → Z |", tabla)
        self.assertIn("client_id, state", tabla)
        self.assertNotIn("F02", tabla)

    def test_tema_fijo_para_tema_claro_y_oscuro(self):
        self.assertIn('"theme": "base"', b.construir_arquitectura(ARQ, "uno"))
        self.assertIn("color:#1f2937", b.construir_arquitectura(ARQ, "uno"))

    def test_vistas_markdown_incluye_titulos_y_leyenda(self):
        v = b.vistas_arquitectura(ARQ)
        self.assertEqual(v.count("```mermaid"), 2)
        self.assertIn("**Uno**", v)
        self.assertIn("_Zonas:", v)


class PruebasSecuencia(unittest.TestCase):
    def test_secuencia_derivada_de_los_flujos_agrupada_por_vista(self):
        s = b.construir_secuencia(ARQ)
        self.assertIn("\nsequenceDiagram\n", s)
        self.assertIn("n_X->>n_Z: F01 · pide", s)
        self.assertIn("n_Y-->>n_Z: F02 · avisa", s)  # telemetría: línea punteada
        self.assertEqual(s.count(" rect "), 2)  # un bloque por vista
        self.assertIn("Note over n_X,n_Z: Uno", s)

    def test_punto_y_coma_no_rompe_la_secuencia(self):
        datos = {**ARQ, "flujos": [dict(ARQ["flujos"][0], etiqueta="a; b")], "vistas": [ARQ["vistas"][0]]}
        self.assertNotIn(";", b.construir_secuencia(datos))

    def test_tipos_de_zona_nuevos_tienen_leyenda_y_color(self):
        for tipo in ("datos", "gobierno", "terceros", "recuperacion"):
            self.assertIn(tipo, b.ZONAS)
            datos = {**ARQ, "zonas": [dict(ARQ["zonas"][0], tipo=tipo), ARQ["zonas"][1]]}
            self.assertIn(b.ZONAS[tipo][1], b.construir_arquitectura(datos, "uno"))
            self.assertIn(b.ZONAS[tipo][2], b.leyenda_arquitectura(datos))


class PruebasStride(unittest.TestCase):
    ARQ = {"flujos": [{"id": "F01", "stride": [
        {"categoria": "S", "amenaza": "falsificar", "mitigacion": "firmar", "parametros": ["Alg"], "caso": "V02"},
        {"categoria": "I", "amenaza": "filtrar", "mitigacion": "cifrar", "parametros": [], "caso": None}]}]}
    PARAMS = {"parametros": [{"nombre": "Alg"}]}
    CASOS = {"casos": [{"id": "V02", "modo": "automatizado"}]}

    def test_tabla_enlaza_casos_y_marca_brechas(self):
        t = b.tabla_stride(self.ARQ, self.CASOS)
        self.assertIn("[V02](Validacion.md#v02)", t)
        self.assertIn("escrito, no ejecutado", t)
        self.assertIn("**sin caso (brecha)**", t)
        self.assertIn("S · Suplantación", t)

    def test_referencias_rotas_fallan_con_la_lista(self):
        b.validar_referencias(self.ARQ, self.PARAMS, self.CASOS)  # válido: no falla
        mal = {"flujos": [{"id": "F09", "stride": [{"categoria": "T", "amenaza": "x", "mitigacion": "y",
                                                  "parametros": ["Inexistente"], "caso": "V99"}]}]}
        with self.assertRaises(ValueError) as e:
            b.validar_referencias(mal, self.PARAMS, self.CASOS)
        self.assertIn("Inexistente", str(e.exception))
        self.assertIn("V99", str(e.exception))


if __name__ == "__main__":
    unittest.main()
