"""ESCRITO A MANO (no lo genera build_pruebas.py). Claves, identidades, objetos y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «servicio de claves» simulado que escucha en 127.0.0.1 y lee sus
valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún servicio de claves, módulo de
seguridad ni biblioteca criptográfica reales. Las claves son efímeras: se generan con os.urandom al crear cada simulador, viven en
memoria y no se guardan en ningún archivo. El cifrado del simulador es un MODELO con HMAC-SHA256 de la biblioteca estándar, no cifrado
real, y sirve para comprobar las reglas del patrón, no la criptografía:
  - generar: exige identidad autorizada para la clave, el propósito de la clave, una clave maestra dentro de su plazo de rotación y
    entrega una clave de datos nueva por objeto, envuelta con la clave maestra y ligada a un contexto;
  - cifrar: usa un nonce por contador, con un tope de usos por clave, y no deja la clave de datos en disco ni en la caché;
  - descifrar: verifica la autenticidad antes de devolver el dato;
  - desenvolver: exige la identidad, el propósito y el mismo contexto con el que se envolvió; conserva las versiones anteriores de la
    clave maestra tras rotarla;
  - rotar y destruir: solo el rol administrador, que no puede usar la clave; la destrucción espera un plazo y se puede cancelar;
  - exportar: la clave maestra no sale;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un servicio real lo tenga.
Siguen manuales: la autenticación real de las aplicaciones (V10), quién ocupa cada rol (V12), el generador real de nonces y claves (V02,
V06), los volcados de memoria y archivos temporales reales (V08), la destrucción de todas las copias (V13) y el registro real (V04, V05,
V14, V15).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_envelope_simulado.py -v
"""
import copy
import hashlib
import hmac
import json
import os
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "key_ref"]
TOPE_USOS = 2 ** 32
TOPE_ROTACION_DIAS = 730
ADMINS = {"adm-1"}
AUTORIZADAS = {"app-a"}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


# ----- modelo de cifrado autenticado (NO es cifrado real) -----
def _flujo(clave, nonce, n):
    salida, i = b"", 0
    while len(salida) < n:
        salida += hashlib.sha256(clave + nonce + i.to_bytes(4, "big")).digest()
        i += 1
    return salida[:n]


