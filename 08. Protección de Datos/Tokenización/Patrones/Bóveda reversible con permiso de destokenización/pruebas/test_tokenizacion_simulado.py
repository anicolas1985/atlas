"""ESCRITO A MANO (no lo genera build_pruebas.py). Valores, identidades, credenciales, claves y horas sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «servicio de tokenización» simulado que escucha en 127.0.0.1, guarda
su bóveda en memoria y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún
servicio de tokenización, base de datos, sistema de claves ni red reales. Las credenciales y la clave de la bóveda son efímeras: se generan
con secrets y os.urandom al crear cada simulador, viven en memoria y no se guardan en ningún archivo. El «cifrado» de la bóveda es un
MODELO con HMAC-SHA256 de la biblioteca estándar, no cifrado real. Qué modela el simulador:
  - tokenizar: exige un canal cifrado (un indicador, no TLS), autentica a quien pide, solo el rol originador tokeniza, y asigna un token
    al azar por valor y propósito (el mismo valor y propósito recuperan el mismo token); la clave vive en un componente aparte;
  - usar_token: un token solo vale para el propósito con el que se emitió;
  - destokenizar: rol separado, finalidad incluida en el permiso, destino aprobado y tope por identidad y hora;
  - leer_boveda: solo la cuenta del servicio, y lo que se lee es cifrado y no incluye la clave;
  - asignar_permiso: quien administra permisos no puede recibirlos;
  - clasificar: dice si un valor es un token;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un servicio real lo tenga.
Siguen manuales: quién ocupa cada rol (V01, V08), cómo validan el propósito los consumidores reales (V02), los permisos reales de la base de
datos y sus copias (V03, V10), el registro real (V04, V13, V14), el generador aleatorio real (V05), las finalidades (V06), la alerta y su
revisión (V07), la autenticación real de las aplicaciones (V09), TLS real (V11), la red hacia cada destino (V12) y la herramienta de
verificación de formatos que imitan al original (V15).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_tokenizacion_simulado.py -v
"""
import copy
import hashlib
import hmac
import json
import os
import secrets
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1
CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
VAL = "DOC-0000-1111"  # valor sintético
CRED = "s3cr3t-sintetico-0001"
TOKEN_ACCESO = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "purpose_ref", "token_ref"]
TOPE_PRUEBAS_POR_HORA = 100
ORIGINADORES = {"app-orig"}
DESTOKENIZADORES = {"svc-dest"}
ADMINS = {"adm-1", "adm-2"}
SERVICIO = "svc-tok"
DESTINOS = {"dst-a"}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


# ----- modelo de cifrado de la bóveda (NO es cifrado real) -----
def _flujo(clave, nonce, n):
    salida, i = b"", 0
    while len(salida) < n:
        salida += hashlib.sha256(clave + nonce + i.to_bytes(4, "big")).digest()
        i += 1
    return salida[:n]


