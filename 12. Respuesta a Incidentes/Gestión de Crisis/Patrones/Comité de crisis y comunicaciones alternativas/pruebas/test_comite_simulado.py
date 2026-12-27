"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, claves y cuentas sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V10 contra un comité de crisis simulado que escucha en 127.0.0.1, con criterios, miembros, canales,
mensajes y destinatarios SINTÉTICOS EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay
canal, correo, mensajería, persona, sistema ni red real: ninguna prueba envía un mensaje a nadie ni notifica a nadie. Qué modela el simulador:
  - activar: compara el evento con una tabla de criterios aprobados; decidir: acepta al titular y, si está ausente, al suplente, y rechaza a quien no tiene
    autoridad designada;
  - coordinar: el canal primario puede estar caído; el canal alterno debe existir, no correr sobre la infraestructura declarada comprometida y admitir solo
    a miembros que presentan una prueba sintética válida (la prueba nunca llega al registro);
  - aprobar y enviar: el mensaje necesita un aprobador designado, la revisión del área legal, el resumen de la versión aprobada y un grupo de destinatarios
    autorizado para ese mensaje; el envío registra el aprobador y la versión;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un comité real lo cumpla.
Siguen manuales: los criterios reales de activación (V01), el canal alternativo real y ensayado (V02), quién es la función responsable (V03), el registro real
(V04), la designación real de la autoridad y de los suplentes (V05), la independencia real de red, de cuentas y de proveedor (V06), el autenticador real de cada
miembro (V07), la revisión real del área legal (V08), los grupos reales y los acuerdos de intercambio (V09) y el repositorio real de mensajes (V10).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_comite_simulado.py -v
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


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.c = cfg["crisis"]
        self.n = 0
        self.eventos = []
        self.criterios = {"impacto": ["alto", "critico"]}
        self.activo = False
        self.titular = "titular-1"
        self.suplente = "suplente-1"
        self.titular_ausente = False
        self.primario_caido = False
        self.comprometida = {"directorio-corporativo"}
        self.miembros = {"miembro-1": huella("prueba-sintetica-miembro-1"), "miembro-2": huella("prueba-sintetica-miembro-2")}
        self.aprobadores = {"portavoz-1"}
        self.audiencia = {"M-01": ["clientes", "reguladores"]}
        self.aprobados = {}
        self.envios = []

    def memoria_de_prueba(self):
        return self.miembros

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
    def op_activar(self, b):
        if self.c["activation"] == "approved-criteria" and b.get("impacto") not in self.criterios["impacto"]:
            return self._rechazo(409, "criterios_no_cumplidos", b)
        self.activo = True
        self._evento(b.get("actor"), "allow", "comite_activado")
        return 201, {"decision": "allow", "activo": True}

    def op_ausente(self, b):
        self.titular_ausente = b["ausente"]
        return 200, {"decision": "allow"}

    def op_decidir(self, b):
        actor = b.get("actor")
        if self.c["authority"] == "designated-with-deputies":
            vigente = {self.suplente} if self.titular_ausente else {self.titular, self.suplente}
            if actor not in vigente:
                return self._rechazo(403, "sin_autoridad", b)
        self._evento(actor, "allow", "decision_tomada")
        return 200, {"decision": "allow", "actor": actor}

    def op_caida_primario(self, b):
        self.primario_caido = b["caido"]
        return 200, {"decision": "allow"}

    def op_comprometer(self, b):
        self.comprometida.add(b["infra"])
        return 200, {"decision": "allow"}

    def op_coordinar(self, b):
        canal = b.get("canal", {})
        if canal.get("tipo") == "primario":
            if self.primario_caido:
                return self._rechazo(503, "canal_primario_no_disponible", b)
        else:
            if self.c["alternate_channel"] != "required":
                return self._rechazo(409, "sin_canal_alterno", b)
            if self.c["channel_independence"] == "out-of-band" and canal.get("infra") in self.comprometida:
                return self._rechazo(409, "canal_no_independiente", b)
        self._evento(b.get("actor"), "allow", "coordinado_por_" + canal.get("tipo", "?"))
        return 200, {"decision": "allow", "canal": canal.get("tipo")}

    def op_unirse(self, b):
        if self.c["channel_auth"] == "authenticated-members":
            if b.get("actor") not in self.miembros:
                return self._rechazo(403, "no_es_miembro", b)
            if huella(b.get("prueba", "")) != self.miembros[b["actor"]]:
                return self._rechazo(401, "miembro_no_autenticado", b)
        self._evento(b.get("actor"), "allow", "ingreso_al_canal")
        return 200, {"decision": "allow"}

    def op_aprobar(self, b):
        self.aprobados[b["mensaje_id"]] = huella(b["texto"])
        return 200, {"decision": "allow", "version": self.aprobados[b["mensaje_id"]]}

    def op_enviar(self, b):
        m = b["mensaje_id"]
        if self.c["external_message"] == "authorized" and b.get("aprobador") not in self.aprobadores:
            return self._rechazo(403, "mensaje_sin_autorizacion", b)
        if self.c["legal_review"] == "required" and b.get("revision_legal") != "aprobada":
            return self._rechazo(409, "sin_revision_legal", b)
        if self.c["message_version"] == "approved-version" and b.get("resumen") != self.aprobados.get(m):
            return self._rechazo(409, "version_no_aprobada", b)
        if self.c["recipients"] == "authorized-groups" and b.get("grupo") not in self.audiencia.get(m, []):
            return self._rechazo(403, "destinatario_no_autorizado", b)
        self.envios.append({"mensaje_id": m, "grupo": b.get("grupo"), "aprobador": b.get("aprobador"), "version": b.get("resumen")})
        self._evento(b.get("actor"), "allow", "mensaje_enviado")
        return 200, {"decision": "allow", "version": b.get("resumen")}

    def op_envios(self, b):
        return 200, {"envios": self.envios}

    def op_eventos(self, b):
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


