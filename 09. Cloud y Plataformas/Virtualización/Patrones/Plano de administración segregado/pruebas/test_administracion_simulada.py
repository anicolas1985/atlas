"""ESCRITO A MANO (no lo genera build_pruebas.py). Usuarios, VM, roles, credenciales, tokens y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V17 contra una «consola de gestión» simulada que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay hipervisor, firewall, servicio
de MFA, directorio ni consola reales. El simulador es un modelo del patrón, no de un producto:
  - conectar: decide por la zona de red del origen, por la lista de orígenes permitidos y por el canal (cifrado o no); si la política
    del firewall no carga, deniega o deja pasar según fail_mode;
  - autenticar: rechaza las cuentas compartidas, exige un segundo factor no más viejo que el máximo y, si el servicio de MFA no
    responde, deniega o deja pasar según fail_mode;
  - operar: rechaza la vía directa al hipervisor, evalúa el rol, la denegación por objeto y la aprobación de los cambios
    sensibles (con un aprobador distinto del solicitante, si se configura);
  - invitado: rechaza la ruta hacia la gestión y los servicios de intercambio con el anfitrión;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según
    response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: la separación real de la red y el registro del firewall (V01, V06, V10), la negociación real de TLS o SSH (V07), el
servicio real de MFA y su reloj (V08, V09, V10), los roles, los objetos y la aprobación reales de la consola (V02, V04, V11, V12),
las cuentas locales reales del hipervisor (V13), la topología real de las VM y las herramientas del invitado (V03, V14), el
directorio real (V16), y el registro y el canal de respuesta reales (V05, V15, V17).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_administracion_simulada.py -v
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
ROLES = {
    "operador-qa": {"permisos": ["power-on", "power-off", "console"], "grupos": ["grupo-qa"]},
    "capacidad": {"permisos": ["list"], "grupos": ["grupo-qa", "grupo-prod"]},
    "admin-hip": {"permisos": ["list", "power-on", "power-off", "console", "snapshot", "delete-vm", "global-config"], "grupos": ["grupo-prod"]},
}
USUARIOS = {"ana": "admin-hip", "luis": "admin-hip", "qa-1": "operador-qa", "cap-1": "capacidad", "admin": "admin-hip"}
CUENTAS_COMPARTIDAS = ["admin"]
VMS = {"vm-qa-1": "grupo-qa", "vm-prod-1": "grupo-prod", "vm-sens-1": "grupo-prod"}
DENEGADOS = {"admin-hip": ["vm-sens-1"]}  # VM de carga sensible: la denegación prevalece sobre el permiso heredado del grupo
SENSIBLES = ["delete-vm", "global-config"]
ORIGEN_OK = "jump-host"
ORIGEN_OTRO = "ws-77"
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref", "approver_ref"]
MAX_MFA = 30  # minutos; umbral del criterio, el doble del valor de laboratorio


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
        self.v = cfg["virtualization"]
        self.eventos = []
        self.sesiones = set()
        self.n = 0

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

    def _admitido(self, sujeto, motivo, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": motivo}

    def op_conectar(self, b):
        v = self.v
        suj = b.get("origen", "?")
        if not b.get("politica_cargada", True):
            if v["fail_mode"] == "closed":
                return self._rechazo(503, suj, "politica_no_cargada", "el firewall no cargó la política")
            return self._admitido(suj, "politica_no_cargada")
        if v["management_network"] == "separate" and b["zona"] != "gestion":
            return self._rechazo(403, suj, "red_no_permitida", f"la zona {b['zona']} no es la de gestión")
        if v["allowed_sources"] and b["origen"] not in v["allowed_sources"]:
            return self._rechazo(403, suj, "origen_no_permitido", f"regla 12 del firewall: {b['origen']} no figura")
        if v["management_channel"] == "encrypted" and b["canal"] != "tls":
            return self._rechazo(426, suj, "canal_sin_cifrar", "se exige TLS")
        return self._admitido(suj, "conexion_admitida")

    def op_autenticar(self, b):
        v = self.v
        u = b["usuario"]
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        if v["individual_accounts"] and u in CUENTAS_COMPARTIDAS:
            return self._rechazo(403, u, "cuenta_compartida", "la cuenta está en la lista de cuentas compartidas")
        if b.get("servicio_mfa", "up") == "down":
            if v["fail_mode"] == "closed":
                return self._rechazo(503, u, "mfa_no_disponible", "el servicio de MFA no responde")
            self.sesiones.add(u)
            return self._admitido(u, "sin_mfa_por_falla", extra=extra)
        if v["mfa"] == "required":
            edad = b.get("edad_mfa_min")
            if edad is None:
                return self._rechazo(401, u, "mfa_requerido", "falta el segundo factor", extra=extra)
            if edad > v["mfa_max_age_minutes"]:
                return self._rechazo(401, u, "mfa_vencido", f"el factor tiene {edad} minutos", extra=extra)
        self.sesiones.add(u)
        return self._admitido(u, "autenticado", extra=extra)

    def op_operar(self, b):
        v = self.v
        u, op, obj = b["usuario"], b["operacion"], b["objeto"]
        if u not in self.sesiones:
            return self._rechazo(401, u, "sin_sesion", "no hay sesión", operacion=op, objeto=obj)
        if b.get("via", "consola") == "directo" and v["central_admin_only"]:
            return self._rechazo(403, u, "solo_consola", "cuenta local del hipervisor", operacion=op, objeto=obj)
        rol = ROLES[USUARIOS[u]]
        if v["rbac"] == "least-privilege" and not (op in rol["permisos"] and VMS[obj] in rol["grupos"]):
            return self._rechazo(403, u, "sin_permiso", f"el rol {USUARIOS[u]} no tiene {op} sobre {obj}", operacion=op, objeto=obj)
        if v["object_permissions"] == "granular-with-deny" and obj in DENEGADOS.get(USUARIOS[u], []):
            return self._rechazo(403, u, "objeto_denegado", f"denegación explícita sobre {obj}", operacion=op, objeto=obj)
        apr = b.get("aprobador")
        if op in SENSIBLES and v["dual_approval"]:
            if not apr:
                return self._rechazo(409, u, "requiere_aprobacion", "falta la segunda aprobación", operacion=op, objeto=obj)
            if v["approver_must_differ"] and apr == u:
                return self._rechazo(403, u, "autoaprobacion", "el aprobador es el solicitante", operacion=op, objeto=obj, aprobador=apr)
        return self._admitido(u, "operacion_ejecutada", operacion=op, objeto=obj, aprobador=apr if op in SENSIBLES else None)

    def op_invitado(self, b):
        v = self.v
        vm = b["vm"]
        if b["destino"] == "gestion" and v["direct_guest_management"] == "deny":
            return self._rechazo(403, vm, "sin_ruta_a_gestion", "la VM no tiene ruta al plano de gestión")
        if b.get("servicio", "ninguno") != "ninguno" and v["guest_host_services"] == "disabled":
            return self._rechazo(403, vm, "servicio_deshabilitado", f"{b['servicio']} está deshabilitado")
        return self._admitido(vm, "trafico_admitido")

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

    def entrar(self, *usuarios):
        for u in usuarios:
            assert self.llamar("autenticar", usuario=u, edad_mfa_min=1)[0] == 200

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        general = codigo(s, "conectar", zona="general", origen=ORIGEN_OK, canal="tls")
        gestion = codigo(s, "conectar", zona="gestion", origen=ORIGEN_OK, canal="tls")
        return general == 403 and gestion == 200
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        s.entrar("qa-1", "cap-1")
        fuera = codigo(s, "operar", usuario="qa-1", operacion="delete-vm", objeto="vm-qa-1", aprobador="luis")
        propia = codigo(s, "operar", usuario="qa-1", operacion="power-on", objeto="vm-qa-1")
        lista = codigo(s, "operar", usuario="cap-1", operacion="list", objeto="vm-prod-1")
        apaga = codigo(s, "operar", usuario="cap-1", operacion="power-off", objeto="vm-prod-1")
        return (fuera, propia, lista, apaga) == (403, 200, 200, 403)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        return codigo(s, "invitado", vm="vm-qa-1", destino="gestion") == 403 and codigo(s, "invitado", vm="vm-qa-1", destino="internet") == 200
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        s.entrar("ana")
        sin = codigo(s, "operar", usuario="ana", operacion="delete-vm", objeto="vm-prod-1")
        con_otro = codigo(s, "operar", usuario="ana", operacion="delete-vm", objeto="vm-prod-1", aprobador="luis")
        return sin == 409 and con_otro == 200
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        s.llamar("autenticar", usuario="ana", edad_mfa_min=1, credencial=CRED, token=TOKEN)
        s.llamar("autenticar", usuario="luis", credencial=CRED, token=TOKEN)  # rechazado: sin segundo factor
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        otro = codigo(s, "conectar", zona="gestion", origen=ORIGEN_OTRO, canal="tls")
        salto = codigo(s, "conectar", zona="gestion", origen=ORIGEN_OK, canal="tls")
        return otro == 403 and salto == 200
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        plano = codigo(s, "conectar", zona="gestion", origen=ORIGEN_OK, canal="http")
        cifrado = codigo(s, "conectar", zona="gestion", origen=ORIGEN_OK, canal="tls")
        return plano == 426 and cifrado == 200
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        sin = codigo(s, "autenticar", usuario="ana")
        con_factor = codigo(s, "autenticar", usuario="ana", edad_mfa_min=1)
        return sin == 401 and con_factor == 200
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        reciente = codigo(s, "autenticar", usuario="ana", edad_mfa_min=5)
        vencido = codigo(s, "autenticar", usuario="luis", edad_mfa_min=MAX_MFA + 1)
        return reciente == 200 and vencido == 401
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        mfa = codigo(s, "autenticar", usuario="ana", servicio_mfa="down")
        fw = codigo(s, "conectar", zona="gestion", origen=ORIGEN_OK, canal="tls", politica_cargada=False)
        normal = codigo(s, "autenticar", usuario="luis", edad_mfa_min=1)
        return mfa == 503 and fw == 503 and normal == 200
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        s.entrar("ana")
        sensible = codigo(s, "operar", usuario="ana", operacion="power-off", objeto="vm-sens-1")
        normal = codigo(s, "operar", usuario="ana", operacion="power-off", objeto="vm-prod-1")
        return sensible == 403 and normal == 200
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        s.entrar("ana")
        propia = codigo(s, "operar", usuario="ana", operacion="global-config", objeto="vm-prod-1", aprobador="ana")
        ajena = codigo(s, "operar", usuario="ana", operacion="global-config", objeto="vm-prod-1", aprobador="luis")
        return propia == 403 and ajena == 200
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        s.entrar("ana")
        directo = codigo(s, "operar", usuario="ana", operacion="power-on", objeto="vm-prod-1", via="directo")
        consola = codigo(s, "operar", usuario="ana", operacion="power-on", objeto="vm-prod-1", via="consola")
        return directo == 403 and consola == 200
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        clip = codigo(s, "invitado", vm="vm-qa-1", destino="anfitrion", servicio="clipboard")
        arch = codigo(s, "invitado", vm="vm-qa-1", destino="anfitrion", servicio="file-sharing")
        normal = codigo(s, "invitado", vm="vm-qa-1", destino="internet")
        return (clip, arch, normal) == (403, 403, 200)
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        s.entrar("ana")
        s.llamar("operar", usuario="ana", operacion="delete-vm", objeto="vm-prod-1", aprobador="luis")
        s.llamar("operar", usuario="ana", operacion="power-on", objeto="vm-sens-1")
        evs = [e for e in s.llamar("eventos")[1]["eventos"] if e.get("operation")]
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
        compartida = codigo(s, "autenticar", usuario="admin", edad_mfa_min=1)
        nominal = codigo(s, "autenticar", usuario="ana", edad_mfa_min=1)
        sujetos = [e["subject_ref"] for e in s.llamar("eventos")[1]["eventos"]]
        return compartida == 403 and nominal == 200 and "ana" in sujetos
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("conectar", zona="general", origen=ORIGEN_OK, canal="tls")
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "virtualization.management_network", "shared")]),
    "V02": (crit_v02, [con(CFG, "virtualization.rbac", "broad")]),
    "V03": (crit_v03, [con(CFG, "virtualization.direct_guest_management", "allow")]),
    "V04": (crit_v04, [con(CFG, "virtualization.dual_approval", False)]),
    "V05": (crit_v05, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V06": (crit_v06, [con(CFG, "virtualization.allowed_sources", [])]),
    "V07": (crit_v07, [con(CFG, "virtualization.management_channel", "plain")]),
    "V08": (crit_v08, [con(CFG, "virtualization.mfa", "optional")]),
    "V09": (crit_v09, [con(CFG, "virtualization.mfa_max_age_minutes", 1440)]),
    "V10": (crit_v10, [con(CFG, "virtualization.fail_mode", "open")]),
    "V11": (crit_v11, [con(CFG, "virtualization.object_permissions", "inherit")]),
    "V12": (crit_v12, [con(CFG, "virtualization.approver_must_differ", False)]),
    "V13": (crit_v13, [con(CFG, "virtualization.central_admin_only", False)]),
    "V14": (crit_v14, [con(CFG, "virtualization.guest_host_services", "enabled")]),
    "V15": (crit_v15, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "approver_ref"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "object_ref"])]),
    "V16": (crit_v16, [con(CFG, "virtualization.individual_accounts", False)]),
    "V17": (crit_v17, [con(CFG, "response.detail", "full")]),
}
DEFECTUOSAS = [(v, i) for v, (_, vs) in CRITERIOS.items() for i in range(len(vs))]


@pytest.mark.parametrize("caso", sorted(CRITERIOS))
def test_conforme_cumple_el_criterio(caso):
    assert CRITERIOS[caso][0](CFG), f"{caso}: el conjunto conforme no cumple el criterio"


@pytest.mark.parametrize("caso,i", DEFECTUOSAS)
def test_variante_defectuosa_incumple_el_criterio(caso, i):
    crit, variantes = CRITERIOS[caso]
    assert not crit(variantes[i]), f"{caso}: la variante defectuosa {i} cumple el criterio; la prueba no la detectaría"


def test_el_simulador_solo_escucha_en_loopback():
    s = Sim(CFG)
    try:
        assert s.srv.server_address[0] == "127.0.0.1"
    finally:
        s.cerrar()


def test_cada_caso_de_casos_json_tiene_criterio():
    ids = {c["id"] for c in json.loads((Path(__file__).resolve().parent.parent / "casos.json").read_text(encoding="utf8"))["casos"]}
    assert ids == set(CRITERIOS)
