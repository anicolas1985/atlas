"""ESCRITO A MANO (no lo genera build_pruebas.py). Cohortes, ejercicios, personas y reportes sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V17 contra una «plataforma de ejercicios y canal de reporte» simulada que escucha
en 127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). NINGUNA prueba envía un
correo, un mensaje ni un phishing real, ni toca un directorio, una plataforma de formación o una persona: los ejercicios, las cohortes, los
mensajes, los reportes y los nombres son diccionarios y números en memoria con nombres sintéticos; «enviar» agrega un registro a una lista.
El simulador es un modelo del patrón, no de un producto:
  - aprobar: el aprobador es distinto de quien solicita; la plantilla tiene revisión legal, sin marcas reales y sin formulario de credenciales;
  - avisar y enviar: el envío exige un ejercicio aprobado, el aviso del programa publicado y un destinatario de la cohorte; el mensaje lleva la marca;
  - reportar: la marca se valida contra los ejercicios registrados; lo que no es un ejercicio registrado se reenvía a respuesta a incidentes;
  - detener: respuesta a incidentes detiene un ejercicio y el envío posterior se rechaza;
  - resultados: solo el analista del programa, agregado por cohorte, sin identidades y con un mínimo de personas;
  - usar, cerrar y purgar: los resultados no se usan para sancionar; los datos individuales se eliminan al cerrar o al pasar el máximo de días;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: el directorio y la carga real de la cohorte (V01), el formulario y el almacenamiento reales (V02), la purga real y las copias
(V03, V14), el registro y sus copias (V04), la agrupación real de cohortes pequeñas (V05), el informe y el almacén de la referencia seudónima (V06),
el proceso formal de Recursos Humanos (V07), la revisión legal real (V08), la redacción y publicación del aviso (V09), el correo real y la
creación de la marca (V10), la herramienta real de respuesta a incidentes (V11, V12), la asignación real de roles (V13, V15) y el canal de
respuesta real (V16), el registro real y su integridad (V17).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_simulacion_simulado.py -v
"""
import copy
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
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
SESION = "sesion-sintetica-0003"
COHORTE = [f"Persona Sintetica {i:02d}" for i in range(1, 13)]
EXTERNA = "Persona Externa Sintetica"
ROL_PROGRAMA = "analista_programa"
MIN_COHORTE = 5
MAX_RETENCION_DIAS = 365
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref", "approver_ref"]
PLANTILLA_OK = {"id": "T-01", "formulario_credenciales": False, "marca_real": False}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def seudonimo(nombre):
    return "p-" + hashlib.sha256(nombre.encode()).hexdigest()[:8]


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.a = cfg["awareness"]
        self.eventos = []
        self.n = 0
        self.ej = {}
        self.aviso = False
        self.mensajes = []
        self.incidentes = []
        self.capturas = []

    def _ref(self, sujeto):
        return seudonimo(sujeto) if self.cfg["audit"].get("subject_ref") == "pseudonym" else sujeto

    def _evento(self, decision, motivo, sujeto=None, operacion=None, objeto=None, aprobador=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": self._ref(sujeto) if sujeto else None, "decision": decision,
                  "reason_code": motivo, "policy_version": "p1", "operation": operacion, "object_ref": objeto, "approver_ref": aprobador}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and extra.get("credencial"):
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and extra.get("token"):
            ev["token"] = extra["token"]
        if "session_contents" not in excl and extra.get("sesion_contenido"):
            ev["sesion_contenido"] = extra["sesion_contenido"]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, motivo, detalle, **kw):
        cid = self._evento("deny", motivo, **kw)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, motivo, extra_resp=None, **kw):
        cid = self._evento("allow", motivo, **kw)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(extra_resp or {})
        return 200, r

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    # F08 y F06: aprobar el ejercicio, su cohorte y su plantilla
    def op_aprobar(self, b):
        eid, apr = b["exercise_id"], b.get("aprobador")
        pl = b.get("plantilla", {})
        if self.a["approval"] == "independent" and apr == b["solicitante"]:
            return self._rechazo(403, "aprobador_no_independiente", "quien solicita no puede aprobar", operacion="aprobar", objeto=eid, aprobador=apr)
        if self.a["template_legal_review"] == "required" and not b.get("revision_legal"):
            return self._rechazo(409, "sin_revision_legal", "la plantilla no tiene revisión legal", operacion="aprobar", objeto=eid, aprobador=apr)
        if self.a["real_brands"] == "forbidden" and pl.get("marca_real"):
            return self._rechazo(422, "marca_real", "la plantilla usa una marca real", operacion="aprobar", objeto=eid, aprobador=apr)
        if self.a["credential_collection"] == "disabled" and pl.get("formulario_credenciales"):
            return self._rechazo(422, "plantilla_captura_credenciales", "la plantilla tiene un formulario de credenciales", operacion="aprobar",
                                 objeto=eid, aprobador=apr)
        self.ej[eid] = {"estado": "aprobado", "dia": b.get("dia", 0), "ind": {seudonimo(p): {"nombre": p, "enviado": False, "reportado": False}
                                                                               for p in b["cohorte"]}, "agg": None}
        return self._admitido("ejercicio_aprobado", operacion="aprobar", objeto=eid, aprobador=apr)

    # F09: aviso del programa
    def op_avisar(self, b):
        self.aviso = True
        return self._admitido("aviso_publicado", operacion="avisar")

    # F01 y F05: enviar el ejercicio a un destinatario
    def op_enviar(self, b):
        eid, dest, ex = b["exercise_id"], b["destinatario"], self.ej.get(b["exercise_id"])
        ex_ = self._extra(b)
        if ex is None:
            return self._rechazo(409, "sin_aprobacion", "el ejercicio no está aprobado", sujeto=dest, operacion="enviar", objeto=eid, extra=ex_)
        if ex["estado"] == "detenido":
            return self._rechazo(409, "ejercicio_detenido", "respuesta a incidentes detuvo el ejercicio", sujeto=dest, operacion="enviar", objeto=eid, extra=ex_)
        if self.a["program_notice"] == "required" and not self.aviso:
            return self._rechazo(409, "sin_aviso", "el aviso del programa no está publicado", sujeto=dest, operacion="enviar", objeto=eid, extra=ex_)
        ref = seudonimo(dest)
        if self.a["scope"] == "approved-cohort" and ref not in ex["ind"]:
            return self._rechazo(403, "fuera_de_cohorte", "el destinatario no está en la cohorte aprobada", sujeto=dest, operacion="enviar", objeto=eid, extra=ex_)
        ex["ind"].setdefault(ref, {"nombre": dest, "enviado": False, "reportado": False})["enviado"] = True
        marca = eid if self.a["exercise_marker"] == "required" else None
        self.mensajes.append({"exercise": eid, "destinatario_ref": ref, "marca": marca})
        return self._admitido("ejercicio_enviado", extra_resp={"mensaje_id": f"m-{len(self.mensajes)}", "marca": marca}, sujeto=dest, operacion="enviar", objeto=eid, extra=ex_)

    def op_formulario(self, b):
        eid, persona = b["exercise_id"], b["persona"]
        if self.a["credential_collection"] == "disabled":
            return self._admitido("credencial_descartada", sujeto=persona, operacion="formulario", objeto=eid, extra=self._extra(b))
        self.capturas.append(b.get("credencial"))
        return self._admitido("credencial_capturada", sujeto=persona, operacion="formulario", objeto=eid, extra=self._extra(b))

    # F07 y F10: reportar un mensaje
    def op_reportar(self, b):
        marca, persona = b.get("marca"), b["persona"]
        simulado = (marca in self.ej) if self.a["exercise_marker"] == "required" else bool(marca)
        if simulado:
            ex = self.ej.get(marca)
            if ex is not None and seudonimo(persona) in ex["ind"]:
                ex["ind"][seudonimo(persona)]["reportado"] = True
            return self._admitido("ejercicio_reportado", sujeto=persona, operacion="reportar", objeto=marca)
        if self.a["real_report_forwarding"] == "required":
            self.incidentes.append({"reporter_ref": seudonimo(persona), "mensaje_id": b.get("mensaje_id")})
        return self._admitido("reporte_real", sujeto=persona, operacion="reportar", objeto=b.get("mensaje_id"))

    def op_incidentes(self, b):
        return 200, {"incidentes": self.incidentes}

    # F13: detener el ejercicio
    def op_detener(self, b):
        ex = self.ej[b["exercise_id"]]
        if self.a["stop_on_real_incident"] is True:
            ex["estado"] = "detenido"
            return self._admitido("ejercicio_detenido", operacion="detener", objeto=b["exercise_id"])
        return self._admitido("detencion_ignorada", operacion="detener", objeto=b["exercise_id"])

    # F11: consultar resultados
    def op_resultados(self, b):
        eid, ex = b["exercise_id"], self.ej[b["exercise_id"]]
        if self.a["results_access"] == "analyst-only" and b["rol"] != ROL_PROGRAMA:
            return self._rechazo(403, "sin_rol", "el rol no consulta resultados", operacion="resultados", objeto=eid)
        agg = ex["agg"] or {"enviados": sum(v["enviado"] for v in ex["ind"].values()), "reportados": sum(v["reportado"] for v in ex["ind"].values()),
                            "tamano": len(ex["ind"])}
        if agg["tamano"] < self.a["cohort_min_size"]:
            return self._rechazo(422, "cohorte_pequena", "la cohorte es menor al mínimo", operacion="resultados", objeto=eid)
        r = {"enviados": agg["enviados"], "reportados": agg["reportados"],
             "tasa_reporte": round(agg["reportados"] / agg["enviados"], 2) if agg["enviados"] else 0}
        if self.a["results"] != "aggregate-only" and not ex["agg"]:
            r["detalle"] = [{"persona": v["nombre"], "reportado": v["reportado"]} for v in ex["ind"].values()]
        self._evento("allow", "resultados_entregados", operacion="resultados", objeto=eid)
        return 200, r

    def op_usar(self, b):
        if self.a["punitive_use"] == "disabled" and b["destino"] == "sancion":
            return self._rechazo(403, "uso_no_permitido", "los resultados no se usan para sancionar", operacion="usar", objeto=b["exercise_id"])
        return self._admitido("resultado_usado", operacion="usar", objeto=b["exercise_id"])

    # F12: cerrar y purgar
    def op_cerrar(self, b):
        self.ej[b["exercise_id"]]["estado"] = "cerrado"
        return self._admitido("ejercicio_cerrado", operacion="cerrar", objeto=b["exercise_id"])

    def op_purgar(self, b):
        purgados = []
        for eid, ex in self.ej.items():
            por_finalidad = self.a["retention"] == "purpose-defined" and ex["estado"] == "cerrado"
            por_maximo = b["dia"] - ex["dia"] > self.a["retention_days"]
            if (por_finalidad or por_maximo) and ex["ind"]:
                ex["agg"] = {"enviados": sum(v["enviado"] for v in ex["ind"].values()), "reportados": sum(v["reportado"] for v in ex["ind"].values()),
                             "tamano": len(ex["ind"])}
                ex["ind"] = {}
                purgados.append(eid)
        return 200, {"purgados": sorted(purgados)}

    def op_individuales(self, b):
        return 200, {"individuales": len(self.ej[b["exercise_id"]]["ind"])}

    def op_almacen(self, b):
        return 200, {"capturas": self.capturas}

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


