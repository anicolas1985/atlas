"""ESCRITO A MANO (no lo genera build_pruebas.py). Buckets, objetos, identidades, credenciales, claves y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un «almacenamiento gestionado simulado» que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay cuenta de proveedor, servicio de
almacenamiento, gestión de claves ni registro reales. El simulador es un modelo del patrón, no de un producto:
  - acceder: decide una lectura, escritura o listado según la credencial (anónima, estática o temporal), TLS (access.require_tls), los
    permisos de la identidad (access.least_privilege), el bloqueo público (access.public_access) y las excepciones vigentes;
  - politica: rechaza una política pública (access.block_public_at_account_level) o con principal comodín (access.wildcard_principals);
  - escribir y inspeccionar cifran según encryption.at_rest; rotar_clave rota según encryption.key_rotation_days;
  - version_*: versionado, marcador de borrado y vencimiento con reloj sintético (durability.versioning y durability.retention_days);
  - purgar y suspender_versionado: exigen aprobación de otra persona (durability.purge_requires_approval);
  - cambiar_config y excepcion: exigen aprobación de otra persona (change.*), responsable, alcance de un bucket y vencimiento (exceptions.*);
  - asignar_rol: separa la administración de la clave del acceso a datos (encryption.key_admin_separate_from_data_access);
  - cada acceso deja un evento con los campos de config.yaml y sin lo que se excluye; el registro es de solo adición (audit.protection) y
    apagarlo genera una alerta (audit.alert_on_disable).
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que un proveedor real lo tenga.
Siguen manuales: el bloqueo real de la cuenta (V01), las políticas y permisos reales (V02), TLS real (V03), el cifrado y la rotación reales
(V04), el historial de versiones real (V05), el mecanismo real de aprobación o MFA delete (V06), el registro real (V07 y V12), la emisión
real de credenciales temporales (V08, dominio 04), el flujo real de aprobación (V09), el mecanismo real de excepciones (V10), las políticas
reales de la clave (V11) y la alarma real (V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_almacenamiento_simulado.py -v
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
CAMPOS = ["timestamp", "request_id", "principal", "operation", "object_ref", "decision", "source_ip_class"]
CONTENIDO = "contenido-sintetico-0001"
CLAVE = "clave-acceso-sintetica-0001"
MAX_DIAS = 60  # umbral del criterio: el doble del valor de laboratorio (30 días)
PERMISOS = {"lector-a": {("leer", "reportes")}, "escritor-b": {("leer", "reportes"), ("escribir", "reportes")}}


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
        self.eventos = []
        self.alertas = []
        self.n = 0
        self.dia = 0
        self.registro_activo = True
        self.versiones = []  # (dia, contenido)
        self.borrado = False
        self.versionado = cfg["durability"]["versioning"]
        self.roles = {}
        self.excepciones = []
        self.cifrado = {}

    def _evento(self, operacion, principal, objeto, decision, extra=None, siempre=False):
        if not siempre and not (self.cfg["audit"]["log_data_events"] and self.registro_activo):
            return
        self.n += 1
        campos = {"timestamp": self.n, "request_id": f"req-{self.n:04d}", "principal": principal, "operation": operacion,
                  "object_ref": objeto, "decision": decision, "source_ip_class": "lab"}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "object_contents" not in excl and extra.get("contenido"):
            ev["object_contents"] = extra["contenido"]
        if "access_key" not in excl and extra.get("clave_acceso"):
            ev["access_key"] = extra["clave_acceso"]
        for k in ("requested_by", "approved_by"):
            if k in extra:
                ev[k] = extra[k]
        ev["_id"] = campos["request_id"]
        ev["_motivo"] = extra.get("motivo", "")
        self.eventos.append(ev)

    def _publico_por_excepcion(self, contenedor):
        return any(e["bucket"] == contenedor and self.dia < e["vence"] for e in self.excepciones)

    # ----- acceso a datos -----
    def op_acceder(self, b):
        a, c = self.cfg["access"], b["contenedor"]
        principal, op = b.get("principal"), b["operacion"]
        ref = f"{c}/{b.get('objeto', '')}"
        extra = {"contenido": b.get("contenido"), "clave_acceso": b.get("clave_acceso")}

        def no(codigo, motivo):
            self._evento(op, principal or "anonimo", ref, "deny", {**extra, "motivo": motivo})
            return codigo, {"decision": "deny", "motivo": motivo}

        if a["require_tls"] and not b.get("tls", True):
            return no(403, "sin_tls")
        if principal is None:
            publico = b.get("acl_publica") or c in getattr(self, "politicas_publicas", set())
            if self._publico_por_excepcion(c) and publico:
                self._evento(op, "anonimo", ref, "allow", {**extra, "motivo": "excepcion_vigente"})
                return 200, {"decision": "allow"}
            if a["public_access"] == "blocked":
                return no(403, "acceso_publico_bloqueado")
            if publico and op == "leer":
                self._evento(op, "anonimo", ref, "allow", extra)
                return 200, {"decision": "allow"}
            return no(403, "sin_permiso")
        if b.get("credencial") == "estatica" and a["credentials"] == "temporary":
            return no(403, "credencial_estatica")
        if a["least_privilege"] and (op, c) not in PERMISOS.get(principal, set()):
            return no(403, "sin_permiso")
        if op == "escribir":
            self.cifrado[ref] = bool(self.cfg["encryption"]["at_rest"])
        self._evento(op, principal, ref, "allow", extra)
        return 200, {"decision": "allow"}

    def op_politica(self, b):
        a = self.cfg["access"]
        if b.get("publica") and a["block_public_at_account_level"]:
            return 403, {"decision": "deny", "motivo": "politica_publica_bloqueada"}
        if b.get("comodin") and not a["wildcard_principals"] and not b.get("publica"):
            return 422, {"decision": "deny", "motivo": "principal_comodin"}
        if b.get("publica"):
            self.__dict__.setdefault("politicas_publicas", set()).add(b["contenedor"])
        return 200, {"decision": "allow"}

    # ----- cifrado -----
    def op_inspeccionar(self, b):
        return 200, {"cifrado": self.cifrado.get(b["ref"], False)}

    def op_rotar_clave(self, b):
        return 200, {"rotada": b["dias"] >= self.cfg["encryption"]["key_rotation_days"]}

    # ----- versiones, retención y purga -----
    def _vigentes(self):
        r = self.cfg["durability"]["retention_days"]
        return [v for v in self.versiones if self.dia - v[0] <= r]

    def op_version_escribir(self, b):
        if self.versionado:
            self.versiones.append((self.dia, b["contenido"]))
        else:
            self.versiones = [(self.dia, b["contenido"])]
        self.borrado = False
        return 200, {}

    def op_version_borrar(self, b):
        if self.versionado:
            self.borrado = True
        else:
            self.versiones = []
        return 200, {}

    def op_avanzar(self, b):
        self.dia += b["dias"]
        return 200, {"dia": self.dia}

    def op_version_recuperar(self, b):
        v = self._vigentes()
        if not v:
            return 404, {"motivo": "sin_versiones"}
        self.borrado = False
        return 200, {"contenido": v[-1][1]}

    def _aprobacion(self, b, solicitante):
        apr = b.get("aprobador")
        if not apr:
            return 409, "requiere_aprobacion"
        if apr == solicitante:
            return 403, "autoaprobacion"
        return None

    def op_purgar(self, b):
        sol = b.get("solicitante", "?")
        if self.cfg["durability"]["purge_requires_approval"]:
            r = self._aprobacion(b, sol)
            if r:
                self._evento("purgar", sol, "versiones", "deny", {"motivo": r[1]}, siempre=True)
                return r[0], {"decision": "deny", "motivo": r[1]}
        self.versiones = []
        return 200, {"decision": "allow"}

    def op_suspender_versionado(self, b):
        sol = b.get("solicitante", "?")
        if self.cfg["durability"]["purge_requires_approval"]:
            r = self._aprobacion(b, sol)
            if r:
                return r[0], {"decision": "deny", "motivo": r[1]}
        self.versionado = False
        return 200, {"decision": "allow"}

    def op_versiones(self, b):
        return 200, {"n": len(self.versiones), "versionado": self.versionado}

    # ----- cambios, excepciones y roles -----
    def op_cambiar_config(self, b):
        sol, apr, c = b.get("solicitante", "?"), b.get("aprobador"), self.cfg["change"]
        if c["approval"]:
            if not apr:
                self._evento("cambiar_config", sol, b["cambio"], "deny", {"motivo": "requiere_aprobacion"}, siempre=True)
                return 409, {"decision": "deny", "motivo": "requiere_aprobacion"}
            if c["approver_must_differ"] and apr == sol:
                self._evento("cambiar_config", sol, b["cambio"], "deny", {"motivo": "autoaprobacion"}, siempre=True)
                return 403, {"decision": "deny", "motivo": "autoaprobacion"}
        self._evento("cambiar_config", sol, b["cambio"], "allow", {"requested_by": sol, "approved_by": apr, "motivo": "cambio_aplicado"}, siempre=True)
        return 200, {"decision": "allow"}

    def op_excepcion(self, b):
        sol, e = b.get("solicitante", "?"), self.cfg["exceptions"]
        if e["owner_required"] and not b.get("responsable"):
            return 422, {"motivo": "sin_responsable"}
        if b["dias"] > e["max_days"]:
            return 422, {"motivo": "plazo_excedido"}
        if e["scope_limit"] == "single-bucket" and b["alcance"] != "bucket":
            return 422, {"motivo": "alcance_amplio"}
        apr = b.get("aprobador")
        if not apr:
            return 409, {"motivo": "requiere_aprobacion"}
        if e["approver_must_differ"] and apr == sol:
            return 403, {"motivo": "autoaprobacion"}
        self.excepciones.append({"bucket": b["contenedor"], "vence": self.dia + b["dias"]})
        self._evento("excepcion", sol, b["contenedor"], "allow", {"requested_by": sol, "approved_by": apr, "motivo": "excepcion_registrada"}, siempre=True)
        return 200, {"decision": "allow"}

    def op_asignar_rol(self, b):
        p, rol = b["principal"], b["rol"]
        tiene = self.roles.setdefault(p, set())
        otro = {"admin-clave": "lector-datos", "lector-datos": "admin-clave"}[rol]
        if self.cfg["encryption"]["key_admin_separate_from_data_access"] and otro in tiene:
            return 403, {"motivo": "funciones_no_separadas"}
        tiene.add(rol)
        return 200, {"decision": "allow"}

    # ----- registro -----
    def op_registro_modificar(self, b):
        actor, accion = b["actor"], b["accion"]
        original = next((e for e in self.eventos if e["_id"] == b["id"]), None)
        if self.cfg["audit"]["protection"] == "append-only":
            self._evento("registro_modificar", actor, b["id"], "deny", {"motivo": "registro_de_solo_adicion"}, siempre=True)
            return 403, {"decision": "deny"}
        if accion == "borrar":
            self.eventos.remove(original)
        else:
            original["decision"] = "editado"
        return 200, {"decision": "allow"}

    def op_registro_apagar(self, b):
        self.registro_activo = False
        if self.cfg["audit"]["alert_on_disable"]:
            self.alertas.append({"actor": b["actor"], "evento": "registro_desactivado"})
        return 200, {}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos}

    def op_alertas(self, b):
        return 200, {"alertas": self.alertas}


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

    def acceder(self, operacion="leer", principal="lector-a", contenedor="reportes", **kw):
        kw.setdefault("credencial", "temporal")
        return self.llamar("acceder", operacion=operacion, principal=principal, contenedor=contenedor, objeto=kw.pop("objeto", "r1"), **kw)[0]

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        anonimo = s.acceder(principal=None)
        con_acl = s.acceder(principal=None, acl_publica=True)
        politica = codigo(s, "politica", contenedor="reportes", publica=True)
        autorizado = s.acceder()
        return (anonimo, con_acl, politica, autorizado) == (403, 403, 403, 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        escribir = s.acceder("escribir")
        listar_ajeno = s.acceder("listar", contenedor="otros")
        comodin = codigo(s, "politica", contenedor="reportes", comodin=True, publica=False)
        leer = s.acceder()
        return (escribir, listar_ajeno, comodin, leer) == (403, 403, 422, 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        return s.acceder(tls=False) == 403 and s.acceder(tls=True) == 200
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        s.acceder("escribir", principal="escritor-b", objeto="r2")
        cifrado = s.llamar("inspeccionar", ref="reportes/r2")[1]["cifrado"]
        vieja = s.llamar("rotar_clave", dias=400)[1]["rotada"]
        nueva = s.llamar("rotar_clave", dias=30)[1]["rotada"]
        return cifrado is True and vieja is True and nueva is False
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        s.llamar("version_escribir", contenido="v1")
        s.llamar("version_escribir", contenido="v2")
        s.llamar("version_borrar")
        s.llamar("avanzar", dias=1)
        c, r = s.llamar("version_recuperar")
        return c == 200 and r["contenido"] == "v2"
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        s.llamar("version_escribir", contenido="v1")
        s.llamar("version_escribir", contenido="v2")
        sin = codigo(s, "purgar", solicitante="ana")
        propia = codigo(s, "purgar", solicitante="ana", aprobador="ana")
        susp = codigo(s, "suspender_versionado", solicitante="ana")
        quedan = s.llamar("versiones")[1]
        if (sin, propia, susp) != (409, 403, 409) or quedan["n"] != 2 or not quedan["versionado"]:
            return False
        ok = codigo(s, "purgar", solicitante="ana", aprobador="luis")
        return ok == 200 and s.llamar("versiones")[1]["n"] == 0
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        s.acceder(contenido=CONTENIDO, clave_acceso=CLAVE)
        s.acceder("escribir", principal="escritor-b", contenido=CONTENIDO, clave_acceso=CLAVE)
        evs = s.llamar("eventos")[1]["eventos"]
        texto = json.dumps(evs)
        con_campos = len(evs) >= 2 and all(e.get("principal") and e.get("operation") and e.get("object_ref") for e in evs)
        return con_campos and CONTENIDO not in texto and CLAVE not in texto
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        estatica = s.acceder(credencial="estatica")
        temporal = s.acceder(credencial="temporal")
        return (estatica, temporal) == (403, 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        sin = codigo(s, "cambiar_config", solicitante="ana", cambio="retencion")
        propia = codigo(s, "cambiar_config", solicitante="ana", aprobador="ana", cambio="retencion")
        ajena = codigo(s, "cambiar_config", solicitante="ana", aprobador="luis", cambio="retencion")
        evs = s.llamar("eventos")[1]["eventos"]
        nombra = any(e.get("requested_by") == "ana" and e.get("approved_by") == "luis" for e in evs)
        return (sin, propia, ajena) == (409, 403, 200) and nombra
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        base = dict(solicitante="ana", aprobador="luis", contenedor="sitio", alcance="bucket", responsable="equipo-a", dias=14)
        leer = lambda: s.acceder(principal=None, contenedor="sitio", acl_publica=True)
        antes = leer()
        sin_resp = codigo(s, "excepcion", **{**base, "responsable": ""})
        larga = codigo(s, "excepcion", **{**base, "dias": 365})
        amplia = codigo(s, "excepcion", **{**base, "alcance": "cuenta"})
        propia = codigo(s, "excepcion", **{**base, "aprobador": "ana"})
        durante_rechazadas = leer()
        valida = codigo(s, "excepcion", **base)
        durante = leer()
        otro = s.acceder(principal=None, contenedor="reportes", acl_publica=True)
        s.llamar("avanzar", dias=15)
        despues = leer()
        return (antes, sin_resp, larga, amplia, propia, durante_rechazadas, valida, durante, otro, despues) == (403, 422, 422, 422, 403, 403, 200, 200, 403, 403)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        r = lambda p, rol: codigo(s, "asignar_rol", principal=p, rol=rol)
        return (r("ana", "lector-datos"), r("ana", "admin-clave"), r("luis", "admin-clave"), r("luis", "lector-datos")) == (200, 403, 200, 403)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        s.acceder()
        original = dict(s.llamar("eventos")[1]["eventos"][0])
        editar = codigo(s, "registro_modificar", actor="admin", id=original["_id"], accion="editar")
        borrar = codigo(s, "registro_modificar", actor="admin", id=original["_id"], accion="borrar")
        evs = s.llamar("eventos")[1]["eventos"]
        intentos = [e for e in evs if e["_motivo"] == "registro_de_solo_adicion"]
        return (editar, borrar) == (403, 403) and len(intentos) == 2 and evs[0] == original
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        s.llamar("registro_apagar", actor="admin")
        s.acceder()
        alertas = s.llamar("alertas")[1]["alertas"]
        evs = s.llamar("eventos")[1]["eventos"]
        return any(a["actor"] == "admin" and a["evento"] == "registro_desactivado" for a in alertas) and evs == []
    finally:
        s.cerrar()


def sin(campo):
    return [c for c in CAMPOS if c != campo]


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "access.public_access", "allowed"), con(CFG, "access.block_public_at_account_level", False)]),
    "V02": (crit_v02, [con(CFG, "access.least_privilege", False), con(CFG, "access.wildcard_principals", True)]),
    "V03": (crit_v03, [con(CFG, "access.require_tls", False)]),
    "V04": (crit_v04, [con(CFG, "encryption.at_rest", False), con(CFG, "encryption.key_rotation_days", 3650)]),
    "V05": (crit_v05, [con(CFG, "durability.versioning", False), con(CFG, "durability.retention_days", 0)]),
    "V06": (crit_v06, [con(CFG, "durability.purge_requires_approval", False)]),
    "V07": (crit_v07, [con(CFG, "audit.log_data_events", False), con(CFG, "audit.exclude", []), con(CFG, "audit.fields", sin("principal"))]),
    "V08": (crit_v08, [con(CFG, "access.credentials", "long-lived")]),
    "V09": (crit_v09, [con(CFG, "change.approval", False), con(CFG, "change.approver_must_differ", False)]),
    "V10": (crit_v10, [con(CFG, "exceptions.max_days", 3650), con(CFG, "exceptions.owner_required", False),
                       con(CFG, "exceptions.scope_limit", "account"), con(CFG, "exceptions.approver_must_differ", False)]),
    "V11": (crit_v11, [con(CFG, "encryption.key_admin_separate_from_data_access", False)]),
    "V12": (crit_v12, [con(CFG, "audit.protection", "none")]),
    "V13": (crit_v13, [con(CFG, "audit.alert_on_disable", False)]),
}
DEFECTUOSAS = [(v, i) for v, (_, vs) in CRITERIOS.items() for i in range(len(vs))]


@pytest.mark.parametrize("caso", sorted(CRITERIOS))
def test_conforme_cumple_el_criterio(caso):
    assert CRITERIOS[caso][0](CFG), f"{caso}: el conjunto conforme no cumple el criterio"


@pytest.mark.parametrize("caso,i", DEFECTUOSAS)
def test_variante_defectuosa_incumple_el_criterio(caso, i):
    crit, variantes = CRITERIOS[caso]
    assert not crit(variantes[i]), f"{caso}: la variante defectuosa {i} cumple el criterio; la prueba no la detectaría"


def test_el_valor_de_laboratorio_de_vencimiento_esta_dentro_del_umbral():
    assert 1 <= CFG["exceptions"]["max_days"] <= MAX_DIAS


def test_el_simulador_solo_escucha_en_loopback():
    s = Sim(CFG)
    try:
        assert s.srv.server_address[0] == "127.0.0.1"
    finally:
        s.cerrar()


def test_cada_caso_de_casos_json_tiene_criterio():
    ids = {c["id"] for c in json.loads((Path(__file__).resolve().parent.parent / "casos.json").read_text(encoding="utf8"))["casos"]}
    assert ids == set(CRITERIOS)
