"""ESCRITO A MANO (no lo genera build_pruebas.py). Tickets, champions, autoridades, hallazgos y relojes sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «sistema de tickets y escalamiento» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún sistema de
tickets, producto, hallazgo, correo ni persona reales, y NINGUNA prueba envía un mensaje: los tickets, los roles y los días son
diccionarios y números en memoria con nombres sintéticos. El simulador es un modelo del patrón, no de un producto:
  - abrir: exige la sesión del champion y rechaza evidencia con un secreto o un dato real;
  - escalar y clasificar: lleva el hallazgo a la arquitectura de seguridad; solo ella fija la severidad;
  - alerta: marca una escalación sin respuesta pasado el plazo;
  - aceptar y vigente: solo la autoridad delegada acepta, con motivo y un vencimiento máximo; vencida, el riesgo vuelve a estar abierto;
  - asignar, criterio y corregir: exige responsable y plazo, y un criterio de cierre fijado antes de corregir;
  - retest y cerrar: el retest lo ejecuta una persona distinta de quien corrigió; no se cierra sin escalar ni sin un retest aprobado;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: el sistema de tickets real y sus permisos (V01, V06, V07), la asignación real de la autoridad (V02), la prueba repetida
sobre el producto (V03, V13), el detector real de secretos (V05), los relojes y las alertas reales (V08, V10), el backlog real (V11, V12)
y el registro y el canal de respuesta reales (V04, V14, V15).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_escalamiento_simulado.py -v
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

SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1
CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref"]
MAX_RESPUESTA_DIAS = 10
MAX_ACEPTACION_DIAS = 180
MAX_REMEDIACION_DIAS = 90


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.c = cfg["champions"]
        self.eventos = []
        self.n = 0
        self.tickets = {}

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, aprobador=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto, "approver_ref": aprobador}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        if "session_contents" not in excl and "sesion_contenido" in extra:
            ev["sesion_contenido"] = extra["sesion_contenido"]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        cid = self._evento(sujeto, "deny", motivo, **kw)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, sujeto, motivo, extra_resp=None, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(extra_resp or {})
        return 200, r

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    # F05: abrir el ticket
    def op_abrir(self, b):
        ex = self._extra(b)
        if self.c["ticket_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, b["champion"], "sin_sesion", "no hay sesión del champion", operacion="abrir", objeto=b["finding_id"], extra=ex)
        if self.c["evidence"] == "redacted" and set(b.get("evidencia", [])) & {"secreto", "dato_real"}:
            return self._rechazo(422, b["champion"], "evidencia_sin_redactar", "la evidencia contiene un secreto o un dato real",
                                 operacion="abrir", objeto=b["finding_id"], extra=ex)
        self.tickets[b["finding_id"]] = {"dia": b.get("dia", 0), "escalado": False, "destino": None, "severidad": None, "respuesta_dia": None,
                                         "criterio": None, "corregido": False, "corrigio": None, "retest": None, "cerrado": False,
                                         "aceptado_hasta": None, "owner": None}
        return self._admitido(b["champion"], "ticket_abierto", operacion="abrir", objeto=b["finding_id"], extra=ex)

    # F01: escalar y clasificar
    def op_escalar(self, b):
        t = self.tickets[b["finding_id"]]
        t["escalado"], t["destino"] = True, self.c["escalation_route"]
        return self._admitido("champion", "hallazgo_escalado", extra_resp={"destino": t["destino"]}, operacion="escalar", objeto=b["finding_id"])

    def op_clasificar(self, b):
        if self.c["severity_set_by"] == "security-architecture" and b["rol"] != "arquitectura":
            return self._rechazo(403, b["rol"], "severidad_no_autorizada", "solo la arquitectura fija la severidad", operacion="clasificar", objeto=b["finding_id"])
        self.tickets[b["finding_id"]]["severidad"] = b["severidad"]
        return self._admitido(b["rol"], "severidad_fijada", operacion="clasificar", objeto=b["finding_id"])

    def op_responder(self, b):
        self.tickets[b["finding_id"]]["respuesta_dia"] = b["dia"]
        return 200, {"ok": True}

    def op_alerta(self, b):
        t = self.tickets[b["finding_id"]]
        return 200, {"alerta": t["respuesta_dia"] is None and b["dia"] - t["dia"] > self.c["response_days"]}

    # F06 y F09: aceptación
    def op_aceptar(self, b):
        ex, sol = self._extra(b), b["actor"]
        if self.c["acceptance"] == "delegated-authority" and b["rol"] != "autoridad_delegada":
            return self._rechazo(403, sol, "sin_autoridad", "el rol no puede aceptar riesgos", operacion="aceptar", objeto=b["finding_id"], extra=ex)
        if self.c["acceptance_reason"] == "required" and not b.get("motivo"):
            return self._rechazo(422, sol, "sin_motivo", "la aceptación no tiene motivo", operacion="aceptar", objeto=b["finding_id"], aprobador=sol, extra=ex)
        if not b.get("dias") or b["dias"] > self.c["acceptance_max_days"]:
            return self._rechazo(422, sol, "vencimiento_excesivo", f"{b.get('dias')} días supera el máximo", operacion="aceptar",
                                 objeto=b["finding_id"], aprobador=sol, extra=ex)
        self.tickets[b["finding_id"]]["aceptado_hasta"] = b.get("dia", 0) + b["dias"]
        return self._admitido(b["solicitante"], "riesgo_aceptado", operacion="aceptar", objeto=b["finding_id"], aprobador=sol, extra=ex)

    def op_vigente(self, b):
        hasta = self.tickets[b["finding_id"]]["aceptado_hasta"]
        return 200, {"estado": "aceptado" if hasta is not None and b["dia"] <= hasta else "abierto"}

    # F02: responsable, plazo, criterio y corrección
    def op_asignar(self, b):
        if self.c["owner_required"] and not b.get("responsable"):
            return self._rechazo(422, "arquitectura", "sin_responsable", "el hallazgo no tiene responsable", operacion="asignar", objeto=b["finding_id"])
        if b["vence_dia"] - b["dia"] > self.c["remediation_days"]:
            return self._rechazo(422, "arquitectura", "plazo_excesivo", "el plazo supera el máximo", operacion="asignar", objeto=b["finding_id"])
        self.tickets[b["finding_id"]]["owner"] = b.get("responsable")
        return self._admitido("arquitectura", "hallazgo_asignado", operacion="asignar", objeto=b["finding_id"])

    def op_criterio(self, b):
        t = self.tickets[b["finding_id"]]
        if self.c["closure_criteria"] == "before-fix" and t["corregido"]:
            return self._rechazo(409, "backlog", "criterio_tardio", "el criterio se cambió después de corregir", operacion="criterio", objeto=b["finding_id"])
        t["criterio"] = b["criterio"]
        return self._admitido("backlog", "criterio_fijado", operacion="criterio", objeto=b["finding_id"])

    def op_corregir(self, b):
        t = self.tickets[b["finding_id"]]
        if self.c["closure_criteria"] == "before-fix" and not t["criterio"]:
            return self._rechazo(409, b["autor"], "sin_criterio", "no hay criterio de cierre", operacion="corregir", objeto=b["finding_id"])
        t["corregido"], t["corrigio"] = True, b["autor"]
        return self._admitido(b["autor"], "hallazgo_corregido", operacion="corregir", objeto=b["finding_id"])

    # F07 y F08: retest y cierre
    def op_retest(self, b):
        t = self.tickets[b["finding_id"]]
        if self.c["retest_independent"] and b["ejecutor"] == t["corrigio"]:
            return self._rechazo(403, b["ejecutor"], "retest_no_independiente", "quien corrigió ejecuta el retest", operacion="retest", objeto=b["finding_id"])
        t["retest"] = "pass"
        return self._admitido(b["ejecutor"], "retest_aprobado", operacion="retest", objeto=b["finding_id"])

    def op_cerrar(self, b):
        t = self.tickets[b["finding_id"]]
        if self.c["escalation_route"] == "SAE" and not t["escalado"]:
            return self._rechazo(409, b["actor"], "sin_escalamiento", "el hallazgo no se escaló", operacion="cerrar", objeto=b["finding_id"])
        if self.c["closure"] == "retest" and t["retest"] != "pass":
            return self._rechazo(409, b["actor"], "sin_retest", "no hay un retest aprobado", operacion="cerrar", objeto=b["finding_id"])
        t["cerrado"] = True
        return self._admitido(b["actor"], "hallazgo_cerrado", operacion="cerrar", objeto=b["finding_id"])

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


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


def abrir(s, fid="H-01", **kw):
    base = {"champion": "champion-a", "finding_id": fid, "sesion": "valida", "evidencia": ["redactada"], "dia": 0}
    base.update(kw)
    return s.llamar("abrir", **base)


def preparar(s, fid="H-01"):
    """Ticket abierto, escalado, con criterio fijado y corregido por «ana»."""
    abrir(s, fid)
    s.llamar("escalar", finding_id=fid)
    s.llamar("criterio", finding_id=fid, criterio="repetir la prueba P-01")
    s.llamar("corregir", finding_id=fid, autor="ana")


def aceptar(s, **kw):
    base = {"finding_id": "H-01", "actor": "autoridad-x", "rol": "autoridad_delegada", "solicitante": "champion-a", "motivo": "ventana acordada", "dias": 30, "dia": 0}
    base.update(kw)
    return s.llamar("aceptar", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        abrir(s)
        c, r = s.llamar("cerrar", finding_id="H-01", actor="champion-a")
        e = s.llamar("escalar", finding_id="H-01")[1]
        return c == 409 and r["reason_code"] == "sin_escalamiento" and e["destino"] == "SAE"
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        abrir(s)
        champion = codigo(s, "aceptar", finding_id="H-01", actor="champion-a", rol="champion", solicitante="champion-a", motivo="m", dias=30)
        autoridad = aceptar(s)[0]
        return (champion, autoridad) == (403, 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        preparar(s)
        sin = s.llamar("cerrar", finding_id="H-01", actor="champion-a")
        s.llamar("retest", finding_id="H-01", ejecutor="luis")
        con_ = codigo(s, "cerrar", finding_id="H-01", actor="champion-a")
        return sin[0] == 409 and sin[1]["reason_code"] == "sin_retest" and con_ == 200
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        abrir(s, evidencia=["secreto"], credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        s.llamar("aceptar", finding_id="H-01", actor="champion-a", rol="champion", solicitante="champion-a", motivo="m", dias=30,
                 credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        secreto = abrir(s, "H-01", evidencia=["secreto"])[0]
        real = abrir(s, "H-02", evidencia=["dato_real"])[0]
        limpia = abrir(s, "H-03", evidencia=["redactada"])[0]
        return (secreto, real, limpia) == (422, 422, 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        sin = abrir(s, "H-01", sesion=None)[0]
        con_ = abrir(s, "H-02")[0]
        return (sin, con_) == (401, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        abrir(s)
        celula = codigo(s, "clasificar", finding_id="H-01", rol="champion", severidad="baja")
        arquitectura = codigo(s, "clasificar", finding_id="H-01", rol="arquitectura", severidad="alta")
        return (celula, arquitectura) == (403, 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        abrir(s, "H-01")
        abrir(s, "H-02")
        s.llamar("responder", finding_id="H-02", dia=2)
        dia3 = s.llamar("alerta", finding_id="H-01", dia=3)[1]["alerta"]
        dia6 = s.llamar("alerta", finding_id="H-01", dia=6)[1]["alerta"]
        respondido = s.llamar("alerta", finding_id="H-02", dia=6)[1]["alerta"]
        return dia3 is False and dia6 is True and respondido is False and cfg["champions"]["response_days"] <= MAX_RESPUESTA_DIAS
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        abrir(s)
        sin = aceptar(s, motivo=None)[0]
        con_ = aceptar(s)[0]
        evs = s.llamar("eventos")[1]["eventos"]
        return (sin, con_) == (422, 200) and evs[-1].get("approver_ref") == "autoridad-x"
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        abrir(s)
        larga = aceptar(s, dias=365)[0]
        corta = aceptar(s, dias=30)[0]
        d10 = s.llamar("vigente", finding_id="H-01", dia=10)[1]["estado"]
        d31 = s.llamar("vigente", finding_id="H-01", dia=31)[1]["estado"]
        return (larga, corta, d10, d31) == (422, 200, "aceptado", "abierto") and cfg["champions"]["acceptance_max_days"] <= MAX_ACEPTACION_DIAS
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        abrir(s)
        sin = codigo(s, "asignar", finding_id="H-01", dia=0, vence_dia=20)
        largo = codigo(s, "asignar", finding_id="H-01", responsable="equipo-pagos", dia=0, vence_dia=60)
        bien = codigo(s, "asignar", finding_id="H-01", responsable="equipo-pagos", dia=0, vence_dia=20)
        return (sin, largo, bien) == (422, 422, 200) and cfg["champions"]["remediation_days"] <= MAX_REMEDIACION_DIAS
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        abrir(s)
        sin = codigo(s, "corregir", finding_id="H-01", autor="ana")
        s.llamar("criterio", finding_id="H-01", criterio="repetir la prueba P-01")
        con_ = codigo(s, "corregir", finding_id="H-01", autor="ana")
        tarde = codigo(s, "criterio", finding_id="H-01", criterio="criterio más laxo")
        return (sin, con_, tarde) == (409, 200, 409)
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        preparar(s)
        propio = codigo(s, "retest", finding_id="H-01", ejecutor="ana")
        otro = codigo(s, "retest", finding_id="H-01", ejecutor="luis")
        return (propio, otro) == (403, 200)
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        abrir(s)
        c, r = s.llamar("aceptar", finding_id="H-01", actor="champion-a", rol="champion", solicitante="champion-a", motivo="m", dias=30)
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        abrir(s)
        aceptar(s)
        s.llamar("aceptar", finding_id="H-01", actor="champion-a", rol="champion", solicitante="champion-a", motivo="m", dias=30)
        evs = s.llamar("eventos")[1]["eventos"]
        aprobado, rechazado = evs[-2], evs[-1]
        return (all(set(CAMPOS) <= set(e) for e in (aprobado, rechazado)) and aprobado.get("approver_ref") == "autoridad-x"
                and aprobado["subject_ref"] == "champion-a" and rechazado["decision"] == "deny")
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "champions.escalation_route", "team")]),
    "V02": (crit_v02, [con(CFG, "champions.acceptance", "champion")]),
    "V03": (crit_v03, [con(CFG, "champions.closure", "none")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "champions.evidence", "as-is")]),
    "V06": (crit_v06, [con(CFG, "champions.ticket_auth", "none")]),
    "V07": (crit_v07, [con(CFG, "champions.severity_set_by", "champion")]),
    "V08": (crit_v08, [con(CFG, "champions.response_days", 365)]),
    "V09": (crit_v09, [con(CFG, "champions.acceptance_reason", "optional"),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "approver_ref"])]),
    "V10": (crit_v10, [con(CFG, "champions.acceptance_max_days", 3650)]),
    "V11": (crit_v11, [con(CFG, "champions.owner_required", False), con(CFG, "champions.remediation_days", 365)]),
    "V12": (crit_v12, [con(CFG, "champions.closure_criteria", "any-time")]),
    "V13": (crit_v13, [con(CFG, "champions.retest_independent", False)]),
    "V14": (crit_v14, [con(CFG, "response.detail", "full")]),
    "V15": (crit_v15, [con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "approver_ref"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "object_ref"])]),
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
