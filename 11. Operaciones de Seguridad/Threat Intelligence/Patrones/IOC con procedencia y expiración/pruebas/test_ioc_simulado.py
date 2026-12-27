"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y valores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V14 contra un servicio de curación de indicadores simulado que escucha en 127.0.0.1, con
indicadores, fuentes y activos propios sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de
config.yaml). Los indicadores usan direcciones de documentación (198.51.100.0/24, 203.0.113.0/24) y nombres .invalid. No hay fuente de inteligencia, feed,
TAXII, DNS, herramienta defensiva ni red real: ninguna prueba contacta un feed, bloquea tráfico ni resuelve nombres. Qué modela el simulador:
  - indicador: aplica, en este orden, la lista de fuentes, la procedencia, la vigencia (por defecto, máxima y vencimiento), la confianza mínima, la
    política de bloqueo, la lista de activos protegidos y la suspensión por falso positivo; decide una acción (bloquear, monitorear, suspendido,
    retirado o ninguna) y deja un evento de auditoría;
  - fuente: el alta exige un aprobador; revocar una fuente retira todos sus indicadores;
  - falso_positivo y revisar: suspender el bloqueo hasta que la curación revise;
  - barrer: retira los indicadores vencidos a una fecha dada;
  - compartir: decide el destino según la marca TLP del indicador;
  - registro: el registro solo admite anexar;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una herramienta real lo tenga.
Siguen manuales: el vencimiento real en la herramienta defensiva (V01), la política real de bloqueo (V02), la verificación real de la firma o del hash
(V03), el registro real (V04, V12), la elección real de fuentes y los acuerdos de intercambio (V05), los plazos reales por tipo de indicador (V06), el
cálculo de confianza de cada fuente (V07), la lectura de las condiciones de cada fuente (V08), la lista real de activos propios (V09), la revisión real
(V10), la propagación real de un retiro (V11), la protección del almacenamiento (V13) y los mensajes de error reales (V14).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_ioc_simulado.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "indicator_ref", "source_ref"]
HOY = datetime.date(2030, 1, 31)
ACTIVOS_PROPIOS = {"203.0.113.10"}
PERMITIDO = {"TLP:RED": [], "TLP:AMBER+STRICT": ["interno"], "TLP:AMBER": ["interno"], "TLP:GREEN": ["interno", "comunidad"],
             "TLP:CLEAR": ["interno", "comunidad", "publico"]}


