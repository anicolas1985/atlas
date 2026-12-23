"""ESCRITO A MANO (no lo genera build_pruebas.py). Hosts, valores de configuración, firmas, personas y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V16 contra un «gestor de configuración y verificador de drift» simulado que
escucha en 127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay
ningún host, servicio SSH, repositorio, gestor de configuración ni directorio reales, y NINGUNA prueba cambia la configuración de un
dispositivo: los «hosts» son diccionarios en memoria. El simulador es un modelo del patrón, no de un producto:
  - obtener, revisar y leer: rechaza una línea base con firma inválida, un cambio revisado por su autor y una versión que no es la
    aprobada y vigente;
  - aplicar y revertir: prueba el acceso administrativo antes de confirmar y guarda la configuración anterior si la reversión es obligatoria;
  - medir: compara el host con la línea base usando el valor efectivo o el del archivo, según la validación; clasifica cada diferencia
    (excepción vigente o drift) y cuenta como drift lo que no tiene clase si así se configura; marca la lista de servicios no deseados;
  - estado: marca no conforme a un host con la verificación vencida;
  - excepcion: exige motivo, aprobador distinto y un vencimiento máximo;
  - remediar: abre una tarea con responsable y vencimiento;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: el servicio SSH real y su configuración efectiva (V01, V02), la reversión y la prueba de acceso reales (V03, V09), la
verificación criptográfica real (V05), el repositorio y sus protecciones (V06, V13), el almacén de excepciones y el directorio (V07,
V08), los relojes reales (V07, V10), el catálogo real de valores y los servicios reales (V11, V14), el sistema de tareas (V12) y el
registro y el canal de respuesta reales (V04, V15, V16).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_baseline_simulado.py -v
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
APROBADA = "v3"  # versión de línea base aprobada y vigente (sintética)
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref", "approver_ref"]
MAX_VERIFICACION_H = 24  # umbral del criterio: un día
MAX_REMEDIACION_DIAS = 7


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
        self.h = cfg["hardening"]
        self.eventos = []
        self.n = 0
        self.hosts = {}
        self.excepciones = {}  # control -> día de vencimiento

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

    def op_preparar(self, b):
        """Fija el estado en memoria de un host sintético."""
        self.hosts[b["host"]] = {"archivo": b.get("archivo", "no"), "efectivo": b.get("efectivo", b.get("archivo", "no")),
                                 "servicios": b.get("servicios", []), "otros": b.get("otros", {}), "acceso": True, "previo": None}
        return 200, {"ok": True}

    # F01: obtener la línea base
    def op_obtener(self, b):
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        if self.h["baseline_signature"] == "required" and b.get("firma") != "valida":
            return self._rechazo(422, "gestor", "firma_invalida", f"la línea base {b.get('baseline_id')} no tiene firma válida", extra=extra)
        return self._admitido("gestor", "baseline_obtenida", extra=extra)

    # F05: revisión del cambio
    def op_revisar(self, b):
        autor, rev = b["autor"], b.get("revisor")
        if self.h["baseline_review"] == "independent":
            if not rev:
                return self._rechazo(409, autor, "sin_revision", "falta la revisión", operacion="revisar_cambio", objeto=b["cambio"])
            if rev == autor:
                return self._rechazo(403, autor, "autorrevision", "el revisor es el autor", operacion="revisar_cambio", objeto=b["cambio"], aprobador=rev)
        return self._admitido(autor, "cambio_aprobado", operacion="revisar_cambio", objeto=b["cambio"], aprobador=rev)

    # F06: lectura de la versión
    def op_leer(self, b):
        if self.h["approved_version_only"] and b["version"] != APROBADA:
            return self._rechazo(409, "gestor", "version_no_aprobada", f"{b['version']} no es la versión aprobada", objeto=b["version"])
        return self._admitido("gestor", "version_leida", objeto=b["version"])

    # F02: aplicar y revertir (solo en memoria)
    def op_aplicar(self, b):
        h = self.hosts[b["host"]]
        if self.h["access_check_before_commit"] and b.get("bloquea"):
            return self._rechazo(409, "gestor", "acceso_bloqueado", "la prueba de acceso administrativo falló", operacion="aplicar", objeto=b["host"])
        h["previo"] = {"archivo": h["archivo"], "efectivo": h["efectivo"]} if self.h["rollback"] == "required" else None
        h["archivo"] = h["efectivo"] = b["valor"]
        if b.get("bloquea"):
            h["acceso"] = False
        return self._admitido("gestor", "cambio_aplicado", operacion="aplicar", objeto=b["host"])

    def op_revertir(self, b):
        h = self.hosts[b["host"]]
        if h["previo"] is None:
            return self._rechazo(409, "gestor", "sin_reversion", "no hay configuración anterior conservada", operacion="revertir", objeto=b["host"])
        h["archivo"], h["efectivo"], h["previo"], h["acceso"] = h["previo"]["archivo"], h["previo"]["efectivo"], None, True
        return self._admitido("gestor", "cambio_revertido", extra_resp={"valor": h["archivo"]}, operacion="revertir", objeto=b["host"])

    # F07: medir contra la línea base
    def op_medir(self, b):
        h, dia = self.hosts[b["host"]], b.get("dia", 0)
        difs = []
        observado = h["efectivo"] if self.h["validation"] == "sshd-effective-config" else h["archivo"]
        if observado != self.h["ssh_root_login"]:
            vigente = self.excepciones.get("ssh_root_login", -1) >= dia
            difs.append({"control": "ssh_root_login", "clase": "excepcion_vigente" if vigente else "drift"})
        for s in self.h["disabled_services"]:
            if s in h["servicios"]:
                difs.append({"control": f"servicio:{s}", "clase": "drift"})
        for k in h["otros"]:
            if self.h["unclassified_difference"] == "drift":
                difs.append({"control": k, "clase": "drift"})
        sin = [d for d in difs if d["clase"] == "drift"]
        self._evento("verificador", "deny" if sin else "allow", "drift_detectado" if sin else "conforme", operacion="medir", objeto=b["host"])
        return 200, {"diferencias": difs}

    def op_estado(self, b):
        if b["horas_desde_verificacion"] > self.h["max_verification_age_hours"]:
            return 200, {"conforme": False, "motivo": "verificacion_vencida"}
        return 200, {"conforme": True}

    # F08: excepciones
    def op_excepcion(self, b):
        sol, apr = b["solicitante"], b.get("aprobador")
        if self.h["exception_reason"] == "required" and not b.get("motivo"):
            return self._rechazo(422, sol, "sin_motivo", "la excepción no tiene motivo", operacion="excepcion", objeto=b["control"])
        if self.h["exception_approver_must_differ"] and not apr:
            return self._rechazo(409, sol, "sin_aprobador", "la excepción no tiene aprobador", operacion="excepcion", objeto=b["control"])
        if self.h["exception_approver_must_differ"] and apr == sol:
            return self._rechazo(403, sol, "autoaprobacion", "el aprobador es el solicitante", operacion="excepcion", objeto=b["control"], aprobador=apr)
        if not b.get("dias") or b["dias"] > self.h["exception_max_days"]:
            return self._rechazo(422, sol, "vencimiento_excesivo", f"{b.get('dias')} días supera el máximo", operacion="excepcion", objeto=b["control"], aprobador=apr)
        self.excepciones[b["control"]] = b.get("dia", 0) + b["dias"]
        return self._admitido(sol, "excepcion_registrada", operacion="excepcion", objeto=b["control"], aprobador=apr)

    # F09: remediación
    def op_remediar(self, b):
        vence = b["dia"] + self.h["remediation_days"]
        self._evento("verificador", "allow", "tarea_abierta", operacion="remediar", objeto=b["host"])
        return 200, {"responsable": "equipo-so", "vence_dia": vence}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos}

    def op_host(self, b):
        h = self.hosts[b["host"]]
        return 200, {"acceso": h["acceso"], "archivo": h["archivo"], "efectivo": h["efectivo"]}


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


def controles(s, host, **kw):
    return {d["control"]: d["clase"] for d in s.llamar("medir", host=host, **kw)[1]["diferencias"]}


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        s.llamar("preparar", host="h-01", archivo="yes", efectivo="yes")
        s.llamar("preparar", host="h-02", archivo="no", efectivo="no")
        return controles(s, "h-01") == {"ssh_root_login": "drift"} and controles(s, "h-02") == {}
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        s.llamar("preparar", host="h-01", archivo="no", efectivo="yes")
        return controles(s, "h-01") == {"ssh_root_login": "drift"}
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        s.llamar("preparar", host="h-01", archivo="no", efectivo="no")
        s.llamar("aplicar", host="h-01", valor="yes")
        c, r = s.llamar("revertir", host="h-01")
        return c == 200 and r["valor"] == "no" and s.llamar("host", host="h-01")[1]["efectivo"] == "no"
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        s.llamar("obtener", baseline_id="b-1", firma="invalida", credencial=CRED, token=TOKEN)
        s.llamar("excepcion", control="ssh_root_login", solicitante="ana", aprobador="ana", motivo="m", dias=30, credencial=CRED, token=TOKEN)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        mala = codigo(s, "obtener", baseline_id="b-1", firma="invalida")
        ninguna = codigo(s, "obtener", baseline_id="b-1", firma="ninguna")
        buena = codigo(s, "obtener", baseline_id="b-1", firma="valida")
        return (mala, ninguna, buena) == (422, 422, 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        propia = codigo(s, "revisar", cambio="c-1", autor="ana", revisor="ana")
        sin = codigo(s, "revisar", cambio="c-1", autor="ana")
        otra = codigo(s, "revisar", cambio="c-1", autor="ana", revisor="luis")
        return (propia, sin, otra) == (403, 409, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        larga = codigo(s, "excepcion", control="ssh_root_login", solicitante="ana", aprobador="luis", motivo="migración", dias=365)
        corta = codigo(s, "excepcion", control="ssh_root_login", solicitante="ana", aprobador="luis", motivo="migración", dias=30)
        s.llamar("preparar", host="h-01", archivo="yes", efectivo="yes")
        antes = controles(s, "h-01", dia=10)
        despues = controles(s, "h-01", dia=31)
        return larga == 422 and corta == 200 and antes == {"ssh_root_login": "excepcion_vigente"} and despues == {"ssh_root_login": "drift"}
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        sin_motivo = codigo(s, "excepcion", control="ssh_root_login", solicitante="ana", aprobador="luis", dias=30)
        propia = codigo(s, "excepcion", control="ssh_root_login", solicitante="ana", aprobador="ana", motivo="m", dias=30)
        sin_aprobador = codigo(s, "excepcion", control="ssh_root_login", solicitante="ana", motivo="m", dias=30)
        completa = codigo(s, "excepcion", control="ssh_root_login", solicitante="ana", aprobador="luis", motivo="m", dias=30)
        return (sin_motivo, propia, sin_aprobador, completa) == (422, 403, 409, 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        s.llamar("preparar", host="h-01", archivo="no", efectivo="no")
        bloquea = codigo(s, "aplicar", host="h-01", valor="locked", bloquea=True)
        acceso = s.llamar("host", host="h-01")[1]["acceso"]
        normal = codigo(s, "aplicar", host="h-01", valor="no")
        return bloquea == 409 and acceso is True and normal == 200
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        reciente = s.llamar("estado", horas_desde_verificacion=5)[1]
        vencida = s.llamar("estado", horas_desde_verificacion=30)[1]
        return reciente["conforme"] is True and vencida["conforme"] is False and cfg["hardening"]["max_verification_age_hours"] <= MAX_VERIFICACION_H
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        s.llamar("preparar", host="h-01", archivo="no", efectivo="no", otros={"umask": "0000"})
        return controles(s, "h-01") == {"umask": "drift"}
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        r = s.llamar("remediar", host="h-01", dia=10)[1]
        return bool(r.get("responsable")) and r["vence_dia"] - 10 <= MAX_REMEDIACION_DIAS
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        anterior = codigo(s, "leer", version="v2")
        borrador = codigo(s, "leer", version="v4-borrador")
        vigente = codigo(s, "leer", version=APROBADA)
        return (anterior, borrador, vigente) == (409, 409, 200)
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        s.llamar("preparar", host="h-01", archivo="no", efectivo="no", servicios=["sshd", "telnet"])
        s.llamar("preparar", host="h-02", archivo="no", efectivo="no", servicios=["sshd"])
        return controles(s, "h-01") == {"servicio:telnet": "drift"} and controles(s, "h-02") == {}
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        s.llamar("excepcion", control="ssh_root_login", solicitante="ana", aprobador="luis", motivo="m", dias=30)
        s.llamar("excepcion", control="ssh_root_login", solicitante="ana", aprobador="ana", motivo="m", dias=30)
        evs = s.llamar("eventos")[1]["eventos"]
        if len(evs) != 2:
            return False
        aprobado, rechazado = evs
        return (all(set(CAMPOS) - {"approver_ref"} <= set(e) for e in evs) and aprobado.get("approver_ref") == "luis"
                and aprobado["subject_ref"] == "ana" and rechazado["decision"] == "deny")
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("obtener", baseline_id="b-1", firma="invalida")
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 422 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "hardening.ssh_root_login", "yes")]),
    "V02": (crit_v02, [con(CFG, "hardening.validation", "config-file")]),
    "V03": (crit_v03, [con(CFG, "hardening.rollback", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V05": (crit_v05, [con(CFG, "hardening.baseline_signature", "none")]),
    "V06": (crit_v06, [con(CFG, "hardening.baseline_review", "none")]),
    "V07": (crit_v07, [con(CFG, "hardening.exception_max_days", 3650)]),
    "V08": (crit_v08, [con(CFG, "hardening.exception_reason", "optional"), con(CFG, "hardening.exception_approver_must_differ", False)]),
    "V09": (crit_v09, [con(CFG, "hardening.access_check_before_commit", False)]),
    "V10": (crit_v10, [con(CFG, "hardening.max_verification_age_hours", 8760)]),
    "V11": (crit_v11, [con(CFG, "hardening.unclassified_difference", "ignore")]),
    "V12": (crit_v12, [con(CFG, "hardening.remediation_days", 365)]),
    "V13": (crit_v13, [con(CFG, "hardening.approved_version_only", False)]),
    "V14": (crit_v14, [con(CFG, "hardening.disabled_services", [])]),
    "V15": (crit_v15, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "approver_ref"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "object_ref"])]),
    "V16": (crit_v16, [con(CFG, "response.detail", "full")]),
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
