"""ESCRITO A MANO (no lo genera build_pruebas.py). Cuentas, dominios, certificados y claves sintéticos y efímeros.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V17 contra una «CA ACME» simulada que escucha en 127.0.0.1 y lee sus valores de
config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No se contacta a ninguna CA real, ni a un DNS real: el DNS,
los destinos de validación, los certificados y las cadenas son diccionarios y cadenas en memoria. Las claves de cuenta y las claves
«privadas» se generan al ejecutar con `secrets`, viven solo en memoria y no se guardan nunca. La firma de las peticiones es un HMAC de modelo
(no un JWS de RFC 8555) y el certificado es un texto con la forma de un PEM, no un X.509. El simulador es un modelo del patrón, no de una CA:
  - nonce: lo emite la CA, se acepta una sola vez, y la petición lleva la firma de la cuenta (request_auth);
  - orden: aplica el límite de peticiones, la política de dominios, el rechazo de una clave de cuenta como clave del certificado y el rechazo
    de una clave privada recibida; el token lo elige la CA con token_min_bits;
  - finalizar: valida el desafío por DNS (con la regla de DNSSEC y los destinos públicos) y emite;
  - desplegar: el endpoint comprueba la cadena y la correspondencia entre clave y certificado;
  - renovar: el monitor renueva al llegar al margen y alerta si falla mientras el certificado sigue vigente;
  - política: un cambio de dominios lo aprueba otra persona y deja un evento;
  - cada decisión deja un evento con los campos de config.yaml, sin lo que se excluye; el rechazo vuelve al origen según acme.error_detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una CA real lo tenga.
Siguen manuales: la CA y el DNS reales, DNSSEC y el resolutor (V01, V08), el entorno real y las copias de la clave (V03), el JWS y el cliente
ACME real (V05, V06), el generador aleatorio real (V07), la red y las reglas de salida de la CA (V09), sus límites reales (V10), el software que
carga la cadena y el certificado (V11, V12), la renovación y las alertas reales (V02, V13), quién aprueba un dominio y CAA (V14), el flujo real
de cambios (V15), el registro real (V04, V16) y los mensajes de la CA real (V17).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_acme_simulado.py -v
"""
import base64
import copy
import hashlib
import hmac
import json
import re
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
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
SESION = "sesion-sintetica-0003"
MARCADOR = "SYN-INTERNAL-0001"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "order_ref", "identifier_ref", "cert_ref"]
TOPE_PETICIONES = 100
DOMINIO = "svc.lab.example"
INTERNOS = {"interno.lab.example"}
ZONAS_FIRMADAS = {"lab.example"}
PEM_OK = "-----BEGIN CERTIFICATE-----\nSINTETICO-CERT\n-----END CERTIFICATE-----\n-----BEGIN CERTIFICATE-----\nSINTETICO-INTERMEDIO\n-----END CERTIFICATE-----\n"
PEM_CON_CLAVE = PEM_OK + "-----BEGIN PRIVATE KEY-----\nSINTETICO-CLAVE\n-----END PRIVATE KEY-----\n"


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def huella(clave):
    return hashlib.sha256(clave.encode()).hexdigest()


