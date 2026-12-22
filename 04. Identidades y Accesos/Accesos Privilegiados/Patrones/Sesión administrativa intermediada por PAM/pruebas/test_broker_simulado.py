"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, identidades, credenciales y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V14 contra un BROKER PAM, una BÓVEDA, un SISTEMA ADMINISTRADO y un
ALMACÉN DE GRABACIONES SIMULADOS que escuchan en 127.0.0.1 (el broker y el sistema) y leen sus valores de config.yaml, y contra
variantes defectuosas (un valor relajado de config.yaml o una comprobación omitida). La autenticación fuerte es un indicador
en la solicitud, las aprobaciones son registros en memoria y el reloj es un número que la prueba mueve: no se espera tiempo
real. No se prueba ningún producto de PAM ni sistema real. Siguen manuales: la segmentación de red real (V03), el cambio real de
la credencial en un sistema (V09), el almacén y el SIEM reales (V06, V11, V12 y V13) y el uso de emergencia con el broker caído
de verdad (V05).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_broker_simulado.py -v
"""
import copy
import json
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
AHORA = 1_000_000
SECRETO_BROKER = "secreto-del-broker"  # lo que el sistema administrado comprueba para aceptar solo al broker
SELLO = "credencial-de-emergencia-sellada"


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def http(metodo, url, datos=None, cabeceras=None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    req = urllib.request.Request(url, data=cuerpo, method=metodo, headers=cabeceras or {})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def servir(atender):
    class H(BaseHTTPRequestHandler):
        def _go(self):
            largo = int(self.headers.get("Content-Length", 0))
            datos = json.loads(self.rfile.read(largo)) if largo else {}
            ruta = urllib.parse.urlparse(self.path)
            estado, cuerpo = atender(self.command, ruta.path, dict(urllib.parse.parse_qsl(ruta.query)), datos, {k.lower(): v for k, v in self.headers.items()})
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        do_GET = do_POST = do_DELETE = _go

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


class Mundo:
    """Broker, bóveda, sistema administrado y grabaciones simulados. `cfg` es config.yaml o una variante; `omite` son comprobaciones que no hace."""

    def __init__(self, cfg=None, omite=()):
        self.cfg, self.omite, self.ahora = cfg or CFG, set(omite), AHORA
        self.n_cred, self.sesiones, self.aprobaciones, self.eventos = 1, {}, [], []
        self.grabaciones, self.grabacion_caida = [], False
        self.alertas, self.revisiones = [], []
        self.broker, self.sistema = servir(self.atender_broker), servir(self.atender_sistema)
        self.url_b, self.url_s = (f"http://127.0.0.1:{s.server_port}" for s in (self.broker, self.sistema))

    # ---- bóveda ----
    @property
    def credencial(self):
        return f"cred-bov-{self.n_cred:04d}-x7Q"

    def rotar(self):
        self.n_cred += 1

    # ---- sistema administrado ----
    def atender_sistema(self, metodo, ruta, q, datos, cab):
        pam, destino, bg = self.cfg["pam"], self.cfg["target"], self.cfg["break_glass"]
        if cab.get("x-emergencia") == SELLO and bg["enabled"]:
            if bg["alert_immediately"]:
                self.alertas.append({"timestamp": self.ahora, "uso": "emergencia"})
            if bg["post_review_required"]:
                self.revisiones.append({"timestamp": self.ahora, "estado": "pendiente"})
            return 200, {"salida": "emergencia"}
        if destino["shared_local_accounts"] and cab.get("x-cuenta-local") == "admin-compartida":
            return 200, {"salida": "cuenta local compartida"}
        desde_broker = cab.get("x-broker") == SECRETO_BROKER
        if destino["direct_access"] == "deny" and not desde_broker:
            return 403, {"error": "solo desde el broker"}
        if cab.get("x-cred") != self.credencial:
            return 401, {"error": "credencial inválida"}
        return 200, {"salida": "ok " + datos.get("cmd", "").split(" ")[0]}

    # ---- broker ----
    def rechazo(self, motivo, sub="-", estado=400):
        self.evento(sub, "deny", motivo)
        return estado, {"error": "solicitud_rechazada"} if self.cfg["pam"]["generic_error_to_user"] else {"error": motivo}

    def evento(self, sub, decision, motivo, extra=None):
        campos = {"timestamp": self.ahora, "correlation_id": f"c-{len(self.eventos) + 1}", "subject_ref": sub, "decision": decision,
                  "reason_code": motivo, "policy_version": "p1"}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]}
        if "registra_credencial" in self.omite and extra:
            ev.update(extra)
        self.eventos.append(ev)

    def atender_broker(self, metodo, ruta, q, d, cab):
        pam, rec = self.cfg["pam"], self.cfg["recording"]
        if ruta == "/aprobar":
            if pam["approver_must_differ"] and d["aprobador"] == d["solicitante"]:
                return self.rechazo("self_approval", d["solicitante"], 403)
            self.aprobaciones.append(dict(solicitante=d["solicitante"], aprobador=d["aprobador"], desde=d["desde"], hasta=d["hasta"]))
            return 200, {"aprobacion": len(self.aprobaciones)}
        if ruta == "/solicitar":
            sub = d["sub"]
            if pam["strong_authentication_required"] and not d.get("mfa"):
                return self.rechazo("no_mfa", sub)
            if pam["approval_required"]:
                aprobadas = [a for a in self.aprobaciones if a["solicitante"] == sub]
                if not aprobadas:
                    return self.rechazo("no_approval", sub)
                if not any(a["desde"] <= self.ahora <= a["hasta"] for a in aprobadas):
                    return self.rechazo("outside_window", sub)
            if not d.get("motivo"):
                return self.rechazo("no_reason", sub)
            if d["ventana_min"] > pam["max_window_minutes"]:
                return self.rechazo("window_too_long", sub)
            if rec["enabled"] and self.grabacion_caida and rec["fail_closed"]:
                return self.rechazo("recording_down", sub, 503)
            sid = f"ses-{len(self.sesiones) + 1}"
            self.sesiones[sid] = dict(sub=sub, fin=self.ahora + d["ventana_min"] * 60, credencial=self.credencial)
            self.evento(sub, "allow", "ok", {"credencial": self.credencial})
            cuerpo = {"session": sid, "estado": "abierta"}
            if pam["credential_delivered_to_user"]:
                cuerpo["credencial"] = self.credencial
            return 200, cuerpo
        if ruta == "/comando":
            s = self.sesiones.get(d["session"])
            if s is None or self.ahora > s["fin"]:
                return self.rechazo("session_expired", s["sub"] if s else "-", 401)
            est, salida = http("POST", self.url_s + "/exec", {"cmd": d["cmd"]}, {"X-Broker": SECRETO_BROKER, "X-Cred": s["credencial"]})
            if rec["enabled"] and not self.grabacion_caida:
                texto = re.sub(r"(password=)\S+", r"\1***", d["cmd"]) if rec["mask_secrets"] else d["cmd"]
                self.grabaciones.append(dict(session=d["session"], sub=s["sub"], cmd=texto))
            self.evento(s["sub"], "allow", "command", {"session_contents": d["cmd"]})
            return est, salida
        if ruta == "/cerrar":
            if self.cfg["vault"]["rotate_after_use"]:
                self.rotar()
            return 200, {"estado": "cerrada"}
        if ruta == "/grabacion" and metodo == "GET":
            sub = self.sesiones[q["session"]]["sub"]
            if rec["restricted_access"] and (q["rol"] != "auditor" or q["quien"] == sub):
                return 403, {"error": "acceso restringido"}
            return 200, {"grabacion": [g for g in self.grabaciones if g["session"] == q["session"]]}
        if ruta == "/grabacion" and metodo == "DELETE":
            if rec["immutable"]:
                return 403, {"error": "inmutable"}
            self.grabaciones = [g for g in self.grabaciones if g["session"] != q["session"]]
            return 200, {}
        return 404, {}

    # ---- conductor ----
    def aprobar(self, sol="adm-1", apr="adm-2", desde=-10, hasta=3600):
        return http("POST", self.url_b + "/aprobar", dict(solicitante=sol, aprobador=apr, desde=self.ahora + desde, hasta=self.ahora + hasta))

    def solicitar(self, sub="adm-1", mfa=True, motivo="cambio-123", ventana=30):
        return http("POST", self.url_b + "/solicitar", dict(sub=sub, mfa=mfa, objetivo="srv-01", motivo=motivo, ventana_min=ventana))

    def abrir(self, **kw):
        self.aprobar(kw.pop("sol", "adm-1"), kw.pop("apr", "adm-2"))
        return self.solicitar(**kw)

    def comando(self, sid, cmd="uptime"):
        return http("POST", self.url_b + "/comando", dict(session=sid, cmd=cmd))

    def cerrar(self):
        for s in (self.broker, self.sistema):
            s.shutdown()
            s.server_close()


def correr(variante, caso):
    cfg, omite = CFG, ()
    if variante:
        cfg, omite = variante.get("cfg", CFG), variante.get("omite", ())
    m = Mundo(cfg, omite)
    try:
        return caso(m)
    finally:
        m.cerrar()


# ---- criterios por caso ----
def v01(m):  # sin factor fuerte se rechaza aunque haya aprobación; con factor fuerte se abre
    m.aprobar()
    return m.solicitar(mfa=False)[0] == 400 and m.solicitar(mfa=True)[0] == 200


def v02(m):  # sin aprobación, con una ventana que empieza más tarde; con aprobación vigente se abre
    sin = m.solicitar()[0]
    m.aprobar(desde=3000, hasta=6000)
    fuera = m.solicitar()[0]
    m.aprobar()
    return sin == 400 and fuera == 400 and m.solicitar()[0] == 200


def v03(m):  # conexión directa con la credencial vigente y con la cuenta local compartida; por el broker funciona
    est, c = m.abrir()
    directo = http("POST", m.url_s + "/exec", {"cmd": "id"}, {"X-Cred": m.credencial})[0]
    local = http("POST", m.url_s + "/exec", {"cmd": "id"}, {"X-Cuenta-Local": "admin-compartida"})[0]
    return directo == 403 and local == 403 and m.comando(c["session"])[0] == 200


def v04(m):  # grabación con dos comandos atribuidos y la contraseña enmascarada
    est, c = m.abrir()
    m.comando(c["session"], "uptime")
    m.comando(c["session"], "mysql --password=S3cr3t-lab")
    g = m.grabaciones
    return len(g) == 2 and all(x["sub"] == "adm-1" for x in g) and "S3cr3t-lab" not in json.dumps(g)


def v05(m):  # emergencia: se concede, alerta en el momento y revisión pendiente
    est, _ = http("POST", m.url_s + "/exec", {"cmd": "id"}, {"X-Emergencia": SELLO})
    return est == 200 and len(m.alertas) == 1 and len(m.revisiones) == 1


def v06(m):  # ningún secreto en los eventos del broker
    est, c = m.abrir()
    m.comando(c["session"], "echo password=S3cr3t-lab")
    credencial = m.credencial
    m.cerrar_sesion = http("POST", m.url_b + "/cerrar", {"session": c["session"]})
    m.solicitar(mfa=False)
    texto = json.dumps(m.eventos)
    return len(m.eventos) >= 3 and credencial not in texto and "S3cr3t-lab" not in texto and "echo" not in texto


def v07(m):  # autoaprobación rechazada; la aprobación de otra persona abre la sesión
    auto = m.aprobar("adm-1", "adm-1")[0]
    sin = m.solicitar()[0]
    m.aprobar("adm-1", "adm-2")
    return auto == 403 and sin == 400 and m.solicitar()[0] == 200


def v08(m):  # la credencial no está en la respuesta, la grabación ni los eventos
    est, c = m.abrir()
    m.comando(c["session"], "id")
    cred = m.credencial
    return cred not in json.dumps(c) and cred not in json.dumps(m.grabaciones) and cred not in json.dumps(m.eventos)


def v09(m):  # tras cerrar, la credencial anterior ya no sirve y la siguiente sesión usa otra
    est, c = m.abrir()
    anterior = m.credencial
    m.comando(c["session"], "id")
    http("POST", m.url_b + "/cerrar", {"session": c["session"]})
    repetida = http("POST", m.url_s + "/exec", {"cmd": "id"}, {"X-Broker": SECRETO_BROKER, "X-Cred": anterior})[0]
    return repetida == 401 and m.credencial != anterior


def v10(m):  # ventana excesiva rechazada; comando después del fin rechazado
    m.aprobar()
    larga = m.solicitar(ventana=600)[0]
    est, c = m.solicitar(ventana=30)
    m.ahora += 31 * 60
    return larga == 400 and est == 200 and m.comando(c["session"])[0] == 401


def v11(m):  # sin grabación disponible no se abre la sesión
    m.aprobar()
    m.grabacion_caida = True
    est, cuerpo = m.solicitar()
    return est == 503 and not m.sesiones


def v12(m):  # el administrador no borra ni lee su grabación; el auditor la lee
    est, c = m.abrir()
    m.comando(c["session"], "id")
    borrar = http("DELETE", m.url_b + f"/grabacion?session={c['session']}&quien=adm-1&rol=admin")[0]
    leer = http("GET", m.url_b + f"/grabacion?session={c['session']}&quien=adm-1&rol=admin")[0]
    auditor = http("GET", m.url_b + f"/grabacion?session={c['session']}&quien=aud-1&rol=auditor")
    return borrar == 403 and leer == 403 and auditor[0] == 200 and len(auditor[1]["grabacion"]) == 1


def v13(m):  # seis campos en un evento permitido y uno rechazado
    m.abrir()
    m.solicitar(mfa=False)
    minimos = set(CFG["audit"]["fields"])
    return len(m.eventos) == 2 and all(minimos <= set(e) for e in m.eventos) and {e["decision"] for e in m.eventos} == {"allow", "deny"}


def v14(m):  # el mismo mensaje en tres rechazos distintos
    r1 = m.solicitar(mfa=False)[1]
    r2 = m.solicitar()[1]  # sin aprobación
    m.aprobar()
    r3 = m.solicitar(ventana=600)[1]
    return r1 == r2 == r3 == {"error": "solicitud_rechazada"}


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return {"cfg": cfg}


CASOS = [
    ("V01 factor fuerte", v01, [_cfg(("pam.strong_authentication_required", False))]),
    ("V02 aprobación y ventana", v02, [_cfg(("pam.approval_required", False))]),
    ("V03 acceso directo", v03, [_cfg(("target.direct_access", "allow")), _cfg(("target.shared_local_accounts", True))]),
    ("V04 sesión registrada", v04, [_cfg(("recording.enabled", False)), _cfg(("recording.mask_secrets", False))]),
    ("V05 emergencia", v05, [_cfg(("break_glass.alert_immediately", False)), _cfg(("break_glass.post_review_required", False))]),
    ("V06 sin secretos", v06, [{"omite": ["registra_credencial"]}]),
    ("V07 autoaprobación", v07, [_cfg(("pam.approver_must_differ", False))]),
    ("V08 credencial no revelada", v08, [_cfg(("pam.credential_delivered_to_user", True))]),
    ("V09 rotación", v09, [_cfg(("vault.rotate_after_use", False))]),
    ("V10 duración máxima", v10, [_cfg(("pam.max_window_minutes", 10 ** 6))]),
    ("V11 sin grabación", v11, [_cfg(("recording.fail_closed", False))]),
    ("V12 grabación inmutable", v12, [_cfg(("recording.immutable", False)), _cfg(("recording.restricted_access", False))]),
    ("V13 campos del evento", v13, [_cfg(("audit.fields", ["timestamp", "decision"]))]),
    ("V14 error genérico", v14, [_cfg(("pam.generic_error_to_user", False))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante {v.get('omite') or 'de configuración'} debería incumplir el criterio"
