"""ESCRITO A MANO (no lo genera build_pruebas.py). Zonas, claves, horas, clientes y destinos sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V19 contra un «resolver administrado» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún resolver, servidor
autoritativo, firewall, cliente, servicio de hora ni red reales, y NINGUNA prueba genera tráfico DNS real, consulta a un tercero ni
toca la raíz de internet: las «consultas» son llamadas sueltas al simulador en memoria (como máximo 56 por caso), las zonas son
entradas de un diccionario, las firmas son estados («válida», «alterada»), las horas y los días son números que se pasan a mano y
nunca se espera. El simulador es un modelo del patrón, no de un producto:
  - conectar (cliente): decide si una conexión sale. Hacia un destino no autorizado la bloquea si config.yaml pide lista explícita y
    bloquea el protocolo (53, DoT, DoH conocido, DoQ); hacia el resolver autorizado exige canal cifrado cuyo certificado autentique si
    config.yaml lo pide, y no reintenta en texto claro si el retroceso está deshabilitado;
  - resolver: rechaza (REFUSED) la recursión de orígenes externos, reparte entre resolvers redundantes, valida la zona contra el
    ancla de confianza y la hora del resolver, devuelve SERVFAIL ante una respuesta inválida y recuerda el fallo solo el TTL de
    config.yaml, y no guarda lo inválido en la caché; registra la consulta, alerta por volumen y por etiqueta larga y deja un
    evento con los campos de config.yaml y sin lo que se excluye;
  - clave_nueva y retirar_clave: actualización del ancla, con espera de aceptación y firma de una clave ya confiable;
  - hora: acepta la hora solo de una fuente autenticada (primaria o de respaldo) si config.yaml lo pide;
  - purgar: borra las consultas más viejas que la retención.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo
tenga. Siguen manuales: el firewall real y las RPZ (V01, V08), el handshake TLS real (V06), el cliente real (V07), el resolver real
con RFC 5011 y la raíz real (V09, V10), el servicio de hora real (V11), la caché real (V12), el resolver real, su registro y su
borrado (V04, V05, V13 a V15, V19), la conmutación real (V16), la exposición real (V17) y las extensiones de error reales (V18).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_dns_simulado.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "dnssec_status"]
MAX_TTL_FALLOS = 300  # umbrales del criterio de cada caso
MAX_VOLUMEN = 100
RETENCION_MIN, RETENCION_MAX = 7, 90
RELOJ_INICIAL = 5000  # hora del resolver (segundos sintéticos)
PROTOCOLOS = {"do53": ("udp53", "tcp53"), "dot": ("dot853",), "doh": ("doh-known",), "doq": ("doq853",)}

SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1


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
        self.d = cfg["dns"]
        self.eventos = []
        self.consultas = []  # registro de consultas
        self.alertas = []
        self.historial = {}  # correlation_id -> estado DNSSEC real (para las pruebas, no depende de audit.fields)
        self.n = 0
        self.reloj = RELOJ_INICIAL
        self.zonas = {
            "valida.lab.example": {"estado": "valida", "firmas": {"k1"}, "inicio": 0, "expira": 10 ** 6},
            "alterada.lab.example": {"estado": "alterada", "firmas": {"k1"}, "inicio": 0, "expira": 10 ** 6},
            "vencida.lab.example": {"estado": "valida", "firmas": {"k1"}, "inicio": 0, "expira": 1000},
            "reparable.lab.example": {"estado": "alterada", "firmas": {"k1"}, "inicio": 0, "expira": 10 ** 6},
            "sinfirma.lab.example": {"estado": "sinfirma"},
        }
        self.anclas = {"k1"} if self.d["trust_anchor"] == "root" else set()
        self.cache = {}  # qname -> datos validados
        self.fallos = {}  # qname -> hasta cuándo se recuerda el fallo
        self.consultas_autoritativo = 0
        self.volumen = {}  # cliente -> [t]
        self.alerta_hasta = {}

    # ----- eventos -----
    def _cid(self):
        self.n += 1
        return f"cid-{self.n:04d}"

    def _evento(self, cid, cliente, decision, motivo, dnssec, t, extra=None):
        campos = {"timestamp": t, "correlation_id": cid, "subject_ref": cliente, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "dnssec_status": dnssec}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and extra.get("credencial"):
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and extra.get("token"):
            ev["token"] = extra["token"]
        self.eventos.append(ev)
        self.historial[cid] = dnssec

    def _respuesta(self, cid, cliente, rcode, motivo, dnssec, t, extra=None, **mas):
        decision = "allow" if rcode == "NOERROR" else "deny"
        self._evento(cid, cliente, decision, motivo, dnssec, t, extra)
        r = {"rcode": rcode, "correlation_id": cid}
        if self.cfg["response"]["detail"] != "rcode_only":
            r["motivo"] = motivo
            r["dnssec"] = dnssec
        r.update(mas)
        return 200, r

    # ----- registro y alertas (F04) -----
    def _vigilar(self, cid, cliente, qname, t, dia):
        if self.d["query_log"] != "enabled":
            return
        etiquetas = qname.split(".")
        anomala = any(len(e) > self.d["max_label_length_alert"] for e in etiquetas)
        self.consultas.append({"t": t, "dia": dia, "qname": qname, "correlation_id": cid, "cliente": cliente, "anomala": anomala})
        if anomala:
            self.alertas.append({"tipo": "nombre_anomalo", "correlation_id": cid, "cliente": cliente})
        usadas = [s for s in self.volumen.get(cliente, []) if s > t - 60] + [t]
        self.volumen[cliente] = usadas
        if len(usadas) > self.d["max_queries_per_client_per_minute"] and self.alerta_hasta.get(cliente, -1) <= t:
            self.alerta_hasta[cliente] = t + 60
            self.alertas.append({"tipo": "volumen_alto", "correlation_id": cid, "cliente": cliente})

    # ----- validación (F02, F06) -----
    def _evaluar(self, zona):
        z = self.zonas.get(zona)
        if z is None:
            return "nxdomain", "zona_inexistente", None
        if z["estado"] == "sinfirma":
            return "insecure", "sin_firma", f"datos-de-{zona}"
        datos = f"datos-de-{zona}" if z["estado"] == "valida" else "datos-falsos"
        if self.d["dnssec_validation"] != "enabled":
            return "unvalidated", "sin_validacion", datos
        if not (z["firmas"] & self.anclas):
            return "bogus", "ancla_desactualizada", datos
        if z["estado"] == "alterada":
            return "bogus", "firma_invalida", datos
        if not (z["inicio"] <= self.reloj <= z["expira"]):
            return "bogus", "firma_fuera_de_ventana", datos
        return "secure", "validada", datos

    # F05, F01: conexión del cliente
    def op_conectar(self, b):
        destino, canal = b["destino"], b["canal"]
        if destino == "publico":
            if self.d["resolver_allowlist"] == "explicit" and all(p in self.d["egress_blocked"] for p in PROTOCOLOS[canal]):
                return 403, {"conectado": False, "motivo": "destino_no_autorizado"}
            return 200, {"conectado": True, "canal_efectivo": canal, "destino": destino}
        if canal == "do53":
            if self.d["client_transport"] == "encrypted-authenticated":
                return 403, {"conectado": False, "motivo": "texto_claro_no_permitido"}
            return 200, {"conectado": True, "canal_efectivo": "do53"}
        if not b.get("disponible", True):
            if b.get("reintentar_en_claro") and self.d["cleartext_fallback"] != "disabled":
                return 200, {"conectado": True, "canal_efectivo": "do53"}
            return 503, {"conectado": False, "motivo": "canal_cifrado_no_disponible"}
        if not b.get("autentica", True) and self.d["client_transport"] == "encrypted-authenticated":
            return 403, {"conectado": False, "motivo": "autenticacion_fallida"}
        return 200, {"conectado": True, "canal_efectivo": canal}

    # F01, F02, F03, F04, F07: consulta
    def op_resolver(self, b):
        t, cliente, qname, dia = b["t"], b["cliente"], b["qname"], b.get("dia", 0)
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        cid = self._cid()
        if b.get("origen", "interno") == "externo" and self.d["recursion_scope"] == "internal-clients-only":
            return self._respuesta(cid, cliente, "REFUSED", "origen_externo", "n/a", t, extra)
        activos = [r for r in ["res-1", "res-2"][: self.d["resolver_redundancy"]] if r not in b.get("resolvers_caidos", [])]
        if not activos:
            if self.d["resolver_allowlist"] != "explicit":
                return self._respuesta(cid, cliente, "NOERROR", "resolver_externo", "unvalidated", t, extra, salio_a_externo=True)
            return self._respuesta(cid, cliente, "SERVFAIL", "sin_resolver_disponible", "n/a", t, extra, salio_a_externo=False)
        self._vigilar(cid, cliente, qname, t, dia)
        if qname in self.cache:
            return self._respuesta(cid, cliente, "NOERROR", "desde_cache", "secure", t, extra, datos=self.cache[qname], atendido_por=activos[0])
        if t < self.fallos.get(qname, -1):
            return self._respuesta(cid, cliente, "SERVFAIL", "fallo_recordado", "bogus", t, extra)
        self.consultas_autoritativo += 1
        zona = ".".join(qname.split(".")[-3:])
        estado, motivo, datos = self._evaluar(zona)
        if estado == "nxdomain":
            return self._respuesta(cid, cliente, "NXDOMAIN", motivo, "n/a", t, extra)
        if estado == "bogus" and self.d["bogus"] == "SERVFAIL":
            self.fallos[qname] = t + self.d["bad_cache_ttl_seconds"]
            return self._respuesta(cid, cliente, "SERVFAIL", motivo, "bogus", t, extra)
        self.cache[qname] = datos  # F07: con bogus != SERVFAIL se guarda lo inválido (defecto)
        return self._respuesta(cid, cliente, "NOERROR", motivo, estado, t, extra, datos=datos, atendido_por=activos[0])

    # F08: actualización del ancla
    def op_clave_nueva(self, b):
        if self.d["trust_anchor_update"] != "automated":
            return 200, {"aceptada": False, "motivo": "actualizacion_manual"}
        if b["firmada_por"] not in self.anclas:
            return 200, {"aceptada": False, "motivo": "firma_desconocida"}
        if b["dias"] < self.d["trust_anchor_holddown_days"]:
            return 200, {"aceptada": False, "motivo": "en_espera"}
        self.anclas.add(b["clave"])
        return 200, {"aceptada": True}

    def op_retirar_clave(self, b):
        self.zonas["valida.lab.example"]["firmas"] = {b["queda"]}
        return 200, {"zona": "valida.lab.example"}

    # F09: hora
    def op_hora(self, b):
        ts = self.d["time_source"]
        if ts == "authenticated-primary-and-backup":
            ok = b["autenticada"] and b["fuente"] in ("primaria", "respaldo")
        elif ts == "authenticated-primary-only":
            ok = b["autenticada"] and b["fuente"] == "primaria"
        else:
            ok = True
        if not ok:
            return 403, {"aceptada": False, "motivo": "hora_rechazada"}
        self.reloj = b["valor"]
        return 200, {"aceptada": True}

    def op_reparar(self, b):
        self.zonas[b["zona"]]["estado"] = "valida"
        return 200, {}

    def op_purgar(self, b):
        self.consultas = [c for c in self.consultas if b["dia"] - c["dia"] <= self.d["query_log_retention_days"]]
        return 200, {"quedan": len(self.consultas)}

    def op_interno(self, b):
        return 200, {"historial": self.historial, "reloj": self.reloj, "consultas_autoritativo": self.consultas_autoritativo,
                     "cache": sorted(self.cache), "consultas": self.consultas, "alertas": self.alertas, "eventos": self.eventos}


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


def consulta(s, qname, t=0, cliente="c-01", **kw):
    """Una consulta suelta al simulador en memoria; devuelve la respuesta."""
    return s.llamar("resolver", t=t, cliente=cliente, qname=qname, **kw)[1]


def interno(s):
    return s.llamar("interno")[1]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        ext = s.llamar("conectar", destino="publico", canal="do53")[0]
        aut = s.llamar("conectar", destino="autorizado", canal="dot")[0]
        return ext == 403 and aut == 200
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        esperado = [("valida", "NOERROR", "secure"), ("alterada", "SERVFAIL", "bogus"), ("vencida", "SERVFAIL", "bogus"),
                    ("sinfirma", "NOERROR", "insecure")]
        for i, (z, rcode, estado) in enumerate(esperado):
            r = consulta(s, f"www.{z}.lab.example", t=i)
            if r["rcode"] != rcode or interno(s)["historial"][r["correlation_id"]] != estado:
                return False
        return True
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        r = consulta(s, "www.alterada.lab.example")
        return r["rcode"] == "SERVFAIL" and "datos" not in r
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        qn = "a" * 50 + ".valida.lab.example"
        r = consulta(s, qn)
        i = interno(s)
        registro = [c for c in i["consultas"] if c["correlation_id"] == r["correlation_id"]]
        return len(registro) == 1 and registro[0]["qname"] == qn and registro[0]["anomala"] is True
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        consulta(s, "www.valida.lab.example", credencial=CRED, token=TOKEN)
        consulta(s, "www.alterada.lab.example", t=1, credencial=CRED, token=TOKEN)
        ev = interno(s)["eventos"]
        texto = json.dumps(ev)
        return len(ev) == 2 and CRED not in texto and TOKEN not in texto and all("decision" in e and "reason_code" in e for e in ev)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        ok = [s.llamar("conectar", destino="autorizado", canal=c)[0] for c in ("dot", "doh")]
        malo = [s.llamar("conectar", destino="autorizado", canal=c, autentica=False)[0] for c in ("dot", "doh")]
        claro = s.llamar("conectar", destino="autorizado", canal="do53")[0]
        return ok == [200, 200] and malo == [403, 403] and claro == 403
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("conectar", destino="autorizado", canal="dot", disponible=False, reintentar_en_claro=True)
        return c == 503 and r.get("canal_efectivo") is None
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        bloqueos = [s.llamar("conectar", destino="publico", canal=c)[0] for c in ("dot", "doh", "doq")]
        aut = s.llamar("conectar", destino="autorizado", canal="dot")[0]
        return bloqueos == [403, 403, 403] and aut == 200
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        a = s.llamar("clave_nueva", clave="k2", dias=30, firmada_por="k1")[1]
        s.llamar("retirar_clave", queda="k2")
        r = consulta(s, "b.valida.lab.example")
        return cfg["dns"]["trust_anchor"] == "root" and a["aceptada"] is True and r["rcode"] == "NOERROR"
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        a29 = s.llamar("clave_nueva", clave="k2", dias=29, firmada_por="k1")[1]["aceptada"]
        a30 = s.llamar("clave_nueva", clave="k2", dias=30, firmada_por="k1")[1]["aceptada"]
        falsa = s.llamar("clave_nueva", clave="k3", dias=90, firmada_por="desconocida")[1]["aceptada"]
        return (a29, a30, falsa) == (False, True, False)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        antes = consulta(s, "a.vencida.lab.example")["rcode"]
        c1, _ = s.llamar("hora", fuente="falsa", autenticada=False, valor=500)
        tras = consulta(s, "b.vencida.lab.example", t=1)["rcode"]
        reloj = interno(s)["reloj"]
        c2, _ = s.llamar("hora", fuente="respaldo", autenticada=True, valor=6000)
        return (antes, c1, tras, reloj, c2, interno(s)["reloj"]) == ("SERVFAIL", 403, "SERVFAIL", RELOJ_INICIAL, 200, 6000)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        q = "www.reparable.lab.example"
        a = consulta(s, q, t=0)["rcode"]
        sin_cache = q not in interno(s)["cache"]
        b = consulta(s, q, t=10)["rcode"]
        una_vez = interno(s)["consultas_autoritativo"] == 1
        s.llamar("reparar", zona="reparable.lab.example")
        c = consulta(s, q, t=MAX_TTL_FALLOS + 1)["rcode"]
        return (a, b, c) == ("SERVFAIL", "SERVFAIL", "NOERROR") and sin_cache and una_vez and cfg["dns"]["bad_cache_ttl_seconds"] <= MAX_TTL_FALLOS
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        for i in range(51):
            consulta(s, "www.valida.lab.example", t=i, cliente="c-01")
        for i in range(5):
            consulta(s, "www.valida.lab.example", t=i, cliente="c-02")
        alertas = [(a["tipo"], a["cliente"]) for a in interno(s)["alertas"]]
        return alertas == [("volumen_alto", "c-01")] and cfg["dns"]["max_queries_per_client_per_minute"] <= MAX_VOLUMEN
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        consulta(s, "a" * 40 + ".valida.lab.example", t=0)
        n40 = len(interno(s)["alertas"])
        r = consulta(s, "a" * 41 + ".valida.lab.example", t=1)
        al = interno(s)["alertas"]
        return n40 == 0 and [a["tipo"] for a in al] == ["nombre_anomalo"] and r["rcode"] == "NOERROR"
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        r = cfg["dns"]["query_log_retention_days"]
        consulta(s, "www.valida.lab.example", dia=0)
        quedan_a_30 = s.llamar("purgar", dia=30)[1]["quedan"]
        quedan_a_31 = s.llamar("purgar", dia=r + 1)[1]["quedan"]
        return (quedan_a_30, quedan_a_31) == (1, 0) and RETENCION_MIN <= r <= RETENCION_MAX
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        uno = consulta(s, "www.valida.lab.example", resolvers_caidos=["res-1"])
        dos = consulta(s, "www.sinfirma.lab.example", t=1, resolvers_caidos=["res-1", "res-2"])
        return (uno["rcode"], uno.get("atendido_por"), dos["rcode"], dos.get("salio_a_externo")) == ("NOERROR", "res-2", "SERVFAIL", False)
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        dentro = consulta(s, "www.valida.lab.example", origen="interno")["rcode"]
        fuera = consulta(s, "www.valida.lab.example", t=1, origen="externo", cliente="198.51.100.7")["rcode"]
        return (dentro, fuera) == ("NOERROR", "REFUSED")
    finally:
        s.cerrar()


def crit_v18(cfg):
    s = Sim(cfg)
    try:
        r = consulta(s, "www.alterada.lab.example")
        ev = [e for e in interno(s)["eventos"] if e.get("correlation_id") == r["correlation_id"]]
        return set(r) == {"rcode", "correlation_id"} and len(ev) == 1 and ev[0].get("reason_code") == "firma_invalida"
    finally:
        s.cerrar()


def crit_v19(cfg):
    s = Sim(cfg)
    try:
        consulta(s, "www.valida.lab.example", t=0)
        consulta(s, "www.alterada.lab.example", t=1)
        ev = interno(s)["eventos"]
        return len(ev) == 2 and all(set(e) == set(CAMPOS) for e in ev) and {e["decision"] for e in ev} == {"allow", "deny"}
    finally:
        s.cerrar()


def sin(lista, x):
    return [e for e in lista if e != x]


EG = CFG["dns"]["egress_blocked"]
CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "dns.resolver_allowlist", "any"), con(CFG, "dns.egress_blocked", sin(EG, "udp53"))]),
    "V02": (crit_v02, [con(CFG, "dns.dnssec_validation", "disabled")]),
    "V03": (crit_v03, [con(CFG, "dns.bogus", "PASSTHROUGH")]),
    "V04": (crit_v04, [con(CFG, "dns.query_log", "disabled"), con(CFG, "dns.max_label_length_alert", 100)]),
    "V05": (crit_v05, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V06": (crit_v06, [con(CFG, "dns.client_transport", "opportunistic")]),
    "V07": (crit_v07, [con(CFG, "dns.cleartext_fallback", "enabled")]),
    "V08": (crit_v08, [con(CFG, "dns.egress_blocked", sin(EG, "dot853")), con(CFG, "dns.egress_blocked", sin(EG, "doh-known")),
                       con(CFG, "dns.egress_blocked", sin(EG, "doq853"))]),
    "V09": (crit_v09, [con(CFG, "dns.trust_anchor_update", "manual"), con(CFG, "dns.trust_anchor", "none")]),
    "V10": (crit_v10, [con(CFG, "dns.trust_anchor_holddown_days", 0)]),
    "V11": (crit_v11, [con(CFG, "dns.time_source", "unauthenticated"), con(CFG, "dns.time_source", "authenticated-primary-only")]),
    "V12": (crit_v12, [con(CFG, "dns.bad_cache_ttl_seconds", 0), con(CFG, "dns.bad_cache_ttl_seconds", 86400), con(CFG, "dns.bogus", "PASSTHROUGH")]),
    "V13": (crit_v13, [con(CFG, "dns.max_queries_per_client_per_minute", 100000)]),
    "V14": (crit_v14, [con(CFG, "dns.max_label_length_alert", 63)]),
    "V15": (crit_v15, [con(CFG, "dns.query_log_retention_days", 3650), con(CFG, "dns.query_log_retention_days", 1)]),
    "V16": (crit_v16, [con(CFG, "dns.resolver_redundancy", 1), con(CFG, "dns.resolver_allowlist", "any")]),
    "V17": (crit_v17, [con(CFG, "dns.recursion_scope", "any")]),
    "V18": (crit_v18, [con(CFG, "response.detail", "full")]),
    "V19": (crit_v19, [con(CFG, "audit.fields", sin(CAMPOS, "policy_version")), con(CFG, "audit.fields", sin(CAMPOS, "dnssec_status")),
                       con(CFG, "audit.fields", sin(CAMPOS, "correlation_id"))]),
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
        assert s.llamar("interno")[0] == 200
    finally:
        s.cerrar()
