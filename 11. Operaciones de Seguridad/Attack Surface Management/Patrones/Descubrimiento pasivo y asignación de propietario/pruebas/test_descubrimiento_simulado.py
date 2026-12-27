"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y valores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V14 contra un correlador de exposición simulado que escucha en 127.0.0.1, con una CMDB, un
alcance y una lista de fuentes sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml).
No hay DNS, certificados, fuentes de inteligencia, CMDB ni activos reales: ninguna prueba descubre, escanea ni ataca nada, y el «escaneo» de V01
es solo la decisión sobre una solicitud, sin enviar tráfico a ningún equipo. Qué modela el simulador:
  - observar: aplica, en este orden, la lista de fuentes, la propiedad del dominio, el alcance aprobado, la frescura de la observación, la
    unión por identificador de activo y la asignación del dueño; crea o reutiliza un hallazgo y deja un evento de auditoría;
  - escanear: decide una solicitud de prueba activa según la autorización del activo (no ejecuta nada);
  - confirmar: solo el dueño asignado confirma, rechaza o cierra; cerrar como remediado exige la referencia de un cambio;
  - plazo: un hallazgo sin respuesta pasado el plazo se escala al responsable del dominio;
  - registro: el registro solo admite anexar;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un correlador real lo tenga.
Siguen manuales: la autorización y la ejecución reales de una prueba activa (V01), la prueba real de propiedad de un dominio (V02), la aprobación real
del alcance (V03), el registro real (V04, V11), la elección de las fuentes reales (V05), la CMDB real (V06), el criterio real de unión (V07), la
frecuencia de actualización de cada fuente (V08), la autenticación real del canal (V09), que el cambio exista y remedie (V10), la protección del
almacenamiento (V12), el calendario y los días hábiles (V13) y los mensajes de error reales (V14).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_descubrimiento_simulado.py -v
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
CONTACTO = "dueno-1@correo-sintetico.invalid"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "exposure_id", "asset_ref"]
HOY = datetime.date(2030, 1, 31)
FUENTES = {"dns-pasivo-sintetico", "ct-log-sintetico"}
DOMINIOS_PROPIOS = (".lab.example",)  # con punto inicial: «notlab.example» no pertenece
ALCANCE = [{"patron": h, "aprobado_por": "aprobador-sint"} for h in ("portal.lab.example", "portal-alias.lab.example", "api.lab.example", "viejo.lab.example", "tienda.lab.example")]
ALCANCE.append({"patron": "beta.lab.example", "aprobado_por": None})


