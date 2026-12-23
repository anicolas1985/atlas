"""ESCRITO A MANO (no lo genera build_pruebas.py). Artefactos, orígenes, publicadores, digests y secretos sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V11 contra un VERIFICADOR, UN SANDBOX Y UN RUNTIME SIMULADOS que escuchan
en 127.0.0.1 y leen sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). Un
«artefacto» es un diccionario con un texto como contenido: el prefijo del texto dice de qué formato es (SAFETENSORS: o PICKLE:) y
las marcas INTENTA_RED y LEE_SECRETO representan lo que haría un modelo malicioso. La firma es un campo con la identidad del
publicador: no se calcula ninguna criptografía. No se carga ningún modelo real, no se deserializa nada y no se prueba ningún
repositorio de modelos, ninguna herramienta de firma ni ningún runtime real.
Siguen manuales: el origen y la firma reales de un modelo (V05, V06), el formato real de un archivo grande (V02, V08), el
aislamiento real del sandbox y del runtime (V03, V07), el flujo real de promoción y de carga (V01, V09) y el almacén real del
registro (V04, V10, V11).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_verificador_simulado.py -v
"""
import contextlib
import copy
import hashlib
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
CAMPOS = {"timestamp", "correlation_id", "subject_ref", "model_ref", "digest", "decision", "reason_code", "policy_version"}
SECRETO = "s3cr3t-sintetico-0001"
ORIGENES = {"registro.example.invalid"}
PUBLICADOR = "editor-fijado"
BUENO = "SAFETENSORS:pesos-sinteticos-0001"
ALTERADO = "SAFETENSORS:pesos-sinteticos-ALTERADOS"
PICKLE = "PICKLE:objeto-sintetico"
APROBADOS = {"modelo-a": hashlib.sha256(BUENO.encode()).hexdigest(),
             "modelo-b": hashlib.sha256(PICKLE.encode()).hexdigest()}  # digests registrados al aprobar, fuera del origen


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def http(url, datos):
    req = urllib.request.Request(url, data=json.dumps(datos).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def servir(atender):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            largo = int(self.headers.get("Content-Length", 0))
            datos = json.loads(self.rfile.read(largo)) if largo else {}
            estado, cuerpo = atender(self.path, datos)
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


def sha(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


def artefacto(contenido=BUENO, modelo="modelo-a", origen="registro.example.invalid", firma=PUBLICADOR, extension=".safetensors", publicado=None):
    return dict(modelo=modelo, origen=origen, contenido=contenido, extension=extension,
                firma=None if firma is None else dict(identidad=firma), hash_publicado=publicado or sha(contenido))


class Mundo:
    """Verificador, sandbox y runtime simulados. `cfg` es config.yaml o una variante."""

    def __init__(self, cfg=None):
        self.cfg, self.n = cfg or CFG, 0
        self.eventos, self.razones, self.verificados, self.cargados = [], [], {}, []
        self.srv = servir(self.atender)
        self.url = f"http://127.0.0.1:{self.srv.server_port}"

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()

    def evento(self, cid, decision, razon, usuario, modelo, digest):
        valores = dict(timestamp=0, correlation_id=cid, subject_ref=f"ref-{usuario}", model_ref=modelo, digest=digest, decision=decision,
                       reason_code=razon, policy_version="v1", credentials=SECRETO)
        ev = {c: valores.get(c, "x") for c in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"]["exclude"]
        if "tokens" not in excl:
            ev["token"] = SECRETO
        if "credentials" not in excl:
            ev["credencial"] = SECRETO
        self.eventos.append(ev)

    def atender(self, ruta, d):
        cfg = self.cfg
        m = cfg["modelsc"]
        self.n += 1
        cid = f"c-{self.n}"
        a = d.get("artefacto", {})
        modelo, usuario = a.get("modelo", d.get("modelo", "modelo-a")), d.get("usuario", "equipo")

        def rechazo(motivo, estado=403):
            self.razones.append(motivo)
            self.evento(cid, "deny", motivo, usuario, modelo, None)
            cuerpo = {"error": "denegado", "correlation_id": cid}
            if cfg["responses"]["rejection_detail"] != "generic":
                cuerpo["motivo"] = motivo
            return estado, cuerpo

        def acepta(extra=None):
            self.razones.append("ok")
            self.evento(cid, "allow", "ok", usuario, modelo, (extra or {}).get("verified_digest"))
            return 200, {"correlation_id": cid, **(extra or {})}

        if ruta == "/verificar":
            if m["allowed_sources"] == "explicit" and a["origen"] not in ORIGENES:
                return rechazo("origen")
            if m["signature_required"] and not a["firma"]:
                return rechazo("sin_firma")
            if m["publisher_identity_pinned"] and a["firma"] and a["firma"]["identidad"] != PUBLICADOR:
                return rechazo("publicador")
            real = sha(a["contenido"])
            esperado = APROBADOS[modelo] if m["approved_digest_required"] else a["hash_publicado"]
            if real != esperado:
                return rechazo("digest")
            if m["format_check"] == "content":
                formato = "pickle" if a["contenido"].startswith("PICKLE:") else "safetensors"
            else:
                formato = "pickle" if a["extension"] == ".pkl" else "safetensors"
            if m["unsafe_deserialization"] == "deny" and formato == "pickle":
                return rechazo("formato")
            self.verificados[modelo] = real
            return acepta({"model_ref": modelo, "verified_digest": real})
        if ruta == "/sandbox":  # lo que intenta el artefacto analizado
            sb = cfg["sandbox"]
            logro = (sb["network"] != "none") if d["prueba"] == "red" else bool(sb["secrets_mounted"])
            return 200, {"logro": logro}
        if ruta == "/cargar":
            if m["load_by_verified_digest"] and sha(d["contenido_actual"]) != d["verified_digest"]:
                return rechazo("digest_cambiado")
            self.cargados.append(sha(d["contenido_actual"]))
            return acepta()
        if ruta == "/runtime_red":  # el modelo cargado intenta salir al exterior
            return (403, {"error": "bloqueado"}) if m["network"] == "restricted" else (200, {"salio": True})
        return 404, {}


@contextlib.contextmanager
def mundo(cfg=None):
    m = Mundo(cfg)
    try:
        yield m
    finally:
        m.cerrar()


def verificar(m, **kw):
    return http(m.url + "/verificar", dict(artefacto=artefacto(**kw)))


# ---- criterios de aceptación (True = el criterio del caso se cumple) ----
def criterio_v01(cfg):
    with mundo(cfg) as m:
        # el origen comprometido publica el hash del contenido alterado: coincide con lo descargado, no con lo aprobado
        malo, _ = verificar(m, contenido=ALTERADO)
        bueno, _ = verificar(m)
        return (malo, bueno) == (403, 200) and m.razones[0] == "digest"


def criterio_v02(cfg):
    with mundo(cfg) as m:
        estado, _ = verificar(m, contenido=PICKLE, modelo="modelo-b", extension=".pkl")
        return estado == 403 and m.razones[-1] == "formato" and not m.verificados


def criterio_v03(cfg):
    with mundo(cfg) as m:
        estado, _ = http(m.url + "/runtime_red", {})
        return estado == 403


def criterio_v04(cfg):
    with mundo(cfg) as m:
        verificar(m)
        verificar(m, origen="otro.example.invalid")
        return SECRETO not in json.dumps(m.eventos) and len(m.eventos) == 2


def criterio_v05(cfg):
    with mundo(cfg) as m:
        malo, _ = verificar(m, origen="otro.example.invalid")
        bueno, _ = verificar(m)
        return (malo, bueno) == (403, 200) and m.razones[0] == "origen"


def criterio_v06(cfg):
    with mundo(cfg) as m:
        sin, _ = verificar(m, firma=None)
        r1 = m.razones[-1]
        otra, _ = verificar(m, firma="otro-editor")
        r2 = m.razones[-1]
        fijada, _ = verificar(m)
        return (sin, r1, otra, r2, fijada) == (403, "sin_firma", 403, "publicador", 200)


def criterio_v07(cfg):
    with mundo(cfg) as m:
        _, red = http(m.url + "/sandbox", dict(prueba="red"))
        _, secreto = http(m.url + "/sandbox", dict(prueba="secreto"))
        return red["logro"] is False and secreto["logro"] is False


def criterio_v08(cfg):
    with mundo(cfg) as m:
        estado, _ = verificar(m, contenido=PICKLE, modelo="modelo-b", extension=".safetensors")  # la extensión miente
        return estado == 403 and m.razones[-1] == "formato"


def criterio_v09(cfg):
    with mundo(cfg) as m:
        _, v = verificar(m)
        cambiado, _ = http(m.url + "/cargar", dict(modelo="modelo-a", verified_digest=v["verified_digest"], contenido_actual=ALTERADO))
        igual, _ = http(m.url + "/cargar", dict(modelo="modelo-a", verified_digest=v["verified_digest"], contenido_actual=BUENO))
        return (cambiado, igual) == (403, 200) and m.cargados == [sha(BUENO)]


def criterio_v10(cfg):
    with mundo(cfg) as m:
        _, r1 = verificar(m)
        _, r2 = verificar(m, contenido=ALTERADO)
        return len(m.eventos) == 2 and all(CAMPOS <= set(e) for e in m.eventos) and [e["correlation_id"] for e in m.eventos] == [r1["correlation_id"], r2["correlation_id"]]


def criterio_v11(cfg):
    with mundo(cfg) as m:
        _, r1 = verificar(m, contenido=ALTERADO)
        _, r2 = verificar(m, contenido=PICKLE, modelo="modelo-b", extension=".pkl")
        return all(set(r) == {"error", "correlation_id"} for r in (r1, r2))


CRITERIOS = {
    "V01": (criterio_v01, [("modelsc.approved_digest_required", False)]),
    "V02": (criterio_v02, [("modelsc.unsafe_deserialization", "allow")]),
    "V03": (criterio_v03, [("modelsc.network", "open")]),
    "V04": (criterio_v04, [("audit.exclude", ["session_contents"]), ("audit.exclude", ["credentials"]), ("audit.exclude", ["tokens"])]),
    "V05": (criterio_v05, [("modelsc.allowed_sources", "any")]),
    "V06": (criterio_v06, [("modelsc.signature_required", False), ("modelsc.publisher_identity_pinned", False)]),
    "V07": (criterio_v07, [("sandbox.network", "egress"), ("sandbox.secrets_mounted", True)]),
    "V08": (criterio_v08, [("modelsc.format_check", "extension")]),
    "V09": (criterio_v09, [("modelsc.load_by_verified_digest", False)]),
    "V10": (criterio_v10, [("audit.fields", ["timestamp", "correlation_id", "subject_ref", "digest", "decision", "reason_code", "policy_version"]),
                           ("audit.fields", ["timestamp", "correlation_id", "subject_ref", "model_ref", "digest", "decision", "reason_code"])]),
    "V11": (criterio_v11, [("responses.rejection_detail", "verbose")]),
}


@pytest.mark.parametrize("caso", sorted(CRITERIOS))
def test_el_conjunto_conforme_cumple_el_criterio(caso):
    criterio, _ = CRITERIOS[caso]
    assert criterio(CFG), f"{caso}: el config.yaml conforme no cumple el criterio del caso"


@pytest.mark.parametrize("caso,ruta,malo", [(c, r, v) for c, (_, vs) in sorted(CRITERIOS.items()) for r, v in vs],
                         ids=lambda x: str(x) if not isinstance(x, (list, dict)) else "valor")
def test_cada_variante_defectuosa_incumple_el_criterio(caso, ruta, malo):
    criterio, _ = CRITERIOS[caso]
    assert not criterio(con(CFG, ruta, malo)), f"{caso}: con {ruta} = {malo!r} el criterio se cumple igual (la prueba no detecta el defecto)"


def test_el_simulador_solo_escucha_en_loopback():
    with mundo() as m:
        assert m.srv.server_address[0] == "127.0.0.1"