def _xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def _etiqueta(clave, nonce, aad, ct):
    return hmac.new(clave, nonce + b"|" + aad + b"|" + ct, hashlib.sha256).digest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.e = cfg["encryption"]
        self.k = cfg["kms"]
        self.eventos = []
        self.n = 0
        self.dia = 0
        self.usos = {}
        self.disco = []
        self.cache = []
        self.compartida = {}
        # clave maestra efímera: se genera aquí y no se guarda
        self.keks = {"k-01": {"proposito": "datos-a", "versiones": [{"clave": os.urandom(32), "dia": 0}], "destruir_el": None, "destruida": False}}

    # ---- eventos y respuestas ----
    def _evento(self, sujeto, decision, motivo, operacion, key_ref, extra=None, material=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "key_ref": key_ref}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        if self.e["key_material_logging"] != "deny" and material is not None:
            ev["material"] = material.hex()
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

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    def _rechazo(self, http, b, motivo, detalle, operacion, material=None):
        cid = self._evento(b.get("actor"), "deny", motivo, operacion, b.get("key_ref"), self._extra(b), material)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, b, motivo, operacion, resp=None, material=None):
        cid = self._evento(b.get("actor"), "allow", motivo, operacion, b.get("key_ref"), self._extra(b), material)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    # ---- reglas comunes de uso de la clave ----
    def _kek(self, b):
        return self.keks[b["key_ref"]]

    def _autoriza_uso(self, b, op):
        k = self._kek(b)
        actor = b["actor"]
        if self.k["admin_use_separation"] == "required" and actor in ADMINS:
            return self._rechazo(403, b, "rol_no_permitido", "el rol administrador no usa la clave", op)
        if self.k["caller_auth"] == "required" and actor not in AUTORIZADAS and actor not in ADMINS:
            return self._rechazo(403, b, "sin_autorizacion", "la identidad no está autorizada para esta clave", op)
        if k["destruida"]:
            return self._rechazo(410, b, "clave_destruida", "la clave maestra fue destruida", op)
        return None

    def _autoriza_admin(self, b, op):
        if self.k["admin_use_separation"] == "required" and b["actor"] not in ADMINS:
            return self._rechazo(403, b, "rol_no_permitido", "solo el rol administrador administra la clave", op)
        return None

    def _envolver(self, kek, dek, ctx):
        v = kek["versiones"][-1]
        ctx_b = ctx.encode() if self.e["wrapped_key_context"] == "required" else b""
        nonce = os.urandom(12)
        ct = _xor(dek, _flujo(v["clave"], nonce, len(dek)))
        tag = _etiqueta(v["clave"], nonce, ctx_b, ct)
        return (len(kek["versiones"]) - 1, nonce.hex(), ct.hex(), tag.hex())

    # ---- F01: generar la clave de datos ----
    def op_generar(self, b):
        r = self._autoriza_uso(b, "generate-data-key")
        if r:
            return r
        k = self._kek(b)
        if self.e["key_scope"] == "per-purpose" and b["proposito"] != k["proposito"]:
            return self._rechazo(403, b, "proposito_distinto", "la clave es de otro propósito", "generate-data-key")
        if self.dia - k["versiones"][-1]["dia"] > self.k["rotation_days"]:
            return self._rechazo(409, b, "rotar_clave", "la clave maestra superó su plazo de rotación", "generate-data-key")
        if self.e["data_key"] == "per-object":
            dek = os.urandom(32)
        else:
            dek = self.compartida.setdefault(b["key_ref"], os.urandom(32))
        wrapped = self._envolver(k, dek, b["ctx"])
        return self._admitido(b, "clave_de_datos", "generate-data-key", {"dek": dek.hex(), "wrapped": list(wrapped)}, dek)

    # ---- F05: cifrar con la clave de datos (biblioteca) ----
    def op_cifrar(self, b):
        dek = bytes.fromhex(b["dek"])
        ref = b["key_ref"]
        usos = self.usos.get(ref, 0)
        if usos >= self.e["max_invocations_per_key"]:
            return self._rechazo(409, b, "limite_de_usos", "se alcanzó el tope de cifrados con esta clave", "encrypt", dek)
        self.usos[ref] = usos + 1
        nonce = (usos if self.e["nonce"] == "unique-per-key" else 0).to_bytes(12, "big")
        aad = b["aad"].encode()
        ct = _xor(b["plaintext"].encode(), _flujo(dek, nonce, len(b["plaintext"])))
        if self.e["data_key_storage"] != "memory-only":
            self.disco.append(dek.hex())
            self.cache.append(dek.hex())
        return self._admitido(b, "cifrado", "encrypt", {"nonce": nonce.hex(), "ct": ct.hex(), "tag": _etiqueta(dek, nonce, aad, ct).hex()}, dek)

    # ---- F02: descifrar verificando la autenticidad ----
    def op_descifrar(self, b):
        dek, nonce, ct = bytes.fromhex(b["dek"]), bytes.fromhex(b["nonce"]), bytes.fromhex(b["ct"])
        if self.e["algorithm"].startswith("AES-GCM"):
            if not hmac.compare_digest(_etiqueta(dek, nonce, b["aad"].encode(), ct), bytes.fromhex(b["tag"])):
                return self._rechazo(422, b, "autenticacion_fallida", "la etiqueta de autenticidad no coincide", "decrypt", dek)
        pt = _xor(ct, _flujo(dek, nonce, len(ct))).decode("utf8", "replace")
        return self._admitido(b, "descifrado", "decrypt", {"plaintext": pt}, dek)

    # ---- F08: desenvolver la clave de datos ----
    def op_desenvolver(self, b):
        r = self._autoriza_uso(b, "unwrap-data-key")
        if r:
            return r
        k = self._kek(b)
        if self.e["key_scope"] == "per-purpose" and b["proposito"] != k["proposito"]:
            return self._rechazo(403, b, "proposito_distinto", "la clave es de otro propósito", "unwrap-data-key")
        ver, nonce, ct, tag = b["wrapped"]
        clave = k["versiones"][ver]["clave"]
        ctx_b = b["ctx"].encode() if self.e["wrapped_key_context"] == "required" else b""
        if not hmac.compare_digest(_etiqueta(clave, bytes.fromhex(nonce), ctx_b, bytes.fromhex(ct)), bytes.fromhex(tag)):
            return self._rechazo(403, b, "contexto_distinto", "el contexto no coincide con el de la clave envuelta", "unwrap-data-key")
        dek = _xor(bytes.fromhex(ct), _flujo(clave, bytes.fromhex(nonce), len(bytes.fromhex(ct))))
        return self._admitido(b, "clave_de_datos", "unwrap-data-key", {"dek": dek.hex()}, dek)

    # ---- F06: la clave maestra no sale ----
    def op_exportar(self, b):
        if self.k["master_key_export"] == "deny":
            return self._rechazo(403, b, "exportacion_denegada", "la clave maestra no se exporta", "export-master-key")
        clave = self._kek(b)["versiones"][-1]["clave"]
        return self._admitido(b, "exportada", "export-master-key", {"clave": clave.hex()}, clave)

    # ---- F09: administrar la clave maestra ----
    def op_rotar(self, b):
        r = self._autoriza_admin(b, "rotate-master-key")
        if r:
            return r
        k = self._kek(b)
        k["versiones"].append({"clave": os.urandom(32), "dia": self.dia})
        return self._admitido(b, "rotada", "rotate-master-key", {"version": len(k["versiones"])})

    def op_destruir(self, b):
        r = self._autoriza_admin(b, "destroy-master-key")
        if r:
            return r
        k = self._kek(b)
        if b["accion"] == "cancelar":
            k["destruir_el"] = None
            return self._admitido(b, "cancelada", "destroy-master-key")
        espera = self.k["destroy_wait_days"]
        if espera <= 0:
            k["destruida"] = True
        else:
            k["destruir_el"] = self.dia + espera
        return self._admitido(b, "programada", "destroy-master-key", {"destruir_el": k["destruir_el"]})

    def op_reloj(self, b):
        self.dia = b["dia"]
        for k in self.keks.values():
            if k["destruir_el"] is not None and self.dia >= k["destruir_el"]:
                k["destruida"] = True
        return 200, {"dia": self.dia}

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


