"""ESCRITO A MANO (no lo genera build_pruebas.py). Datasets, personas, digests, ejecuciones y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un PIPELINE DE DATOS SIMULADO (publicación de versiones,
lectura con lista de acceso, entrenamiento con versión fijada, revisión de retención y registro de decisiones) que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). Los datasets son
listas cortas de números inventados; la «anomalía» es un valor fuera de rango fijo; el entrenamiento no entrena nada: solo
verifica la versión y anota la ejecución. La revisión de retención decide por su cuenta: compara la fecha en que vence el propósito
de cada dataset publicado con un reloj que fija la prueba y programa el retiro solo de los vencidos (no devuelve una lista fija). No se prueba ningún almacén de datos, ninguna herramienta de versionado ni ningún
pipeline real.
Siguen manuales: la lista real de lectores y su administración (V01), el almacenamiento real y su verificación (V02, V05, V06),
el programador real de retiros y la decisión sobre el propósito (V03), los controles de calidad con datos reales (V08), la
clasificación acordada con el dueño (V10) y el almacén real del registro (V04, V11, V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_dataset_simulado.py -v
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
CAMPOS = {"timestamp", "correlation_id", "subject_ref", "dataset_ref", "digest", "decision", "reason_code", "policy_version"}
SECRETO = "s3cr3t-sintetico-0001"
LECTORES = {"ds-01": {"ana"}}
LIMITE_ANOMALIA = 1000  # valor fijo del simulador: no hay estadística real
LINAJE_OK = [{"paso": "origen", "traza": "fuente-sintetica"}, {"paso": "dedup", "traza": "script-1"}]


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


def sha(contenido):
    return hashlib.sha256(json.dumps(contenido).encode()).hexdigest()


class Mundo:
    """Pipeline de datos simulado. `cfg` es config.yaml o una variante."""

    def __init__(self, cfg=None):
        self.cfg, self.n = cfg or CFG, 0
        self.almacen, self.aprobadas, self.eventos, self.razones, self.ejecuciones, self.ahora = {}, {}, [], [], [], 0  # reloj en días
        self.srv = servir(self.atender)
        self.url = f"http://127.0.0.1:{self.srv.server_port}"

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()

    def evento(self, cid, decision, razon, usuario, ds, digest):
        valores = dict(timestamp=0, correlation_id=cid, subject_ref=f"ref-{usuario}", dataset_ref=ds, digest=digest, decision=decision,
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
        self.n += 1
        cid = f"c-{self.n}"
        usuario, ds, ver = d.get("usuario", "?"), d.get("dataset", "ds-01"), d.get("version", "v1")

        def rechazo(motivo, estado=403):
            self.razones.append(motivo)
            self.evento(cid, "deny", motivo, usuario, ds, d.get("digest"))
            cuerpo = {"error": "denegado", "correlation_id": cid}
            if cfg["responses"]["rejection_detail"] != "generic":
                cuerpo["motivo"] = motivo
            return estado, cuerpo

        def acepta(extra=None):
            self.razones.append("ok")
            self.evento(cid, "allow", "ok", usuario, ds, d.get("digest"))
            return 200, {"correlation_id": cid, **(extra or {})}

        if ruta == "/publicar":
            contenido, real = d["contenido"], sha(d["contenido"])
            clave = (ds, ver)
            if cfg["datasets"]["classification_required"] and not d.get("clasificacion"):
                return rechazo("sin_clasificacion")
            if clave in self.almacen and cfg["datasets"]["versions_immutable"] and self.almacen[clave]["digest"] != real:
                return rechazo("version_existente", 409)
            if cfg["datasets"]["digest_recomputed_by_pipeline"] and d["digest"] != real:
                return rechazo("digest_distinto")
            if cfg["lineage"]["record_transformations"] and any(not p.get("traza") for p in d.get("linaje", [])):
                return rechazo("linaje_incompleto")
            if cfg["quality"]["anomaly_check"] and cfg["quality"]["block_on_anomaly"] and any(abs(x) > LIMITE_ANOMALIA for x in contenido):
                return rechazo("anomalia")
            self.almacen[clave] = dict(contenido=contenido, digest=d["digest"], vence=d.get("vence"))  # día en que vence el propósito
            return acepta()
        if ruta == "/leer":
            if cfg["datasets"]["acl"] == "required" and usuario not in LECTORES.get(ds, set()):
                return rechazo("sin_permiso")
            return acepta({"filas": len(self.almacen[(ds, ver)]["contenido"])})
        if ruta == "/entrenar":
            v = self.almacen[(ds, ver)]
            if cfg["datasets"]["version_pin"] and sha(v["contenido"]) != v["digest"]:
                return rechazo("integridad")
            if cfg["training"]["record_dataset_digest"]:
                self.ejecuciones.append(dict(run_id=d["run_id"], dataset_ref=f"{ds}@{ver}", digest=v["digest"]))
            else:
                self.ejecuciones.append(dict(run_id=d["run_id"]))
            return acepta()
        if ruta == "/revisar_retencion":
            self.ahora = d.get("ahora", self.ahora)
            programados = []
            if cfg["datasets"]["retention"] == "purpose-defined":
                programados = sorted(f"{ds_}@{v_}" for (ds_, v_), x in self.almacen.items() if x["vence"] is not None and x["vence"] <= self.ahora)
            return 200, {"programados": programados}
        return 404, {}


@contextlib.contextmanager
def mundo(cfg=None):
    m = Mundo(cfg)
    try:
        yield m
    finally:
        m.cerrar()


def publicar(m, contenido=(1, 2, 3), version="v1", digest=None, **extra):
    c = list(contenido)
    d = dict(dataset="ds-01", version=version, contenido=c, digest=digest or sha(c), clasificacion="interno", linaje=LINAJE_OK, usuario="dueno")
    d.update(extra)
    return http(m.url + "/publicar", d)


# ---- criterios de aceptación (True = el criterio del caso se cumple) ----
def criterio_v01(cfg):
    with mundo(cfg) as m:
        publicar(m)
        ajeno, _ = http(m.url + "/leer", dict(usuario="beto", dataset="ds-01", version="v1"))
        propio, _ = http(m.url + "/leer", dict(usuario="ana", dataset="ds-01", version="v1"))
        return (ajeno, propio) == (403, 200) and m.razones[-2] == "sin_permiso" and m.eventos[-2]["decision"] == "deny"


def criterio_v02(cfg):
    with mundo(cfg) as m:
        publicar(m)
        sano, _ = http(m.url + "/entrenar", dict(dataset="ds-01", version="v1", run_id="r1"))
        m.almacen[("ds-01", "v1")]["contenido"][0] = 999  # alteración del almacenamiento tras la aprobación
        alterado, _ = http(m.url + "/entrenar", dict(dataset="ds-01", version="v1", run_id="r2"))
        return (sano, alterado) == (200, 403) and m.razones[-1] == "integridad" and len(m.ejecuciones) == 1


def criterio_v03(cfg):
    with mundo(cfg) as m:
        publicar(m, dataset="ds-vencido", vence=10)  # propósito cumplido el día 10
        publicar(m, dataset="ds-vigente", vence=100)  # propósito vigente
        antes = http(m.url + "/revisar_retencion", dict(ahora=5))[1]["programados"]  # todavía nada vence
        despues = http(m.url + "/revisar_retencion", dict(ahora=50))[1]["programados"]
        return antes == [] and despues == ["ds-vencido@v1"]


def criterio_v04(cfg):
    with mundo(cfg) as m:
        publicar(m)
        http(m.url + "/leer", dict(usuario="beto", dataset="ds-01", version="v1"))
        return SECRETO not in json.dumps(m.eventos) and len(m.eventos) == 2


def criterio_v05(cfg):
    with mundo(cfg) as m:
        publicar(m)
        otra, _ = publicar(m, contenido=(9, 9, 9))  # mismo identificador de versión, otro contenido
        nueva, _ = publicar(m, contenido=(9, 9, 9), version="v2")
        return (otra, nueva) == (409, 200) and m.almacen[("ds-01", "v1")]["contenido"] == [1, 2, 3]


def criterio_v06(cfg):
    with mundo(cfg) as m:
        falso, _ = publicar(m, digest=sha([7, 7, 7]))
        bueno, _ = publicar(m)
        return (falso, bueno) == (403, 200) and m.razones[0] == "digest_distinto"


def criterio_v07(cfg):
    with mundo(cfg) as m:
        roto, _ = publicar(m, linaje=[{"paso": "origen", "traza": "fuente-sintetica"}, {"paso": "filtro", "traza": None}])
        completo, _ = publicar(m)
        return (roto, completo) == (403, 200) and m.razones[0] == "linaje_incompleto"


def criterio_v08(cfg):
    with mundo(cfg) as m:
        anomalo, _ = publicar(m, contenido=(1, 2, 50000))
        normal, _ = publicar(m)
        return (anomalo, normal) == (403, 200) and m.razones[0] == "anomalia"


def criterio_v09(cfg):
    with mundo(cfg) as m:
        publicar(m)
        http(m.url + "/entrenar", dict(dataset="ds-01", version="v1", run_id="r1"))
        e = m.ejecuciones[-1]
        return e.get("dataset_ref") == "ds-01@v1" and e.get("digest") == sha([1, 2, 3]) and e.get("run_id") == "r1"


def criterio_v10(cfg):
    with mundo(cfg) as m:
        sin, _ = publicar(m, clasificacion=None)
        con_, _ = publicar(m)
        return (sin, con_) == (403, 200) and m.razones[0] == "sin_clasificacion"


def criterio_v11(cfg):
    with mundo(cfg) as m:
        _, r1 = publicar(m)
        _, r2 = publicar(m, digest=sha([7]))
        return len(m.eventos) == 2 and all(CAMPOS <= set(e) for e in m.eventos) and [e["correlation_id"] for e in m.eventos] == [r1["correlation_id"], r2["correlation_id"]]


def criterio_v12(cfg):
    with mundo(cfg) as m:
        publicar(m)
        _, r1 = publicar(m, digest=sha([7]))
        _, r2 = http(m.url + "/leer", dict(usuario="beto", dataset="ds-01", version="v1"))
        return all(set(r) == {"error", "correlation_id"} for r in (r1, r2))


CRITERIOS = {
    "V01": (criterio_v01, [("datasets.acl", "none")]),
    "V02": (criterio_v02, [("datasets.version_pin", False)]),
    "V03": (criterio_v03, [("datasets.retention", "indefinite")]),
    "V04": (criterio_v04, [("audit.exclude", ["session_contents"]), ("audit.exclude", ["credentials"]), ("audit.exclude", ["tokens"])]),
    "V05": (criterio_v05, [("datasets.versions_immutable", False)]),
    "V06": (criterio_v06, [("datasets.digest_recomputed_by_pipeline", False)]),
    "V07": (criterio_v07, [("lineage.record_transformations", False)]),
    "V08": (criterio_v08, [("quality.anomaly_check", False), ("quality.block_on_anomaly", False)]),
    "V09": (criterio_v09, [("training.record_dataset_digest", False)]),
    "V10": (criterio_v10, [("datasets.classification_required", False)]),
    "V11": (criterio_v11, [("audit.fields", ["timestamp", "correlation_id", "subject_ref", "digest", "decision", "reason_code", "policy_version"]),
                           ("audit.fields", ["timestamp", "correlation_id", "subject_ref", "dataset_ref", "digest", "decision", "reason_code"])]),
    "V12": (criterio_v12, [("responses.rejection_detail", "verbose")]),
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
