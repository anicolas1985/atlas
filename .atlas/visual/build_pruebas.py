#!/usr/bin/env python3
"""Genera, desde `casos.json`, la tabla de Validacion.md y la colección de Postman de un patrón.

Una sola fuente (`casos.json`) evita que Validacion.md, los scripts y Postman se desalineen.

Uso:
    python3 .atlas/visual/build_pruebas.py            # escribe
    python3 .atlas/visual/build_pruebas.py --check    # falla si algo está desactualizado

Salidas, junto al `casos.json` del patrón:
  - Validacion.md: tabla entre `<!-- atlas:casos -->` y `<!-- /atlas:casos -->`
  - pruebas/postman/coleccion.postman_collection.json
  - pruebas/postman/entorno.ejemplo.postman_environment.json  (variables VACÍAS; nunca guardar tokens reales)
Formato de `casos.json`: ver el de API REST.
"""
import argparse
import json
import re
import sys
from pathlib import Path

PLANTILLAS = Path(__file__).resolve().parent / "plantillas"
ESQUEMA = "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
MODO = {"automatizado": "Automatizado (Postman y pytest)", "parcial": "Parcial (requiere Runner o SIEM)",
        "manual": "Manual (guía en la colección y aquí)"}


def _celda(t):
    return str(t).replace("|", "\\|").replace("\n", " ").strip()


def tabla_casos(datos):
    filas = ["| ID | Preparación y estímulo | Criterio esperado | Evidencia | Ejecución |", "|---|---|---|---|---|"]
    for c in datos["casos"]:
        filas.append("| " + " | ".join([f'<a id="{c["id"].lower()}"></a>{c["id"]}', _celda(c["preparacion"]), _celda(c["criterio"]),
                                        _celda(c["evidencia"]), MODO[c["modo"]]]) + " |")
    return "\n".join(filas)


def _tests(c, p):
    js = []
    if "estado" in p:
        js.append(f'pm.test("{c["id"]} · {p["nombre"]}: responde {p["estado"]}", function () {{ pm.response.to.have.status({p["estado"]}); }});')
    if p.get("claves_exactas"):
        k = json.dumps(sorted(p["claves_exactas"]))
        js.append(f'pm.test("{c["id"]}: el cuerpo trae exactamente {", ".join(sorted(p["claves_exactas"]))}", function () {{ pm.expect(Object.keys(pm.response.json()).sort()).to.eql({k}); }});')
    if p.get("claves_permitidas"):
        k = json.dumps(p["claves_permitidas"])
        js.append(f'pm.test("{c["id"]}: no aparecen atributos internos", function () {{ Object.keys(pm.response.json()).forEach(function (x) {{ pm.expect({k}).to.include(x); }}); }});')
    if p.get("esquema_respuesta") == "resource":
        js.append('pm.test("Resource: id y name son cadenas y name tiene hasta 120 caracteres", function () {'
                  ' const body = pm.response.json(); pm.expect(body.id).to.be.a("string");'
                  ' pm.expect(body.name).to.be.a("string");'
                  ' pm.expect(Array.from(body.name).length).to.be.at.most(120); });')
    if p.get("sin_claves"):
        k = ", ".join(json.dumps(x) for x in p["sin_claves"])
        js.append(f'pm.test("{c["id"]}: el cuerpo no revela datos", function () {{ pm.expect(pm.response.json()).to.not.have.any.keys({k}); }});')
    for h in p.get("cabeceras_respuesta", []):
        js.append(f'pm.test({json.dumps(c["id"] + ": la respuesta incluye " + h)}, function () {{ pm.expect(pm.response.headers.has({json.dumps(h)})).to.be.true; }});')
    for h in p.get("sin_cabeceras_respuesta", []):
        js.append(f'pm.test({json.dumps(c["id"] + ": la respuesta no incluye " + h)}, function () {{ pm.expect(pm.response.headers.has({json.dumps(h)})).to.be.false; }});')
    if p.get("cuerpo_sin_texto"):
        k = json.dumps(p["cuerpo_sin_texto"], ensure_ascii=False)
        js.append(f'pm.test("{c["id"]}: el cuerpo no revela detalles internos", function () {{ const t = pm.response.text(); {k}.forEach(function (x) {{ pm.expect(t).to.not.include(x); }}); }});')
    if p.get("guardar_cuerpo"):
        js.append(f'pm.collectionVariables.set("{p["guardar_cuerpo"]}", pm.response.text());')
    if p.get("igual_a"):
        js.append(f'pm.test("{c["id"]}: 404 uniforme, idéntico al de un objeto inexistente", function () {{ pm.expect(pm.response.text()).to.eql(pm.collectionVariables.get("{p["igual_a"]}")); }});')
    if p.get("rafaga"):
        js.append('pm.test("V05: responde 200 o 429", function () { pm.expect([200, 429]).to.include(pm.response.code); });')
        js.append('if (pm.response.code === 429) { pm.collectionVariables.set("v05_429", "1"); }')
        js.append('if (pm.info.iterationCount > 1 && pm.info.iteration === pm.info.iterationCount - 1) {'
                  ' pm.test("V05: se vio al menos un 429", function () { pm.expect(pm.collectionVariables.get("v05_429")).to.eql("1"); }); }')
    if p.get("error_oauth"):
        err = json.dumps(p["error_oauth"])
        js.append(f'pm.test("{c["id"]}: error OAuth {p["error_oauth"]}", function () {{ pm.expect(pm.response.json().error).to.eql({err}); }});')
    if p.get("no_redirige_a_sufijo_de"):
        var = p["no_redirige_a_sufijo_de"]
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", var):
            raise ValueError(f"variable de redirect inválida: {var}")
        js.append(
            f'pm.test("{c["id"]}: no redirige a la redirect_uri con sufijo", function () {{'
            f' const destino = pm.response.headers.get("Location") || "";'
            f' const base = (pm.variables.get("{var}") || "").replace(/\\/$/, "");'
            f' pm.expect(destino.indexOf(base + "/sufijo")).to.not.eql(0); }});')
    return js


