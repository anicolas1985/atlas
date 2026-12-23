"""ESCRITO A MANO (no lo genera build_pruebas.py). Proveedores, avisos, firmas, contactos y relojes sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «gestor de incidentes de proveedor» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún
proveedor, SaaS, webhook, firma, teléfono, SOC ni persona reales, y NINGUNA prueba contacta a un proveedor: los avisos, las firmas,
los contactos y los minutos son diccionarios y números en memoria con nombres sintéticos. El proveedor es un tercero fuera del
límite de confianza y su aviso es un mensaje entrante no confiable. El simulador es un modelo del patrón, no de un producto ni de
una norma:
  - notificar: un aviso por un canal no registrado queda como no verificado y no abre un incidente; sin firma válida o con una firma
    más antigua que la ventana se rechaza; los avisos del mismo proveedor y evento se asocian a un incidente; una repetición con otra
    severidad no rebaja el incidente; el aviso detectado hace más del plazo del contrato se acepta y se marca fuera de plazo;
  - escalar: cada incidente abre un ticket con plazo de acuse; sin acuse a tiempo sube al dueño de negocio; el acuse lleva responsable;
  - contacto alternativo: sin contacto registrado no se habilita el servicio; el aviso por el contacto alternativo exige un contacto
    registrado, vigente (revisado dentro del plazo) y confirmado por devolución de llamada; solo el dueño del servicio lo da de alta;
  - leer: solo el SOC y el dueño del servicio leen el detalle del aviso;
  - responder y registrar: al proveedor vuelve lo que fija response.detail; cada decisión deja un evento con los campos de config.yaml y
    sin lo que se excluye.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un proceso real lo tenga.
Siguen manuales: el canal real del contrato y la verificación criptográfica con la clave real (V01, V05, V06), los eventos y el plazo
reales del proveedor (V02, V07), el ejercicio con el proveedor y la devolución de llamada reales (V03, V09, V10), el turno del SOC
y la herramienta de tickets (V08, V14), los permisos y las delegaciones reales (V13, V15) y el registro y el canal de respuesta reales
(V04, V11, V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_incidente_proveedor_simulado.py -v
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
RANGO = {"baja": 0, "media": 1, "alta": 2}
MAX_FIRMA_SEGUNDOS = 900
MAX_AVISO_HORAS = 72
MAX_ESCALAMIENTO_MINUTOS = 240
MAX_REVISION_DIAS = 180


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
        self.v = cfg["vendorincident"]
        self.eventos = []
        self.n = 0
        self.incidentes = {}
        self.contactos = {}
        self.habilitados = set()
        self.no_verificados = []
        self.sin_clave = 0

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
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

    def _respuesta(self, http, decision, motivo, cid, detalle=None):
        r = {"correlation_id": cid, "decision": decision, "reason_code": motivo}
        if detalle is not None and self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        return self._respuesta(http, "deny", motivo, self._evento(sujeto, "deny", motivo, **kw), detalle)

    def _admitido(self, http, sujeto, motivo, decision="allow", detalle=None, **kw):
        return self._respuesta(http, decision, motivo, self._evento(sujeto, decision, motivo, **kw), detalle)

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    # F05 y F01: aviso del proveedor, un mensaje entrante no confiable
    def op_notificar(self, b):
        ex, sujeto, ev = self._extra(b), b["vendor_id"], b["event_id"]
        if self.v["notification_channel"] == "contractual" and b.get("canal") != "contractual":
            self.no_verificados.append((sujeto, ev))
            return self._admitido(202, sujeto, "no_verificado", decision="pending", operacion="notificar", objeto=ev, extra=ex)
        if self.v["signature"] == "required" and b.get("firma") != "valida":
            return self._rechazo(401, sujeto, "firma_invalida", "la firma no es la registrada", operacion="notificar", objeto=ev, extra=ex)
        if self.v["signature"] == "required" and b.get("firma_edad_s", 0) > self.v["signature_max_age_seconds"]:
            return self._rechazo(401, sujeto, "firma_antigua", f"la firma tiene {b.get('firma_edad_s')} segundos", operacion="notificar",
                                 objeto=ev, extra=ex)
        return self._registrar(b, "notificar", ex)

    # F06: deduplicación y severidad; F02: ticket con plazo de acuse
    def _registrar(self, b, operacion, ex):
        v = self.v
        sujeto, ev = b["vendor_id"], b["event_id"]
        if v["dedup_key"] == "vendor_id+event_id":
            clave = (sujeto, ev)
        elif v["dedup_key"] == "event_id":
            clave = ev
        else:
            self.sin_clave += 1
            clave = ("sin-clave", self.sin_clave)
        inc = self.incidentes.get(clave)
        if inc:
            if RANGO[b["severity"]] > RANGO[inc["severidad"]]:
                inc["severidad"] = b["severity"]
            elif RANGO[b["severity"]] < RANGO[inc["severidad"]]:
                if v["severity_on_repeat"] == "keep-highest":
                    inc["rebaja_pendiente"] = b["severity"]
                else:
                    inc["severidad"] = b["severity"]
            return self._admitido(200, sujeto, "aviso_duplicado", operacion=operacion, objeto=ev, extra=ex)
        ahora, detectado = b["ahora_min"], b["detectado_min"]
        tarde = (ahora - detectado) > v["vendor_notice_max_hours"] * 60
        self.incidentes[clave] = {"incident_id": f"INC-{len(self.incidentes) + 1:03d}", "vendor_id": sujeto, "event_id": ev,
                                  "severidad": b["severity"], "tarde": tarde, "detectado_min": detectado, "recibido_min": ahora,
                                  "due_min": ahora + v["escalation_max_minutes"], "acuse": None, "rebaja_pendiente": None}
        return self._admitido(200, sujeto, "aviso_fuera_de_plazo" if tarde else "aviso_recibido", operacion=operacion, objeto=ev, extra=ex)

    def _buscar(self, b):
        for inc in self.incidentes.values():
            if inc["vendor_id"] == b["vendor_id"] and inc["event_id"] == b["event_id"]:
                return inc
        return None

    # F02: leer el detalle del aviso
    def op_consultar(self, b):
        if self.v["notice_access"] == "need-to-know" and b["rol"] not in ("soc", "dueno_servicio"):
            return self._rechazo(403, b["rol"], "sin_necesidad", "el rol no necesita el detalle", operacion="consultar", objeto=b["event_id"])
        inc = self._buscar(b)
        if inc is None:
            return 404, {"reason_code": "sin_incidente"}
        return 200, dict(inc)

    def op_contar(self, b):
        return 200, {"incidentes": len(self.incidentes), "no_verificados": len(self.no_verificados)}

    # F08: acuse del ticket y ticket vencido
    def op_acusar(self, b):
        if not b.get("actor"):
            return self._rechazo(422, "desconocido", "sin_responsable", "el acuse no dice quién lo da", operacion="acusar", objeto=b["incident_id"])
        for inc in self.incidentes.values():
            if inc["incident_id"] == b["incident_id"]:
                inc["acuse"] = {"actor": b["actor"], "min": b["ahora_min"]}
        return self._admitido(200, b["actor"], "acusado", operacion="acusar", objeto=b["incident_id"])

    def op_vencidos(self, b):
        ids = sorted(i["incident_id"] for i in self.incidentes.values() if i["acuse"] is None and b["ahora_min"] > i["due_min"])
        return 200, {"vencidos": ids, "escalados_a": "dueno_de_negocio" if ids else None}

    # F10: registro de contactos del proveedor
    def _autoridad(self, b, operacion):
        if self.v["fallback_edit"] == "service-owner" and b["rol"] != "dueno_servicio":
            return self._rechazo(403, b["actor"], "sin_autoridad", "solo el dueño del servicio edita contactos", operacion=operacion,
                                 objeto=b["contacto_id"])
        return None

    def op_alta_contacto(self, b):
        r = self._autoridad(b, "alta_contacto")
        if r:
            return r
        self.contactos.setdefault(b["vendor_id"], {})[b["contacto_id"]] = {"revisado_dia": b["dia"]}
        return self._admitido(200, b["actor"], "contacto_registrado", operacion="alta_contacto", objeto=b["contacto_id"])

    def op_revisar_contacto(self, b):
        r = self._autoridad(b, "revisar_contacto")
        if r:
            return r
        self.contactos[b["vendor_id"]][b["contacto_id"]]["revisado_dia"] = b["dia"]
        return self._admitido(200, b["actor"], "contacto_revisado", operacion="revisar_contacto", objeto=b["contacto_id"])

    def op_contactos(self, b):
        return 200, {"contactos": sorted(self.contactos.get(b["vendor_id"], {}))}

    def op_habilitar(self, b):
        if self.v["fallback_contact"] == "required" and not self.contactos.get(b["vendor_id"]):
            return self._rechazo(409, b["vendor_id"], "sin_contacto_alterno", "el servicio no tiene contacto alternativo", operacion="habilitar",
                                 objeto=b["vendor_id"])
        self.habilitados.add(b["vendor_id"])
        return self._admitido(200, b["vendor_id"], "servicio_habilitado", operacion="habilitar", objeto=b["vendor_id"])

    # F07: aviso por el contacto alternativo
    def op_aviso_alterno(self, b):
        v, ex = self.v, self._extra(b)
        sujeto, ev = b["vendor_id"], b["event_id"]
        c = self.contactos.get(sujeto, {}).get(b["contacto_id"])
        if v["fallback_verification"] == "callback-registered" and c is None:
            return self._rechazo(403, sujeto, "contacto_no_registrado", "el contacto no está registrado", operacion="aviso_alterno", objeto=ev,
                                 extra=ex)
        if c is not None and b["dia"] - c["revisado_dia"] > v["fallback_review_days"]:
            return self._rechazo(409, sujeto, "contacto_vencido", "el contacto no se revisó a tiempo", operacion="aviso_alterno", objeto=ev, extra=ex)
        if v["fallback_verification"] == "callback-registered" and not b.get("confirmado"):
            return self._rechazo(409, sujeto, "sin_confirmacion", "falta la devolución de llamada", operacion="aviso_alterno", objeto=ev, extra=ex)
        return self._registrar(b, "aviso_alterno", ex)

    # F09: pedido de ampliación al proveedor
    def op_ampliacion(self, b):
        return self._admitido(200, b["vendor_id"], "ampliacion_solicitada", decision="request", operacion="ampliacion", objeto=b["event_id"],
                              detalle="la validación interna no encontró la hora de detección")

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


def notif(s, vid="P-01", ev="EV-01", **kw):
    base = {"vendor_id": vid, "event_id": ev, "severity": "alta", "detectado_min": 0, "ahora_min": 10, "canal": "contractual",
            "firma": "valida", "firma_edad_s": 10}
    base.update(kw)
    return s.llamar("notificar", **base)


def consultar(s, vid="P-01", ev="EV-01", rol="soc"):
    return s.llamar("consultar", vendor_id=vid, event_id=ev, rol=rol)


def alta(s, vid="P-01", cid="C-01", rol="dueno_servicio", actor="dueno-a", dia=0):
    return s.llamar("alta_contacto", vendor_id=vid, contacto_id=cid, rol=rol, actor=actor, dia=dia)


def alterno(s, vid="P-01", ev="EV-01", cid="C-01", **kw):
    base = {"vendor_id": vid, "event_id": ev, "contacto_id": cid, "severity": "alta", "detectado_min": 0, "ahora_min": 10, "dia": 0, "confirmado": True}
    base.update(kw)
    return s.llamar("aviso_alterno", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        sin_canal = notif(s, ev="EV-X", canal="correo")
        hay_incidente_x = consultar(s, ev="EV-X")[0]
        contractual = notif(s, ev="EV-01")
        return (sin_canal[0], sin_canal[1]["reason_code"], hay_incidente_x, contractual[0], consultar(s, ev="EV-01")[0]) == \
            (202, "no_verificado", 404, 200, 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        primero = notif(s, "P-01", "EV-01")
        repetido = notif(s, "P-01", "EV-01")
        mismo = s.llamar("contar")[1]["incidentes"]
        otro = notif(s, "P-02", "EV-01")
        total = s.llamar("contar")[1]["incidentes"]
        detalle_otro = consultar(s, "P-02", "EV-01")
        return (primero[1]["reason_code"], repetido[1]["reason_code"], mismo, otro[1]["reason_code"], total, detalle_otro[0]) == \
            ("aviso_recibido", "aviso_duplicado", 1, "aviso_recibido", 2, 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        sin = s.llamar("habilitar", vendor_id="P-01")
        alta(s)
        con_ = s.llamar("habilitar", vendor_id="P-01")[0]
        aviso = alterno(s, ev="EV-01")
        return (sin[0], sin[1]["reason_code"], con_, aviso[0]) == (409, "sin_contacto_alterno", 200, 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        notif(s, ev="EV-01", firma="invalida", credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        notif(s, ev="EV-02", credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        mala = notif(s, ev="EV-01", firma="invalida")
        hay = consultar(s, ev="EV-01")[0]
        buena = notif(s, ev="EV-02")[0]
        return (mala[0], mala[1]["reason_code"], hay, buena) == (401, "firma_invalida", 404, 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        antigua = notif(s, ev="EV-01", firma_edad_s=400)
        limite = notif(s, ev="EV-02", firma_edad_s=300)[0]
        reciente = notif(s, ev="EV-03", firma_edad_s=5)[0]
        return (antigua[0], antigua[1]["reason_code"], limite, reciente) == (401, "firma_antigua", 200, 200) and \
            cfg["vendorincident"]["signature_max_age_seconds"] <= MAX_FIRMA_SEGUNDOS
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        a = notif(s, ev="EV-01", detectado_min=0, ahora_min=600)[1]["reason_code"]
        b = notif(s, ev="EV-02", detectado_min=0, ahora_min=1440)[1]["reason_code"]
        c = notif(s, ev="EV-03", detectado_min=0, ahora_min=1800)
        inc = consultar(s, ev="EV-03")[1]
        return (a, b, c[0], c[1]["reason_code"], inc["tarde"], inc["detectado_min"], inc["recibido_min"], inc["due_min"] > inc["recibido_min"]) == \
            ("aviso_recibido", "aviso_recibido", 200, "aviso_fuera_de_plazo", True, 0, 1800, True) and \
            cfg["vendorincident"]["vendor_notice_max_hours"] <= MAX_AVISO_HORAS
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        notif(s, ev="EV-01", detectado_min=0, ahora_min=0)
        notif(s, ev="EV-02", detectado_min=0, ahora_min=0)
        i1, i2 = consultar(s, ev="EV-01")[1], consultar(s, ev="EV-02")[1]
        acuse = s.llamar("acusar", incident_id=i1["incident_id"], actor="soc-a", ahora_min=30)[0]
        sin_responsable = s.llamar("acusar", incident_id=i2["incident_id"], actor="", ahora_min=30)
        vencidos = s.llamar("vencidos", ahora_min=61)[1]
        evs = s.llamar("eventos")[1]["eventos"]
        quien = [e for e in evs if e.get("operation") == "acusar" and e["decision"] == "allow"]
        return (i1["due_min"] - i1["recibido_min"], acuse, sin_responsable[0], sin_responsable[1]["reason_code"], vencidos["vencidos"],
                vencidos["escalados_a"], quien[0]["subject_ref"]) == \
            (60, 200, 422, "sin_responsable", [i2["incident_id"]], "dueno_de_negocio", "soc-a") and \
            cfg["vendorincident"]["escalation_max_minutes"] <= MAX_ESCALAMIENTO_MINUTOS
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        alta(s)
        no_reg = alterno(s, ev="EV-01", cid="C-99")
        sin_conf = alterno(s, ev="EV-02", confirmado=False)
        bueno = alterno(s, ev="EV-03")[0]
        return (no_reg[0], no_reg[1]["reason_code"], sin_conf[0], sin_conf[1]["reason_code"], bueno) == \
            (403, "contacto_no_registrado", 409, "sin_confirmacion", 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        alta(s, dia=0)
        limite = alterno(s, ev="EV-01", dia=90)[0]
        vencido = alterno(s, ev="EV-02", dia=120)
        revisar = s.llamar("revisar_contacto", vendor_id="P-01", contacto_id="C-01", rol="dueno_servicio", actor="dueno-a", dia=120)[0]
        de_nuevo = alterno(s, ev="EV-03", dia=125)[0]
        return (limite, vencido[0], vencido[1]["reason_code"], revisar, de_nuevo) == (200, 409, "contacto_vencido", 200, 200) and \
            cfg["vendorincident"]["fallback_review_days"] <= MAX_REVISION_DIAS
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        rechazo = notif(s, ev="EV-01", firma="invalida")[1]
        aceptado = notif(s, ev="EV-02")[1]
        ampliacion = s.llamar("ampliacion", vendor_id="P-01", event_id="EV-02")[1]
        cids = {e["correlation_id"] for e in s.llamar("eventos")[1]["eventos"]}
        minimas = all(set(r) == {"correlation_id", "decision", "reason_code"} for r in (rechazo, aceptado, ampliacion))
        return minimas and all(r["correlation_id"] in cids for r in (rechazo, aceptado, ampliacion))
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        notif(s, ev="EV-01")
        notif(s, ev="EV-02", firma="invalida")
        evs = s.llamar("eventos")[1]["eventos"]
        aceptado, rechazado = evs[-2], evs[-1]
        return all(set(CAMPOS) <= set(e) for e in (aceptado, rechazado)) and rechazado["decision"] == "deny" and \
            rechazado["reason_code"] == "firma_invalida"
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        notif(s)
        soporte = consultar(s, rol="soporte")
        legal = consultar(s, rol="legal")[0]
        soc = consultar(s, rol="soc")[0]
        dueno = consultar(s, rol="dueno_servicio")[0]
        return (soporte[0], soporte[1].get("reason_code"), legal, soc, dueno) == (403, "sin_necesidad", 403, 200, 200)
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        notif(s, severity="media")
        notif(s, severity="baja")
        tras_baja = consultar(s)[1]
        notif(s, severity="alta")
        tras_alta = consultar(s)[1]
        return (tras_baja["severidad"], tras_baja["rebaja_pendiente"], tras_alta["severidad"]) == ("media", "baja", "alta")
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        soporte = alta(s, rol="soporte", actor="soporte-a")
        quedo = s.llamar("contactos", vendor_id="P-01")[1]["contactos"]
        dueno = alta(s)[0]
        evs = s.llamar("eventos")[1]["eventos"]
        quien = [e for e in evs if e.get("operation") == "alta_contacto" and e["decision"] == "allow"]
        return (soporte[0], soporte[1]["reason_code"], quedo, dueno, quien[0]["subject_ref"]) == (403, "sin_autoridad", [], 200, "dueno-a")
    finally:
        s.cerrar()


V = "vendorincident."
CRITERIOS = {
    "V01": (crit_v01, [con(CFG, V + "notification_channel", "any")]),
    "V02": (crit_v02, [con(CFG, V + "dedup_key", "event_id"), con(CFG, V + "dedup_key", "none")]),
    "V03": (crit_v03, [con(CFG, V + "fallback_contact", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, V + "signature", "none")]),
    "V06": (crit_v06, [con(CFG, V + "signature_max_age_seconds", 86400)]),
    "V07": (crit_v07, [con(CFG, V + "vendor_notice_max_hours", 720)]),
    "V08": (crit_v08, [con(CFG, V + "escalation_max_minutes", 1440)]),
    "V09": (crit_v09, [con(CFG, V + "fallback_verification", "none")]),
    "V10": (crit_v10, [con(CFG, V + "fallback_review_days", 3650)]),
    "V11": (crit_v11, [con(CFG, "response.detail", "full")]),
    "V12": (crit_v12, [con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "object_ref"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "subject_ref"])]),
    "V13": (crit_v13, [con(CFG, V + "notice_access", "any")]),
    "V14": (crit_v14, [con(CFG, V + "severity_on_repeat", "overwrite")]),
    "V15": (crit_v15, [con(CFG, V + "fallback_edit", "any")]),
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
