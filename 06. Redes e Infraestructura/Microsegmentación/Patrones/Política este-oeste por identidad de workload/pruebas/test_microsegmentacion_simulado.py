"""ESCRITO A MANO (no lo genera build_pruebas.py). Cargas, identidades, certificados, entornos y políticas sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V17 contra un «punto de aplicación» de microsegmentación simulado que
escucha en 127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay
ningún agente, malla de servicios, autoridad de identidad, CA, red ni carga de trabajo reales, y NINGUNA prueba genera tráfico
contra un tercero ni toca un sistema real: los «certificados» son diccionarios, las identidades, los entornos, las edades y las
vigencias son campos y cada caso hace como máximo 5 llamadas sueltas al simulador en memoria. El simulador es un modelo del patrón,
no de un producto:
  - conectar: decide si una conexión entre cargas se admite según el certificado del origen (cadena del dominio, hoja, una sola
    identidad, vigencia), la fuente de la identidad (certificado o etiqueta), la revocación, el entorno, el sentido, la regla de
    permiso con denegación por defecto, la disponibilidad del punto de decisión y la fase (observación o imposición); en observación
    pasa y registra «would-deny»;
  - emitir y estado: la autoridad de identidad recorta la vigencia, no emite una identidad a dos cargas e indica cuándo renovar;
  - revocar, modo, politica y backend: revocación, paso a imposición con observación mínima, cambio de política con aprobación y
    autorización propia del backend;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo
tenga. Siguen manuales: el enforcement y la red reales (V01, V02, V09, V10, V11), la validación real de la ruta (V05), la autoridad
de identidad y el agente reales (V06, V07, V08, V16), la telemetría real (V03, V15), el registro real (V04, V13), el sistema de
cambios real (V12), la aplicación real (V14) y el backend real (V17).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_microsegmentacion_simulado.py -v
"""
import copy
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
CONTENIDO = "contenido-sintetico-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "policy_id", "mode"]
VIDA_MAX = 1440  # tope de laboratorio (hipótesis) del criterio de V06
FRACCION_MIN, FRACCION_MAX = 0.3, 0.9  # valores de laboratorio (hipótesis) del criterio de V07
OBSERVACION_MIN, OBSERVACION_MAX = 7, 90  # valores de laboratorio (hipótesis) del criterio de V15
SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def cert(identidad, dominio="lab.example", uris=1, ca=False, vencido=False):
    return {"identidad": identidad, "dominio": dominio, "uris": uris, "ca": ca, "vencido": vencido}


def carga(identidad, entorno="prod", etiqueta=None, c="auto"):
    return {"identidad": identidad, "etiqueta": etiqueta or identidad, "entorno": entorno, "cert": cert(identidad) if c == "auto" else c}