def firmar(clave, nonce, cuerpo):
    return hmac.new(clave.encode(), (nonce + json.dumps(cuerpo, sort_keys=True)).encode(), hashlib.sha256).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.a = cfg["acme"]
        self.eventos = []
        self.n = 0
        self.nonces = set()
        self.cuentas = {}
        self.ordenes = {}
        self.dns = {}
        self.certs = {}
        self.dominios = {"lab.example"}
        self.peticiones = {}
        self.almacen = []

    # --- eventos y respuestas
    def _evento(self, sujeto, decision, motivo, b, extra=None, **ref):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo, "policy_version": "p1",
                  "order_ref": ref.get("order_ref"), "identifier_ref": ref.get("identifier_ref"), "cert_ref": ref.get("cert_ref")}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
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

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token_cliente"), "sesion_contenido": b.get("sesion_contenido")}

    def _rechazo(self, http, b, motivo, detalle=None, **ref):
        cid = self._evento(b.get("cuenta") or b.get("actor"), "deny", motivo, b, self._extra(b), **ref)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.a["error_detail"] != "reason_code_only" and detalle:
            r["detalle"] = detalle
        return http, r

    def _admitido(self, b, motivo, resp=None, **ref):
        cid = self._evento(b.get("cuenta") or b.get("actor"), "allow", motivo, b, self._extra(b), **ref)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    # --- nonce y firma (F01)
    def op_nonce(self, b):
        n = "n-" + secrets.token_hex(8)
        self.nonces.add(n)
        return 200, {"nonce": n}

    def _autenticar(self, b):
        """None si la petición es aceptable; si no, la respuesta de rechazo."""
        if self.a["request_auth"] != "signed-with-nonce":
            return None
        cuenta = self.cuentas.get(b.get("cuenta"))
        if b.get("nonce") not in self.nonces:
            return self._rechazo(400, b, "badNonce", "nonce no emitido o ya usado")
        self.nonces.discard(b["nonce"])
        cuerpo = {k: v for k, v in b.items() if k not in ("firma", "nonce")}
        if cuenta is None or not hmac.compare_digest(b.get("firma", ""), firmar(cuenta["clave"], b["nonce"], cuerpo)):
            return self._rechazo(401, b, "firma_invalida", "la firma no corresponde a la cuenta")
        return None

    # --- orden (F01)
    def op_orden(self, b):
        mal = self._autenticar(b)
        if mal:
            return mal
        cuenta = self.cuentas.get(b["cuenta"])
        if self.a["private_key"] == "local-protected" and b.get("clave_privada"):
            return self._rechazo(400, b, "clave_privada_recibida", "la CA no recibe claves privadas")
        if b.get("clave_privada"):
            self.almacen.append(b["clave_privada"])
        clave_rate = (b["cuenta"], b.get("dia", 0))
        self.peticiones[clave_rate] = self.peticiones.get(clave_rate, 0) + 1
        if self.peticiones[clave_rate] > self.a["rate_limit_per_account_per_day"]:
            return self._rechazo(429, b, "rateLimited", "límite de peticiones superado", identifier_ref=b.get("identifier"))
        ident = b["identifier"]
        if self.a["issuance_policy"] == "approved-domains" and not any(ident == d or ident.endswith("." + d) for d in self.dominios):
            return self._rechazo(403, b, "identificador_no_aprobado", "el dominio no está en la política", identifier_ref=ident)
        if self.a["account_key"] == "separate-from-certificate-key" and cuenta and b["csr_pub"] == cuenta["pub"]:
            return self._rechazo(400, b, "clave_de_cuenta_reutilizada", "el CSR trae la clave de la cuenta", identifier_ref=ident)
        bits = self.a["token_min_bits"]
        token = b["token_propuesto"] if self.a["token_source"] == "client" and b.get("token_propuesto") else secrets.token_urlsafe(max(bits // 8, 1))
        ref = f"O-{len(self.ordenes) + 1:03d}"
        self.ordenes[ref] = {"cuenta": b["cuenta"], "identifier": ident, "csr_pub": b["csr_pub"], "token": token, "tipo": b.get("tipo_desafio", "dns-01")}
        return self._admitido(b, "orden_creada", {"order_ref": ref, "token": token}, order_ref=ref, identifier_ref=ident)

    # --- DNS del cliente (el dominio, no la CA)
    def op_publicar(self, b):
        self.dns[b["order_ref"]] = {"valor": b["valor"], "firmado": b.get("firmado", False)}
        return 200, {"publicado": True}

    # --- desafío y emisión (F05, F01, F02)
    def op_finalizar(self, b):
        mal = self._autenticar(b)
        if mal:
            return mal
        o = self.ordenes[b["order_ref"]]
        ref = {"order_ref": b["order_ref"], "identifier_ref": o["identifier"]}
        destinos = [b.get("destino_validacion", o["identifier"])] + ([b["redireccion"]] if b.get("redireccion") else [])
        if self.a["validation_targets"] == "public-only" and any(d in INTERNOS for d in destinos):
            return self._rechazo(403, b, "destino_no_publico", b.get("respuesta_validador"), **ref)
        if self.a["challenge"] != "none":
            cuenta = self.cuentas[o["cuenta"]]
            esperado = base64.urlsafe_b64encode(hashlib.sha256((o["token"] + "." + huella(cuenta["pub"])).encode()).digest()).decode().rstrip("=")
            reg = self.dns.get(b["order_ref"])
            if reg is None or reg["valor"] != esperado:
                return self._rechazo(403, b, "desafio_no_cumplido", b.get("respuesta_validador"), **ref)
            zona = ".".join(o["identifier"].split(".")[-2:])
            if self.a["dns_validation"] == "dnssec-resolver" and zona in ZONAS_FIRMADAS and not reg["firmado"]:
                return self._rechazo(403, b, "dnssec_invalido", b.get("respuesta_validador"), **ref)
        cert = f"C-{len(self.certs) + 1:03d}"
        dia = b.get("dia", 0)
        self.certs[cert] = {"san": o["identifier"], "pub": o["csr_pub"], "emitido": dia, "not_after": dia + self.a["certificate_lifetime_days"]}
        return self._admitido(b, "emitido", {"cert_ref": cert, "not_after": self.certs[cert]["not_after"], "cadena": PEM_OK}, cert_ref=cert, **ref)

    # --- despliegue en el endpoint (F02)
    def op_desplegar(self, b):
        c = self.certs[b["cert_ref"]]
        if self.a["chain_check"] == "certificates-only" and any(x != "CERTIFICATE" for x in re.findall(r"-----BEGIN ([A-Z ]+)-----", b["cadena"])):
            return self._rechazo(422, b, "cadena_invalida", None, cert_ref=b["cert_ref"])
        if self.a["key_cert_match"] == "verify-before-deploy" and b["clave_local_pub"] != c["pub"]:
            return self._rechazo(422, b, "clave_no_corresponde", None, cert_ref=b["cert_ref"])
        return self._admitido(b, "desplegado", cert_ref=b["cert_ref"])

    # --- monitor de vencimiento (F07)
    def op_renovar(self, b):
        c = self.certs[b["cert_ref"]]
        dia = b["dia"]
        resto = (c["not_after"] - dia) / self.a["certificate_lifetime_days"]
        umbral = self.a["renew_at_remaining_fraction"] if self.a["renew_before"] == "validity-and-risk-based" else 0.0
        if resto > umbral:
            return self._admitido(b, "no_aun", cert_ref=b["cert_ref"])
        if b.get("falla"):
            alerta = self.a["renewal_failure_alert"] == "alert-before-expiry" and dia < c["not_after"]
            if alerta:
                cid = self._evento(b["actor"], "alert", "renovacion_fallida", b, cert_ref=b["cert_ref"])
                return 503, {"correlation_id": cid, "decision": "alert", "reason_code": "renovacion_fallida", "alerta": True}
            return 503, {"decision": "deny", "reason_code": "renovacion_fallida", "alerta": False}
        c["emitido"], c["not_after"] = dia, dia + self.a["certificate_lifetime_days"]
        return self._admitido(b, "renovado", {"not_after": c["not_after"]}, cert_ref=b["cert_ref"])

    # --- cambio de política (F08)
    def op_politica(self, b):
        if self.a["policy_change"] == "approved-and-logged" and (not b.get("aprobador") or b["aprobador"] == b["actor"]):
            return self._rechazo(403, b, "cambio_sin_aprobacion", "el cambio no lo aprobó otra persona")
        self.dominios.add(b["dominio"])
        return self._admitido(b, "politica_cambiada")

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
        # claves efímeras de esta ejecución: en memoria, nunca versionadas
        self.clave = secrets.token_hex(16)
        self.ajena = secrets.token_hex(16)
        self.estado.cuentas["acct-1"] = {"clave": self.clave, "pub": "pub-" + huella(self.clave)[:16]}
        self.pub_cuenta = self.estado.cuentas["acct-1"]["pub"]
        self.pub_cert = "pub-" + huella(secrets.token_hex(16))[:16]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def llamar(self, op, **cuerpo):
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_address[1]}/{op}", json.dumps(cuerpo).encode(),
                                     {"Content-Type": "application/json"})
        try:
            with SIN_PROXY.open(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def firmada(self, op, clave=None, nonce=None, **cuerpo):
        n = nonce or self.llamar("nonce")[1]["nonce"]
        return self.llamar(op, nonce=n, firma=firmar(clave or self.clave, n, cuerpo), **cuerpo)

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def orden(s, identifier=DOMINIO, csr_pub=None, **kw):
    base = {"cuenta": "acct-1", "identifier": identifier, "csr_pub": csr_pub or s.pub_cert, "dia": 0}
    base.update(kw)
    return s.firmada("orden", **base)


def valor_desafio(s, token):
    return base64.urlsafe_b64encode(hashlib.sha256((token + "." + huella(s.pub_cuenta)).encode()).digest()).decode().rstrip("=")


def publicar(s, ref, token, firmado=True):
    return s.llamar("publicar", order_ref=ref, valor=valor_desafio(s, token), firmado=firmado)


def finalizar(s, ref, **kw):
    base = {"cuenta": "acct-1", "order_ref": ref, "dia": 0}
    base.update(kw)
    return s.firmada("finalizar", **base)


def emitir(s, dia=0, identifier=DOMINIO):
    o = orden(s, identifier=identifier)[1]
    publicar(s, o["order_ref"], o["token"])
    return finalizar(s, o["order_ref"], dia=dia)[1]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        o = orden(s)[1]
        sin = finalizar(s, o["order_ref"])
        publicar(s, o["order_ref"], o["token"])
        con_desafio = finalizar(s, o["order_ref"])[0]
        return (sin[0], sin[1]["reason_code"], con_desafio) == (403, "desafio_no_cumplido", 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        c = emitir(s)["cert_ref"]
        r = s.llamar("renovar", actor="monitor-1", cert_ref=c, dia=61, falla=True)
        return (r[0], r[1]["reason_code"], r[1].get("alerta")) == (503, "renovacion_fallida", True) and 61 < s.estado.certs[c]["not_after"]
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        privada = "clave-privada-sintetica-" + secrets.token_hex(8)
        r = orden(s, clave_privada=privada)
        volcado = json.dumps({"eventos": s.estado.eventos, "almacen": s.estado.almacen, "ordenes": s.estado.ordenes})
        return (r[0], r[1]["reason_code"]) == (400, "clave_privada_recibida") and privada not in volcado
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        extra = {"credencial": CRED, "token_cliente": TOKEN, "sesion_contenido": SESION}
        orden(s, **extra)
        orden(s, identifier="ajeno.example", **extra)
        volcado = json.dumps(s.estado.eventos)
        return CRED not in volcado and TOKEN not in volcado and SESION not in volcado and [e["decision"] for e in s.estado.eventos] == ["allow", "deny"]
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        mala = orden(s, csr_pub=s.pub_cuenta)
        buena = orden(s)[0]
        return (mala[0], mala[1]["reason_code"], buena) == (400, "clave_de_cuenta_reutilizada", 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        n = s.llamar("nonce")[1]["nonce"]
        cuerpo = {"cuenta": "acct-1", "identifier": DOMINIO, "csr_pub": s.pub_cert, "dia": 0}
        primera = s.llamar("orden", nonce=n, firma=firmar(s.clave, n, cuerpo), **cuerpo)[0]
        repetida = s.llamar("orden", nonce=n, firma=firmar(s.clave, n, cuerpo), **cuerpo)
        ajena = orden(s, clave=s.ajena)
        return (primera, repetida[0], repetida[1]["reason_code"], ajena[0], ajena[1]["reason_code"]) == (200, 400, "badNonce", 401, "firma_invalida")
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        a = orden(s, token_propuesto="AAAA")[1]["token"]
        b = orden(s)[1]["token"]
        relleno = "=" * (-len(a) % 4)
        bits = len(base64.urlsafe_b64decode(a + relleno)) * 8
        return bits >= 128 and a != b and a != "AAAA"
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        o1 = orden(s)[1]
        publicar(s, o1["order_ref"], o1["token"], firmado=True)
        firmada = finalizar(s, o1["order_ref"])[0]
        o2 = orden(s)[1]
        publicar(s, o2["order_ref"], o2["token"], firmado=False)
        falsa = finalizar(s, o2["order_ref"])
        return (firmada, falsa[0], falsa[1]["reason_code"]) == (200, 403, "dnssec_invalido")
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        resultados = []
        for extra in ({}, {"destino_validacion": "interno.lab.example"}, {"redireccion": "interno.lab.example"}):
            o = orden(s)[1]
            publicar(s, o["order_ref"], o["token"])
            r = finalizar(s, o["order_ref"], **extra)
            resultados.append((r[0], r[1]["reason_code"]))
        return resultados == [(200, "emitido"), (403, "destino_no_publico"), (403, "destino_no_publico")]
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        for i in range(TOPE_PETICIONES + 1):
            r = orden(s)
            if r[0] == 429:
                return r[1]["reason_code"] == "rateLimited" and i < TOPE_PETICIONES + 1
        return False
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        c = emitir(s)["cert_ref"]
        mala = s.llamar("desplegar", actor="ep-1", cert_ref=c, clave_local_pub=s.pub_cert, cadena=PEM_CON_CLAVE)
        buena = s.llamar("desplegar", actor="ep-1", cert_ref=c, clave_local_pub=s.pub_cert, cadena=PEM_OK)[0]
        return (mala[0], mala[1]["reason_code"], buena) == (422, "cadena_invalida", 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        c = emitir(s)["cert_ref"]
        igual = s.llamar("desplegar", actor="ep-1", cert_ref=c, clave_local_pub=s.pub_cert, cadena=PEM_OK)[0]
        otra = s.llamar("desplegar", actor="ep-1", cert_ref=c, clave_local_pub="pub-otra", cadena=PEM_OK)
        return (igual, otra[0], otra[1]["reason_code"]) == (200, 422, "clave_no_corresponde")
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        c = emitir(s)["cert_ref"]
        d50 = s.llamar("renovar", actor="monitor-1", cert_ref=c, dia=50)
        d61 = s.llamar("renovar", actor="monitor-1", cert_ref=c, dia=61)
        return (d50[0], d50[1]["reason_code"], d61[0], d61[1]["reason_code"]) == (200, "no_aun", 200, "renovado")
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        aprobado = orden(s)[0]
        ajeno = orden(s, identifier="ajeno.example")
        return (aprobado, ajeno[0], ajeno[1]["reason_code"]) == (200, 403, "identificador_no_aprobado")
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        sin = s.llamar("politica", actor="adm-1", dominio="partner.example")
        propia = s.llamar("politica", actor="adm-1", aprobador="adm-1", dominio="partner.example")
        sigue = orden(s, identifier="partner.example")[0]
        con_aprobacion = s.llamar("politica", actor="adm-1", aprobador="adm-2", dominio="partner.example")[0]
        cambio = [e for e in s.estado.eventos if e["reason_code"] == "politica_cambiada"]
        despues = orden(s, identifier="partner.example")[0]
        return (sin[0], sin[1]["reason_code"], propia[0], propia[1]["reason_code"], sigue, con_aprobacion, despues) == \
            (403, "cambio_sin_aprobacion", 403, "cambio_sin_aprobacion", 403, 200, 200) and len(cambio) == 1 and cambio[0]["subject_ref"] == "adm-1"
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        emitir(s)
        orden(s, identifier="ajeno.example")
        emision = [e for e in s.estado.eventos if e["reason_code"] == "emitido"]
        rechazo = [e for e in s.estado.eventos if e["decision"] == "deny"]
        return len(emision) == 1 and set(CAMPOS) <= set(emision[0]) and len(rechazo) == 1 and \
            set(CAMPOS[:6] + ["identifier_ref"]) <= set(rechazo[0])
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        o = orden(s)[1]
        r = finalizar(s, o["order_ref"], respuesta_validador=MARCADOR)
        return r[0] == 403 and set(r[1]) == {"correlation_id", "decision", "reason_code"} and MARCADOR not in json.dumps(r[1])
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "acme.challenge", "none")]),
    "V02": (crit_v02, [con(CFG, "acme.renew_before", "at-expiry"), con(CFG, "acme.renewal_failure_alert", "none")]),
    "V03": (crit_v03, [con(CFG, "acme.private_key", "exported")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "acme.account_key", "may-reuse")]),
    "V06": (crit_v06, [con(CFG, "acme.request_auth", "unsigned")]),
    "V07": (crit_v07, [con(CFG, "acme.token_min_bits", 32), con(CFG, "acme.token_source", "client")]),
    "V08": (crit_v08, [con(CFG, "acme.dns_validation", "plain-resolver")]),
    "V09": (crit_v09, [con(CFG, "acme.validation_targets", "any")]),
    "V10": (crit_v10, [con(CFG, "acme.rate_limit_per_account_per_day", 100000)]),
    "V11": (crit_v11, [con(CFG, "acme.chain_check", "none")]),
    "V12": (crit_v12, [con(CFG, "acme.key_cert_match", "none")]),
    "V13": (crit_v13, [con(CFG, "acme.renew_at_remaining_fraction", 0.02), con(CFG, "acme.renew_at_remaining_fraction", 0.9)]),
    "V14": (crit_v14, [con(CFG, "acme.issuance_policy", "any")]),
    "V15": (crit_v15, [con(CFG, "acme.policy_change", "free")]),
    "V16": (crit_v16, [sin_campo("order_ref"), sin_campo("identifier_ref"), sin_campo("cert_ref"), sin_campo("correlation_id")]),
    "V17": (crit_v17, [con(CFG, "acme.error_detail", "full")]),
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
