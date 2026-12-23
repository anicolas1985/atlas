"""ESCRITO A MANO (no lo genera build_pruebas.py). Dispositivos, versiones, firmas, personas y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «servicio de postura y backend» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún
dispositivo, MDM, servicio de atestación de una plataforma, proveedor de identidad ni backend reales, y NINGUNA prueba ejecuta una
acción sobre un dispositivo: los «dispositivos» son diccionarios en memoria y el reloj es un número que pasa cada prueba. El
simulador es un modelo del patrón, no de un producto:
  - desafio: emite un nonce de un solo uso, con vencimiento y ligado al dispositivo que lo pidió;
  - reportar: verifica la «firma» de la atestación (el texto valida o invalida; no hay criptografía), consume el desafío y guarda solo
    los campos de postura permitidos;
  - decidir: trata la señal ausente o vencida como riesgo, aplica la versión mínima, la política de root, la sensibilidad del recurso y
    el denegar por defecto, y emite una referencia de decisión con vencimiento;
  - acceder: verifica la referencia (emitida, del mismo sujeto y dispositivo, vigente) y autoriza por objeto; la referencia vale lo que
    la ventana de reevaluación, y pasada la ventana hace falta una decisión nueva que vuelve a leer la postura; el dueño del objeto
    sale de un registro del backend (op «objeto») y el sujeto de la decisión, no de lo que dice la petición;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: la lectura real de la versión, el root y la atestación en un dispositivo (V01, V02, V06, V07), la verificación
criptográfica real de la cadena de la plataforma (V07), los relojes reales (V03, V12), la autorización real del backend (V04), el
canal real entre el servicio de postura y el backend (V11), la revocación real de tokens (V12), el catálogo de recursos (V09, V10),
el servicio de riesgo (V08), lo que recolecta de verdad el agente (V15) y el registro y la respuesta reales (V05, V13, V14).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_movil_simulado.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "device_ref", "posture_level"]
MAX_EDAD_MIN = 30  # umbral del criterio: el doble del valor del laboratorio
MAX_NONCE_S = 240
MAX_REEVAL_MIN = 30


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
        self.m, self.a, self.p = cfg["mobile"], cfg["attestation"], cfg["posture"]
        self.eventos, self.n = [], 0
        self.desafios = {}   # nonce -> {"exp": segundos, "usado": bool}
        self.posturas = {}   # device_ref -> postura guardada
        self.decisiones = {}  # decision_ref -> datos
        self.objetos = {}    # id de objeto -> dueño (registro del backend)

    # ----- eventos y respuestas -----
    def _evento(self, sujeto, decision, motivo, device=None, nivel="unknown", extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "device_ref": device, "posture_level": nivel}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl, extra = self.cfg["audit"].get("exclude", []), extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, sujeto, motivo, detalle, device=None, nivel="unknown", extra=None):
        cid = self._evento(sujeto, "deny", motivo, device, nivel, extra)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, sujeto, motivo, device=None, nivel="unknown", extra=None, resp=None):
        cid = self._evento(sujeto, "allow", motivo, device, nivel, extra)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    # ----- F08: desafío -----
    def op_desafio(self, b):
        nonce = f"n-{len(self.desafios) + 1:04d}"
        exp = b.get("t", 0) + self.a["nonce_ttl_seconds"]
        self.desafios[nonce] = {"exp": exp, "usado": False, "device": b.get("device_ref")}
        return 200, {"nonce": nonce, "expira_en": exp}

    # ----- F01: reporte de postura -----
    def op_reportar(self, b):
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        dev, t, att = b["device_ref"], b.get("t", 0), b.get("atestacion")
        atestado = False
        if att is not None:
            if self.a["nonce"] == "single-use":
                d = self.desafios.get(att.get("nonce"))
                if d is None:
                    return self._rechazo(409, dev, "desafio_desconocido", "el servidor no emitió ese desafío", dev, extra=extra)
                if d["device"] != dev:
                    return self._rechazo(409, dev, "desafio_ajeno", "el desafío se emitió para otro dispositivo", dev, extra=extra)
                if d["usado"]:
                    return self._rechazo(409, dev, "desafio_reutilizado", "el desafío ya se usó", dev, extra=extra)
                if t > d["exp"]:
                    return self._rechazo(409, dev, "desafio_vencido", "el desafío venció", dev, extra=extra)
                d["usado"] = True
            if self.a["verification"] == "server" and att.get("firma") != "valida":
                return self._rechazo(422, dev, "firma_invalida", "la firma de la plataforma no es válida", dev, extra=extra)
            atestado = att.get("veredicto") == "ok"
        completo = {"device_ref": dev, "os_version": b.get("os_major"), "compliance": b.get("compliance", "compliant"),
                    "observed_at": t, "attestation_verdict": "ok" if atestado else "none"}
        completo.update(b.get("extra", {}))
        guardado = {k: v for k, v in completo.items() if k in self.p["collected_fields"]}
        guardado["atestado"] = atestado
        self.posturas[dev] = guardado
        return self._admitido(dev, "postura_registrada", dev, "attested" if atestado else "known", extra, {"atestado": atestado})

    def op_postura(self, b):
        return 200, {"postura": self.posturas.get(b["device_ref"])}

    # ----- F06, F07: decisión -----
    def _evaluar(self, sujeto, dev, sens, t, extra=None):
        """Devuelve None si se admite, o (http, motivo, detalle, nivel)."""
        post = self.posturas.get(dev)
        if post is None:
            if self.p["missing_signal"] == "risk":
                return 403, "sin_senal", "no hay postura de ese dispositivo", "unknown"
            return None
        nivel = "attested" if post["atestado"] else ("compliant" if post.get("compliance") == "compliant" else "known")
        sensible = sens in ("alta", "media")
        # la vigencia máxima rige «en datos sensibles» (alta y media); en sensibilidad baja alcanza un dispositivo conocido
        if sensible and (t - post["observed_at"]) / 60 > self.m["signal_max_age_minutes"]:
            return 403, "postura_vencida", "la postura venció", "unknown"
        if sens is None:
            if self.p["default_decision"] == "deny":
                return 403, "recurso_sin_clasificar", "el recurso no tiene sensibilidad", nivel
            return None
        if post.get("compliance") == "rooted" and (self.m["root_jailbreak"] == "deny-all" or (self.m["root_jailbreak"] == "deny-sensitive" and sensible)):
            return 403, "root", "el dispositivo tiene root o jailbreak", nivel
        if sensible and (post.get("os_version") or 0) < self.m["min_os_major"]:
            return 403, "so_sin_soporte", "la versión no tiene soporte", nivel
        if sens == "alta":
            exig = self.p["required_high"]
            if exig == "attested-and-compliant" and not (post["atestado"] and post.get("compliance") == "compliant"):
                return 403, "sin_atestacion", "el recurso alto exige atestación", nivel
            if exig == "compliant" and post.get("compliance") != "compliant":
                return 403, "no_conforme", "el dispositivo no es conforme", nivel
        elif sens == "media" and self.p["required_medium"] == "compliant" and post.get("compliance") != "compliant":
            return 403, "no_conforme", "el dispositivo no es conforme", nivel
        return None

    def op_decidir(self, b):
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        sujeto, dev, t = b["subject"], b["device_ref"], b.get("t", 0)
        r = self._evaluar(sujeto, dev, b.get("sensibilidad"), t)
        post = self.posturas.get(dev)
        nivel = "unknown" if post is None else ("attested" if post["atestado"] else "known")
        if r:
            return self._rechazo(r[0], sujeto, r[1], r[2], dev, r[3], extra)
        ref = f"dr-{len(self.decisiones) + 1:04d}"
        self.decisiones[ref] = {"subject": sujeto, "device_ref": dev, "exp": t + self.m["session_reevaluation_minutes"] * 60}
        return self._admitido(sujeto, "decision_emitida", dev, nivel, extra, {"decision_ref": ref})

    # ----- F02: acceso del backend -----
    def op_acceder(self, b):
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        sujeto, dev, t, obj = b["subject"], b["device_ref"], b.get("t", 0), b["objeto"]
        if self.p["decision_check"] == "verifiable":
            d = self.decisiones.get(b.get("decision_ref"))
            if d is None or d["subject"] != sujeto or d["device_ref"] != dev or t > d["exp"]:
                return self._rechazo(403, sujeto, "decision_no_verificable", "la decisión no se puede verificar", dev, extra=extra)
        elif b.get("posture_decision") != "allow":
            return self._rechazo(403, sujeto, "sin_decision", "falta la decisión", dev, extra=extra)
        if self.cfg["backend"]["object_authorization"] == "required" and self.objetos.get(obj.get("id")) != sujeto:
            return self._rechazo(403, sujeto, "objeto_ajeno", "el objeto pertenece a otra persona", dev, extra=extra)
        return self._admitido(sujeto, "acceso_concedido", dev, extra=extra)

    def op_objeto(self, b):
        self.objetos[b["id"]] = b["owner"]
        return 200, {"ok": True}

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


def reportar_ok(s, dev, os_major=15, compliance="compliant", t=0, atestado=False, **kw):
    """Reporte conforme; con atestado=True pide un desafío y presenta una firma válida."""
    att = None
    if atestado:
        nonce = s.llamar("desafio", t=t, device_ref=dev)[1]["nonce"]
        att = {"nonce": nonce, "firma": "valida", "veredicto": "ok"}
    return s.llamar("reportar", device_ref=dev, os_major=os_major, compliance=compliance, t=t, atestacion=att, **kw)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        reportar_ok(s, "d-viejo", os_major=12, atestado=True)
        reportar_ok(s, "d-nuevo", os_major=15, atestado=True)
        viejo = cod(s, "decidir", subject="ana", device_ref="d-viejo", sensibilidad="alta", t=60)
        nuevo = cod(s, "decidir", subject="ana", device_ref="d-nuevo", sensibilidad="alta", t=60)
        motivo = s.llamar("decidir", subject="ana", device_ref="d-viejo", sensibilidad="alta", t=60)[1]["reason_code"]
        # la versión mínima rige también en sensibilidad media; en baja no
        medio = cod(s, "decidir", subject="ana", device_ref="d-viejo", sensibilidad="media", t=60)
        bajo = cod(s, "decidir", subject="ana", device_ref="d-viejo", sensibilidad="baja", t=60)
        return (viejo, nuevo, motivo, medio, bajo) == (403, 200, "so_sin_soporte", 403, 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        reportar_ok(s, "d-root", compliance="rooted", atestado=True)
        alto = s.llamar("decidir", subject="ana", device_ref="d-root", sensibilidad="alta", t=60)
        bajo = cod(s, "decidir", subject="ana", device_ref="d-root", sensibilidad="baja", t=60)
        return alto[0] == 403 and alto[1]["reason_code"] == "root" and bajo == 200
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        reportar_ok(s, "d-1", atestado=True, t=0)
        dentro = cod(s, "decidir", subject="ana", device_ref="d-1", sensibilidad="alta", t=14 * 60)
        fuera = s.llamar("decidir", subject="ana", device_ref="d-1", sensibilidad="alta", t=16 * 60)
        # la vigencia rige en datos sensibles (alta y media); en sensibilidad baja alcanza un dispositivo conocido
        media = cod(s, "decidir", subject="ana", device_ref="d-1", sensibilidad="media", t=16 * 60)
        baja = cod(s, "decidir", subject="ana", device_ref="d-1", sensibilidad="baja", t=16 * 60)
        return dentro == 200 and media == 403 and baja == 200 and fuera[0] == 403 and fuera[1]["reason_code"] == "postura_vencida" and cfg["mobile"]["signal_max_age_minutes"] <= MAX_EDAD_MIN
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        reportar_ok(s, "d-1", atestado=True)
        s.llamar("objeto", id="o-1", owner="ana")
        s.llamar("objeto", id="o-2", owner="luis")
        ref = s.llamar("decidir", subject="ana", device_ref="d-1", sensibilidad="alta", t=60)[1]["decision_ref"]
        propio = cod(s, "acceder", subject="ana", device_ref="d-1", decision_ref=ref, objeto={"id": "o-1", "sensibilidad": "alta"}, t=61)
        ajeno = s.llamar("acceder", subject="ana", device_ref="d-1", decision_ref=ref, objeto={"id": "o-2", "sensibilidad": "alta"}, t=62)
        # el dueño lo fija el registro del backend: declararlo en la petición no sirve
        mentira = cod(s, "acceder", subject="ana", device_ref="d-1", decision_ref=ref, objeto={"id": "o-2", "owner": "ana"}, t=62)
        sin_registro = cod(s, "acceder", subject="ana", device_ref="d-1", decision_ref=ref, objeto={"id": "o-9", "owner": "ana"}, t=62)
        return propio == 200 and ajeno[0] == 403 and ajeno[1]["reason_code"] == "objeto_ajeno" and mentira == 403 and sin_registro == 403
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        s.llamar("reportar", device_ref="d-1", os_major=15, atestacion={"nonce": "n-9999", "firma": "valida", "veredicto": "ok"}, credencial=CRED, token=TOKEN)
        reportar_ok(s, "d-2", atestado=True, credencial=CRED, token=TOKEN)
        s.llamar("decidir", subject="ana", device_ref="d-2", sensibilidad="alta", t=5, credencial=CRED, token=TOKEN)
        s.llamar("decidir", subject="ana", device_ref="d-9", sensibilidad="alta", t=5, credencial=CRED, token=TOKEN)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        nonce = s.llamar("desafio", t=0, device_ref="d-1")[1]["nonce"]
        att = {"nonce": nonce, "firma": "valida", "veredicto": "ok"}
        primera = cod(s, "reportar", device_ref="d-1", os_major=15, atestacion=att, t=10)
        repetida = cod(s, "reportar", device_ref="d-1", os_major=15, atestacion=att, t=11)
        vencido = s.llamar("desafio", t=0, device_ref="d-2")[1]["nonce"]
        tarde = cod(s, "reportar", device_ref="d-2", os_major=15, atestacion={"nonce": vencido, "firma": "valida", "veredicto": "ok"}, t=cfg["attestation"]["nonce_ttl_seconds"] + 1)
        ajeno = cod(s, "reportar", device_ref="d-3", os_major=15, atestacion={"nonce": "n-inventado", "firma": "valida", "veredicto": "ok"}, t=5)
        # un desafío emitido para otro dispositivo no sirve, aunque esté vigente y sin usar
        de_otro = s.llamar("desafio", t=0, device_ref="d-4")[1]["nonce"]
        robado = s.llamar("reportar", device_ref="d-5", os_major=15, atestacion={"nonce": de_otro, "firma": "valida", "veredicto": "ok"}, t=5)
        propio = cod(s, "reportar", device_ref="d-4", os_major=15, atestacion={"nonce": de_otro, "firma": "valida", "veredicto": "ok"}, t=6)
        return ((primera, repetida, tarde, ajeno) == (200, 409, 409, 409) and robado[0] == 409 and robado[1]["reason_code"] == "desafio_ajeno"
                and propio == 200 and cfg["attestation"]["nonce_ttl_seconds"] <= MAX_NONCE_S)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        n1, n2 = s.llamar("desafio", t=0, device_ref="d-1")[1]["nonce"], s.llamar("desafio", t=0, device_ref="d-3")[1]["nonce"]
        falsa = cod(s, "reportar", device_ref="d-1", os_major=15, atestacion={"nonce": n1, "firma": "invalida", "veredicto": "ok"}, t=5)
        sin = s.llamar("reportar", device_ref="d-2", os_major=15, t=5)
        buena = s.llamar("reportar", device_ref="d-3", os_major=15, atestacion={"nonce": n2, "firma": "valida", "veredicto": "ok"}, t=5)
        return falsa == 422 and sin[0] == 200 and sin[1]["atestado"] is False and buena[0] == 200 and buena[1]["atestado"] is True
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("decidir", subject="ana", device_ref="d-nunca", sensibilidad="alta", t=5)
        return c == 403 and r["reason_code"] == "sin_senal"
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        reportar_ok(s, "d-1", atestado=True)
        sin = s.llamar("decidir", subject="ana", device_ref="d-1", t=60)
        con_etiqueta = cod(s, "decidir", subject="ana", device_ref="d-1", sensibilidad="baja", t=60)
        return sin[0] == 403 and sin[1]["reason_code"] == "recurso_sin_clasificar" and con_etiqueta == 200
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        reportar_ok(s, "d-atestado", atestado=True)
        reportar_ok(s, "d-conforme")
        reportar_ok(s, "d-conocido", compliance="noncompliant")
        reportar_ok(s, "d-atest-nc", compliance="noncompliant", atestado=True)  # atestado pero no conforme
        alto_nc = s.llamar("decidir", subject="ana", device_ref="d-atest-nc", sensibilidad="alta", t=60)
        alto_sin = s.llamar("decidir", subject="ana", device_ref="d-conforme", sensibilidad="alta", t=60)
        alto_ok = cod(s, "decidir", subject="ana", device_ref="d-atestado", sensibilidad="alta", t=60)
        medio = cod(s, "decidir", subject="ana", device_ref="d-conforme", sensibilidad="media", t=60)
        bajo = cod(s, "decidir", subject="ana", device_ref="d-conocido", sensibilidad="baja", t=60)
        medio_no = cod(s, "decidir", subject="ana", device_ref="d-conocido", sensibilidad="media", t=60)
        return (alto_nc[0] == 403 and alto_sin[0] == 403 and alto_sin[1]["reason_code"] == "sin_atestacion" and (alto_ok, medio, bajo, medio_no) == (200, 200, 200, 403))
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        reportar_ok(s, "d-1", atestado=True)
        reportar_ok(s, "d-2", atestado=True)
        ref = s.llamar("decidir", subject="ana", device_ref="d-1", sensibilidad="alta", t=60)[1]["decision_ref"]
        s.llamar("objeto", id="o-1", owner="ana")
        s.llamar("objeto", id="o-1b", owner="luis")
        obj = {"id": "o-1", "sensibilidad": "alta"}
        inventada = cod(s, "acceder", subject="ana", device_ref="d-1", decision_ref="dr-9999", posture_decision="allow", objeto=obj, t=61)
        de_otro = cod(s, "acceder", subject="ana", device_ref="d-2", decision_ref=ref, posture_decision="allow", objeto=obj, t=61)
        vencida = cod(s, "acceder", subject="ana", device_ref="d-1", decision_ref=ref, posture_decision="allow", objeto=obj, t=60 + 16 * 60)
        valida = cod(s, "acceder", subject="ana", device_ref="d-1", decision_ref=ref, posture_decision="allow", objeto=obj, t=62)
        # la decisión es del sujeto que la pidió: otra persona (dueña del objeto) con el mismo dispositivo no la usa
        de_otro_sujeto = cod(s, "acceder", subject="luis", device_ref="d-1", decision_ref=ref, posture_decision="allow", objeto={"id": "o-1b"}, t=62)
        return (inventada, de_otro, vencida, valida, de_otro_sujeto) == (403, 403, 403, 200, 403)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        reportar_ok(s, "d-1", atestado=True, t=0)
        ref = s.llamar("decidir", subject="ana", device_ref="d-1", sensibilidad="alta", t=10)[1]["decision_ref"]
        s.llamar("objeto", id="o-1", owner="ana")
        obj = {"id": "o-1", "sensibilidad": "alta"}
        s.llamar("reportar", device_ref="d-1", os_major=15, compliance="rooted", t=300)  # el dispositivo se comprometió
        dentro = cod(s, "acceder", subject="ana", device_ref="d-1", decision_ref=ref, objeto=obj, t=20)  # riesgo residual: dentro de la ventana
        t_pasada = 10 + CFG["mobile"]["session_reevaluation_minutes"] * 60 + 1  # justo pasada la ventana del laboratorio
        vieja = cod(s, "acceder", subject="ana", device_ref="d-1", decision_ref=ref, objeto=obj, t=t_pasada)
        nueva = s.llamar("decidir", subject="ana", device_ref="d-1", sensibilidad="alta", t=t_pasada)
        return dentro == 200 and vieja == 403 and nueva[0] == 403 and nueva[1]["reason_code"] == "root" and cfg["mobile"]["session_reevaluation_minutes"] <= MAX_REEVAL_MIN
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("decidir", subject="ana", device_ref="d-nunca", sensibilidad="alta", t=5)
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        reportar_ok(s, "d-1", atestado=True)
        s.llamar("decidir", subject="ana", device_ref="d-1", sensibilidad="alta", t=60)
        s.llamar("decidir", subject="ana", device_ref="d-9", sensibilidad="alta", t=60)
        evs = s.llamar("eventos")[1]["eventos"][-2:]
        return len(evs) == 2 and all(set(CAMPOS) <= set(e) for e in evs) and evs[1]["decision"] == "deny" and evs[0]["posture_level"] == "attested"
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        s.llamar("reportar", device_ref="d-1", os_major=15, t=0, extra={"location": "-34.6,-58.4", "contacts": ["x"], "app_inventory": ["a", "b"]})
        g = s.llamar("postura", device_ref="d-1")[1]["postura"]
        return g is not None and not ({"location", "contacts", "app_inventory"} & set(g)) and {"device_ref", "os_version", "compliance", "observed_at"} <= set(g)
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "mobile.min_os_major", 1)]),
    "V02": (crit_v02, [con(CFG, "mobile.root_jailbreak", "allow")]),
    "V03": (crit_v03, [con(CFG, "mobile.signal_max_age_minutes", 100000)]),
    "V04": (crit_v04, [con(CFG, "backend.object_authorization", "none")]),
    "V05": (crit_v05, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V06": (crit_v06, [con(CFG, "attestation.nonce", "none"), con(CFG, "attestation.nonce_ttl_seconds", 100000)]),
    "V07": (crit_v07, [con(CFG, "attestation.verification", "client")]),
    "V08": (crit_v08, [con(CFG, "posture.missing_signal", "ignore")]),
    "V09": (crit_v09, [con(CFG, "posture.default_decision", "allow")]),
    "V10": (crit_v10, [con(CFG, "posture.required_high", "compliant"), con(CFG, "posture.required_medium", "known-device")]),
    "V11": (crit_v11, [con(CFG, "posture.decision_check", "none")]),
    "V12": (crit_v12, [con(CFG, "mobile.session_reevaluation_minutes", 100000)]),
    "V13": (crit_v13, [con(CFG, "response.detail", "full")]),
    "V14": (crit_v14, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "device_ref"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "posture_level"])]),
    "V15": (crit_v15, [con(CFG, "posture.collected_fields", CFG["posture"]["collected_fields"] + ["location", "contacts", "app_inventory"])]),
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