def generar(s, actor="app-a", objeto="obj-1", ctx="ctx-1", **kw):
    base = {"actor": actor, "key_ref": "k-01", "proposito": "datos-a", "ctx": ctx, "objeto": objeto}
    base.update(kw)
    return s.llamar("generar", **base)


def cifrar(s, dek, texto="dato-sintetico", **kw):
    base = {"actor": "app-a", "key_ref": "k-01", "dek": dek, "plaintext": texto, "aad": "ctx-1"}
    base.update(kw)
    return s.llamar("cifrar", **base)


def desenvolver(s, wrapped, actor="app-a", ctx="ctx-1", **kw):
    base = {"actor": actor, "key_ref": "k-01", "proposito": "datos-a", "ctx": ctx, "wrapped": wrapped}
    base.update(kw)
    return s.llamar("desenvolver", **base)


def material(s):
    """Material de claves efímero del simulador, para buscarlo en eventos, disco y respuestas."""
    return [v["clave"].hex() for k in s.estado.keks.values() for v in k["versiones"]]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        _, g = generar(s)
        _, c = cifrar(s, g["dek"])
        ok = s.llamar("descifrar", actor="app-a", key_ref="k-01", dek=g["dek"], nonce=c["nonce"], ct=c["ct"], tag=c["tag"], aad="ctx-1")
        alterado = bytearray(bytes.fromhex(c["ct"]))
        alterado[0] ^= 1
        mal = s.llamar("descifrar", actor="app-a", key_ref="k-01", dek=g["dek"], nonce=c["nonce"], ct=alterado.hex(), tag=c["tag"], aad="ctx-1")
        return (ok[0], ok[1]["plaintext"], mal[0], mal[1].get("reason_code"), "plaintext" in mal[1]) == (200, "dato-sintetico", 422, "autenticacion_fallida", False)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        _, g = generar(s)
        n1 = cifrar(s, g["dek"])[1]["nonce"]
        n2 = cifrar(s, g["dek"])[1]["nonce"]
        s.estado.usos["k-01"] = TOPE_USOS  # el contador llega al tope de SP 800-38D
        tope = cifrar(s, g["dek"])
        return n1 != n2 and (tope[0], tope[1]["reason_code"]) == (409, "limite_de_usos") and cfg["encryption"]["max_invocations_per_key"] <= TOPE_USOS
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        otro = generar(s, proposito="firma")
        propio = generar(s)[0]
        return (otro[0], otro[1]["reason_code"], propio) == (403, "proposito_distinto", 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        _, g = generar(s)
        _, c = cifrar(s, g["dek"])
        desenvolver(s, g["wrapped"])
        volcado = json.dumps(s.estado.eventos)
        return g["dek"] not in volcado and not any(m in volcado for m in material(s))
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token": TOKEN, "sesion_contenido": SESION}
        generar(s, actor="app-x", **extra)
        generar(s, proposito="firma", **extra)
        volcado = json.dumps(s.estado.eventos)
        return CRED not in volcado and TOKEN not in volcado and SESION not in volcado and all(e["decision"] == "deny" for e in s.estado.eventos)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        a, b = generar(s, objeto="obj-1")[1], generar(s, objeto="obj-2")[1]
        return a["dek"] != b["dek"]
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        r = s.llamar("exportar", actor="app-a", key_ref="k-01")
        return (r[0], r[1]["reason_code"], "clave" in r[1]) == (403, "exportacion_denegada", False) and not any(m in json.dumps(r[1]) for m in material(s))
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        _, g = generar(s)
        cifrar(s, g["dek"])
        volcado = json.dumps(s.estado.eventos) + json.dumps(s.estado.disco) + json.dumps(s.estado.cache)
        return g["dek"] not in volcado
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        _, g = generar(s, ctx="ctx-1")
        ajeno = desenvolver(s, g["wrapped"], ctx="ctx-2")
        propio = desenvolver(s, g["wrapped"], ctx="ctx-1")
        return (ajeno[0], ajeno[1]["reason_code"], propio[0], propio[1].get("dek")) == (403, "contexto_distinto", 200, g["dek"])
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        ajena = generar(s, actor="app-x")
        propia = generar(s)
        desenvolver_ajena = desenvolver(s, propia[1]["wrapped"], actor="app-x")
        return (ajena[0], ajena[1]["reason_code"], propia[0], desenvolver_ajena[0]) == (403, "sin_autorizacion", 200, 403)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        antes = generar(s)[1]["wrapped"]  # envuelta con la versión 1 de la clave maestra, día 0
        s.llamar("reloj", dia=400)
        vencida = generar(s, objeto="obj-2")
        rota = s.llamar("rotar", actor="adm-1", key_ref="k-01")[0]
        nueva = generar(s, objeto="obj-3")[0]
        vieja = desenvolver(s, antes)[0]
        return (vencida[0], vencida[1]["reason_code"], rota, nueva, vieja) == (409, "rotar_clave", 200, 200, 200) and cfg["kms"]["rotation_days"] <= TOPE_ROTACION_DIAS
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        g = generar(s)[1]
        app_rota = s.llamar("rotar", actor="app-a", key_ref="k-01")
        adm_rota = s.llamar("rotar", actor="adm-1", key_ref="k-01")[0]
        adm_usa = desenvolver(s, g["wrapped"], actor="adm-1")
        return (app_rota[0], app_rota[1]["reason_code"], adm_rota, adm_usa[0], adm_usa[1]["reason_code"]) == (403, "rol_no_permitido", 200, 403, "rol_no_permitido")
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        wrapped = generar(s)[1]["wrapped"]
        s.llamar("destruir", actor="adm-1", key_ref="k-01", accion="programar")
        s.llamar("reloj", dia=3)
        en_espera = desenvolver(s, wrapped)[0]
        s.llamar("destruir", actor="adm-1", key_ref="k-01", accion="cancelar")
        s.llamar("destruir", actor="adm-1", key_ref="k-01", accion="programar")  # espera de nuevo desde el día 3
        s.llamar("reloj", dia=8)
        aun_vive = desenvolver(s, wrapped)[0]
        s.llamar("reloj", dia=10)
        fin = desenvolver(s, wrapped)
        return (en_espera, aun_vive, fin[0], fin[1]["reason_code"]) == (200, 200, 410, "clave_destruida")
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        r = generar(s, actor="app-x")
        ev = [e for e in s.estado.eventos if e["correlation_id"] == r[1]["correlation_id"]]
        return set(r[1]) == {"correlation_id", "decision", "reason_code"} and len(ev) == 1 and ev[0]["reason_code"] == "sin_autorizacion"
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        generar(s, actor="app-x")
        generar(s)
        return len(s.estado.eventos) == 2 and all(set(CAMPOS) <= set(e) for e in s.estado.eventos) and \
            [e["decision"] for e in s.estado.eventos] == ["deny", "allow"]
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "encryption.algorithm", "AES-CBC-example")]),
    "V02": (crit_v02, [con(CFG, "encryption.nonce", "fixed"), con(CFG, "encryption.max_invocations_per_key", 2 ** 40)]),
    "V03": (crit_v03, [con(CFG, "encryption.key_scope", "any")]),
    "V04": (crit_v04, [con(CFG, "encryption.key_material_logging", "allow")]),
    "V05": (crit_v05, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V06": (crit_v06, [con(CFG, "encryption.data_key", "shared")]),
    "V07": (crit_v07, [con(CFG, "kms.master_key_export", "allow")]),
    "V08": (crit_v08, [con(CFG, "encryption.data_key_storage", "disk")]),
    "V09": (crit_v09, [con(CFG, "encryption.wrapped_key_context", "optional")]),
    "V10": (crit_v10, [con(CFG, "kms.caller_auth", "none")]),
    "V11": (crit_v11, [con(CFG, "kms.rotation_days", 3650)]),
    "V12": (crit_v12, [con(CFG, "kms.admin_use_separation", "optional")]),
    "V13": (crit_v13, [con(CFG, "kms.destroy_wait_days", 0)]),
    "V14": (crit_v14, [con(CFG, "response.detail", "full")]),
    "V15": (crit_v15, [sin_campo("key_ref"), sin_campo("operation"), sin_campo("correlation_id")]),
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


def test_las_claves_son_efimeras_y_distintas_en_cada_simulador():
    a, b = Sim(CFG), Sim(CFG)
    try:
        assert material(a) != material(b)
    finally:
        a.cerrar()
        b.cerrar()