def _fecha(dias):
    return (HOY - datetime.timedelta(days=dias)).isoformat()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.a = cfg["asm"]
        self.n = 0
        self.eventos = []
        self.hallazgos = []
        self.cmdb = {"A-100": {"owner": "dueno-1", "hosts": ["portal.lab.example", "portal-alias.lab.example"]},
                     "A-101": {"owner": None, "hosts": ["api.lab.example"]}, "A-102": {"owner": "dueno-2", "hosts": ["beta.lab.example"]},
                     "A-104": {"owner": "dueno-1", "hosts": ["viejo.lab.example"]}, "A-105": {"owner": "dueno-2", "hosts": ["tienda.lab.example"]}}
        self.autorizaciones = {"AUT-1": "A-100"}

    def memoria_de_prueba(self):
        return self.cmdb

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, exposure, asset, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "exposure_id": exposure, "asset_ref": asset}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido"), ("owner_contact", "contacto_dueno")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    def _extra(self, b):
        return {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion"), "contacto_dueno": b.get("contacto")}

    def _rechazo(self, codigo, motivo, b, detalle="", exposure=None, asset=None):
        cid = self._evento(b.get("actor"), "deny", motivo, exposure, asset or b.get("asset_ref"), self._extra(b))
        resp = {"decision": "deny", "reason_code": motivo, "correlation_id": cid}
        if self.cfg["response"]["detail"] != "reason_code_only":
            resp["detalle"] = detalle
        return codigo, resp

    # ---- operaciones ----
    def _asset_de(self, host):
        return next((k for k, v in self.cmdb.items() if host in v["hosts"]), None)

    def op_observar(self, b):
        host = b.get("hostname", "")
        if self.a["passive_sources"] == "allowlist" and b.get("source") not in FUENTES:
            return self._rechazo(403, "fuente_no_autorizada", b, f"la fuente {b.get('source')} no está en la lista cerrada")
        if self.a["ownership_check"] == "required" and not host.endswith(DOMINIOS_PROPIOS):
            return self._rechazo(409, "propiedad_no_verificada", b, f"{host} no está en {DOMINIOS_PROPIOS}")
        if self.a["scope"] == "approved" and not any(e["aprobado_por"] and (host == e["patron"] or host.endswith("." + e["patron"])) for e in b.get("alcance_extra", ALCANCE)):
            return self._rechazo(409, "fuera_de_alcance", b, f"{host} no está en un alcance aprobado")
        edad = (HOY - datetime.date.fromisoformat(b["observed_at"])).days if b.get("observed_at") else 0
        if edad > self.a["max_observation_age_days"]:
            return self._rechazo(409, "observacion_obsoleta", b, f"la observación tiene {edad} días")
        asset = b.get("asset_ref") or self._asset_de(host)
        previo = next((h for h in self.hallazgos if h["asset_ref"] == asset), None) if self.a["asset_identity"] == "unique-id" else None
        owner = (self.cmdb.get(asset) or {}).get("owner")
        if previo:
            self._evento(b.get("actor"), "allow", "unido", previo["exposure_id"], asset, self._extra(b))
            return 200, {"exposure_id": previo["exposure_id"], "asset_ref": asset, "unido": True, "owner_status": previo["owner_status"]}
        h = {"exposure_id": f"EX-{len(self.hallazgos) + 1:02d}", "asset_ref": asset, "hostname": host, "owner": owner, "estado": "abierto",
             "owner_status": "assigned" if owner else "sin_dueno"}
        if not owner and self.a["owner_assignment"] == "required":
            h["owner_status"] = "sin_dueno"
            h["escalado_a"] = "responsable-dominio"
        elif not owner:
            h["owner_status"], h["owner"] = "assigned", "nadie"
        self.hallazgos.append(h)
        self._evento(b.get("actor"), "allow", "ok" if owner else "sin_dueno", h["exposure_id"], asset, self._extra(b))
        return 200, {k: h.get(k) for k in ("exposure_id", "asset_ref", "owner", "owner_status", "escalado_a")}

    def op_escanear(self, b):
        if self.a["active_scan"] == "explicit-authorization":
            aut = b.get("autorizacion")
            if not aut or aut not in self.autorizaciones:
                return self._rechazo(403, "autorizacion_requerida", b, "no hay autorización para esta prueba")
            if self.autorizaciones[aut] != b.get("asset_ref"):
                return self._rechazo(403, "autorizacion_ajena", b, f"la autorización {aut} es de otro activo")
        self._evento(b.get("actor"), "allow", "solicitud_registrada", None, b.get("asset_ref"))
        return 200, {"decision": "allow", "reason_code": "solicitud_registrada"}  # no se escanea nada

    def _hallazgo(self, eid):
        return next(h for h in self.hallazgos if h["exposure_id"] == eid)

    def op_confirmar(self, b):
        h = self._hallazgo(b["exposure_id"])
        actor = b.get("actor")
        if self.a["owner_confirmation"] == "assigned-owner":
            if not actor:
                return self._rechazo(401, "identidad_requerida", b, "falta la identidad del canal", h["exposure_id"], h["asset_ref"])
            if actor != h["owner"]:
                return self._rechazo(403, "no_es_el_dueno", b, f"{actor} no es el dueño de {h['asset_ref']}", h["exposure_id"], h["asset_ref"])
        accion = b.get("accion")
        if accion == "remediado":
            if self.a["closure"] == "authorized-change" and not b.get("change_ref"):
                return self._rechazo(409, "cambio_requerido", b, "falta la referencia del cambio", h["exposure_id"], h["asset_ref"])
            h["estado"] = "cerrado"
        elif accion == "rechazado":
            if self.a["closure"] == "authorized-change" and not b.get("motivo"):
                return self._rechazo(409, "motivo_requerido", b, "falta el motivo", h["exposure_id"], h["asset_ref"])
            h["estado"] = "rechazado"
        else:
            h["estado"] = "confirmado"
        self._evento(actor, "allow", accion or "confirmado", h["exposure_id"], h["asset_ref"], self._extra(b))
        return 200, {"decision": "allow", "estado": h["estado"]}

    def op_plazo(self, b):
        h = self._hallazgo(b["exposure_id"])
        if h["estado"] == "abierto" and b["dias"] >= self.a["confirmation_deadline_days"]:
            h["escalado_a"] = "responsable-dominio"
            self._evento("sistema", "escalate", "plazo_vencido", h["exposure_id"], h["asset_ref"])
            return 200, {"estado": "escalado", "escalado_a": "responsable-dominio", "reason_code": "plazo_vencido"}
        return 200, {"estado": h["estado"]}

    def op_registro(self, b):
        if b["accion"] in ("borrar", "modificar") and self.cfg["audit"]["mode"] == "append-only":
            return self._rechazo(403, "permiso_denegado", b, "el registro solo admite anexar", b.get("exposure_id"))
        h = next((x for x in self.hallazgos if x["exposure_id"] == b.get("exposure_id")), None)
        if h is None and b["accion"] != "anexar":
            return 404, {"decision": "deny", "reason_code": "no_existe"}
        if b["accion"] == "borrar":
            self.hallazgos.remove(h)
        elif b["accion"] == "modificar":
            h["estado"] = b.get("estado", "modificado")
        else:
            self.hallazgos.append({"exposure_id": f"EX-{len(self.hallazgos) + 1:02d}", "asset_ref": None, "estado": "nota", "owner": None, "owner_status": "nota"})
        return 200, {"decision": "allow"}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "hallazgos": self.hallazgos}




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