def _xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.t = cfg["tokenization"]
        self.eventos = []
        self.n = 0
        self.hora = 0
        self.cuenta = {}
        # clave de la bóveda y credenciales efímeras: se generan aquí y no se guardan; la clave vive en un componente aparte de la bóveda
        self.kms = {"clave": os.urandom(32)}
        self.creds = {a: secrets.token_hex(16) for a in ("app-orig", "cons-1", "svc-tok", "svc-dest", "adm-1", "adm-2")}
        self.boveda = {}
        self.indice = {}
        self.permisos = {"svc-dest": {"reclamo"}}

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, operacion, finalidad, token, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        ref = hashlib.sha256(token.encode()).hexdigest()[:8] if token else None
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "purpose_ref": finalidad, "token_ref": ref}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave_excl, campo in (("credentials", "credencial"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido"), ("sensitive_values", "valor")):
            if clave_excl not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    @staticmethod
    def _extra(b):
        return {k: b.get(k) for k in ("credencial", "token_acceso", "sesion_contenido", "valor")}

    def _rechazo(self, http, b, motivo, detalle, operacion):
        cid = self._evento(b.get("actor"), "deny", motivo, operacion, b.get("finalidad") or b.get("proposito"), b.get("token"), self._extra(b))
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, b, motivo, operacion, resp=None, token=None):
        cid = self._evento(b.get("actor"), "allow", motivo, operacion, b.get("finalidad") or b.get("proposito"), token or b.get("token"), self._extra(b))
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    # ---- reglas comunes ----
    def _entrada(self, b, op):
        if self.t["channel"] == "authenticated-encrypted" and b.get("canal") != "cifrado":
            return self._rechazo(426, b, "canal_no_protegido", "el valor solo se acepta por un canal cifrado", op)
        if self.t["caller_auth"] == "required" and (b.get("actor") not in self.creds or self.creds[b["actor"]] != b.get("secreto")):
            return self._rechazo(401, b, "identidad_no_autenticada", "la credencial no corresponde a la identidad", op)
        return None

    def _token_de(self, valor, proposito):
        if self.t["token_generation"] == "random-not-derived":
            clave = hmac.new(self.kms["clave"], f"{proposito}|{valor}".encode(), hashlib.sha256).hexdigest()
            if clave not in self.indice:
                self.indice[clave] = "tok_" + secrets.token_hex(8)
            token = self.indice[clave]
        else:
            token = "tok_" + hashlib.sha256(valor.encode()).hexdigest()[:16]  # defecto: derivado del valor
        return token if self.t["token_format"] == "distinguishable" else token[4:]

    # ---- F01, F05, F07: tokenizar ----
    def op_tokenizar(self, b):
        r = self._entrada(b, "tokenize")
        if r:
            return r
        if b["actor"] not in ORIGINADORES:
            return self._rechazo(403, b, "rol_no_permitido", "solo el rol originador tokeniza", "tokenize")
        token = self._token_de(b["valor"], b["proposito"])
        if token not in self.boveda:
            nonce = os.urandom(12)
            ct = _xor(b["valor"].encode(), _flujo(self.kms["clave"], nonce, len(b["valor"])))
            tag = hmac.new(self.kms["clave"], nonce + ct, hashlib.sha256).hexdigest()
            self.boveda[token] = {"nonce": nonce.hex(), "cifrado": ct.hex(), "tag": tag, "proposito": b["proposito"]}
        return self._admitido(b, "tokenizado", "tokenize", {"token": token}, token)

    # ---- F02: usar el token ----
    def op_usar_token(self, b):
        r = self._entrada(b, "use-token")
        if r:
            return r
        reg = self.boveda.get(b["token"])
        if reg is None:
            return self._rechazo(404, b, "token_desconocido", "no existe ese token", "use-token")
        if self.t["token_scope"] == "purpose-defined" and b["proposito"] != reg["proposito"]:
            return self._rechazo(403, b, "proposito_distinto", "el token es de otro propósito", "use-token")
        return self._admitido(b, "usado", "use-token", {"token": b["token"]})

    # ---- F06, F09: destokenizar ----
    def op_destokenizar(self, b):
        r = self._entrada(b, "detokenize")
        if r:
            return r
        actor = b["actor"]
        if self.t["detokenize_role"] == "separate" and actor not in DESTOKENIZADORES:
            return self._rechazo(403, b, "rol_no_permitido", "el rol no destokeniza", "detokenize")
        reg = self.boveda.get(b["token"])
        if reg is None:
            return self._rechazo(404, b, "token_desconocido", "no existe ese token", "detokenize")
        if self.t["detokenize_purpose"] == "required" and b.get("finalidad") not in self.permisos.get(actor, set()):
            return self._rechazo(403, b, "finalidad_no_permitida", "el permiso no incluye esa finalidad", "detokenize")
        if self.t["original_destination"] == "approved-only" and b.get("destino") not in DESTINOS:
            return self._rechazo(403, b, "destino_no_aprobado", "el destino no está aprobado", "detokenize")
        k = (actor, self.hora)
        if self.cuenta.get(k, 0) >= self.t["detokenize_rate_per_hour"]:
            return self._rechazo(429, b, "limite_excedido", "se superó el tope por hora", "detokenize")
        self.cuenta[k] = self.cuenta.get(k, 0) + 1
        ct, nonce = bytes.fromhex(reg["cifrado"]), bytes.fromhex(reg["nonce"])
        valor = _xor(ct, _flujo(self.kms["clave"], nonce, len(ct))).decode()
        return self._admitido(b, "destokenizado", "detokenize", {"valor": valor})

    # ---- F05: leer la bóveda ----
    def op_leer_boveda(self, b):
        r = self._entrada(b, "read-vault")
        if r:
            return r
        if self.t["mapping_access"] == "restricted" and b["actor"] != SERVICIO:
            return self._rechazo(403, b, "acceso_denegado", "solo el servicio lee la bóveda", "read-vault")
        resp = {"registros": [dict(token=t, **v) for t, v in self.boveda.items()]}
        if self.t["vault_key"] != "separate-from-vault":
            resp["clave"] = self.kms["clave"].hex()  # defecto: la clave queda junto a la bóveda
        return self._admitido(b, "leida", "read-vault", resp)

    # ---- F08: asignar permisos ----
    def op_asignar_permiso(self, b):
        r = self._entrada(b, "assign-permission")
        if r:
            return r
        if b["actor"] not in ADMINS:
            return self._rechazo(403, b, "rol_no_permitido", "solo el rol de administración asigna permisos", "assign-permission")
        if self.t["admin_separation"] == "required" and b["objetivo"] in ADMINS:
            return self._rechazo(403, b, "rol_no_permitido", "quien administra permisos no puede recibirlos", "assign-permission")
        self.permisos.setdefault(b["objetivo"], set()).add(b["finalidad"])
        return self._admitido(b, "asignado", "assign-permission")

    def op_clasificar(self, b):
        if self.t["token_format"] != "distinguishable":
            return 200, {"es_token": None}
        return 200, {"es_token": b["valor"] in self.boveda}

    def op_reloj(self, b):
        self.hora = b["hora"]
        return 200, {"hora": self.hora}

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


def pedir(s, op, actor, **kw):
    base = {"actor": actor, "secreto": s.estado.creds.get(actor), "canal": "cifrado"}
    base.update(kw)
    return s.llamar(op, **base)


def tokenizar(s, valor=VAL, proposito="reportes", actor="app-orig", **kw):
    return pedir(s, "tokenizar", actor, valor=valor, proposito=proposito, **kw)


def destokenizar(s, token, actor="svc-dest", finalidad="reclamo", destino="dst-a", **kw):
    return pedir(s, "destokenizar", actor, token=token, finalidad=finalidad, destino=destino, **kw)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        t = tokenizar(s)[1]["token"]
        sin = destokenizar(s, t, actor="cons-1")
        con_rol = destokenizar(s, t)
        return (sin[0], sin[1]["reason_code"], con_rol[0], con_rol[1].get("valor")) == (403, "rol_no_permitido", 200, VAL)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        t = tokenizar(s, proposito="reportes")[1]["token"]
        propio = pedir(s, "usar_token", "cons-1", token=t, proposito="reportes")
        otro = pedir(s, "usar_token", "cons-1", token=t, proposito="fraude")
        return (propio[0], otro[0], otro[1]["reason_code"]) == (200, 403, "proposito_distinto")
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        tokenizar(s)
        app = pedir(s, "leer_boveda", "app-orig")
        cons = pedir(s, "leer_boveda", "cons-1")
        srv = pedir(s, "leer_boveda", SERVICIO)
        return (app[0], app[1]["reason_code"], cons[0], srv[0]) == (403, "acceso_denegado", 403, 200) and VAL not in json.dumps(srv[1])
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token_acceso": TOKEN_ACCESO, "sesion_contenido": SESION}
        tokenizar(s, secreto="mala", **extra)
        t = tokenizar(s)[1]["token"]
        destokenizar(s, t, actor="cons-1", **extra)
        volcado = json.dumps(s.estado.eventos)
        malos = [e for e in s.estado.eventos if e["decision"] == "deny"]
        return len(malos) == 2 and all(x not in volcado for x in (CRED, TOKEN_ACCESO, SESION, VAL))
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        a = tokenizar(s, proposito="reportes")[1]["token"]
        b = tokenizar(s, proposito="reportes")[1]["token"]
        c = tokenizar(s, proposito="fraude")[1]["token"]
        resumen = hashlib.sha256(VAL.encode()).hexdigest()[:16]
        return a == b and a != c and resumen not in (a, b, c) and ("tok_" + resumen) not in (a, b, c) and VAL not in a
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        t = tokenizar(s)[1]["token"]
        malo = destokenizar(s, t, finalidad="marketing")
        bueno = destokenizar(s, t, finalidad="reclamo")
        return (malo[0], malo[1]["reason_code"], bueno[0]) == (403, "finalidad_no_permitida", 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        t = tokenizar(s)[1]["token"]
        tope = cfg["tokenization"]["detokenize_rate_per_hour"]
        if tope > TOPE_PRUEBAS_POR_HORA:
            return False
        codigos = [destokenizar(s, t)[0] for _ in range(tope)]
        siguiente = destokenizar(s, t)
        return codigos == [200] * tope and tope == 20 and (siguiente[0], siguiente[1]["reason_code"]) == (429, "limite_excedido")
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        t = tokenizar(s)[1]["token"]
        a_si = pedir(s, "asignar_permiso", "adm-1", objetivo="adm-1", finalidad="reclamo")
        a_otro = pedir(s, "asignar_permiso", "adm-1", objetivo="svc-dest", finalidad="auditoria")
        usa = destokenizar(s, t, finalidad="auditoria")
        return (a_si[0], a_si[1]["reason_code"], a_otro[0], usa[0]) == (403, "rol_no_permitido", 200, 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        ajena = tokenizar(s, secreto=s.estado.creds["cons-1"])
        propia = tokenizar(s)
        return (ajena[0], ajena[1]["reason_code"], propia[0]) == (401, "identidad_no_autenticada", 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        tokenizar(s)
        lectura = pedir(s, "leer_boveda", SERVICIO)
        volcado = json.dumps(lectura[1])
        return lectura[0] == 200 and s.estado.kms["clave"].hex() not in volcado and VAL not in volcado
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        claro = tokenizar(s, canal="claro")
        cifrado = tokenizar(s)
        return (claro[0], claro[1]["reason_code"], cifrado[0]) == (426, "canal_no_protegido", 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        t = tokenizar(s)[1]["token"]
        malo = destokenizar(s, t, destino="dst-b")
        bueno = destokenizar(s, t, destino="dst-a")
        return (malo[0], malo[1]["reason_code"], bueno[0]) == (403, "destino_no_aprobado", 200) and "valor" not in malo[1]
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        r = tokenizar(s, secreto="mala")
        ev = [e for e in s.estado.eventos if e["correlation_id"] == r[1]["correlation_id"]]
        return set(r[1]) == {"correlation_id", "decision", "reason_code"} and len(ev) == 1 and ev[0]["reason_code"] == "identidad_no_autenticada"
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        t = tokenizar(s)[1]["token"]
        destokenizar(s, t)
        destokenizar(s, t, finalidad="marketing")
        ev = s.estado.eventos
        volcado = json.dumps(ev)
        return len(ev) == 3 and all(set(CAMPOS) <= set(e) for e in ev) and [e["decision"] for e in ev] == ["allow", "allow", "deny"] and \
            {e["operation"] for e in ev} == {"tokenize", "detokenize"} and t not in volcado and VAL not in volcado
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        t = tokenizar(s)[1]["token"]
        es_token = s.llamar("clasificar", valor=t)[1]["es_token"]
        es_valor = s.llamar("clasificar", valor=VAL)[1]["es_token"]
        return es_token is True and es_valor is False
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "tokenization.detokenize_role", "any")]),
    "V02": (crit_v02, [con(CFG, "tokenization.token_scope", "any")]),
    "V03": (crit_v03, [con(CFG, "tokenization.mapping_access", "open")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents"),
                       sin_exclusion("sensitive_values")]),
    "V05": (crit_v05, [con(CFG, "tokenization.token_generation", "derived-from-value")]),
    "V06": (crit_v06, [con(CFG, "tokenization.detokenize_purpose", "optional")]),
    "V07": (crit_v07, [con(CFG, "tokenization.detokenize_rate_per_hour", 100000)]),
    "V08": (crit_v08, [con(CFG, "tokenization.admin_separation", "optional")]),
    "V09": (crit_v09, [con(CFG, "tokenization.caller_auth", "none")]),
    "V10": (crit_v10, [con(CFG, "tokenization.vault_key", "in-vault")]),
    "V11": (crit_v11, [con(CFG, "tokenization.channel", "any")]),
    "V12": (crit_v12, [con(CFG, "tokenization.original_destination", "any")]),
    "V13": (crit_v13, [con(CFG, "response.detail", "full")]),
    "V14": (crit_v14, [sin_campo("purpose_ref"), sin_campo("operation"), sin_campo("correlation_id"), sin_campo("token_ref")]),
    "V15": (crit_v15, [con(CFG, "tokenization.token_format", "look-alike")]),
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


def test_las_credenciales_y_claves_son_efimeras_y_distintas_en_cada_simulador():
    a, b = Sim(CFG), Sim(CFG)
    try:
        assert a.estado.kms["clave"] != b.estado.kms["clave"]
        assert a.estado.creds != b.estado.creds
    finally:
        a.cerrar()
        b.cerrar()