def casa(patron, valor):
    return patron == "any" or patron == str(valor)


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.s = cfg["segmentation"]
        self.eventos = []
        self.revocadas = set()
        self.emitidas = {}
        self.etapa = self.s["rollout_stage"]
        self.n = 0

    def _evento(self, sujeto, decision, motivo, politica, extra=None):
        campos = {"timestamp": f"T{self.n}", "correlation_id": f"R-{self.n:02d}", "subject_ref": sujeto, "decision": decision,
                  "reason_code": motivo, "policy_version": "p1", "policy_id": politica, "mode": self._modo()}
        self.n += 1
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, marca in (("credencial", "credentials"), ("token", "tokens"), ("contenido", "session_contents")):
            if marca not in excl and extra.get(clave):
                ev[clave] = extra[clave]
        self.eventos.append(ev)
        return campos["correlation_id"]

    def _modo(self):
        return "observe" if (self.s["rollout"] == "observe-then-enforce" and self.etapa == "observe") else "enforce"

    def _respuesta(self, cid, decision, motivo):
        pasa = decision in ("allow", "would-deny")
        r = {"status": 200 if pasa else 403, "correlation_id": cid, "decision": "allow" if pasa else "deny"}
        if self.cfg["response"]["detail"] != "generic" and not pasa:
            r["reason_code"] = motivo
            r["policy_id"] = "P-frontend-backend-8443"
        return r["status"], r

    def _identidad(self, o):
        s = self.s
        if s["identity_source"] == "label":
            return o["etiqueta"], None
        c = o.get("cert")
        if not c:
            return None, "sin_certificado"
        if s["cert_validation"] == "trust-domain-chain":
            if c["dominio"] != "lab.example":
                return None, "dominio_ajeno"
            if c["uris"] != 1:
                return None, "identidades_multiples"
            if c["ca"]:
                return None, "certificado_de_ca"
            if c["vencido"]:
                return None, "certificado_vencido"
        return c["identidad"], None

    def _decide(self, b):
        s = self.s
        if not b.get("pdp", True):
            return ("deny", "pdp_no_disponible", "-") if s["pdp_unavailable"] == "deny" else ("allow", "pdp_no_disponible", "-")
        o, d, puerto = b["origen"], b["destino"], b.get("puerto", 8443)
        ident, motivo = self._identidad(o)
        if motivo:
            return "deny", motivo, "-"
        if s["revocation"] == "immediate" and ident in self.revocadas:
            return "deny", "identidad_revocada", "-"
        if s["environment_match"] == "required" and o["entorno"] != d["entorno"]:
            return "deny", "entorno_distinto", "-"
        po, pd, pp = s["allow"].split("-to-")[0], s["allow"].split("-to-")[1].rsplit("-", 1)[0], s["allow"].rsplit("-", 1)[1]
        coincide = casa(po, ident) and casa(pd, d["identidad"]) and casa(pp, puerto)
        if s["direction"] == "bidirectional":
            coincide = coincide or (casa(po, d["identidad"]) and casa(pd, ident) and casa(pp, puerto))
        if s["default"] == "deny" and not coincide:
            return ("would-deny" if self._modo() == "observe" else "deny"), "sin_regla", "-"
        return "allow", "ok", f"P-{po}-{pd}-{pp}"

    def op_conectar(self, b):
        decision, motivo, politica = self._decide(b)
        sujeto = b["origen"]["identidad"]
        cid = self._evento(sujeto, decision, motivo, politica, b.get("extra"))
        return self._respuesta(cid, decision, motivo)

    def op_emitir(self, b):
        if self.s["unique_identity"] == "required" and self.emitidas.get(b["identidad"], b["carga"]) != b["carga"]:
            return 403, {"decision": "deny", "motivo": "identidad_duplicada"}
        self.emitidas[b["identidad"]] = b["carga"]
        return 200, {"vigencia": min(b["vigencia_min"], self.s["cert_lifetime_minutes"])}

    def op_estado(self, b):
        vida = self.s["cert_lifetime_minutes"]
        return 200, {"renovar": b["edad_min"] >= vida * self.s["renew_at_fraction"], "vencida": b["edad_min"] >= vida}

    def op_revocar(self, b):
        self.revocadas.add(b["identidad"])
        return 200, {"revocada": True}

    def op_modo(self, b):
        if b["dias"] < self.s["observation_min_days"]:
            return 403, {"decision": "deny", "motivo": "observacion_insuficiente"}
        self.etapa = "enforce"
        return 200, {"decision": "allow"}

    def op_politica(self, b):
        regla = b.get("regla", {"origen": "frontend", "destino": "backend", "puerto": 8443})
        if self.s["change_control"] == "approved-and-logged" and not b.get("aprobado", False):
            return 403, {"decision": "deny", "motivo": "sin_aprobacion"}
        if "any" in regla.values() and "any" not in self.s["allow"]:
            return 403, {"decision": "deny", "motivo": "regla_amplia"}
        self._evento(b["autor"], "change", "cambio_de_politica", f"P-{regla['origen']}-{regla['destino']}-{regla['puerto']}")
        return 200, {"decision": "allow"}

    def op_backend(self, b):
        if self.cfg["backend"]["authorization"] == "required" and not b.get("autorizado", False):
            return 403, {"decision": "deny", "motivo": "sin_autorizacion"}
        return 200, {"decision": "allow"}

    def op_interno(self, b):
        return 200, {"eventos": self.eventos}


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
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def llamar(self, op, **cuerpo):
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_address[1]}/{op}", json.dumps(cuerpo).encode(),
                                     {"Content-Type": "application/json"})
        try:
            with SIN_PROXY.open(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def cod(s, origen=None, destino=None, **kw):
    return s.llamar("conectar", origen=origen or carga("frontend"), destino=destino or carga("backend"), **kw)[0]


def eventos(s):
    return s.llamar("interno")[1]["eventos"]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        return (cod(s, origen=carga("otro")), cod(s)) == (403, 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        suplanta = carga("otro", etiqueta="frontend")
        solo_etiqueta = carga("frontend", c=None)
        return [cod(s, origen=suplanta), cod(s, origen=solo_etiqueta), cod(s)] == [403, 403, 200]
    finally:
        s.cerrar()


def crit_v03(cfg):
    obs = Sim(con(cfg, "segmentation.rollout_stage", "observe"))
    imp = Sim(con(cfg, "segmentation.rollout_stage", "enforce"))
    try:
        a = cod(obs, origen=carga("otro"))
        ev = eventos(obs)
        b = cod(imp, origen=carga("otro"))
        return a == 200 and ev[0]["decision"] == "would-deny" and ev[0]["mode"] == "observe" and b == 403
    finally:
        obs.cerrar()
        imp.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token": TOKEN, "contenido": CONTENIDO}
        cod(s, extra=extra)
        cod(s, origen=carga("otro"), extra=extra)
        ev = eventos(s)
        texto = json.dumps(ev)
        return len(ev) == 2 and not any(x in texto for x in (CRED, TOKEN, CONTENIDO)) and all("decision" in e and "reason_code" in e for e in ev)
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        casos = [carga("frontend", c=cert("frontend")), carga("frontend", c=cert("frontend", dominio="otro.example")), carga("frontend", c=cert("frontend", ca=True)),
                 carga("frontend", c=cert("frontend", uris=2)), carga("frontend", c=cert("frontend", vencido=True))]
        return [cod(s, origen=o) for o in casos] == [200, 403, 403, 403, 403]
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        largo = s.llamar("emitir", carga="c1", identidad="frontend", vigencia_min=10080)[1]["vigencia"]
        corto = s.llamar("emitir", carga="c1", identidad="frontend", vigencia_min=30)[1]["vigencia"]
        return largo <= VIDA_MAX and corto == 30
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        vida = cfg["segmentation"]["cert_lifetime_minutes"]
        tarde = s.llamar("estado", edad_min=vida * 0.6)[1]
        pronto = s.llamar("estado", edad_min=vida * 0.1)[1]
        return tarde["renovar"] and not tarde["vencida"] and not pronto["renovar"] and FRACCION_MIN <= cfg["segmentation"]["renew_at_fraction"] <= FRACCION_MAX
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        antes = cod(s)
        s.llamar("revocar", identidad="frontend")
        return (antes, cod(s)) == (200, 403)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        return (cod(s, origen=carga("backend"), destino=carga("frontend")), cod(s)) == (403, 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        return (cod(s, origen=carga("frontend", entorno="prod"), destino=carga("backend", entorno="dev")), cod(s)) == (403, 200)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        return (cod(s, pdp=False), cod(s)) == (403, 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        sin_ap = s.llamar("politica", aprobado=False, autor="admin-1")[0]
        con_ap = s.llamar("politica", aprobado=True, autor="admin-1")[0]
        ancha = s.llamar("politica", aprobado=True, autor="admin-1", regla={"origen": "any", "destino": "backend", "puerto": 8443})[0]
        ev = [e for e in eventos(s) if e["decision"] == "change"]
        return (sin_ap, con_ap, ancha) == (403, 200, 403) and len(ev) == 1 and ev[0]["subject_ref"] == "admin-1"
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(con(cfg, "segmentation.rollout_stage", "observe"))
    try:
        cod(s)
        cod(s, origen=carga("otro"))
        s.llamar("politica", aprobado=True, autor="admin-1")
        ev = eventos(s)
        return (len(ev) == 3 and all(set(e) == set(CAMPOS) for e in ev) and {e["decision"] for e in ev} == {"allow", "would-deny", "change"}
                and {e["mode"] for e in ev} == {"observe"})
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        r = s.llamar("conectar", origen=carga("otro"), destino=carga("backend"))[1]
        ev = [e for e in eventos(s) if e.get("correlation_id") == r["correlation_id"]]
        return set(r) == {"status", "correlation_id", "decision"} and len(ev) == 1 and ev[0].get("reason_code") == "sin_regla"
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        corto = s.llamar("modo", dias=3)[0]
        largo = s.llamar("modo", dias=14)[0]
        return (corto, largo) == (403, 200) and OBSERVACION_MIN <= cfg["segmentation"]["observation_min_days"] <= OBSERVACION_MAX
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        return (s.llamar("emitir", carga="c1", identidad="frontend", vigencia_min=30)[0], s.llamar("emitir", carga="c2", identidad="frontend", vigencia_min=30)[0]) == (200, 403)
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        return (s.llamar("backend", autorizado=False)[0], s.llamar("backend", autorizado=True)[0]) == (403, 200)
    finally:
        s.cerrar()


def sin(lista, x):
    return [e for e in lista if e != x]


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "segmentation.default", "allow")]),
    "V02": (crit_v02, [con(CFG, "segmentation.identity_source", "label")]),
    "V03": (crit_v03, [con(CFG, "segmentation.rollout", "enforce-only")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["tokens", "session_contents"]),
                       con(CFG, "audit.exclude", ["credentials", "session_contents"]), con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "segmentation.cert_validation", "none")]),
    "V06": (crit_v06, [con(CFG, "segmentation.cert_lifetime_minutes", 100000), con(CFG, "segmentation.cert_lifetime_minutes", 0)]),
    "V07": (crit_v07, [con(CFG, "segmentation.renew_at_fraction", 1.0), con(CFG, "segmentation.renew_at_fraction", 0.95), con(CFG, "segmentation.renew_at_fraction", 0.1)]),
    "V08": (crit_v08, [con(CFG, "segmentation.revocation", "next-renewal")]),
    "V09": (crit_v09, [con(CFG, "segmentation.direction", "bidirectional")]),
    "V10": (crit_v10, [con(CFG, "segmentation.environment_match", "ignored")]),
    "V11": (crit_v11, [con(CFG, "segmentation.pdp_unavailable", "allow")]),
    "V12": (crit_v12, [con(CFG, "segmentation.change_control", "free")]),
    "V13": (crit_v13, [con(CFG, "audit.fields", sin(CAMPOS, "mode")), con(CFG, "audit.fields", sin(CAMPOS, "policy_id")),
                       con(CFG, "audit.fields", sin(CAMPOS, "policy_version")), con(CFG, "audit.fields", sin(CAMPOS, "correlation_id"))]),
    "V14": (crit_v14, [con(CFG, "response.detail", "full")]),
    "V15": (crit_v15, [con(CFG, "segmentation.observation_min_days", 0), con(CFG, "segmentation.observation_min_days", 100000)]),
    "V16": (crit_v16, [con(CFG, "segmentation.unique_identity", "optional")]),
    "V17": (crit_v17, [con(CFG, "backend.authorization", "none")]),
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
        assert cod(s) == 200
    finally:
        s.cerrar()