def obs(s, host="portal.lab.example", fuente="dns-pasivo-sintetico", dias=10, **kw):
    return s.llamar("observar", actor="analista-1", hostname=host, source=fuente, observed_at=_fecha(dias), **kw)


def crit_v01(cfg):
    def f(s):
        c1, r1 = s.llamar("escanear", actor="analista-1", asset_ref="A-100")
        c2, r2 = s.llamar("escanear", actor="analista-1", asset_ref="A-101", autorizacion="AUT-1")
        c3, r3 = s.llamar("escanear", actor="analista-1", asset_ref="A-100", autorizacion="AUT-1")
        return (c1 == 403 and r1["reason_code"] == "autorizacion_requerida" and c2 == 403 and r2["reason_code"] == "autorizacion_ajena"
                and c3 == 200 and r3["reason_code"] == "solicitud_registrada")
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        c1, r1 = obs(s, host="portal-lab.example.net")
        c3, r3 = obs(s, host="notlab.example")
        c2, _ = obs(s)
        return (c1 == c3 == 409 and r1["reason_code"] == r3["reason_code"] == "propiedad_no_verificada"
                and c2 == 200 and len(s.estado.hallazgos) == 1)
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        c1, r1 = obs(s, host="otro.fuera.lab.example")
        c2, r2 = obs(s, host="beta.lab.example")
        c3, _ = obs(s, host="portal.lab.example")
        return c1 == c2 == 409 and r1["reason_code"] == r2["reason_code"] == "fuera_de_alcance" and c3 == 200
    return sim(cfg, f)


