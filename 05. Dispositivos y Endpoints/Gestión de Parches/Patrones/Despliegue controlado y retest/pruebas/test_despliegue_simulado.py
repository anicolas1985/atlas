"""ESCRITO A MANO (no lo genera build_pruebas.py). Hosts, parches, firmas, órdenes de cambio, personas y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V18 contra un «orquestador de parcheo» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún host, agente de parcheo,
repositorio de parches, sistema de cambios, escáner ni reloj reales, y NINGUNA prueba instala, revierte ni reinicia nada en un
dispositivo: los «hosts» son diccionarios en memoria. El simulador es un modelo del patrón, no de un producto:
  - ordenar: rechaza un parche con firma inválida o ausente y una orden de cambio inexistente o de otro parche;
  - solicitar: exige aprobador en un grupo crítico y en una emergencia, y que sea distinto del solicitante;
  - canario y ampliar: decide por el tamaño del canario, su salud, el tiempo observado, la ventana horaria y la ruta de emergencia;
  - instalar y revertir: guarda la versión anterior si la reversión está definida;
  - plazos: escala un parche crítico vencido y fuerza uno rutinario al terminar la gracia;
  - verificar y cerrar: compara la versión efectiva, el reinicio pendiente y el retest;
  - avanzar: un reloj simulado con un chequeo periódico de los hosts cerrados;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: el healthcheck y el registro reales (V01, V02), el sistema de tickets (V03), la lectura real de versiones y el reinicio
real (V04, V14), la verificación criptográfica real y el directorio (V06, V11), el sistema de cambios real (V07), la representatividad
del canario (V08), los relojes y calendarios reales (V09, V10, V13, V16), el procedimiento real de emergencia (V12), el escáner real (V15)
y el registro y el canal de respuesta reales (V05, V17, V18).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_despliegue_simulado.py -v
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
CAMBIOS = {"CH-01": "paquete-lab-1.1"}  # órdenes de cambio sintéticas y el parche al que corresponden
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref", "approver_ref"]
MAX_CANARIO_PCT = 10  # umbral del criterio, el doble del valor de laboratorio
MIN_OBSERVACION_MIN = 60  # umbral del criterio: menos de una hora no es observar
MAX_PLAZO_CRITICO = 14


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def _minutos(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.p = cfg["patching"]
        self.eventos = []
        self.n = 0
        self.canario = None  # {"salud": ...}
        self.emergencia_aprobada = False
        self.hosts = {}
        self.cerrados = {}  # host -> version objetivo
        self.reloj = 0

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

    # F01: parche y orden de cambio
    def op_ordenar(self, b):
        p = self.p
        suj = b.get("origen", "inventario")
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        if p["verify_signature"] and b.get("firma") != "valida":
            return self._rechazo(422, suj, "firma_invalida", f"el parche {b['parche']} no tiene firma válida de un firmante aprobado", extra=extra)
        if p["change_authorization"] == "required" and CAMBIOS.get(b.get("change_id")) != b["parche"]:
            return self._rechazo(403, suj, "orden_no_autorizada", f"la orden {b.get('change_id')} no corresponde a {b['parche']}", extra=extra)
        return self._admitido(suj, "orden_aceptada", extra=extra)

    # F06: aprobación
    def op_solicitar(self, b):
        p = self.p
        sol, apr = b["solicitante"], b.get("aprobador")
        emergencia = b.get("emergencia", False)
        if emergencia and p["emergency_path"] != "canary-and-approval":
            self.emergencia_aprobada = True
            return self._admitido(sol, "emergencia_sin_control", operacion="solicitar_despliegue", objeto=b["grupo"])
        if (emergencia or b["grupo"] == "critico") and not apr:
            return self._rechazo(409, sol, "requiere_aprobacion", "falta la aprobación", operacion="solicitar_despliegue", objeto=b["grupo"])
        if apr and p["approver_must_differ"] and apr == sol:
            return self._rechazo(403, sol, "autoaprobacion", "el aprobador es el solicitante", operacion="solicitar_despliegue", objeto=b["grupo"], aprobador=apr)
        if emergencia:
            self.emergencia_aprobada = True
        return self._admitido(sol, "solicitud_aprobada", operacion="solicitar_despliegue", objeto=b["grupo"], aprobador=apr)

    # F07: canario
    def op_canario(self, b):
        p = self.p
        n, total = b["hosts_canario"], b["hosts_total"]
        if n < p["canary_min_hosts"]:
            return self._rechazo(422, "orquestador", "canario_vacio", "el canario no tiene hosts")
        if n * 100 / total > p["canary_percent"]:
            return self._rechazo(422, "orquestador", "canario_demasiado_grande", f"{n} de {total} hosts supera el {p['canary_percent']} %")
        self.canario = {"salud": b.get("salud", "pass")}
        return self._admitido("orquestador", "canario_definido")

    # F07 y F02: ampliar el despliegue
    def op_ampliar(self, b):
        p = self.p
        emergencia = b.get("emergencia", False)
        hora, minutos = b.get("hora", "03:00"), b.get("minutos_observados", 0)
        if emergencia and p["emergency_path"] != "canary-and-approval":
            return self._admitido("orquestador", "ampliado_sin_control", operacion="ampliar")
        if p["deployment_ring"] == "test-first":
            if self.canario is None:
                return self._rechazo(409, "orquestador", "sin_canario", "no hubo despliegue previo a un canario", operacion="ampliar")
            if self.canario["salud"] != "pass":
                return self._rechazo(409, "orquestador", "canario_en_rojo", "el canario falló el healthcheck", operacion="ampliar")
        if emergencia and not self.emergencia_aprobada:
            return self._rechazo(409, "orquestador", "emergencia_sin_aprobacion", "la emergencia no tiene aprobación", operacion="ampliar")
        requerido = p["emergency_canary_minutes"] if emergencia else p["observation_hours"] * 60
        if minutos < requerido:
            return self._rechazo(409, "orquestador", "observacion_insuficiente", f"{minutos} min de {requerido}", operacion="ampliar")
        if p["maintenance_window"] == "enforced" and not (_minutos(p["window_start"]) <= _minutos(hora) < _minutos(p["window_end"])):
            return self._rechazo(403, "orquestador", "fuera_de_ventana", f"{hora} no está en la ventana", operacion="ampliar")
        return self._admitido("orquestador", "ampliado", operacion="ampliar")

    # F02: instalar y revertir (solo en memoria)
    def op_instalar(self, b):
        h = self.hosts.setdefault(b["host"], {"version": b["version_actual"], "previa": None})
        h["previa"] = h["version"] if self.p["rollback"] == "defined" else None
        h["version"] = b["version_objetivo"]
        return self._admitido("orquestador", "instalado", objeto=b["host"])

    def op_revertir(self, b):
        h = self.hosts.get(b["host"])
        if h is None or h["previa"] is None:
            return self._rechazo(409, "orquestador", "sin_reversion", "no hay versión anterior conservada", objeto=b["host"])
        h["version"], h["previa"] = h["previa"], None
        return self._admitido("orquestador", "revertido", extra_resp={"version": h["version"], "salud": "pass"}, objeto=b["host"])

    def op_plazos(self, b):
        p = self.p
        if b["tipo"] == "critico":
            if p["sla"] == "risk-based" and b["dias"] > p["sla_critical_days"] and not b.get("instalado"):
                return self._admitido("orquestador", "plazo_vencido", extra_resp={"accion": "escalar"})
            return self._admitido("orquestador", "plazo_vigente", extra_resp={"accion": "ninguna"})
        if p["force_after_grace"] and b["dias"] > p["grace_days"] and not b.get("instalado"):
            return self._admitido("orquestador", "gracia_vencida", extra_resp={"accion": "forzar"})
        return self._admitido("orquestador", "en_gracia", extra_resp={"accion": "esperar"})

    # F02: verificación de la versión efectiva
    def op_verificar(self, b):
        p = self.p
        if not p["verify_effective_version"]:
            return self._admitido(b["host"], "cerrado_por_envio", objeto=b["host"])
        if not b.get("responde", True):
            return self._rechazo(409, b["host"], "host_sin_respuesta", "el host no responde", objeto=b["host"])
        if b["observada"] != b["objetivo"]:
            return self._rechazo(409, b["host"], "version_distinta", f"{b['observada']} no es {b['objetivo']}", objeto=b["host"])
        if b.get("reinicio_pendiente") and p["reboot_pending"] == "not-applied":
            return self._rechazo(409, b["host"], "reinicio_pendiente", "falta reiniciar", objeto=b["host"])
        return self._admitido(b["host"], "version_verificada", objeto=b["host"])

    # F09: cierre con retest
    def op_cerrar(self, b):
        if self.p["retest_before_close"] and b.get("retest") != "pass":
            return self._rechazo(409, "orquestador", "sin_retest_correcto", "la reevaluación no dio «corregida»", objeto=b["host"])
        self.cerrados[b["host"]] = b.get("objetivo", "1.1")
        return self._admitido("orquestador", "cerrado", objeto=b["host"])

    # F08: monitoreo posterior con reloj simulado
    def op_avanzar(self, b):
        intervalo = self.p["monitor_interval_hours"]
        reg = b.get("regresion")
        reabiertos = []
        if reg and intervalo and intervalo > 0:
            t = intervalo
            while t <= b["horas"]:
                if reg["a_las_horas"] <= t and reg["host"] in self.cerrados:
                    self.cerrados.pop(reg["host"])
                    reabiertos.append(reg["host"])
                    break
                t += intervalo
        return 200, {"reabiertos": reabiertos}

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


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


def canario_ok(s, salud="pass"):
    assert codigo(s, "canario", hosts_canario=5, hosts_total=100, salud=salud) == 200


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        canario_ok(s, "fail")
        roto = codigo(s, "ampliar", minutos_observados=1440, hora="03:00")
        s2 = Sim(cfg)
        try:
            canario_ok(s2, "pass")
            sano = codigo(s2, "ampliar", minutos_observados=1440, hora="03:00")
        finally:
            s2.cerrar()
        return roto == 409 and sano == 200
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        s.llamar("instalar", host="h-01", version_actual="1.0", version_objetivo="1.1")
        c, r = s.llamar("revertir", host="h-01")
        return c == 200 and r["version"] == "1.0" and r["salud"] == "pass"
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("plazos", tipo="critico", dias=15)
        c2, r2 = s.llamar("plazos", tipo="critico", dias=5)
        return r["accion"] == "escalar" and r2["accion"] == "ninguna" and cfg["patching"]["sla_critical_days"] <= MAX_PLAZO_CRITICO
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        fallida = codigo(s, "verificar", host="h-01", observada="1.0", objetivo="1.1")
        offline = codigo(s, "verificar", host="h-02", observada="1.0", objetivo="1.1", responde=False)
        buena = codigo(s, "verificar", host="h-03", observada="1.1", objetivo="1.1")
        return (fallida, offline, buena) == (409, 409, 200)
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        s.llamar("ordenar", parche="paquete-lab-1.1", firma="invalida", change_id="CH-01", credencial=CRED, token=TOKEN)
        s.llamar("ordenar", parche="paquete-lab-1.1", firma="valida", change_id="CH-99", credencial=CRED, token=TOKEN)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        mala = codigo(s, "ordenar", parche="paquete-lab-1.1", firma="invalida", change_id="CH-01")
        ninguna = codigo(s, "ordenar", parche="paquete-lab-1.1", firma="ninguna", change_id="CH-01")
        buena = codigo(s, "ordenar", parche="paquete-lab-1.1", firma="valida", change_id="CH-01")
        return (mala, ninguna, buena) == (422, 422, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        inexistente = codigo(s, "ordenar", parche="paquete-lab-1.1", firma="valida", change_id="CH-99")
        ajena = codigo(s, "ordenar", parche="paquete-lab-2.0", firma="valida", change_id="CH-01")
        buena = codigo(s, "ordenar", parche="paquete-lab-1.1", firma="valida", change_id="CH-01")
        return (inexistente, ajena, buena) == (403, 403, 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        grande = codigo(s, "canario", hosts_canario=40, hosts_total=100)
        vacio = codigo(s, "canario", hosts_canario=0, hosts_total=100)
        bueno = codigo(s, "canario", hosts_canario=5, hosts_total=100)
        return (grande, vacio, bueno) == (422, 422, 200) and cfg["patching"]["canary_percent"] <= MAX_CANARIO_PCT
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        canario_ok(s)
        pronto = codigo(s, "ampliar", minutos_observados=5, hora="03:00")
        a_tiempo = codigo(s, "ampliar", minutos_observados=24 * 60, hora="03:00")
        return pronto == 409 and a_tiempo == 200 and cfg["patching"]["observation_hours"] * 60 >= MIN_OBSERVACION_MIN
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        canario_ok(s)
        fuera = codigo(s, "ampliar", minutos_observados=1440, hora="13:00")
        dentro = codigo(s, "ampliar", minutos_observados=1440, hora="03:00")
        return fuera == 403 and dentro == 200
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        propia = codigo(s, "solicitar", grupo="critico", solicitante="ana", aprobador="ana")
        sin = codigo(s, "solicitar", grupo="critico", solicitante="ana")
        otra = codigo(s, "solicitar", grupo="critico", solicitante="ana", aprobador="luis")
        return (propia, sin, otra) == (403, 409, 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        sin_apr = codigo(s, "solicitar", grupo="normal", solicitante="ana", emergencia=True)
        con_apr = codigo(s, "solicitar", grupo="normal", solicitante="ana", aprobador="luis", emergencia=True)
        sin_canario = codigo(s, "ampliar", emergencia=True, minutos_observados=30, hora="03:00")
        s2 = Sim(cfg)
        try:
            s2.llamar("solicitar", grupo="normal", solicitante="ana", aprobador="luis", emergencia=True)
            canario_ok(s2)
            fuera = codigo(s2, "ampliar", emergencia=True, minutos_observados=30, hora="13:00")
            con_canario = codigo(s2, "ampliar", emergencia=True, minutos_observados=30, hora="03:00")
        finally:
            s2.cerrar()
        return sin_apr == 409 and con_apr == 200 and sin_canario == 409 and fuera == 403 and con_canario == 200
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        gracia = s.llamar("plazos", tipo="rutinario", dias=10)[1]["accion"]
        forzar = s.llamar("plazos", tipo="rutinario", dias=31)[1]["accion"]
        return gracia == "esperar" and forzar == "forzar"
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        pendiente = codigo(s, "verificar", host="h-01", observada="1.1", objetivo="1.1", reinicio_pendiente=True)
        reiniciado = codigo(s, "verificar", host="h-01", observada="1.1", objetivo="1.1", reinicio_pendiente=False)
        return pendiente == 409 and reiniciado == 200
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        sin = codigo(s, "cerrar", host="h-01")
        fallido = codigo(s, "cerrar", host="h-01", retest="fail")
        bueno = codigo(s, "cerrar", host="h-01", retest="pass")
        return (sin, fallido, bueno) == (409, 409, 200)
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        s.llamar("cerrar", host="h-01", retest="pass")
        r = s.llamar("avanzar", horas=30, regresion={"host": "h-01", "version": "1.0", "a_las_horas": 2})[1]
        return r["reabiertos"] == ["h-01"]
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        s.llamar("solicitar", grupo="critico", solicitante="ana", aprobador="luis")
        s.llamar("solicitar", grupo="critico", solicitante="ana", aprobador="ana")
        evs = s.llamar("eventos")[1]["eventos"]
        if len(evs) != 2:
            return False
        aprobado, rechazado = evs
        return (all(set(CAMPOS) - {"approver_ref"} <= set(e) for e in evs) and aprobado.get("approver_ref") == "luis"
                and aprobado["subject_ref"] == "ana" and rechazado["decision"] == "deny")
    finally:
        s.cerrar()


def crit_v18(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("ordenar", parche="paquete-lab-1.1", firma="invalida", change_id="CH-01")
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 422 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "patching.deployment_ring", "all-at-once")]),
    "V02": (crit_v02, [con(CFG, "patching.rollback", "none")]),
    "V03": (crit_v03, [con(CFG, "patching.sla", "none"), con(CFG, "patching.sla_critical_days", 90)]),
    "V04": (crit_v04, [con(CFG, "patching.verify_effective_version", False)]),
    "V05": (crit_v05, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V06": (crit_v06, [con(CFG, "patching.verify_signature", False)]),
    "V07": (crit_v07, [con(CFG, "patching.change_authorization", "none")]),
    "V08": (crit_v08, [con(CFG, "patching.canary_percent", 100), con(CFG, "patching.canary_min_hosts", 0)]),
    "V09": (crit_v09, [con(CFG, "patching.observation_hours", 0)]),
    "V10": (crit_v10, [con(CFG, "patching.maintenance_window", "ignored")]),
    "V11": (crit_v11, [con(CFG, "patching.approver_must_differ", False)]),
    "V12": (crit_v12, [con(CFG, "patching.emergency_path", "bypass")]),
    "V13": (crit_v13, [con(CFG, "patching.force_after_grace", False)]),
    "V14": (crit_v14, [con(CFG, "patching.reboot_pending", "counts-as-applied")]),
    "V15": (crit_v15, [con(CFG, "patching.retest_before_close", False)]),
    "V16": (crit_v16, [con(CFG, "patching.monitor_interval_hours", 0), con(CFG, "patching.monitor_interval_hours", 720)]),
    "V17": (crit_v17, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "approver_ref"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "object_ref"])]),
    "V18": (crit_v18, [con(CFG, "response.detail", "full")]),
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
