import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import medir_profundidad as m


def patron(d, params, casos, flujos, extra=None):
    d = Path(d)
    (d / "parametros.json").write_text(json.dumps({"componentes": [{"nombre": "GW"}], "parametros": params}))
    (d / "casos.json").write_text(json.dumps({"casos": casos}))
    (d / "arquitectura.json").write_text(json.dumps({"flujos": flujos}))
    (d / "Validacion.md").write_text('<a id="v01"></a> V01\n')
    (d / "README.md").write_text("x")
    for n in ("politica.json", "config.yaml", "diagrama.json"):
        (d / n).write_text("{}")
    (d / "pruebas").mkdir()
    (d / "pruebas" / "test_politica.py").write_text("")


def param(nombre, fund, rev="revisada", prueba="V01"):
    return {"nombre": nombre, "componente": "GW", "fundamento": fund, "revision": rev, "prueba": prueba}


PREF = ["https://www.rfc-editor.org/rfc/rfc9700"]
OK = {"marco": "RFC 9700", "clausula": "§2.3; contrastada con el texto", "enlace": "https://www.rfc-editor.org/rfc/rfc9700.html"}


class Brechas(unittest.TestCase):
    def medir(self, params, casos, flujos):
        with tempfile.TemporaryDirectory() as t:
            patron(t, params, casos, flujos)
            return m.medir_brechas(t, PREF)

    def test_patron_limpio(self):
        b = self.medir([param("a", [OK])], [{"id": "V01", "modo": "automatizado", "parametros": ["a"]}],
                       [{"id": "F01", "stride": [{"caso": "V01", "parametros": ["a"]}]}])
        for k in ("stride_sin_caso", "param_sin_fundamento", "param_sin_contrastar", "citas_sospechosas", "incoherencias", "fuentes_no_registradas", "casos_manuales"):
            self.assertEqual(b[k], 0, k)

    def test_stride_sin_caso_e_inexistente_y_flujo_sin_stride(self):
        b = self.medir([param("a", [OK])], [{"id": "V01", "modo": "manual"}],
                       [{"id": "F01", "stride": [{"caso": "", "parametros": []}, {"caso": "V99", "parametros": []}]}, {"id": "F02"}])
        self.assertEqual((b["stride_sin_caso"], b["flujos_sin_stride"]), (3, 1))
        self.assertEqual(b["casos_manuales"], 1)

    def test_flujo_sin_stride_declarado_con_razon_sin_razon_y_sin_declaracion(self):
        casos = [{"id": "V01", "modo": "manual"}]
        con = self.medir([param("a", [OK])], casos, [{"id": "F01", "sin_stride": "Dentro de una zona; se analiza en F02."}])
        self.assertEqual((con["stride_sin_caso"], con["flujos_sin_stride"], con["flujos_sin_stride_declarados"]), (0, 0, 1))
        for razon in ("", "   ", None, ["x"]):
            sin = self.medir([param("a", [OK])], casos, [{"id": "F01", "sin_stride": razon}])
            self.assertEqual((sin["stride_sin_caso"], sin["flujos_sin_stride"], sin["flujos_sin_stride_declarados"]), (1, 1, 0), repr(razon))
        nada = self.medir([param("a", [OK])], casos, [{"id": "F01"}])
        self.assertEqual((nada["stride_sin_caso"], nada["flujos_sin_stride"], nada["flujos_sin_stride_declarados"]), (1, 1, 0))

    def test_sin_stride_con_filas_es_incoherencia(self):
        b = self.medir([param("a", [OK])], [{"id": "V01", "modo": "manual"}],
                       [{"id": "F01", "sin_stride": "razón", "stride": [{"caso": "V01", "parametros": []}]}])
        self.assertEqual((b["incoherencias"], b["flujos_sin_stride_declarados"]), (1, 0))

    def test_fundamento_hipotesis_y_contraste(self):
        flojo = {"marco": "X", "clausula": "«cita literal»", "enlace": "https://otro.example/x"}
        b = self.medir([param("a", []), param("b", [], "hipotesis"), param("c", [flojo])], [{"id": "V01", "modo": "manual"}], [])
        self.assertEqual((b["param_sin_fundamento"], b["hipotesis"], b["param_sin_contrastar"]), (1, 1, 1))
        self.assertEqual(b["fuentes_no_registradas"], 1)
        self.assertEqual(b["citas_sospechosas"], 1)  # comillas sin contrastar

    def test_incoherencias(self):
        b = self.medir([param("a", [OK], prueba="V77")], [{"id": "V01", "modo": "manual", "parametros": ["zzz"]}],
                       [{"id": "F01", "stride": [{"caso": "V01", "parametros": ["qqq"]}]}])
        self.assertEqual(b["incoherencias"], 3)  # el componente no se valida: API REST usa componentes fuera de la lista

    def test_puntaje_pondera(self):
        self.assertEqual(m.puntaje(dict.fromkeys(m.PESOS, 0) | {"stride_sin_caso": 2, "casos_manuales": 2}), 7)


if __name__ == "__main__":
    unittest.main()