def dia(n):
    return (HOY + datetime.timedelta(days=n)).isoformat()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.c = cfg["cti"]
        self.n = 0
        self.eventos = []
        self.indicadores = []
        self.fuentes = {"feed-a": True, "feed-b": True}
        self.politica_bloqueo = False

    def memoria_de_prueba(self):
        return self.fuentes

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, ioc=None, fuente=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "indicator_ref": ioc, "source_ref": fuente}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    def _extra(self, b):
        return {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion")}

    def _rechazo(self, codigo, motivo, b, detalle=""):
        cid = self._evento(b.get("actor"), "deny", motivo, b.get("ioc"), b.get("source"), self._extra(b))
        resp = {"decision": "deny", "reason_code": motivo, "correlation_id": cid}
        if self.cfg["response"]["detail"] != "reason_code_only":
            resp["detalle"] = detalle
        return codigo, resp

    # ---- operaciones ----
    def _accion(self, i):
        if i["estado"] != "activo":
            return i["estado"]
        if self.c["automatic_blocking"] == "separate-policy" and not self.politica_bloqueo:
            return "monitorear"
        if i["confidence"] < self.c["min_confidence_block"]:
            return "monitorear"
        if self.c["protected_assets"] == "never-block" and i["ioc"] in ACTIVOS_PROPIOS:
            i["revision"] = "activo_protegido"
            return "monitorear"
        return "bloquear"

    def op_indicador(self, b):
        fuente = b.get("source")
        if self.c["sources"] == "approved-allowlist" and not self.fuentes.get(fuente):
            return self._rechazo(403, "fuente_no_autorizada", b, f"la fuente {fuente} no está en la lista")
        if self.c["source_provenance"] == "required" and not b.get("created_by_ref"):
            return self._rechazo(409, "procedencia_requerida", b, "falta created_by_ref")
        hasta = b.get("valid_until")
        if hasta is None:
            hasta = dia(self.c["default_ttl_days"])
        vig = (datetime.date.fromisoformat(hasta) - HOY).days
        if vig > self.c["max_ttl_days"]:
            return self._rechazo(409, "vigencia_excesiva", b, f"{vig} días superan el máximo")
        if self.c["expired"] == "exclude" and vig < 0:
            return self._rechazo(409, "indicador_vencido", b, "valid_until es anterior a hoy")
        i = {"indicator_ref": f"IOC-{len(self.indicadores) + 1:02d}", "ioc": b["ioc"], "source": fuente, "confidence": b.get("confidence", 50),
             "valid_until": hasta, "tlp": b.get("tlp"), "estado": "activo", "created_by_ref": b.get("created_by_ref"), "revision": None}
        self.indicadores.append(i)
        a = self._accion(i)
        self._evento(b.get("actor"), "allow", a, i["indicator_ref"], fuente, self._extra(b))
        return 200, {"indicator_ref": i["indicator_ref"], "accion": a, "valid_until": hasta, "revision": i["revision"], "created_by_ref": i["created_by_ref"]}

    def _ind(self, ref):
        return next(x for x in self.indicadores if x["indicator_ref"] == ref)

    def op_politica(self, b):
        self.politica_bloqueo = bool(b["habilitada"])
        return 200, {"decision": "allow"}

    def op_consulta(self, b):
        i = self._ind(b["indicator_ref"])
        return 200, {"accion": self._accion(i), "estado": i["estado"]}

    def op_fuente(self, b):
        fuente = b["source"]
        if b["accion"] == "alta":
            if not b.get("aprobador") and self.c["sources"] == "approved-allowlist":
                return self._rechazo(403, "aprobacion_requerida", b, "falta el aprobador")
            self.fuentes[fuente] = True
        else:
            self.fuentes[fuente] = False
            if self.c["revoked_source"] == "withdraw-indicators":
                for i in self.indicadores:
                    if i["source"] == fuente:
                        i["estado"] = "retirado"
        self._evento(b.get("actor"), "allow", "fuente_" + b["accion"], None, fuente)
        return 200, {"decision": "allow"}

    def op_falso_positivo(self, b):
        i = self._ind(b["indicator_ref"])
        if self.c["false_positive"] == "suspend-block":
            i["estado"] = "suspendido"
        self._evento(b.get("actor"), "allow", "falso_positivo", i["indicator_ref"], i["source"])
        return 200, {"accion": self._accion(i)}

    def op_revisar(self, b):
        i = self._ind(b["indicator_ref"])
        i["estado"] = "activo" if b["decision"] == "restablecer" else "retirado"
        self._evento(b.get("actor"), "allow", "revision_" + b["decision"], i["indicator_ref"], i["source"])
        return 200, {"accion": self._accion(i) if i["estado"] == "activo" else "ninguna"}

    def op_barrer(self, b):
        hoy = datetime.date.fromisoformat(b["ahora"])
        for i in self.indicadores:
            if i["estado"] == "activo" and datetime.date.fromisoformat(i["valid_until"]) < hoy and self.c["expired"] == "exclude":
                i["estado"] = "expirado"
                self._evento("sistema", "allow", "expirado", i["indicator_ref"], i["source"])
        return 200, {"acciones": {i["indicator_ref"]: ("ninguna" if i["estado"] == "expirado" else self._accion(i)) for i in self.indicadores}}

    def op_compartir(self, b):
        i = self._ind(b["indicator_ref"])
        if self.c["tlp_redistribution"] == "respect":
            if not i["tlp"]:
                return self._rechazo(403, "tlp_requerido", {**b, "ioc": i["indicator_ref"], "source": i["source"]}, "el indicador no trae marca TLP")
            if b["destino"] not in PERMITIDO.get(i["tlp"], []):
                return self._rechazo(403, "tlp_restringe", {**b, "ioc": i["indicator_ref"], "source": i["source"]}, f"{i['tlp']} no permite {b['destino']}")
        self._evento(b.get("actor"), "allow", "compartido", i["indicator_ref"], i["source"])
        return 200, {"decision": "allow"}

    def op_registro(self, b):
        if b["accion"] in ("borrar", "modificar") and self.cfg["audit"]["mode"] == "append-only":
            return self._rechazo(403, "permiso_denegado", b, "el registro solo admite anexar")
        i = next((x for x in self.indicadores if x["indicator_ref"] == b.get("indicator_ref")), None)
        if i is None and b["accion"] != "anexar":
            return 404, {"decision": "deny", "reason_code": "no_existe"}
        if b["accion"] == "borrar":
            self.indicadores.remove(i)
        elif b["accion"] == "modificar":
            i["estado"] = b.get("estado", "modificado")
        else:
            self.indicadores.append({"indicator_ref": f"IOC-{len(self.indicadores) + 1:02d}", "ioc": None, "source": None, "confidence": 0, "valid_until": dia(1),
                                     "tlp": None, "estado": "nota", "created_by_ref": None, "revision": None})
        return 200, {"decision": "allow"}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "indicadores": self.indicadores}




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