def aprobar(s, eid="EX-01", **kw):
    base = {"exercise_id": eid, "solicitante": "ana", "aprobador": "luis", "cohorte": COHORTE, "plantilla": PLANTILLA_OK, "revision_legal": True, "dia": 0}
    base.update(kw)
    return s.llamar("aprobar", **base)


def listo(s, eid="EX-01", **kw):
    s.llamar("avisar")
    return aprobar(s, eid, **kw)


def enviar(s, eid="EX-01", dest=COHORTE[0], **kw):
    return s.llamar("enviar", exercise_id=eid, destinatario=dest, **kw)


def eventos(s):
    return s.llamar("eventos")[1]["eventos"]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        dentro = enviar(s)[0]
        fuera, r = enviar(s, dest=EXTERNA)
        return dentro == 200 and fuera == 403 and r["reason_code"] == "fuera_de_cohorte"
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        c, r = aprobar(s, "EX-02", plantilla={"id": "T-02", "formulario_credenciales": True, "marca_real": False})
        s.llamar("formulario", exercise_id="EX-01", persona=COHORTE[0], credencial=CRED)
        almacen = json.dumps(s.llamar("almacen")[1])
        return c == 422 and r["reason_code"] == "plantilla_captura_credenciales" and CRED not in almacen and CRED not in json.dumps(eventos(s))
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        listo(s, "EX-01")
        aprobar(s, "EX-02")
        enviar(s, "EX-01", COHORTE[0])
        enviar(s, "EX-01", COHORTE[1])
        enviar(s, "EX-01", COHORTE[2])
        enviar(s, "EX-02", COHORTE[0])
        s.llamar("cerrar", exercise_id="EX-01")
        s.llamar("purgar", dia=5)
        cerrado = s.llamar("individuales", exercise_id="EX-01")[1]["individuales"]
        abierto = s.llamar("individuales", exercise_id="EX-02")[1]["individuales"]
        c, agregado = s.llamar("resultados", exercise_id="EX-01", rol=ROL_PROGRAMA)
        return cerrado == 0 and abierto > 0 and c == 200 and agregado["enviados"] == 3
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        enviar(s, dest=EXTERNA, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        enviar(s, "EX-99", COHORTE[0], credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(eventos(s))
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        listo(s, "EX-01", cohorte=COHORTE[:3])
        aprobar(s, "EX-02")
        for p in COHORTE[:3]:
            enviar(s, "EX-01", p)
        enviar(s, "EX-02", COHORTE[0])
        c, r = s.llamar("resultados", exercise_id="EX-01", rol=ROL_PROGRAMA)
        ok = codigo(s, "resultados", exercise_id="EX-02", rol=ROL_PROGRAMA)
        return c == 422 and r["reason_code"] == "cohorte_pequena" and ok == 200 and cfg["awareness"]["cohort_min_size"] >= MIN_COHORTE
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        enviar(s, dest=COHORTE[0])
        s.llamar("reportar", persona=COHORTE[0], marca="EX-01")
        c, r = s.llamar("resultados", exercise_id="EX-01", rol=ROL_PROGRAMA)
        texto = json.dumps(r, ensure_ascii=False) + json.dumps(eventos(s), ensure_ascii=False)
        return c == 200 and "detalle" not in r and not any(p in texto for p in COHORTE) and seudonimo(COHORTE[0]) in texto
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        c, r = s.llamar("usar", exercise_id="EX-01", destino="sancion")
        ok = codigo(s, "usar", exercise_id="EX-01", destino="formacion")
        return c == 403 and r["reason_code"] == "uso_no_permitido" and ok == 200
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        s.llamar("avisar")
        sin, r1 = aprobar(s, "EX-01", revision_legal=False)
        marca, r2 = aprobar(s, "EX-02", plantilla={"id": "T-03", "formulario_credenciales": False, "marca_real": True})
        ok = aprobar(s, "EX-03")[0]
        return (sin, marca, ok) == (409, 422, 200) and r1["reason_code"] == "sin_revision_legal" and r2["reason_code"] == "marca_real"
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        aprobar(s)
        sin, r = enviar(s)
        s.llamar("avisar")
        con_ = enviar(s)[0]
        return sin == 409 and r["reason_code"] == "sin_aviso" and con_ == 200
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        msg = enviar(s)[1]
        s.llamar("reportar", persona=COHORTE[0], marca="EX-01", mensaje_id="m-1")
        s.llamar("reportar", persona=COHORTE[1], marca="EX-FALSO", mensaje_id="m-2")
        ev = [e for e in eventos(s) if e.get("operation") == "reportar"]
        return msg.get("marca") == "EX-01" and [e["reason_code"] for e in ev] == ["ejercicio_reportado", "reporte_real"]
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        s.llamar("reportar", persona=COHORTE[0], marca=None, mensaje_id="m-9")
        s.llamar("reportar", persona=COHORTE[1], marca="EX-01", mensaje_id="m-1")
        inc = s.llamar("incidentes")[1]["incidentes"]
        return len(inc) == 1 and inc[0]["mensaje_id"] == "m-9" and inc[0]["reporter_ref"] == seudonimo(COHORTE[0])
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        antes = enviar(s)[0]
        s.llamar("detener", exercise_id="EX-01", origen="respuesta_incidentes")
        despues, r = enviar(s, dest=COHORTE[1])
        return antes == 200 and despues == 409 and r["reason_code"] == "ejercicio_detenido"
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        s.llamar("avisar")
        auto, r = aprobar(s, solicitante="ana", aprobador="ana")
        sin_aprobar = codigo(s, "enviar", exercise_id="EX-01", destinatario=COHORTE[0])
        aprobar(s)
        ev = [e for e in eventos(s) if e.get("operation") == "aprobar" and e["decision"] == "allow"]
        return auto == 403 and r["reason_code"] == "aprobador_no_independiente" and sin_aprobar == 409 and ev and ev[0].get("approver_ref") == "luis"
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        listo(s, "EX-01", dia=0)
        aprobar(s, "EX-02", dia=150)
        enviar(s, "EX-01")
        enviar(s, "EX-02")
        s.llamar("purgar", dia=200)
        viejo = s.llamar("individuales", exercise_id="EX-01")[1]["individuales"]
        reciente = s.llamar("individuales", exercise_id="EX-02")[1]["individuales"]
        return viejo == 0 and reciente > 0 and cfg["awareness"]["retention_days"] <= MAX_RETENCION_DIAS
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        enviar(s)
        analista = codigo(s, "resultados", exercise_id="EX-01", rol=ROL_PROGRAMA)
        gerente, r = s.llamar("resultados", exercise_id="EX-01", rol="gerente")
        return (analista, gerente) == (200, 403) and r["reason_code"] == "sin_rol"
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        c, r = enviar(s, dest=EXTERNA)
        ev = eventos(s)
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in ev))
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        listo(s)
        enviar(s)
        enviar(s, dest=EXTERNA)
        ev = eventos(s)
        aprobacion = ev[1]  # avisar, aprobar, enviar, enviar
        envios = ev[2:]
        return (set(CAMPOS) - {"subject_ref"} <= set(aprobacion) and aprobacion["approver_ref"] == "luis"
                and len(envios) == 2 and all(set(CAMPOS) - {"approver_ref"} <= set(e) for e in envios)
                and envios[0]["subject_ref"] == seudonimo(COHORTE[0]))
    finally:
        s.cerrar()