TEXTO = "texto sintetico aprobado del mensaje M-01"


def preparar(s):
    s.llamar("aprobar", mensaje_id="M-01", texto=TEXTO)


def enviar(s, **ovr):
    cuerpo = {"actor": "portavoz-1", "mensaje_id": "M-01", "aprobador": "portavoz-1", "revision_legal": "aprobada", "resumen": huella(TEXTO), "grupo": "clientes"}
    cuerpo.update(ovr)
    return s.llamar("enviar", **cuerpo)


def crit_v01(cfg):
    def f(s):
        c1, r1 = s.llamar("activar", actor="coordinador-1", impacto="bajo")
        activo1 = s.estado.activo
        c2, _ = s.llamar("activar", actor="coordinador-1", impacto="critico")
        motivos = [e["reason_code"] for e in s.llamar("eventos")[1]["eventos"]]
        return c1 == 409 and r1["reason_code"] == "criterios_no_cumplidos" and not activo1 and c2 == 201 and s.estado.activo and "comite_activado" in motivos
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        s.llamar("caida_primario", caido=True)
        c1, r1 = s.llamar("coordinar", actor="comite", canal={"tipo": "primario"})
        c2, _ = s.llamar("coordinar", actor="comite", canal={"tipo": "alterno", "infra": "externa"})
        motivos = [e["reason_code"] for e in s.llamar("eventos")[1]["eventos"]]
        return c1 == 503 and r1["reason_code"] == "canal_primario_no_disponible" and c2 == 200 and "coordinado_por_alterno" in motivos
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        preparar(s)
        c1, r1 = enviar(s, aprobador=None)
        c2, r2 = enviar(s, aprobador="analista-9")
        c3, _ = enviar(s)
        envio = s.llamar("envios")[1]["envios"]
        return (c1 == 403 and r1["reason_code"] == "mensaje_sin_autorizacion" and c2 == 403 and r2["reason_code"] == "mensaje_sin_autorizacion" and c3 == 200
                and len(envio) == 1 and envio[0]["aprobador"] == "portavoz-1" and envio[0]["version"] == huella(TEXTO))
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        s.llamar("activar", actor="coordinador-1", impacto="bajo", **extra)
        s.llamar("decidir", actor="analista-9", **extra)
        evs = s.llamar("eventos")[1]["eventos"]
        t = json.dumps(evs)
        rechazos = [e for e in evs if e["decision"] == "deny"]
        return not any(x in t for x in (CRED, TOKEN, SESION)) and len(rechazos) == 2 and all(set(e) <= set(CAMPOS) for e in evs)
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c1, r1 = s.llamar("decidir", actor="analista-9")
        c2, _ = s.llamar("decidir", actor="titular-1")
        s.llamar("ausente", ausente=True)
        c3, _ = s.llamar("decidir", actor="suplente-1")
        c4, r4 = s.llamar("decidir", actor="titular-1")
        motivos = [e["reason_code"] for e in s.llamar("eventos")[1]["eventos"]]
        return c1 == 403 and r1["reason_code"] == "sin_autoridad" and c2 == 200 and c3 == 200 and c4 == 403 and r4["reason_code"] == "sin_autoridad" and "decision_tomada" in motivos
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        c1, r1 = s.llamar("coordinar", actor="comite", canal={"tipo": "alterno", "infra": "directorio-corporativo"})
        c2, _ = s.llamar("coordinar", actor="comite", canal={"tipo": "alterno", "infra": "externa"})
        return c1 == 409 and r1["reason_code"] == "canal_no_independiente" and c2 == 200
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = s.llamar("unirse", actor="miembro-1", prueba="prueba-falsa", credencial=CRED)
        c2, r2 = s.llamar("unirse", actor="intruso-9", prueba=huella("x"))
        c3, _ = s.llamar("unirse", actor="miembro-1", prueba="prueba-sintetica-miembro-1")
        t = json.dumps(s.llamar("eventos")[1]["eventos"])
        return (c1 == 401 and r1["reason_code"] == "miembro_no_autenticado" and c2 == 403 and r2["reason_code"] == "no_es_miembro" and c3 == 200
                and "prueba-falsa" not in t and "prueba-sintetica-miembro-1" not in t and CRED not in t)
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        preparar(s)
        c1, r1 = enviar(s, revision_legal=None)
        c2, _ = enviar(s)
        return c1 == 409 and r1["reason_code"] == "sin_revision_legal" and c2 == 200
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        preparar(s)
        c1, r1 = enviar(s, grupo="prensa")
        c2, _ = enviar(s, grupo="reguladores")
        return c1 == 403 and r1["reason_code"] == "destinatario_no_autorizado" and c2 == 200 and [e["grupo"] for e in s.estado.envios] == ["reguladores"]
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        preparar(s)
        c1, r1 = enviar(s, resumen=huella(TEXTO + " con un cambio de último momento"))
        c2, _ = enviar(s)
        envio = s.llamar("envios")[1]["envios"]
        return c1 == 409 and r1["reason_code"] == "version_no_aprobada" and c2 == 200 and len(envio) == 1 and envio[0]["version"] == huella(TEXTO) and envio[0]["aprobador"] == "portavoz-1"
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "crisis.activation", "any")]),
    "V02": (crit_v02, [con(CFG, "crisis.alternate_channel", "optional")]),
    "V03": (crit_v03, [con(CFG, "crisis.external_message", "any")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents")]),
    "V05": (crit_v05, [con(CFG, "crisis.authority", "anyone")]),
    "V06": (crit_v06, [con(CFG, "crisis.channel_independence", "shared")]),
    "V07": (crit_v07, [con(CFG, "crisis.channel_auth", "none")]),
    "V08": (crit_v08, [con(CFG, "crisis.legal_review", "optional")]),
    "V09": (crit_v09, [con(CFG, "crisis.recipients", "any")]),
    "V10": (crit_v10, [con(CFG, "crisis.message_version", "any")]),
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