def _texto(s):
    return json.dumps(s.llamar("eventos")[1]["eventos"])


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION, "contacto": CONTACTO}
        obs(s, host="portal-lab.example.net", **extra)
        obs(s, **extra)
        t = _texto(s)
        return not any(x in t for x in (CRED, TOKEN, SESION, CONTACTO))
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c1, r1 = obs(s, fuente="feed-no-listado")
        c2, _ = obs(s, fuente="ct-log-sintetico")
        return c1 == 403 and r1["reason_code"] == "fuente_no_autorizada" and c2 == 200
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        c1, r1 = obs(s, host="portal.lab.example")
        c2, r2 = obs(s, host="api.lab.example")
        return (c1 == c2 == 200 and r1["owner"] == "dueno-1" and r1["owner_status"] == "assigned"
                and r2["owner_status"] == "sin_dueno" and r2["escalado_a"] == "responsable-dominio" and r2["owner"] is None)
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = obs(s, host="portal.lab.example", cert_ref="C-01")
        c2, r2 = obs(s, host="portal-alias.lab.example", cert_ref="C-01")
        hs = s.llamar("eventos")[1]["hallazgos"]
        return (c1 == c2 == 200 and r1["exposure_id"] == r2["exposure_id"] and r1["asset_ref"] == r2["asset_ref"] == "A-100"
                and len(hs) == 1)
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        c1, r1 = obs(s, host="viejo.lab.example", dias=45)
        c2, _ = obs(s, host="portal.lab.example", dias=10)
        return c1 == 409 and r1["reason_code"] == "observacion_obsoleta" and c2 == 200
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        _, r = obs(s)
        eid = r["exposure_id"]
        c1, r1 = s.llamar("confirmar", exposure_id=eid, actor="analista-1", accion="confirmado")
        c2, r2 = s.llamar("confirmar", exposure_id=eid, accion="confirmado")
        c3, r3 = s.llamar("confirmar", exposure_id=eid, actor="dueno-1", accion="confirmado")
        return (c1 == 403 and r1["reason_code"] == "no_es_el_dueno" and c2 == 401 and r2["reason_code"] == "identidad_requerida"
                and c3 == 200 and r3["estado"] == "confirmado")
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        _, r = obs(s)
        eid = r["exposure_id"]
        c1, r1 = s.llamar("confirmar", exposure_id=eid, actor="dueno-1", accion="remediado")
        c2, r2 = s.llamar("confirmar", exposure_id=eid, actor="dueno-1", accion="rechazado")
        c3, r3 = s.llamar("confirmar", exposure_id=eid, actor="dueno-1", accion="remediado", change_ref="CHG-01")
        return (c1 == 409 and r1["reason_code"] == "cambio_requerido" and c2 == 409 and r2["reason_code"] == "motivo_requerido"
                and c3 == 200 and r3["estado"] == "cerrado")
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        obs(s)
        obs(s, host="portal-lab.example.net", contacto=CONTACTO)
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 2 and all(set(e) == set(CAMPOS) for e in evs) and CONTACTO not in json.dumps(evs)
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        _, r = obs(s)
        eid = r["exposure_id"]
        c1, r1 = s.llamar("registro", actor="analista-1", accion="borrar", exposure_id=eid)
        c2, r2 = s.llamar("registro", actor="analista-1", accion="modificar", exposure_id=eid, estado="cerrado")
        c3, _ = s.llamar("registro", actor="analista-1", accion="anexar")
        hs = s.llamar("eventos")[1]["hallazgos"]
        return (c1 == c2 == 403 and r1["reason_code"] == r2["reason_code"] == "permiso_denegado" and c3 == 200
                and hs[0]["exposure_id"] == eid and hs[0]["estado"] == "abierto" and len(hs) == 2)
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        _, r = obs(s)
        _, r2 = obs(s, host="tienda.lab.example")
        eid, eid2 = r["exposure_id"], r2["exposure_id"]
        c1, r1 = s.llamar("plazo", exposure_id=eid, dias=9)
        c2, r3 = s.llamar("plazo", exposure_id=eid, dias=11)
        s.llamar("confirmar", exposure_id=eid2, actor="dueno-2", accion="confirmado")
        c3, r4 = s.llamar("plazo", exposure_id=eid2, dias=11)
        evs = [e for e in s.llamar("eventos")[1]["eventos"] if e["reason_code"] == "plazo_vencido"]
        return (c1 == c2 == c3 == 200 and r1["estado"] == "abierto" and r3["estado"] == "escalado" and r3["escalado_a"] == "responsable-dominio"
                and r3["reason_code"] == "plazo_vencido" and r4["estado"] == "confirmado" and len(evs) == 1)
    return sim(cfg, f)


def crit_v14(cfg):
    def f(s):
        c, r = obs(s, host="portal-lab.example.net")
        return c == 409 and set(r) == {"decision", "reason_code", "correlation_id"} and "lab.example" not in json.dumps(r) and "dns-pasivo" not in json.dumps(r)
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "asm.active_scan", "any")]),
    "V02": (crit_v02, [con(CFG, "asm.ownership_check", "optional")]),
    "V03": (crit_v03, [con(CFG, "asm.scope", "any")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents"), sin_exclusion("owner_contact")]),
    "V05": (crit_v05, [con(CFG, "asm.passive_sources", "any")]),
    "V06": (crit_v06, [con(CFG, "asm.owner_assignment", "optional")]),
    "V07": (crit_v07, [con(CFG, "asm.asset_identity", "none")]),
    "V08": (crit_v08, [con(CFG, "asm.max_observation_age_days", 3650)]),
    "V09": (crit_v09, [con(CFG, "asm.owner_confirmation", "anyone")]),
    "V10": (crit_v10, [con(CFG, "asm.closure", "free")]),
    "V11": (crit_v11, [sin_campo("exposure_id"), sin_campo("asset_ref"), sin_campo("correlation_id"), sin_campo("subject_ref")]),
    "V12": (crit_v12, [con(CFG, "audit.mode", "read-write")]),
    "V13": (crit_v13, [con(CFG, "asm.confirmation_deadline_days", 365)]),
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