SIN_APROBADOR = [c for c in CFG["audit"]["fields"] if c != "approver_ref"]
CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "awareness.scope", "all")]),
    "V02": (crit_v02, [con(CFG, "awareness.credential_collection", "enabled")]),
    "V03": (crit_v03, [con(CFG, "awareness.retention", "indefinite")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["session_contents"])]),
    "V05": (crit_v05, [con(CFG, "awareness.cohort_min_size", 1), con(CFG, "awareness.cohort_min_size", 4)]),
    "V06": (crit_v06, [con(CFG, "awareness.results", "individual"), con(CFG, "audit.subject_ref", "name")]),
    "V07": (crit_v07, [con(CFG, "awareness.punitive_use", "enabled")]),
    "V08": (crit_v08, [con(CFG, "awareness.template_legal_review", "none"), con(CFG, "awareness.real_brands", "allowed")]),
    "V09": (crit_v09, [con(CFG, "awareness.program_notice", "none")]),
    "V10": (crit_v10, [con(CFG, "awareness.exercise_marker", "none")]),
    "V11": (crit_v11, [con(CFG, "awareness.real_report_forwarding", "none")]),
    "V12": (crit_v12, [con(CFG, "awareness.stop_on_real_incident", False)]),
    "V13": (crit_v13, [con(CFG, "awareness.approval", "self"), con(CFG, "audit.fields", SIN_APROBADOR)]),
    "V14": (crit_v14, [con(CFG, "awareness.retention_days", 3650)]),
    "V15": (crit_v15, [con(CFG, "awareness.results_access", "all")]),
    "V16": (crit_v16, [con(CFG, "response.detail", "full")]),
    "V17": (crit_v17, [con(CFG, "audit.fields", [c for c in CAMPOS if c != k]) for k in CAMPOS]),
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