def _item(c, p):
    header = [{"key": "Accept", "value": "application/json"}]
    header += [{"key": k, "value": v} for k, v in p.get("cabeceras", {}).items()]
    if p.get("token"):
        header.append({"key": "Authorization", "value": "Bearer {{" + p["token"] + "}}"})
    base = "{{" + p.get("base", "base_url") + "}}"
    partes = [x for x in (p.get("ruta") or "").split("/") if x]
    raw = base + (p.get("ruta") or "")
    url = {"raw": raw, "host": [base], "path": partes}
    if p.get("query"):
        url["query"] = [{"key": k, "value": str(v)} for k, v in p["query"].items()]
        url["raw"] = raw + "?" + "&".join(f"{k}={v}" for k, v in p["query"].items())
    req = {"method": p.get("metodo", "GET"), "header": header, "url": url}
    if p.get("form") is not None:
        req["header"].append({"key": "Content-Type", "value": "application/x-www-form-urlencoded"})
        req["body"] = {"mode": "urlencoded",
                       "urlencoded": [{"key": k, "value": "" if v is None else str(v), "type": "text"} for k, v in p["form"].items()]}
    elif p.get("cuerpo") is not None:
        req["header"].append({"key": "Content-Type", "value": "application/json"})
        req["body"] = {"mode": "raw", "raw": json.dumps(p["cuerpo"], ensure_ascii=False)}
    item = {"name": f'{c["id"]} · {p["nombre"]}',
            "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": _tests(c, p)}}],
            "request": req}
    if p.get("seguir_redirect") is False:
        item["protocolProfileBehavior"] = {"followRedirects": False}
    return item


def coleccion(datos, nombre):
    manuales = [c for c in datos["casos"] if c.get("pasos_manuales")]
    desc = ["Generada desde casos.json; no editar a mano. Solo para un laboratorio autorizado y datos sintéticos.",
            "Estado: casos escritos, no ejecutados contra ningún entorno real.", ""]
    for c in manuales:
        desc.append(f'{c["id"]} · {c["titulo"]} ({MODO[c["modo"]]}):')
        desc.extend(f"  {i}. {s}" for i, s in enumerate(c["pasos_manuales"], 1))
    return {"info": {"name": nombre, "schema": ESQUEMA, "description": "\n".join(desc)},
            "item": [{"name": f'{c["id"]} · {c["titulo"]}', "item": [_item(c, p) for p in c["peticiones"]]}
                     for c in datos["casos"] if c["peticiones"]],
            "variable": [{"key": "v03_cuerpo", "value": ""}, {"key": "v05_429", "value": ""}]}


def entorno(datos, nombre):
    return {"name": nombre + " (ejemplo, valores vacíos)",
            "values": [{"key": k, "value": "", "type": "secret" if k.startswith(("token", "code")) else "default", "enabled": True}
                       for k in datos["variables"]],
            "_postman_variable_scope": "environment"}


def _json(o):
    return json.dumps(o, ensure_ascii=False, indent=2) + "\n"


def salidas(carpeta):
    datos = json.loads((carpeta / "casos.json").read_text(encoding="utf8"))
    nombre = datos.get("nombre", "API REST") + " · casos de prueba"
    val = (carpeta / "Validacion.md").read_text(encoding="utf8")
    inicio, fin = "<!-- atlas:casos -->", "<!-- /atlas:casos -->"
    patron = re.compile(re.escape(inicio) + r".*?" + re.escape(fin), re.S)
    if not patron.search(val):
        raise ValueError("Validacion.md no tiene los marcadores atlas:casos")
    pm = carpeta / "pruebas" / "postman"
    extra = {}
    if datos.get("lab_generico"):
        extra[carpeta / "pruebas" / "lab" / "test_casos.py"] = (PLANTILLAS / "plantilla_lab.py").read_text(encoding="utf8")
    if (carpeta / "politica.json").exists():
        extra[carpeta / "pruebas" / "test_politica.py"] = (PLANTILLAS / "plantilla_politica.py").read_text(encoding="utf8")
    if any(c.get("peticiones") for c in datos.get("casos", [])):
        extra[pm / "coleccion.postman_collection.json"] = _json(coleccion(datos, nombre))
        extra[pm / "entorno.ejemplo.postman_environment.json"] = _json(entorno(datos, nombre))
    return {**extra, carpeta / "Validacion.md": patron.sub(lambda _: f"{inicio}\n{tabla_casos(datos)}\n{fin}", val, count=1)}


def main(raiz, solo_comprobar):
    pendientes = []
    for casos in sorted(raiz.rglob("casos.json")):
        for ruta, contenido in salidas(casos.parent).items():
            if not ruta.exists() or ruta.read_text(encoding="utf8") != contenido:
                pendientes.append(ruta.relative_to(raiz).as_posix())
                if not solo_comprobar:
                    ruta.parent.mkdir(parents=True, exist_ok=True)
                    ruta.write_text(contenido, encoding="utf8")
    if solo_comprobar and pendientes:
        print("Desactualizados:", *pendientes, sep="\n  ")
        return 1
    print(("Desactualizados: " if solo_comprobar else "Actualizados: ") + str(len(pendientes)))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    a = ap.parse_args()
    sys.exit(main(Path(a.root), a.check))