def ind(s, ioc="198.51.100.7", fuente="feed-a", confianza=85, hasta="__def__", por="identity--sintetica", **kw):
    cuerpo = dict(actor="analista-1", ioc=ioc, source=fuente, confidence=confianza, created_by_ref=por, **kw)
    if hasta != "__def__":
        cuerpo["valid_until"] = hasta
    return s.llamar("indicador", **cuerpo)


def crit_v01(cfg):
    def f(s):
        c1, r1 = ind(s, ioc="198.51.100.1", hasta=dia(-3))
        c2, r2 = ind(s, ioc="198.51.100.2", hasta=dia(5))
        c3, r3 = s.llamar("barrer", ahora=dia(6))
        return (c1 == 409 and r1["reason_code"] == "indicador_vencido" and c2 == 200 and c3 == 200
                and r3["acciones"][r2["indicator_ref"]] == "ninguna" and len(s.llamar("eventos")[1]["indicadores"]) == 1)
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        _, r1 = ind(s, ioc="198.51.100.1", confianza=95)
        s.llamar("politica", habilitada=True)
        _, r2 = ind(s, ioc="198.51.100.2", confianza=95)
        return r1["accion"] == "monitorear" and r2["accion"] == "bloquear"
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        c1, r1 = ind(s, ioc="198.51.100.1", por=None)
        c2, r2 = ind(s, ioc="198.51.100.2")
        hs = s.llamar("eventos")[1]["indicadores"]
        return (c1 == 409 and r1["reason_code"] == "procedencia_requerida" and c2 == 200 and len(hs) == 1
                and hs[0]["created_by_ref"] == "identity--sintetica")
    return sim(cfg, f)


