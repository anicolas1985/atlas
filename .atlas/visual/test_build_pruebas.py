import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_pruebas as b

DATOS = {
    "variables": {"base_url": "x", "token_a": "y"},
    "casos": [
        {"id": "V01", "titulo": "Propio", "preparacion": "A | B", "criterio": "200", "evidencia": "e", "modo": "automatizado",
         "peticiones": [{"nombre": "ok", "ruta": "/v1/r/{{recurso_a}}", "token": "token_a", "estado": 200, "claves_exactas": ["name", "id"]}]},
        {"id": "V02", "titulo": "Sin token", "preparacion": "p", "criterio": "401", "evidencia": "e", "modo": "automatizado",
         "peticiones": [{"nombre": "nada", "ruta": "/v1/r", "token": None, "estado": 401}]},
        {"id": "V05", "titulo": "Cuota", "preparacion": "p", "criterio": "429", "evidencia": "e", "modo": "parcial",
         "peticiones": [{"nombre": "rafaga", "ruta": "/v1/r", "token": "token_a", "rafaga": True}], "pasos_manuales": ["Iterar"]},
        {"id": "V07", "titulo": "Telemetría", "preparacion": "p", "criterio": "alerta", "evidencia": "e", "modo": "manual",
         "peticiones": [], "pasos_manuales": ["Cortar F10", "Medir"]},
    ],
}


class Pruebas(unittest.TestCase):
    def test_tabla_escapa_barras_y_muestra_modo(self):
        t = b.tabla_casos(DATOS)
        self.assertIn("A \\| B", t)
        self.assertIn("Manual (guía en la colección y aquí)", t)
        self.assertEqual(t.count("\n| <a id="), 4)

    def test_coleccion_con_cabecera_de_token_solo_si_hay_token(self):
        c = b.coleccion(DATOS, "N")
        items = [i for f in c["item"] for i in f["item"]]
        con = items[0]["request"]["header"]
        sin = items[1]["request"]["header"]
        self.assertIn({"key": "Authorization", "value": "Bearer {{token_a}}"}, con)
        self.assertFalse(any(h["key"] == "Authorization" for h in sin))
        self.assertEqual(items[0]["request"]["url"]["path"], ["v1", "r", "{{recurso_a}}"])

    def test_tests_de_postman(self):
        c = b.coleccion(DATOS, "N")
        js = "\n".join(i["event"][0]["script"]["exec"][k] for f in c["item"] for i in f["item"]
                       for k in range(len(i["event"][0]["script"]["exec"])))
        self.assertIn("have.status(200)", js)
        self.assertIn('["id", "name"]', js)  # claves ordenadas
        self.assertIn("pm.info.iterationCount > 1", js)  # el chequeo de ráfaga no rompe una ejecución única

    def test_aserciones_de_cabeceras_y_cuerpo(self):
        datos = {"casos": [{"id": "V13", "titulo": "t", "preparacion": "p", "criterio": "c", "evidencia": "e", "modo": "automatizado",
                            "peticiones": [{"nombre": "n", "ruta": "/v1/r", "token": None, "metodo": "OPTIONS",
                                            "cabeceras_respuesta": ["Cache-Control"], "sin_cabeceras_respuesta": ["Access-Control-Allow-Origin"],
                                            "cuerpo_sin_texto": ["Traceback"]}]}]}
        item = b.coleccion(datos, "N")["item"][0]["item"][0]
        js = "\n".join(item["event"][0]["script"]["exec"])
        self.assertEqual(item["request"]["method"], "OPTIONS")
        self.assertIn('headers.has("Cache-Control")).to.be.true', js)
        self.assertIn('headers.has("Access-Control-Allow-Origin")).to.be.false', js)
        self.assertIn('["Traceback"]', js)

    def test_casos_manuales_van_en_la_descripcion_y_no_como_peticiones(self):
        c = b.coleccion(DATOS, "N")
        self.assertIn("V07 · Telemetría", c["info"]["description"])
        self.assertIn("1. Cortar F10", c["info"]["description"])
        self.assertNotIn("V07", [f["name"][:3] for f in c["item"]])

    def test_entorno_sin_valores_y_tokens_secretos(self):
        e = b.entorno(DATOS, "N")
        self.assertTrue(all(v["value"] == "" for v in e["values"]))
        self.assertEqual({v["key"]: v["type"] for v in e["values"]}, {"base_url": "default", "token_a": "secret"})

    def test_peticion_al_authorization_server_no_sigue_el_redirect(self):
        datos = {"variables": {"as_token_url": "", "code_s256_a": "", "redirect_uri": ""},
                 "casos": [{"id": "V24", "titulo": "PKCE", "preparacion": "p", "criterio": "c", "evidencia": "e", "modo": "parcial",
                            "peticiones": [
                                {"nombre": "canje", "base": "as_token_url", "ruta": "", "metodo": "POST", "estado": 400,
                                 "error_oauth": "invalid_grant",
                                 "form": {"grant_type": "authorization_code", "code": "{{code_s256_a}}"}},
                                {"nombre": "redirect", "base": "as_authorize_url", "ruta": "", "seguir_redirect": False,
                                 "query": {"redirect_uri": "{{redirect_uri}}/sufijo"},
                                 "no_redirige_a_sufijo_de": "redirect_uri"}]}]}
        items = b.coleccion(datos, "N")["item"][0]["item"]
        canje, redir = items
        self.assertEqual(canje["request"]["url"]["raw"], "{{as_token_url}}")
        self.assertEqual(canje["request"]["body"]["mode"], "urlencoded")
        js = "\n".join(canje["event"][0]["script"]["exec"])
        self.assertIn('to.eql("invalid_grant")', js)
        self.assertEqual(redir["protocolProfileBehavior"]["followRedirects"], False)
        self.assertIn("{{redirect_uri}}/sufijo", redir["request"]["url"]["raw"])
        self.assertIn('"/sufijo"', "\n".join(redir["event"][0]["script"]["exec"]))
        entorno = {v["key"]: v["type"] for v in b.entorno(datos, "N")["values"]}
        self.assertEqual(entorno["code_s256_a"], "secret")
        self.assertEqual(entorno["redirect_uri"], "default")


if __name__ == "__main__":
    unittest.main()
