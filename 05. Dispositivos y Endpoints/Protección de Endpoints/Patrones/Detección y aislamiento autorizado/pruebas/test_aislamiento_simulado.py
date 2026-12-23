"""ESCRITO A MANO (no lo genera build_pruebas.py). Equipos, agentes, firmas, personas y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V14 contra una «consola de detección y aislamiento» simulada que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún
endpoint, agente EDR, consola, red ni SOC reales, y NINGUNA prueba aísla, apaga, borra ni reconfigura un equipo real: los
«equipos» son diccionarios en memoria, el «aislamiento» es un campo de ese diccionario que pasa de «normal» a «aislado», la «firma»
es un texto (valida o invalida; no hay criptografía) y el reloj es un número que pasa cada prueba. El simulador es un modelo del
patrón, no de un producto:
  - telemetria y salud: autentica al agente por su firma, guarda el último reporte y lista los sensores silenciosos, también los
    registrados que nunca reportaron;
  - alerta: rechaza la evidencia más vieja que el plazo;
  - solicitar y aprobar: exigen un caso abierto por una alerta, limitan la autorización al host del caso y exigen una solicitud previa,
    un aprobador distinto, de un solo uso y con vencimiento; la aprobación registra quién la dio;
  - aislar: descarta la orden sin firma válida (ligada al equipo y al caso), exige un caso con autorización para ese equipo, trata el
    equipo no registrado como de impacto alto, exige la aprobación (del mismo caso y host) para el impacto alto, toma el aprobador de la
    aprobación y no de la petición, rechaza apagar el equipo, conserva el canal de gestión y fija un vencimiento;
  - revertir y estado: revierte solo el rol «soc» y con el caso del aislamiento, por el canal de gestión, y marcan como vencido el
    aislamiento que nadie renovó;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que un EDR real lo tenga.
Siguen manuales: detener un agente real y el reloj real (V01, V06, V11), la clasificación real de activos críticos y el aislamiento
real (V02, V03), la autenticación y la firma reales (V05, V10), el procedimiento real para un brote extendido (V07), la identidad
real de las personas (V08), el almacén de aprobaciones (V09), la captura real de evidencia volátil y su cadena de custodia (V12) y el
registro y la respuesta reales (V04, V13, V14).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_aislamiento_simulado.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "device_id", "case_id", "approver_ref"]
MAX_SILENCIO_MIN = 30
MAX_EVIDENCIA_MIN = 30
MAX_APROBACION_MIN = 60
MAX_AISLAMIENTO_H = 72
MIN, H = 60, 3600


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
        self.cfg, self.e = cfg, cfg["edr"]
        self.eventos, self.n = [], 0
        self.equipos = {}      # device_id -> {"impacto", "red", "canal", "encendido", "vence"}
        self.reportes = {}     # device_id -> último reporte (segundos)
        self.casos = {}        # caso -> {"host", "solicitante"}
        self.aprobaciones = {}  # approval_ref -> datos
        self.solicitudes = 0

    def equipo(self, dev, impacto="bajo"):
        return self.equipos.setdefault(dev, {"impacto": impacto, "red": "normal", "canal": True, "encendido": True, "vence": None, "caso": None})

    def _evento(self, sujeto, decision, motivo, dev=None, caso=None, aprobador=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "device_id": dev, "case_id": caso, "approver_ref": aprobador}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl, extra = self.cfg["audit"].get("exclude", []), extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        cid = self._evento(sujeto, "deny", motivo, **kw)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, sujeto, motivo, resp=None, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    @staticmethod
    def _x(b):
        return {"credencial": b.get("credencial"), "token": b.get("token")}

    def op_equipo(self, b):
        self.equipo(b["device_id"], b.get("impacto", "bajo"))
        return 200, {"ok": True}

    # F01: telemetría y salud
    def op_telemetria(self, b):
        dev, x = b["device_id"], self._x(b)
        if self.e["agent_auth"] == "required" and b.get("firma_agente") != "valida":
            return self._rechazo(401, "consola", "agente_no_autenticado", "la firma del agente no es válida", dev=dev, extra=x)
        self.reportes[dev] = b.get("t", 0)
        return self._admitido("consola", "evento_aceptado", dev=dev, extra=x)

    def op_salud(self, b):
        if self.e["sensor_health"] != "monitored":
            return 200, {"silenciosos": []}
        lim = self.e["sensor_silence_max_minutes"] * MIN
        callados = {d for d, t in self.reportes.items() if b["t"] - t > lim}
        return 200, {"silenciosos": sorted(callados | (set(self.equipos) - set(self.reportes)))}

    # F05: alerta
    def op_alerta(self, b):
        dev, caso, x = b["device_id"], b["caso"], self._x(b)
        if (b["t"] - b["evidencia_t"]) > self.e["evidence_max_age_minutes"] * MIN:
            return self._rechazo(409, "soc", "evidencia_vieja", "la evidencia es más vieja que el plazo", dev=dev, caso=caso, extra=x)
        self.casos[caso] = {"host": dev}
        return self._admitido("soc", "alerta_valida", dev=dev, caso=caso, extra=x)

    # F06: solicitud
    def op_solicitar(self, b):
        caso, hosts, sol, x = b["caso"], b["hosts"], b["solicitante"], self._x(b)
        c = self.casos.get(caso)
        if c is None:
            return self._rechazo(409, sol, "caso_inexistente", "el caso no existe", caso=caso, extra=x)
        if self.e["isolation_scope"] == "single-host" and hosts != [c["host"]]:
            return self._rechazo(403, sol, "alcance_excedido", "la autorización excede el host del caso", dev=c["host"], caso=caso, extra=x)
        c["solicitante"] = sol
        return self._admitido(sol, "solicitud_registrada", dev=c["host"], caso=caso, extra=x)

    # F07: aprobación
    def op_aprobar(self, b):
        caso, apr, x = b["caso"], b["aprobador"], self._x(b)
        c = self.casos.get(caso)
        if c is None:
            return self._rechazo(409, apr, "caso_inexistente", "el caso no existe", caso=caso, aprobador=apr, extra=x)
        if "solicitante" not in c:
            return self._rechazo(409, apr, "sin_solicitud", "el caso no tiene solicitud", dev=c["host"], caso=caso, aprobador=apr, extra=x)
        if self.e["approver_must_differ"] and apr == c.get("solicitante"):
            return self._rechazo(403, apr, "autoaprobacion", "el aprobador es el solicitante", dev=c["host"], caso=caso, aprobador=apr, extra=x)
        self.solicitudes += 1
        ref = f"ap-{self.solicitudes:04d}"
        self.aprobaciones[ref] = {"caso": caso, "host": c["host"], "aprobador": apr, "exp": b["t"] + self.e["approval_ttl_minutes"] * MIN, "usada": False}
        return self._admitido(c.get("solicitante"), "aprobacion_emitida", {"approval_ref": ref}, dev=c["host"], caso=caso, aprobador=apr, extra=x)

    # F02: orden de aislamiento (solo en memoria: no se aísla nada)
    def op_aislar(self, b):
        dev, caso, sol, t, x = b["device_id"], b["caso"], b["solicitante"], b["t"], self._x(b)
        eq = self.equipos.get(dev) or self.equipo(dev, "alto")  # equipo no registrado: impacto alto
        if self.e["order_signature"] == "required" and (b.get("firma") != "valida" or b.get("firmada_para", [dev, caso]) != [dev, caso]):
            return self._rechazo(403, "agente", "orden_no_firmada", "la orden no tiene firma válida para este equipo y caso", dev=dev, caso=caso, extra=x)
        c = self.casos.get(caso)
        if c is None or c["host"] != dev or "solicitante" not in c:
            return self._rechazo(403, sol, "sin_autorizacion", "no hay un caso con autorización para este equipo", dev=dev, caso=caso, extra=x)
        aprobador = None
        if self.e["isolation_approval"] == "required-by-impact" and eq["impacto"] == "alto":
            a = self.aprobaciones.get(b.get("approval_ref"))
            if a is None:
                return self._rechazo(403, sol, "sin_aprobacion", "falta la aprobación", dev=dev, caso=caso, extra=x)
            if a["caso"] != caso or a["host"] != dev or t > a["exp"] or (self.e["approval_single_use"] and a["usada"]):
                return self._rechazo(403, sol, "aprobacion_invalida", "la aprobación no sirve para esta orden", dev=dev, caso=caso, extra=x)
            a["usada"] = True
            aprobador = a["aprobador"]
        if self.e["preserve_evidence"] and b.get("accion", "red") != "red":
            return self._rechazo(403, sol, "accion_destructiva", "solo se aísla la red", dev=dev, caso=caso, aprobador=aprobador, extra=x)
        eq["red"] = "aislado"
        eq["canal"] = self.e["management_channel"] == "preserved"
        eq["encendido"] = b.get("accion", "red") == "red"
        eq["vence"] = t + self.e["isolation_max_hours"] * H
        eq["caso"] = caso
        return self._admitido(sol, "aislamiento_aplicado", {"encendido": eq["encendido"]}, dev=dev, caso=caso, aprobador=aprobador, extra=x)

    def op_revertir(self, b):
        dev, caso, x = b["device_id"], b.get("caso"), self._x(b)
        eq = self.equipos.get(dev)
        if eq is None or b.get("rol") != "soc" or caso is None or caso != eq["caso"]:
            return self._rechazo(403, b.get("rol", "desconocido"), "sin_autoridad", "solo el SOC, con el caso del aislamiento, revierte", dev=dev, caso=caso, extra=x)
        if not eq["canal"]:
            return self._rechazo(409, "soc", "sin_canal_de_gestion", "no hay canal para revertir", dev=dev, caso=caso, extra=x)
        eq["red"], eq["vence"] = "normal", None
        return self._admitido("soc", "aislamiento_revertido", {"red": "normal"}, dev=dev, caso=caso, extra=x)

    def op_estado(self, b):
        eq = self.equipo(b["device_id"])
        if eq["red"] == "aislado" and eq["vence"] is not None and b["t"] > eq["vence"]:
            return 200, {"red": "aislado", "estado": "vencido"}
        return 200, {"red": eq["red"], "estado": eq["red"], "encendido": eq["encendido"], "canal": eq["canal"]}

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
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def cod(s, op, **kw):
    return s.llamar(op, **kw)[0]


def autorizar(s, dev, caso="c-1", t=0):
    """Alerta y solicitud válidas para un equipo (sin aprobación)."""
    s.llamar("alerta", device_id=dev, caso=caso, evidencia_t=t, t=t)
    s.llamar("solicitar", caso=caso, hosts=[dev], solicitante="ana")


def aprobacion(s, dev, caso="c-1", t=0):
    """Alerta, solicitud y aprobación válidas para un equipo; devuelve la referencia."""
    autorizar(s, dev, caso, t)
    return s.llamar("aprobar", caso=caso, aprobador="luis", t=t)[1]["approval_ref"]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        s.llamar("telemetria", device_id="e-1", firma_agente="valida", t=0)
        s.llamar("telemetria", device_id="e-2", firma_agente="valida", t=0)
        s.llamar("telemetria", device_id="e-1", firma_agente="valida", t=10 * MIN)
        s.llamar("equipo", device_id="e-3")  # registrado, nunca reportó
        sil = s.llamar("salud", t=16 * MIN)[1]["silenciosos"]
        return sil == ["e-2", "e-3"] and cfg["edr"]["sensor_silence_max_minutes"] <= MAX_SILENCIO_MIN
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        s.llamar("equipo", device_id="e-alto", impacto="alto")
        s.llamar("equipo", device_id="e-bajo", impacto="bajo")
        autorizar(s, "e-alto", "c-1")
        sin = s.llamar("aislar", device_id="e-alto", caso="c-1", solicitante="ana", firma="valida", t=5)
        ref = aprobacion(s, "e-alto")
        con_apr = cod(s, "aislar", device_id="e-alto", caso="c-1", solicitante="ana", firma="valida", approval_ref=ref, aprobador="luis", t=5)
        autorizar(s, "e-bajo", "c-2")
        bajo = cod(s, "aislar", device_id="e-bajo", caso="c-2", solicitante="ana", firma="valida", t=5)
        # sin caso con autorización para ese equipo no se aísla, aunque el equipo sea de impacto bajo
        s.llamar("equipo", device_id="e-bajo-2", impacto="bajo")
        sin_caso = s.llamar("aislar", device_id="e-bajo-2", caso="c-9", solicitante="ana", firma="valida", t=5)
        ajeno = cod(s, "aislar", device_id="e-bajo-2", caso="c-2", solicitante="ana", firma="valida", t=5)
        s.llamar("alerta", device_id="e-bajo-2", caso="c-8", evidencia_t=0, t=0)  # alerta sin solicitud de autorización
        sin_solicitud = cod(s, "aislar", device_id="e-bajo-2", caso="c-8", solicitante="ana", firma="valida", t=5)
        # un equipo no registrado se trata como de impacto alto: con caso autorizado pero sin aprobación se rechaza
        autorizar(s, "e-nuevo", "c-3")
        nuevo = s.llamar("aislar", device_id="e-nuevo", caso="c-3", solicitante="ana", firma="valida", t=5)
        estado = s.llamar("estado", device_id="e-bajo-2", t=6)[1]["red"]
        return (sin[0] == 403 and sin[1]["reason_code"] == "sin_aprobacion" and con_apr == 200 and bajo == 200
                and sin_caso[0] == 403 and sin_caso[1]["reason_code"] == "sin_autorizacion"
                and ajeno == 403 and sin_solicitud == 403 and estado == "normal"
                and nuevo[0] == 403 and nuevo[1]["reason_code"] == "sin_aprobacion")
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        s.llamar("equipo", device_id="e-1", impacto="bajo")
        autorizar(s, "e-1", "c-1")
        s.llamar("aislar", device_id="e-1", caso="c-1", solicitante="ana", firma="valida", t=0)
        # quien no es del SOC o con el caso de otro aislamiento no revierte
        sin_rol = s.llamar("revertir", device_id="e-1", caso="c-1", rol="analista")
        otro_caso = s.llamar("revertir", device_id="e-1", caso="c-9", rol="soc")
        sin_caso = cod(s, "revertir", device_id="e-1", rol="soc")
        aislado = s.llamar("estado", device_id="e-1", t=1)[1]["red"]
        r = s.llamar("revertir", device_id="e-1", caso="c-1", rol="soc")
        normal = s.llamar("estado", device_id="e-1", t=1)[1]["red"]
        s.llamar("aislar", device_id="e-1", caso="c-1", solicitante="ana", firma="valida", t=10)
        canal = s.llamar("estado", device_id="e-1", t=11)[1]["canal"]
        # canal de gestión cortado (estado forzado): la reversión falla con 409 y el equipo sigue aislado
        s.estado.equipos["e-1"]["canal"] = False
        sin_canal = s.llamar("revertir", device_id="e-1", caso="c-1", rol="soc")
        sigue = s.llamar("estado", device_id="e-1", t=12)[1]["red"]
        return (r[0] == 200 and normal == "normal" and canal is True and sin_rol[0] == 403 and sin_rol[1]["reason_code"] == "sin_autoridad"
                and otro_caso[0] == 403 and sin_caso == 403 and aislado == "aislado"
                and sin_canal[0] == 409 and sin_canal[1]["reason_code"] == "sin_canal_de_gestion" and sigue == "aislado")
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        x = dict(credencial=CRED, token=TOKEN)
        s.llamar("equipo", device_id="e-alto", impacto="alto")
        s.llamar("telemetria", device_id="e-alto", firma_agente="invalida", **x)
        s.llamar("alerta", device_id="e-alto", caso="c-1", evidencia_t=0, t=0, **x)
        s.llamar("solicitar", caso="c-1", hosts=["e-alto", "e-2"], solicitante="ana", **x)
        s.llamar("aprobar", caso="c-1", aprobador="ana", t=0, **x)
        s.llamar("aislar", device_id="e-alto", caso="c-1", solicitante="ana", firma="valida", t=5, **x)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        falsa = s.llamar("telemetria", device_id="e-1", firma_agente="invalida", t=0)
        sil = s.llamar("salud", t=60 * MIN)[1]["silenciosos"]
        buena = cod(s, "telemetria", device_id="e-1", firma_agente="valida", t=0)
        return falsa[0] == 401 and falsa[1]["reason_code"] == "agente_no_autenticado" and sil == [] and buena == 200
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        reciente = cod(s, "alerta", device_id="e-1", caso="c-1", evidencia_t=55 * MIN, t=60 * MIN)
        vieja = s.llamar("alerta", device_id="e-2", caso="c-2", evidencia_t=0, t=60 * MIN)
        return reciente == 200 and vieja[0] == 409 and vieja[1]["reason_code"] == "evidencia_vieja" and cfg["edr"]["evidence_max_age_minutes"] <= MAX_EVIDENCIA_MIN
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        s.llamar("alerta", device_id="e-1", caso="c-1", evidencia_t=0, t=0)
        uno = cod(s, "solicitar", caso="c-1", hosts=["e-1"], solicitante="ana")
        tres = s.llamar("solicitar", caso="c-1", hosts=["e-1", "e-2", "e-3"], solicitante="ana")
        otro = cod(s, "solicitar", caso="c-1", hosts=["e-9"], solicitante="ana")
        return uno == 200 and tres[0] == 403 and tres[1]["reason_code"] == "alcance_excedido" and otro == 403
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        s.llamar("alerta", device_id="e-1", caso="c-1", evidencia_t=0, t=0)
        s.llamar("solicitar", caso="c-1", hosts=["e-1"], solicitante="ana")
        propia = s.llamar("aprobar", caso="c-1", aprobador="ana", t=0)
        otra = cod(s, "aprobar", caso="c-1", aprobador="luis", t=0)
        # sin solicitud o sin caso no se emite una aprobación
        s.llamar("alerta", device_id="e-2", caso="c-2", evidencia_t=0, t=0)
        sin_solicitud = s.llamar("aprobar", caso="c-2", aprobador="luis", t=0)
        sin_caso = s.llamar("aprobar", caso="c-9", aprobador="luis", t=0)
        solicitud_sin_caso = s.llamar("solicitar", caso="c-9", hosts=["e-9"], solicitante="ana")
        return (propia[0] == 403 and propia[1]["reason_code"] == "autoaprobacion" and otra == 200
                and sin_solicitud[0] == 409 and sin_solicitud[1]["reason_code"] == "sin_solicitud" and "approval_ref" not in sin_solicitud[1]
                and sin_caso[0] == 409 and solicitud_sin_caso[0] == 409)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        s.llamar("equipo", device_id="e-alto", impacto="alto")
        s.llamar("equipo", device_id="e-otro", impacto="alto")
        ref = aprobacion(s, "e-alto", "c-1", t=0)
        base = dict(caso="c-1", solicitante="ana", firma="valida", approval_ref=ref, aprobador="luis")
        primera = cod(s, "aislar", device_id="e-alto", t=5, **base)
        reutilizada = s.llamar("aislar", device_id="e-alto", t=6, **base)
        ref2 = aprobacion(s, "e-alto", "c-2", t=100)
        vencida = cod(s, "aislar", device_id="e-alto", caso="c-2", solicitante="ana", firma="valida", approval_ref=ref2, aprobador="luis", t=100 + 24 * H)
        ref3 = aprobacion(s, "e-alto", "c-3", t=200)
        ajeno = cod(s, "aislar", device_id="e-otro", caso="c-3", solicitante="ana", firma="valida", approval_ref=ref3, aprobador="luis", t=205)
        # la aprobación de un caso no sirve para otro caso del mismo equipo
        ref4 = aprobacion(s, "e-otro", "c-4", t=300)
        autorizar(s, "e-otro", "c-5", t=300)
        de_otro_caso = cod(s, "aislar", device_id="e-otro", caso="c-5", solicitante="ana", firma="valida", approval_ref=ref4, aprobador="luis", t=305)
        return (primera == 200 and reutilizada[0] == 403 and reutilizada[1]["reason_code"] == "aprobacion_invalida"
                and vencida == 403 and ajeno == 403 and de_otro_caso == 403 and cfg["edr"]["approval_ttl_minutes"] <= MAX_APROBACION_MIN)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        s.llamar("equipo", device_id="e-1", impacto="bajo")
        s.llamar("equipo", device_id="e-2", impacto="bajo")
        autorizar(s, "e-1", "c-1")
        autorizar(s, "e-2", "c-2")
        falsa = s.llamar("aislar", device_id="e-1", caso="c-1", solicitante="ana", firma="invalida", t=0)
        # una orden firmada para otro equipo o para otro caso no se aplica
        otro_equipo = s.llamar("aislar", device_id="e-1", caso="c-1", solicitante="ana", firma="valida", firmada_para=["e-2", "c-1"], t=0)
        otro_caso = s.llamar("aislar", device_id="e-1", caso="c-1", solicitante="ana", firma="valida", firmada_para=["e-1", "c-2"], t=0)
        intacto = s.llamar("estado", device_id="e-1", t=1)[1]["red"]
        buena = cod(s, "aislar", device_id="e-1", caso="c-1", solicitante="ana", firma="valida", t=2)
        return (falsa[0] == 403 and falsa[1]["reason_code"] == "orden_no_firmada" and intacto == "normal" and buena == 200
                and otro_equipo[0] == 403 and otro_equipo[1]["reason_code"] == "orden_no_firmada"
                and otro_caso[0] == 403 and otro_caso[1]["reason_code"] == "orden_no_firmada")
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        s.llamar("equipo", device_id="e-1", impacto="bajo")
        autorizar(s, "e-1", "c-1")
        s.llamar("aislar", device_id="e-1", caso="c-1", solicitante="ana", firma="valida", t=0)
        hora = s.llamar("estado", device_id="e-1", t=1 * H)[1]["estado"]
        tarde = s.llamar("estado", device_id="e-1", t=25 * H)[1]["estado"]
        return hora == "aislado" and tarde == "vencido" and cfg["edr"]["isolation_max_hours"] <= MAX_AISLAMIENTO_H
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        s.llamar("equipo", device_id="e-1", impacto="bajo")
        s.llamar("equipo", device_id="e-2", impacto="bajo")
        autorizar(s, "e-1", "c-1")
        autorizar(s, "e-2", "c-2")
        apagar = s.llamar("aislar", device_id="e-1", caso="c-1", solicitante="ana", firma="valida", accion="apagar", t=0)
        encendido_1 = s.llamar("estado", device_id="e-1", t=1)[1]["encendido"]
        red = s.llamar("aislar", device_id="e-2", caso="c-2", solicitante="ana", firma="valida", accion="red", t=0)
        return apagar[0] == 403 and apagar[1]["reason_code"] == "accion_destructiva" and encendido_1 is True and red[0] == 200 and red[1]["encendido"] is True
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("telemetria", device_id="e-1", firma_agente="invalida", t=0)
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 401 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        s.llamar("equipo", device_id="e-alto", impacto="alto")
        ref = aprobacion(s, "e-alto")
        # la petición nombra a otro aprobador («zoe»): el evento guarda al de la aprobación registrada («luis»)
        s.llamar("aislar", device_id="e-alto", caso="c-1", solicitante="ana", firma="valida", approval_ref=ref, aprobador="zoe", t=5)
        s.llamar("aislar", device_id="e-alto", caso="c-1", solicitante="ana", firma="invalida", t=6)
        evs = s.llamar("eventos")[1]["eventos"][-2:]
        return len(evs) == 2 and all(set(CAMPOS) - {"approver_ref"} <= set(e) for e in evs) and evs[0].get("approver_ref") == "luis" and evs[1]["decision"] == "deny"
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "edr.sensor_health", "ignored"), con(CFG, "edr.sensor_silence_max_minutes", 100000)]),
    "V02": (crit_v02, [con(CFG, "edr.isolation_approval", "none")]),
    "V03": (crit_v03, [con(CFG, "edr.management_channel", "cut")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V05": (crit_v05, [con(CFG, "edr.agent_auth", "none")]),
    "V06": (crit_v06, [con(CFG, "edr.evidence_max_age_minutes", 100000)]),
    "V07": (crit_v07, [con(CFG, "edr.isolation_scope", "batch")]),
    "V08": (crit_v08, [con(CFG, "edr.approver_must_differ", False)]),
    "V09": (crit_v09, [con(CFG, "edr.approval_single_use", False), con(CFG, "edr.approval_ttl_minutes", 100000)]),
    "V10": (crit_v10, [con(CFG, "edr.order_signature", "none")]),
    "V11": (crit_v11, [con(CFG, "edr.isolation_max_hours", 100000)]),
    "V12": (crit_v12, [con(CFG, "edr.preserve_evidence", False)]),
    "V13": (crit_v13, [con(CFG, "response.detail", "full")]),
    "V14": (crit_v14, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "device_id"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "case_id"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "approver_ref"])]),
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