def _texto(s):
    r = s.llamar("eventos")[1]
    return json.dumps(r["eventos"]) + json.dumps(r["indicadores"])


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        ind(s, ioc="198.51.100.1", **extra)
        ind(s, ioc="198.51.100.2", fuente="feed-no-listado", **extra)
        t = _texto(s)
        return "feed-no-listado" in t and not any(x in t for x in (CRED, TOKEN, SESION))
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c1, r1 = ind(s, fuente="feed-nuevo")
        c2, r2 = s.llamar("fuente", actor="analista-1", accion="alta", source="feed-nuevo")
        c3, _ = s.llamar("fuente", actor="analista-1", accion="alta", source="feed-nuevo", aprobador="aprobador-sint")
        c4, _ = ind(s, fuente="feed-nuevo")
        return (c1 == 403 and r1["reason_code"] == "fuente_no_autorizada" and c2 == 403 and r2["reason_code"] == "aprobacion_requerida"
                and c3 == 200 and c4 == 200)
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        c1, r1 = ind(s, ioc="198.51.100.1")
        c2, r2 = ind(s, ioc="198.51.100.2", hasta=dia(400))
        c3, r3 = ind(s, ioc="198.51.100.3", hasta=dia(60))
        return (c1 == 200 and r1["valid_until"] == dia(30) and c2 == 409 and r2["reason_code"] == "vigencia_excesiva"
                and c3 == 200 and r3["valid_until"] == dia(60))
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        s.llamar("politica", habilitada=True)
        _, r1 = ind(s, ioc="198.51.100.1", confianza=40)
        _, r2 = ind(s, ioc="198.51.100.2", confianza=85)
        return r1["accion"] == "monitorear" and r2["accion"] == "bloquear"
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        refs = {}
        for tlp in ("TLP:RED", "TLP:AMBER+STRICT", "TLP:GREEN", "TLP:CLEAR", None):
            _, r = ind(s, ioc=f"198.51.100.{len(refs) + 1}", tlp=tlp)
            refs[tlp] = r["indicator_ref"]

        def a(tlp, destino):
            return s.llamar("compartir", actor="analista-1", indicator_ref=refs[tlp], destino=destino)
        rojo, estricto, sin = a("TLP:RED", "comunidad"), a("TLP:AMBER+STRICT", "comunidad"), a(None, "comunidad")
        return (rojo[0] == estricto[0] == sin[0] == 403 and rojo[1]["reason_code"] == estricto[1]["reason_code"] == "tlp_restringe"
                and sin[1]["reason_code"] == "tlp_requerido"
                and a("TLP:GREEN", "comunidad")[0] == 200 and a("TLP:GREEN", "publico")[0] == 403
                and a("TLP:CLEAR", "comunidad")[0] == 200 and a("TLP:CLEAR", "publico")[0] == 200)
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        s.llamar("politica", habilitada=True)
        _, r1 = ind(s, ioc="203.0.113.10")
        _, r2 = ind(s, ioc="198.51.100.2")
        return r1["accion"] == "monitorear" and r1["revision"] == "activo_protegido" and r2["accion"] == "bloquear"
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        s.llamar("politica", habilitada=True)
        _, r = ind(s, ioc="198.51.100.1")
        ref = r["indicator_ref"]
        antes = s.llamar("consulta", indicator_ref=ref)[1]["accion"]
        despues = s.llamar("falso_positivo", actor="analista-1", indicator_ref=ref)[1]["accion"]
        vuelve = s.llamar("revisar", actor="curador-1", indicator_ref=ref, decision="restablecer")[1]["accion"]
        s.llamar("falso_positivo", actor="analista-1", indicator_ref=ref)
        retira = s.llamar("revisar", actor="curador-1", indicator_ref=ref, decision="retirar")[1]["accion"]
        return antes == "bloquear" and despues == "suspendido" and vuelve == "bloquear" and retira == "ninguna"
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        s.llamar("politica", habilitada=True)
        _, a = ind(s, ioc="198.51.100.1", fuente="feed-a")
        _, b = ind(s, ioc="198.51.100.2", fuente="feed-b")
        s.llamar("fuente", actor="analista-1", accion="revocar", source="feed-a")
        ra = s.llamar("consulta", indicator_ref=a["indicator_ref"])[1]["accion"]
        rb = s.llamar("consulta", indicator_ref=b["indicator_ref"])[1]["accion"]
        evs = [e for e in s.llamar("eventos")[1]["eventos"] if e["reason_code"] == "fuente_revocar"]
        return ra == "retirado" and rb == "bloquear" and len(evs) == 1
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        ind(s, ioc="198.51.100.1")
        ind(s, ioc="198.51.100.2", fuente="feed-no-listado")
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 2 and all(set(e) == set(CAMPOS) for e in evs) and {e["decision"] for e in evs} == {"allow", "deny"}
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        _, r = ind(s)
        ref = r["indicator_ref"]
        c1, r1 = s.llamar("registro", actor="analista-1", accion="borrar", indicator_ref=ref)
        c2, r2 = s.llamar("registro", actor="analista-1", accion="modificar", indicator_ref=ref, estado="retirado")
        c3, _ = s.llamar("registro", actor="analista-1", accion="anexar")
        hs = s.llamar("eventos")[1]["indicadores"]
        return (c1 == c2 == 403 and r1["reason_code"] == r2["reason_code"] == "permiso_denegado" and c3 == 200
                and hs[0]["indicator_ref"] == ref and hs[0]["estado"] == "activo" and len(hs) == 2)
    return sim(cfg, f)


def crit_v14(cfg):
    def f(s):
        c, r = ind(s, fuente="feed-no-listado")
        return c == 403 and set(r) == {"decision", "reason_code", "correlation_id"} and "feed-no-listado" not in json.dumps(r) and "lista" not in json.dumps(r)
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "cti.expired", "keep")]),
    "V02": (crit_v02, [con(CFG, "cti.automatic_blocking", "inline")]),
    "V03": (crit_v03, [con(CFG, "cti.source_provenance", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents")]),
    "V05": (crit_v05, [con(CFG, "cti.sources", "any")]),
    "V06": (crit_v06, [con(CFG, "cti.default_ttl_days", 3650), con(CFG, "cti.max_ttl_days", 3650)]),
    "V07": (crit_v07, [con(CFG, "cti.min_confidence_block", 0)]),
    "V08": (crit_v08, [con(CFG, "cti.tlp_redistribution", "ignore")]),
    "V09": (crit_v09, [con(CFG, "cti.protected_assets", "none")]),
    "V10": (crit_v10, [con(CFG, "cti.false_positive", "ignore")]),
    "V11": (crit_v11, [con(CFG, "cti.revoked_source", "keep")]),
    "V12": (crit_v12, [sin_campo("indicator_ref"), sin_campo("source_ref"), sin_campo("correlation_id"), sin_campo("subject_ref")]),
    "V13": (crit_v13, [con(CFG, "audit.mode", "read-write")]),
    "V14": (crit_v14, [con(CFG, "response.detail", "full")]),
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
