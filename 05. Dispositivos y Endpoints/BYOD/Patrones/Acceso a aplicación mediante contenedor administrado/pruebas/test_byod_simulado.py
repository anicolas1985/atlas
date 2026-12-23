"""ESCRITO A MANO (no lo genera build_pruebas.py). Dispositivos, personas, tokens, claves y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «broker de gestión de aplicaciones y contenedor» simulado que
escucha en 127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay
ningún dispositivo, MDM, contenedor, proveedor de identidad ni consola de gestión reales, y NINGUNA prueba ejecuta una acción sobre
un dispositivo (ni borrar, ni aislar, ni inscribir): los «dispositivos» son diccionarios en memoria, un «borrado» es una lista de
nombres de categorías que el simulador devuelve, y el reloj es un número. El simulador es un modelo del patrón, no de un producto:
  - alta: exige el aviso aceptado y guarda solo los campos de postura permitidos;
  - login: exige un segundo factor (un booleano) y emite un token sintético;
  - abrir: comprueba la aplicación, la postura mínima, la política vigente y que el acceso no esté revocado;
  - exportar y almacenar: bloquean tres destinos personales (lista de bloqueo, con la clase «publica» como excepción) y guardan el dato cifrado o en claro;
  - baja: exige un rol autorizado, revoca el acceso, devuelve qué categorías alcanzaría el borrado y deja la orden pendiente;
  - estado_borrado: escala la orden que nadie confirma pasado el plazo;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: la identidad real de la aplicación y de la persona (V01, V07; dominio 04), lo que recolecta de verdad el agente
(V02), el borrado, el cifrado y la gestión de claves reales (V03, V06), el bloqueo real del sistema operativo (V04), la detección
real de root (V08), la entrega de la política (V09), la revocación real de tokens (V10), la confirmación real del dispositivo
(V11), la autenticación de las personas administradoras (V12), el texto y la validez del aviso (V15) y el registro y la respuesta
reales (V05, V13, V14).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_byod_simulado.py -v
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
VIGENTE = "p7"  # versión de la política de contenedor vigente (sintética)
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "device_ref", "operation"]
PERSONALES = {"location", "contacts", "photos", "personal_apps", "browsing"}
DESTINOS_PERSONALES = {"portapapeles_personal", "app_personal", "almacenamiento_personal"}
MAX_CONFIRMACION_DIAS = 7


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
        self.cfg, self.b = cfg, cfg["byod"]
        self.eventos, self.n = [], 0
        self.dispositivos = {}   # device_ref -> datos guardados
        self.revocados = set()   # personas con el acceso revocado
        self.ordenes = {}        # device_ref -> {"dia", "estado", "persona"}

    def _evento(self, sujeto, decision, motivo, dev=None, op=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "device_ref": dev, "operation": op}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl, extra = self.cfg["audit"].get("exclude", []), extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, sujeto, motivo, detalle, dev=None, op=None, extra=None):
        cid = self._evento(sujeto, "deny", motivo, dev, op, extra)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, sujeto, motivo, dev=None, op=None, extra=None, resp=None):
        cid = self._evento(sujeto, "allow", motivo, dev, op, extra)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    @staticmethod
    def _x(b):
        return {"credencial": b.get("credencial"), "token": b.get("token")}

    # F08: alta con aviso
    def op_alta(self, b):
        dev, sujeto, x = b["device_ref"], b["subject"], self._x(b)
        if self.b["privacy_notice"] == "required" and not b.get("aceptado"):
            return self._rechazo(403, sujeto, "sin_aviso", "el aviso de privacidad no se aceptó", dev, "alta", x)
        completo = {"device_ref": dev, "os_version": b.get("os_major"), "compliance": b.get("compliance", "compliant"), "app_id": b.get("app_id")}
        completo.update(b.get("extra", {}))
        self.dispositivos[dev] = {"campos": {k: v for k, v in completo.items() if k in self.b["collected_fields"]},
                                  "almacen": None}
        return self._admitido(sujeto, "alta_completa", dev, "alta", x)

    def op_dispositivo(self, b):
        d = self.dispositivos.get(b["device_ref"])
        return 200, {"campos": None if d is None else d["campos"]}

    # F05: autenticación
    def op_login(self, b):
        sujeto, x = b["subject"], self._x(b)
        if self.b["mfa"] == "required" and not b.get("factor2"):
            return self._rechazo(401, sujeto, "sin_mfa", "falta el segundo factor", None, "login", x)
        return self._admitido(sujeto, "token_emitido", None, "login", x, {"token": f"tk-{sujeto}"})

    # F06: política
    def op_politica(self, b):
        return 200, {"version": VIGENTE}

    # F01: abrir el contenedor
    def op_abrir(self, b):
        sujeto, dev, x = b["subject"], b["device_ref"], self._x(b)
        if sujeto in self.revocados:
            return self._rechazo(403, sujeto, "acceso_revocado", "el acceso fue revocado", dev, "abrir", x)
        if self.b["device_scope"] == "app-only" and b.get("app_id") not in self.b["authorized_apps"]:
            return self._rechazo(403, sujeto, "app_no_autorizada", "la aplicación no está autorizada", dev, "abrir", x)
        if (b.get("os_major") or 0) < self.b["min_os_major"] or (self.b["block_rooted"] and b.get("rooted")):
            return self._rechazo(403, sujeto, "postura_insuficiente", "el dispositivo no cumple la postura mínima", dev, "abrir", x)
        if self.b["policy_before_open"] and b.get("politica_aplicada") != VIGENTE:
            return self._rechazo(409, sujeto, "politica_pendiente", "la política vigente no está aplicada", dev, "abrir", x)
        return self._admitido(sujeto, "contenedor_abierto", dev, "abrir", x)

    # F02: exportar y almacenar
    def op_exportar(self, b):
        sujeto, dev, x = b["subject"], b["device_ref"], self._x(b)
        if self.b["export_policy"] == "restricted" and b["destino"] in DESTINOS_PERSONALES and b.get("clase") != "publica":
            return self._rechazo(403, sujeto, "exportacion_bloqueada", "el destino es personal", dev, "exportar", x)
        return self._admitido(sujeto, "exportacion_permitida", dev, "exportar", x)

    def op_almacenar(self, b):
        d = self.dispositivos[b["device_ref"]]
        d["almacen"] = {"dato": b["dato"], "cifrado": self.b["container_encryption"] == "managed-key", "clave_revocada": False}
        return 200, {"cifrado": d["almacen"]["cifrado"]}

    def op_revocar_clave(self, b):
        self.dispositivos[b["device_ref"]]["almacen"]["clave_revocada"] = True
        return 200, {"ok": True}

    def op_leer(self, b):
        a = self.dispositivos[b["device_ref"]]["almacen"]
        if a["cifrado"] and a["clave_revocada"]:
            return 403, {"reason_code": "ilegible"}
        return 200, {"dato": a["dato"]}

    # F07: baja y borrado (solo un modelo en memoria; no se borra nada)
    def op_baja(self, b):
        sol, rol, dev, persona, x = b["solicitante"], b.get("rol"), b["device_ref"], b["subject"], self._x(b)
        roles = self.b["wipe_authorized_roles"]
        if roles and rol not in roles:
            return self._rechazo(403, sol, "sin_autoridad", "el rol no puede ordenar un borrado", dev, "baja", x)
        if self.b["access_revocation"] == "immediate":
            self.revocados.add(persona)
        alcance = ["datos_laborales"] + ([] if self.b["selective_wipe"] == "managed-data-only" else ["fotos", "contactos"])
        self.ordenes[dev] = {"dia": b.get("dia", 0), "estado": "pendiente", "persona": persona}
        return self._admitido(sol, "baja_ordenada", dev, "baja", x,
                              {"borrados": alcance, "conservados": [c for c in ("fotos", "contactos") if c not in alcance], "estado": "pendiente"})

    def op_confirmar_borrado(self, b):
        o = self.ordenes[b["device_ref"]]
        o["estado"] = "confirmado"
        self.revocados.add(o["persona"])
        return 200, {"estado": "confirmado"}

    def op_estado_borrado(self, b):
        o = self.ordenes[b["device_ref"]]
        if o["estado"] == "confirmado":
            return 200, {"estado": "confirmado"}
        if self.b["wipe_confirmation"] == "required" and b["dia"] - o["dia"] > self.b["wipe_confirm_max_days"]:
            return 200, {"estado": "escalado"}
        return 200, {"estado": "pendiente"}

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


def alta(s, dev="d-1", **kw):
    return s.llamar("alta", device_ref=dev, subject="ana", aceptado=True, os_major=15, app_id="managed-client", **kw)


ABRIR_OK = dict(subject="ana", device_ref="d-1", app_id="managed-client", os_major=15, rooted=False, politica_aplicada=VIGENTE)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        buena = cod(s, "abrir", **ABRIR_OK)
        ajena = s.llamar("abrir", **{**ABRIR_OK, "app_id": "app-no-administrada"})
        return buena == 200 and ajena[0] == 403 and ajena[1]["reason_code"] == "app_no_autorizada"
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        alta(s, extra={"location": "-34.6,-58.4", "contacts": ["x"], "photos": ["f"], "personal_apps": ["a"]})
        g = s.llamar("dispositivo", device_ref="d-1")[1]["campos"]
        return g is not None and not (PERSONALES & set(g)) and {"device_ref", "os_version", "compliance"} <= set(g)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        alta(s)
        r = s.llamar("baja", solicitante="rrhh-1", rol="it-admin", subject="ana", device_ref="d-1", dia=0)[1]
        return r["borrados"] == ["datos_laborales"] and set(r["conservados"]) == {"fotos", "contactos"}
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        bloqueados = [cod(s, "exportar", subject="ana", device_ref="d-1", destino=d, clase="interna") for d in sorted(DESTINOS_PERSONALES)]
        corporativo = cod(s, "exportar", subject="ana", device_ref="d-1", destino="app_corporativa", clase="interna")
        # la política es una lista de bloqueo de tres destinos personales: la clase «publica» es la excepción declarada y un destino
        # que no está en la lista se permite
        publico = cod(s, "exportar", subject="ana", device_ref="d-1", destino="app_personal", clase="publica")
        no_listado = cod(s, "exportar", subject="ana", device_ref="d-1", destino="correo_personal", clase="interna")
        return bloqueados == [403, 403, 403] and corporativo == 200 and publico == 200 and no_listado == 200
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        x = dict(credencial=CRED, token=TOKEN)
        s.llamar("alta", device_ref="d-1", subject="ana", aceptado=False, **x)
        alta(s, **x)
        s.llamar("login", subject="ana", factor2=False, **x)
        s.llamar("abrir", **{**ABRIR_OK, "app_id": "otra"}, **x)
        s.llamar("exportar", subject="ana", device_ref="d-1", destino="app_personal", clase="interna", **x)
        s.llamar("baja", solicitante="rrhh-1", rol="it-admin", subject="ana", device_ref="d-1", **x)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        alta(s)
        cifrado = s.llamar("almacenar", device_ref="d-1", dato="informe-sintetico")[1]["cifrado"]
        antes = cod(s, "leer", device_ref="d-1")
        s.llamar("revocar_clave", device_ref="d-1")
        despues = cod(s, "leer", device_ref="d-1")
        return cifrado is True and antes == 200 and despues == 403
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        sola = s.llamar("login", subject="ana", factor2=False)
        doble = s.llamar("login", subject="ana", factor2=True)
        return sola[0] == 401 and sola[1]["reason_code"] == "sin_mfa" and doble[0] == 200 and "token" in doble[1]
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        root = s.llamar("abrir", **{**ABRIR_OK, "rooted": True})
        viejo = cod(s, "abrir", **{**ABRIR_OK, "os_major": 12})
        bueno = cod(s, "abrir", **ABRIR_OK)
        return root[0] == 403 and root[1]["reason_code"] == "postura_insuficiente" and viejo == 403 and bueno == 200
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        sin = cod(s, "abrir", **{**ABRIR_OK, "politica_aplicada": None})
        vieja = cod(s, "abrir", **{**ABRIR_OK, "politica_aplicada": "p1"})
        vigente = cod(s, "abrir", **ABRIR_OK)
        return (sin, vieja, vigente) == (409, 409, 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        alta(s)
        antes = cod(s, "abrir", **ABRIR_OK)
        s.llamar("baja", solicitante="rrhh-1", rol="it-admin", subject="ana", device_ref="d-1", dia=0)
        estado = s.llamar("estado_borrado", device_ref="d-1", dia=0)[1]["estado"]
        despues = s.llamar("abrir", **ABRIR_OK)
        return antes == 200 and estado == "pendiente" and despues[0] == 403 and despues[1]["reason_code"] == "acceso_revocado"
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        alta(s)
        s.llamar("baja", solicitante="rrhh-1", rol="it-admin", subject="ana", device_ref="d-1", dia=0)
        dia2 = s.llamar("estado_borrado", device_ref="d-1", dia=2)[1]["estado"]
        dia4 = s.llamar("estado_borrado", device_ref="d-1", dia=4)[1]["estado"]
        s.llamar("confirmar_borrado", device_ref="d-1")
        cerrado = s.llamar("estado_borrado", device_ref="d-1", dia=9)[1]["estado"]
        return (dia2, dia4, cerrado) == ("pendiente", "escalado", "confirmado") and cfg["byod"]["wipe_confirm_max_days"] <= MAX_CONFIRMACION_DIAS
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        alta(s)
        sin = s.llamar("baja", solicitante="soporte-1", rol="soporte", subject="ana", device_ref="d-1")
        con_rol = s.llamar("baja", solicitante="rrhh-1", rol="it-admin", subject="ana", device_ref="d-1")
        evs = s.llamar("eventos")[1]["eventos"]
        return (sin[0] == 403 and sin[1]["reason_code"] == "sin_autoridad" and con_rol[0] == 200
                and evs[-1]["subject_ref"] == "rrhh-1" and evs[-1]["operation"] == "baja")
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("abrir", **{**ABRIR_OK, "app_id": "otra"})
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        s.llamar("abrir", **ABRIR_OK)
        s.llamar("abrir", **{**ABRIR_OK, "app_id": "otra"})
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 2 and all(set(CAMPOS) <= set(e) for e in evs) and evs[1]["decision"] == "deny" and evs[0]["operation"] == "abrir"
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        sin = s.llamar("alta", device_ref="d-1", subject="ana", aceptado=False, os_major=15, app_id="managed-client")
        guardado = s.llamar("dispositivo", device_ref="d-1")[1]["campos"]
        con_aviso = cod(s, "alta", device_ref="d-2", subject="ana", aceptado=True, os_major=15, app_id="managed-client")
        return sin[0] == 403 and sin[1]["reason_code"] == "sin_aviso" and guardado is None and con_aviso == 200
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "byod.device_scope", "full-device")]),
    "V02": (crit_v02, [con(CFG, "byod.collected_fields", CFG["byod"]["collected_fields"] + ["location", "contacts", "photos", "personal_apps"])]),
    "V03": (crit_v03, [con(CFG, "byod.selective_wipe", "full-device")]),
    "V04": (crit_v04, [con(CFG, "byod.export_policy", "open")]),
    "V05": (crit_v05, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V06": (crit_v06, [con(CFG, "byod.container_encryption", "none")]),
    "V07": (crit_v07, [con(CFG, "byod.mfa", "optional")]),
    "V08": (crit_v08, [con(CFG, "byod.block_rooted", False), con(CFG, "byod.min_os_major", 1)]),
    "V09": (crit_v09, [con(CFG, "byod.policy_before_open", False)]),
    "V10": (crit_v10, [con(CFG, "byod.access_revocation", "after-wipe-confirmation")]),
    "V11": (crit_v11, [con(CFG, "byod.wipe_confirmation", "none"), con(CFG, "byod.wipe_confirm_max_days", 365)]),
    "V12": (crit_v12, [con(CFG, "byod.wipe_authorized_roles", ["it-admin", "soporte"]), con(CFG, "byod.wipe_authorized_roles", [])]),
    "V13": (crit_v13, [con(CFG, "response.detail", "full")]),
    "V14": (crit_v14, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "device_ref"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "operation"])]),
    "V15": (crit_v15, [con(CFG, "byod.privacy_notice", "optional")]),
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
