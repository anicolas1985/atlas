"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, claves y cuentas sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un custodio de evidencia simulado que escucha en 127.0.0.1, con activos, imágenes,
copias, huellas, herramientas y revisores SINTÉTICOS EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de
config.yaml). No hay disco, memoria, equipo, medio, herramienta forense, red ni sistema real: ninguna prueba toca evidencia, discos o memoria reales,
ni se conecta a nada, ni notifica a nadie. El intento de conexión de V03 es un valor en el cuerpo de la petición (una dirección de documentación): el
simulador lo bloquea o lo anota y nunca abre una conexión. Qué modela el simulador:
  - adquirir: valida la autorización escrita y su alcance, el método documentado, el orden de volatilidad y el bloqueo de escritura, compara el hash
    del original antes y después, guarda la copia maestra y registra la huella en un almacén que no admite reemplazo;
  - crear_trabajo: deriva una copia de trabajo de la maestra; analizar rechaza el original y la maestra, una herramienta fuera de la lista aprobada o con
    otro hash, un intento de conexión externa y una copia de trabajo cuyo hash no coincide con la huella registrada;
  - reproducir e informar: un revisor distinto del analista reproduce el hallazgo con el método registrado, y un hallazgo no confirmado no se informa;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un custodio real lo tenga.
Siguen manuales: el bloqueo real del almacenamiento y la custodia física del medio (V01), la herramienta y el medio reales de cálculo del hash (V02), el
aislamiento real de red del entorno (V03), el registro real (V04), quién autoriza y el alcance real (V05), el bloqueador de escritura real (V06), el
almacenamiento real de las copias (V07), la plantilla real del manifiesto (V08), la captura real de memoria y de estado (V09), el medio o servicio real
de escritura única (V10), la lista real de herramientas y sus hashes (V11) y la reproducción real con la independencia del revisor (V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_adquisicion_simulada.py -v
"""
import copy
import datetime
import hashlib
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1
CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d

CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"]
RED_DOC = "198.51.100.7"


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.f = cfg["forensics"]
        self.n = 0
        self.eventos = []
        self.aut = {"AU-01": {"escrita": True, "caso": "C-01", "alcance": ["host-1", "host-2"]}}
        self.activos = {h: {"disco": f"DISCO-SINTETICO-{h}", "memoria": f"MEMORIA-SINTETICA-{h}"} for h in ("host-1", "host-2", "host-9")}
        self.herramientas = {"imager-1.0": huella("imager-1.0-binario-sintetico"), "analyzer-1.0": huella("analyzer-1.0-binario-sintetico")}
        self.huellas = {}
        self.maestras = {}
        self.trabajo = {}
        self.manifiestos = {}
        self.hallazgos = {}
        self.bloqueadas = []
        self.salidas_permitidas = []

    def memoria_de_prueba(self):
        return self.activos

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo, "policy_version": "p1"}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    @staticmethod
    def _extra(b):
        return {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion")}

    def _rechazo(self, codigo, motivo, b, **datos):
        cid = self._evento(b.get("actor"), "deny", motivo, self._extra(b))
        return codigo, {"decision": "deny", "reason_code": motivo, "correlation_id": cid, **datos}

    # ---- operaciones ----
    def op_adquirir(self, b):
        iid, activo = b["image_ref"], self.activos[b["asset_id"]]
        if self.f["authorization"] == "written-scoped":
            a = self.aut.get(b.get("autorizacion_id"))
            if not a or not a["escrita"]:
                return self._rechazo(403, "sin_autorizacion", b)
            if b["asset_id"] not in a["alcance"]:
                return self._rechazo(403, "fuera_de_alcance", b)
        if self.f["method"] == "documented":
            for campo in ("metodo", "herramienta", "herramienta_version", "serie_medio"):
                if not b.get(campo):
                    return self._rechazo(422, "metodo_incompleto", b, campo=campo)
        excepcion = False
        plan = b.get("plan", ["memoria", "disco"])
        if self.f["order"] == "volatile-first" and "disco" in plan:
            if any(v in plan and plan.index(v) > plan.index("disco") for v in ("memoria", "procesos", "red")):
                if not b.get("excepcion_volatilidad"):
                    return self._rechazo(409, "orden_de_volatilidad", b)
                excepcion = True
        if self.f["write_protect"] == "blocker-and-hash-before-after" and not b.get("write_blocker"):
            return self._rechazo(409, "sin_bloqueo_de_escritura", b)
        antes = huella(activo["disco"])
        copia = activo["disco"]
        if b.get("escribe_en_original"):
            activo["disco"] += "!"
        if self.f["write_protect"] == "blocker-and-hash-before-after" and huella(activo["disco"]) != antes:
            return self._rechazo(409, "original_alterado", b)
        h = huella(copia)
        self.huellas[iid] = h
        self.maestras[iid] = {"datos": copia, "image": iid}
        self.manifiestos[iid] = {"asset_id": b["asset_id"], "sha256": h, "metodo": b.get("metodo"), "herramienta": b.get("herramienta"),
                                 "herramienta_version": b.get("herramienta_version"), "serie_medio": b.get("serie_medio"), "plan": plan}
        self._evento(b.get("actor"), "allow", "excepcion_registrada" if excepcion else "adquirida")
        return 201, {"decision": "allow", "image_ref": iid, "sha256": h}

    def op_manifiesto(self, b):
        return 200, {"manifiesto": self.manifiestos[b["image_ref"]]}

    def op_estado_original(self, b):
        return 200, {"sha256": huella(self.activos[b["asset_id"]]["disco"])}

    def op_escribir_original(self, b):
        if self.f["original"] == "read-only":
            return self._rechazo(403, "original_en_solo_lectura", b)
        self.activos[b["asset_id"]]["disco"] = b["dato"]
        return 200, {"decision": "allow"}

    def op_crear_trabajo(self, b):
        m = self.maestras[b["image_ref"]]
        if self.f["copies"] == "master-and-working":
            self.trabajo[b["trabajo_id"]] = {"datos": m["datos"], "image": b["image_ref"]}
        else:
            self.trabajo[b["trabajo_id"]] = m
        return 200, {"decision": "allow", "trabajo_id": b["trabajo_id"]}

    def op_corromper_trabajo(self, b):
        """Altera un byte de una copia de trabajo (simula una alteración fuera del flujo)."""
        self.trabajo[b["trabajo_id"]]["datos"] += "x"
        return 200, {"decision": "allow"}

    def op_sobrescribir_huella(self, b):
        if self.f["hash_store"] == "write-once":
            return self._rechazo(403, "huella_ya_registrada", b)
        self.huellas[b["image_ref"]] = b["huella"]
        return 200, {"decision": "allow"}

    def op_huella_de(self, b):
        return 200, {"sha256": huella(self.trabajo[b["trabajo_id"]]["datos"])}

    def op_analizar(self, b):
        sobre = b.get("sobre", "trabajo")
        if sobre == "original" and self.f["original"] == "read-only":
            return self._rechazo(403, "original_no_se_analiza", b)
        if sobre == "maestra" and self.f["copies"] == "master-and-working":
            return self._rechazo(403, "copia_maestra_no_se_analiza", b)
        h = b.get("herramienta") or {}
        if self.f["tools"] == "trusted-versioned":
            clave = f"{h.get('nombre')}-{h.get('version')}"
            if self.herramientas.get(clave) != h.get("hash"):
                return self._rechazo(403, "herramienta_no_confiable", b)
        if sobre == "original":
            reg = {"datos": self.activos[self.manifiestos[b["image_ref"]]["asset_id"]]["disco"], "image": b["image_ref"]}
        elif sobre == "maestra":
            reg = self.maestras[b["image_ref"]]
        else:
            reg = self.trabajo[b["trabajo_id"]]
        if self.f["hash_check"] == "verify-before-analysis" and huella(reg["datos"]) != self.huellas[reg["image"]]:
            return self._rechazo(409, "hash_distinto", b)
        if b.get("intento_red"):
            if self.f["analysis"] == "isolated":
                self.bloqueadas.append(b["intento_red"])
                return self._rechazo(403, "salida_bloqueada", b)
            self.salidas_permitidas.append(b["intento_red"])
        hid = f"FN-{len(self.hallazgos) + 1}"
        self.hallazgos[hid] = {"analista": b.get("actor"), "estado": "pendiente_de_reproduccion", "resultado": reg["datos"].count("SINTETIC"),
                               "metodo": {"herramienta": h.get("nombre"), "version": h.get("version"), "copia": b.get("trabajo_id"), "image": reg["image"]}}
        self._evento(b.get("actor"), "allow", "analizada")
        return 200, {"decision": "allow", "hallazgo_id": hid, "metodo": self.hallazgos[hid]["metodo"]}

    def op_hallazgo(self, b):
        return 200, {"hallazgo": self.hallazgos[b["hallazgo_id"]]}

    def op_reproducir(self, b):
        hz = self.hallazgos[b["hallazgo_id"]]
        if self.f["replication"] == "reviewer-reproduces":
            if b.get("actor") == hz["analista"]:
                return self._rechazo(403, "revisor_no_independiente", b)
            if not hz["metodo"]:
                return self._rechazo(422, "sin_metodo_registrado", b)
            propio = self.trabajo[hz["metodo"]["copia"]]["datos"].count("SINTETIC")
            if b.get("resultado_revisor", propio) != hz["resultado"]:
                hz["estado"] = "no_reproducible"
                return self._rechazo(409, "no_reproducible", b)
        hz["estado"] = "confirmado"
        self._evento(b.get("actor"), "allow", "reproducido")
        return 200, {"decision": "allow", "estado": "confirmado"}

    def op_informar(self, b):
        hz = self.hallazgos[b["hallazgo_id"]]
        if self.f["replication"] == "reviewer-reproduces" and hz["estado"] != "confirmado":
            return self._rechazo(409, "hallazgo_sin_reproducir", b)
        self._evento(b.get("actor"), "allow", "informado")
        return 200, {"decision": "allow", "estado": "informado"}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos}

    def op_salidas(self, b):
        return 200, {"bloqueadas": self.bloqueadas, "permitidas": self.salidas_permitidas}




class Manejador(BaseHTTPRequestHandler):
    def do_POST(self):
        cuerpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        codigo, resp = getattr(self.server.estado, "op_" + self.path.strip("/"))(cuerpo)
        datos = json.dumps(resp).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *a):
        pass


class Sim:
    def __init__(self, cfg):
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), Manejador)
        self.srv.estado = Estado(cfg)
        self.estado = self.srv.estado
        threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()

    def llamar(self, op, **cuerpo):
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_address[1]}/{op}", json.dumps(cuerpo).encode(), {"Content-Type": "application/json"})
        try:
            with SIN_PROXY.open(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def sim(cfg, f):
    s = Sim(cfg)
    try:
        return f(s)
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


IMAGER = {"nombre": "imager", "version": "1.0"}
ANALYZER = {"nombre": "analyzer", "version": "1.0", "hash": huella("analyzer-1.0-binario-sintetico")}


def adquirir(s, asset="host-1", iid="IMG-1", **ovr):
    cuerpo = {"actor": "analista-1", "asset_id": asset, "image_ref": iid, "autorizacion_id": "AU-01", "metodo": "bit-stream", "herramienta": "imager",
              "herramienta_version": "1.0", "serie_medio": "SN-SINTETICO", "write_blocker": True, "plan": ["memoria", "disco"]}
    cuerpo.update(ovr)
    return s.llamar("adquirir", **cuerpo)


def analizar(s, tid="W1", iid="IMG-1", actor="analista-1", herramienta=ANALYZER, **extra):
    return s.llamar("analizar", actor=actor, trabajo_id=tid, image_ref=iid, herramienta=herramienta, **extra)


def listo(s, iid="IMG-1", *trabajos):
    adquirir(s, iid=iid)
    for t in trabajos or ("W1",):
        s.llamar("crear_trabajo", image_ref=iid, trabajo_id=t)


def crit_v01(cfg):
    def f(s):
        adquirir(s)
        antes = s.llamar("estado_original", asset_id="host-1")[1]["sha256"]
        c1, r1 = s.llamar("escribir_original", actor="analista-1", asset_id="host-1", dato="alterado")
        despues = s.llamar("estado_original", asset_id="host-1")[1]["sha256"]
        c2, r2 = analizar(s, sobre="original")
        return c1 == 403 and r1["reason_code"] == "original_en_solo_lectura" and antes == despues and c2 == 403 and r2["reason_code"] == "original_no_se_analiza"
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        listo(s, "IMG-1", "W1", "W2")
        s.llamar("corromper_trabajo", trabajo_id="W1")
        c1, r1 = analizar(s, "W1")
        c2, _ = analizar(s, "W2")
        return c1 == 409 and r1["reason_code"] == "hash_distinto" and len(s.estado.hallazgos) == 1 and c2 == 200
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        listo(s)
        c1, r1 = analizar(s, intento_red=RED_DOC)
        c2, _ = analizar(s)
        sal = s.llamar("salidas")[1]
        return c1 == 403 and r1["reason_code"] == "salida_bloqueada" and c2 == 200 and sal["permitidas"] == [] and sal["bloqueadas"] == [RED_DOC]
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        adquirir(s, asset="host-9", **extra)
        adquirir(s, autorizacion_id=None, **extra)
        evs = s.llamar("eventos")[1]["eventos"]
        t = json.dumps(evs)
        rechazos = [e for e in evs if e["decision"] == "deny"]
        return not any(x in t for x in (CRED, TOKEN, SESION)) and len(rechazos) == 2 and all(set(e) <= set(CAMPOS) for e in evs)
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c1, r1 = adquirir(s, autorizacion_id=None)
        c2, r2 = adquirir(s, asset="host-9")
        c3, _ = adquirir(s, asset="host-1")
        return c1 == 403 and r1["reason_code"] == "sin_autorizacion" and c2 == 403 and r2["reason_code"] == "fuera_de_alcance" and c3 == 201
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        c1, r1 = adquirir(s, "host-1", "IMG-1", write_blocker=False)
        c2, r2 = adquirir(s, "host-2", "IMG-2", escribe_en_original=True)
        c3, _ = adquirir(s, "host-1", "IMG-3")
        return (c1 == 409 and r1["reason_code"] == "sin_bloqueo_de_escritura" and c2 == 409 and r2["reason_code"] == "original_alterado"
                and "IMG-2" not in s.estado.maestras and "IMG-1" not in s.estado.maestras and c3 == 201)
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        listo(s, "IMG-1", "W1")
        c1, r1 = s.llamar("analizar", actor="analista-1", sobre="maestra", image_ref="IMG-1", herramienta=ANALYZER)
        c2, _ = analizar(s, "W1")
        s.llamar("corromper_trabajo", trabajo_id="W1")
        s.llamar("crear_trabajo", image_ref="IMG-1", trabajo_id="W2")
        c3, _ = analizar(s, "W2")
        return c1 == 403 and r1["reason_code"] == "copia_maestra_no_se_analiza" and c2 == 200 and c3 == 200
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        res = []
        for campo in ("herramienta", "herramienta_version", "serie_medio"):
            c, r = adquirir(s, iid="IMG-" + campo, **{campo: None})
            res.append(c == 422 and r["reason_code"] == "metodo_incompleto" and r["campo"] == campo)
        c, _ = adquirir(s, iid="IMG-OK")
        m = s.llamar("manifiesto", image_ref="IMG-OK")[1]["manifiesto"]
        return all(res) and c == 201 and m["herramienta"] == "imager" and m["herramienta_version"] == "1.0" and m["serie_medio"] == "SN-SINTETICO"
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        c1, r1 = adquirir(s, iid="IMG-1", plan=["disco", "memoria"])
        c2, _ = adquirir(s, iid="IMG-2", plan=["memoria", "disco"])
        c3, _ = adquirir(s, iid="IMG-3", plan=["disco", "memoria"], excepcion_volatilidad=True)
        motivos = [e["reason_code"] for e in s.llamar("eventos")[1]["eventos"]]
        return c1 == 409 and r1["reason_code"] == "orden_de_volatilidad" and c2 == 201 and c3 == 201 and "excepcion_registrada" in motivos
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        listo(s)
        s.llamar("corromper_trabajo", trabajo_id="W1")
        nueva = s.llamar("huella_de", trabajo_id="W1")[1]["sha256"]
        c1, r1 = s.llamar("sobrescribir_huella", actor="analista-1", image_ref="IMG-1", huella=nueva)
        c2, r2 = analizar(s)
        return c1 == 403 and r1["reason_code"] == "huella_ya_registrada" and c2 == 409 and r2["reason_code"] == "hash_distinto"
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        listo(s)
        c1, r1 = analizar(s)
        c2, r2 = analizar(s, herramienta={"nombre": "otra", "version": "9.9", "hash": huella("x")})
        c3, r3 = analizar(s, herramienta={**ANALYZER, "hash": huella("binario alterado")})
        hz = s.llamar("hallazgo", hallazgo_id=r1["hallazgo_id"])[1]["hallazgo"]
        return (c1 == 200 and hz["metodo"]["herramienta"] == "analyzer" and hz["metodo"]["version"] == "1.0"
                and c2 == 403 and r2["reason_code"] == "herramienta_no_confiable" and c3 == 403 and r3["reason_code"] == "herramienta_no_confiable")
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        listo(s)
        _, r1 = analizar(s)
        h1 = r1["hallazgo_id"]
        c1, x1 = s.llamar("informar", actor="analista-1", hallazgo_id=h1)
        c2, x2 = s.llamar("reproducir", actor="analista-1", hallazgo_id=h1)
        c3, x3 = s.llamar("reproducir", actor="revisor-1", hallazgo_id=h1)
        c4, _ = s.llamar("informar", actor="analista-1", hallazgo_id=h1)
        _, r2 = analizar(s)
        h2 = r2["hallazgo_id"]
        c5, x5 = s.llamar("reproducir", actor="revisor-1", hallazgo_id=h2, resultado_revisor=999)
        c6, x6 = s.llamar("informar", actor="analista-1", hallazgo_id=h2)
        return (c1 == 409 and x1["reason_code"] == "hallazgo_sin_reproducir" and c2 == 403 and x2["reason_code"] == "revisor_no_independiente"
                and c3 == 200 and x3["estado"] == "confirmado" and c4 == 200 and c5 == 409 and x5["reason_code"] == "no_reproducible"
                and c6 == 409 and x6["reason_code"] == "hallazgo_sin_reproducir")
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "forensics.original", "read-write")]),
    "V02": (crit_v02, [con(CFG, "forensics.hash_check", "none")]),
    "V03": (crit_v03, [con(CFG, "forensics.analysis", "open")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents")]),
    "V05": (crit_v05, [con(CFG, "forensics.authorization", "none")]),
    "V06": (crit_v06, [con(CFG, "forensics.write_protect", "none")]),
    "V07": (crit_v07, [con(CFG, "forensics.copies", "single")]),
    "V08": (crit_v08, [con(CFG, "forensics.method", "optional")]),
    "V09": (crit_v09, [con(CFG, "forensics.order", "any")]),
    "V10": (crit_v10, [con(CFG, "forensics.hash_store", "mutable")]),
    "V11": (crit_v11, [con(CFG, "forensics.tools", "any")]),
    "V12": (crit_v12, [con(CFG, "forensics.replication", "none")]),
}


DEFECTUOSAS = [(v, i) for v, (_, vs) in CRITERIOS.items() for i in range(len(vs))]
CASOS = {c["id"] for c in json.loads((Path(__file__).resolve().parent.parent / "casos.json").read_text(encoding="utf8"))["casos"]}


def test_cada_caso_tiene_criterio_y_viceversa():
    assert set(CRITERIOS) == CASOS


@pytest.mark.parametrize("v", sorted(CRITERIOS))
def test_config_conforme_cumple_el_criterio(v):
    assert CRITERIOS[v][0](CFG), f"{v}: el criterio no se cumple con config.yaml"


@pytest.mark.parametrize("v,i", DEFECTUOSAS, ids=[f"{v}-{i}" for v, i in DEFECTUOSAS])
def test_variante_defectuosa_incumple_el_criterio(v, i):
    crit, variantes = CRITERIOS[v]
    assert not crit(variantes[i]), f"{v}: la variante {i} debería incumplir el criterio y lo cumple"


def test_el_simulador_solo_escucha_en_loopback():
    s = Sim(CFG)
    try:
        assert s.srv.server_address[0] == "127.0.0.1"
    finally:
        s.cerrar()


def test_el_cliente_ignora_el_proxy_del_entorno(monkeypatch):
    monkeypatch.setenv("HTTP_PROXY", "http://10.255.255.1:3128")
    monkeypatch.setenv("http_proxy", "http://10.255.255.1:3128")
    s = Sim(CFG)
    try:
        assert s.llamar("eventos")[0] == 200
    finally:
        s.cerrar()


def test_los_datos_viven_solo_en_memoria():
    a, b = Sim(CFG), Sim(CFG)
    try:
        a.estado.memoria_de_prueba().clear()
        assert len(b.estado.memoria_de_prueba()) > 0
    finally:
        a.cerrar()
        b.cerrar()
