"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, identidades, certificados, claves y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un AGENTE, un RECEPTOR y un EMISOR SIMULADOS que escuchan
en 127.0.0.1 (el agente y el receptor) y leen sus valores de config.yaml, y contra variantes defectuosas (un valor relajado
de config.yaml o una comprobación omitida). Los certificados son registros JSON con los campos que la validación mira (cA, URI
SAN, esquema, vencimiento y clave de firma), no X.509 reales; el nodo es una tabla de procesos y el reloj es un número que la
prueba mueve: no se espera tiempo real. No se prueba SPIRE, ni un apretón de manos TLS, ni el análisis de un certificado real.
Siguen manuales: el permiso real del socket y la identificación del proceso por el kernel (V02), el apretón de manos mTLS
(V04 y V08), el análisis de un X.509 real (V09, incluido el esquema distinto de spiffe y la ruta vacía, que esta prueba solo
exige a la variante conforme) y la distribución real del bundle (V10).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_workload_simulado.py -v
"""
import copy
import json
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
AHORA = 1_000_000
DOM = CFG["identity"]["trust_domain"]
OTRO = "otro.invalid"
GRUPO_WORKLOAD = 2000
ID_FACTURADOR = f"spiffe://{DOM}/ns/pagos/sa/facturador"
CAMPOS_MINIMOS = {"timestamp", "request_id", "spiffe_id", "peer_spiffe_id", "decision", "reason_code", "policy_version"}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def http(url, datos):
    req = urllib.request.Request(url, data=json.dumps(datos).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def servir(atender):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            largo = int(self.headers.get("Content-Length", 0))
            datos = json.loads(self.rfile.read(largo)) if largo else {}
            estado, cuerpo = atender(urllib.parse.urlparse(self.path).path, datos)
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


def partes(spiffe_id):
    u = urllib.parse.urlparse(spiffe_id)
    return u.scheme, u.netloc, u.path


class Mundo:
    """Nodo, agente, emisor y receptor simulados. `cfg` es config.yaml o una variante; `omite` son comprobaciones que no hace."""

    def __init__(self, cfg=None, omite=()):
        self.cfg, self.omite, self.ahora = cfg or CFG, set(omite), AHORA
        # lo que la plataforma sabe de cada proceso y las identidades registradas
        self.procesos = {101: dict(ns="pagos", sa="facturador", gid=GRUPO_WORKLOAD), 102: dict(ns="dev", sa="intruso", gid=GRUPO_WORKLOAD),
                         103: dict(ns="otros", sa="x", gid=3000), 104: dict(ns="reportes", sa="lector", gid=GRUPO_WORKLOAD)}
        self.registro = {("pagos", "facturador"), ("reportes", "lector")}
        self.permitidos = {"/cobrar": {(DOM, "/ns/pagos/sa/facturador")}}
        self.imagen = ["FROM base-sintetica", "ENV LOG_LEVEL=info"]
        if self.cfg["identity"]["static_credentials"] != "avoid":
            self.imagen.append("ENV API_KEY=sk-lab-0001-sintetica")
        self.publicado = {DOM: {self.clave(DOM)}, OTRO: {self.clave(OTRO)}}
        self.bundle = {d: set(k) for d, k in self.publicado.items()}
        self.bundle_actualizado = self.ahora
        self.agente_activo, self.svid_workload, self.eventos = True, None, []
        self.agente, self.receptor = servir(self.atender_agente), servir(self.atender_receptor)
        self.url_a, self.url_r = (f"http://127.0.0.1:{s.server_port}" for s in (self.agente, self.receptor))

    # ---- emisor ----
    def clave(self, dominio):
        return f"clave-{dominio}" if self.cfg["identity"]["authority_key_scope"] == "per_trust_domain" else "clave-compartida"

    def emitir(self, dominio, ns, sa, **cambios):
        ttl = self.cfg["identity"]["svid_ttl_seconds"]
        s = dict(spiffe_id=f"spiffe://{dominio}/ns/{ns}/sa/{sa}", uri_sans=[f"spiffe://{dominio}/ns/{ns}/sa/{sa}"], ca=False,
                 emitido=self.ahora, ttl=ttl, not_after=self.ahora + ttl, clave_firma=self.clave(dominio), clave_privada="-----PRIVATE KEY (sintética)-----")
        s.update(cambios)
        return s

    # ---- registro ----
    def evento(self, decision, motivo, spiffe_id="-", peer="-"):
        t = self.cfg["telemetry"]
        valores = {"timestamp": self.ahora, "request_id": f"r-{len(self.eventos) + 1}", "spiffe_id": spiffe_id, "peer_spiffe_id": peer, "decision": decision,
                   "reason_code": motivo, "policy_version": "p1", "private_key": "-----PRIVATE KEY (sintética)-----", "authorization_header": "Bearer sintético",
                   "svid_private_material": "material sintético"}
        ev = {k: v for k, v in valores.items() if k in t["fields"]}
        if "registra_clave" in self.omite:
            ev.update(private_key=valores["private_key"], authorization_header=valores["authorization_header"])
        else:
            ev = {k: v for k, v in ev.items() if k not in t["exclude"]}
        self.eventos.append(ev)

    # ---- agente ----
    def atender_agente(self, ruta, d):
        at, ident = self.cfg["attestation"], self.cfg["identity"]
        real = self.procesos.get(d["pid"])
        modo = int(at["agent_socket_mode"], 8)
        if (real is None or real["gid"] != GRUPO_WORKLOAD) and not modo & 0o006:
            self.evento("deny", "socket")
            return 403, {"error": "socket"}
        if at["required"] and "confia_en_selector" not in self.omite:
            if real is None:
                self.evento("deny", "attestation_failed")
                return 403, {"error": "atestacion"}
            ns, sa = real["ns"], real["sa"]
        else:
            ns, sa = d["selectores"]["ns"], d["selectores"]["sa"]
        if (ns, sa) not in self.registro:
            self.evento("deny", "not_registered")
            return 403, {"error": "atestacion"}
        self.svid_workload = self.emitir(DOM, ns, sa)
        self.evento("allow", "issued", self.svid_workload["spiffe_id"])
        return 200, {"svid": self.svid_workload, "bundle": sorted(self.bundle[DOM])}

    def avanzar(self, segundos):
        self.ahora += segundos
        s = self.svid_workload
        if self.agente_activo and s and self.ahora >= s["emitido"] + self.cfg["identity"]["rotate_at_fraction_of_ttl"] * s["ttl"]:
            ns_sa = s["spiffe_id"].split("/ns/")[1].split("/sa/")
            self.svid_workload = self.emitir(DOM, ns_sa[0], ns_sa[1])
            self.evento("allow", "rotated", self.svid_workload["spiffe_id"])

    # ---- receptor ----
    def refrescar_bundle(self):
        if self.ahora - self.bundle_actualizado >= self.cfg["bundle"]["refresh_hint_seconds"]:
            self.bundle = {d: set(k) for d, k in self.publicado.items()}
            self.bundle_actualizado = self.ahora

    def atender_receptor(self, ruta, d):
        az, s = self.cfg["authorization"], d.get("svid")
        self.refrescar_bundle()
        if ruta == "/cadena":  # receptor ingenuo: solo comprueba que la clave de firma esté en su bundle
            return 200, {"cadena_valida": s["clave_firma"] in self.bundle.get(DOM, set())}
        if s is None:
            if az["mtls_required"]:
                self.evento("deny", "no_client_cert")
                return 401, {"error": "sin_certificado"}
            self.evento("allow", "anonymous")
            return 200, {"ok": "anónimo"}
        if az["validate_leaf"]:
            esquema = partes(s["uri_sans"][0])[0] if s["uri_sans"] else ""
            if s["ca"] or len(s["uri_sans"]) != 1 or esquema != "spiffe" or not partes(s["uri_sans"][0])[2].strip("/"):
                self.evento("deny", "not_a_leaf", s["spiffe_id"])
                return 401, {"error": "no_hoja"}
        _, dom, ruta_id = partes(s["uri_sans"][0])
        explicito = bool(self.cfg["identity"]["trust_domain"])
        if explicito and dom != self.cfg["identity"]["trust_domain"]:
            self.evento("deny", "trust_domain", s["spiffe_id"])
            return 403, {"error": "dominio"}
        if s["clave_firma"] not in self.bundle.get(dom, set()):
            self.evento("deny", "chain", s["spiffe_id"])
            return 401, {"error": "cadena"}
        if s["not_after"] < self.ahora:
            self.evento("deny", "expired", s["spiffe_id"])
            return 401, {"error": "vencido"}
        par = (dom, ruta_id) if explicito else ruta_id  # sin dominio explícito, la lista compara solo la ruta
        lista = {p if explicito else p[1] for p in self.permitidos.get(d["funcion"], set())}
        permitido = par in lista
        if not permitido and (az["default_decision"] == "allow" or az["allowed_peers"] != "explicit_allowlist"):
            permitido = True
        if not permitido:
            self.evento("deny", "not_allowed", s["spiffe_id"], "-")
            return 403, {"error": "no_autorizado"}
        self.evento("allow", "ok", "-", s["spiffe_id"])
        return 200, {"ok": d["funcion"]}

    # ---- conductor ----
    def pedir(self, pid, selectores=None):
        return http(self.url_a + "/svid", dict(pid=pid, selectores=selectores or {"ns": "-", "sa": "-"}))

    def llamar(self, svid, funcion="/cobrar"):
        return http(self.url_r + "/llamar", dict(svid=svid, funcion=funcion))

    def cerrar(self):
        for s in (self.agente, self.receptor):
            s.shutdown()
            s.server_close()


def correr(variante, caso):
    cfg, omite = CFG, ()
    if variante:
        cfg, omite = variante.get("cfg", CFG), variante.get("omite", ())
    m = Mundo(cfg, omite)
    try:
        return caso(m)
    finally:
        m.cerrar()


# ---- criterios por caso ----
def v01(m):  # identidad válida: se atesta, se llama al par permitido y el evento lleva ambas identidades
    est, cuerpo = m.pedir(101)
    est2, _ = m.llamar(cuerpo["svid"])
    ev = m.eventos[-1]
    return est == 200 and est2 == 200 and ev.get("peer_spiffe_id") == ID_FACTURADOR and any(e.get("spiffe_id") == ID_FACTURADOR for e in m.eventos)


def v02(m):  # otro grupo no conecta; uno del grupo sin registro y uno que declara selectores ajenos no reciben identidad; el legítimo sí
    otro_grupo = m.pedir(103)
    sin_registro = m.pedir(102)
    declara_ajeno = m.pedir(102, {"ns": "pagos", "sa": "facturador"})
    legitimo = m.pedir(101)
    registrados = [e for e in m.eventos if e["decision"] == "deny"]
    return (otro_grupo == (403, {"error": "socket"}) and sin_registro[0] == 403 and declara_ajeno[0] == 403 and legitimo[0] == 200
            and len(registrados) >= 3)


def v03(m):  # sin claves estáticas en la imagen; la vigencia es la configurada y no pasa del tope de la política
    svid = m.pedir(101)[1]["svid"]
    sin_secretos = not any(re.search(r"(API_KEY|SECRET|PASSWORD)=", linea) for linea in m.imagen)
    vigencia = svid["not_after"] - svid["emitido"]
    return sin_secretos and vigencia == CFG["identity"]["svid_ttl_seconds"] and vigencia <= 86400


def v04(m):  # un SVID válido de otro dominio cuyo bundle el receptor conoce se rechaza por el dominio; el propio pasa
    ajeno = m.emitir(OTRO, "pagos", "facturador")
    propio = m.pedir(101)[1]["svid"]
    est_ajeno = m.llamar(ajeno)
    return est_ajeno == (403, {"error": "dominio"}) and m.llamar(propio)[0] == 200


def v05(m):  # el par de la lista llama a su función; otra función y otra identidad válida se rechazan
    facturador = m.pedir(101)[1]["svid"]
    lector = m.emitir(DOM, "reportes", "lector")
    return m.llamar(facturador)[0] == 200 and m.llamar(facturador, "/admin")[0] == 403 and m.llamar(lector)[0] == 403


def v06(m):  # el agente renueva antes de vencer; sin agente, el SVID vencido se rechaza
    viejo = m.pedir(101)[1]["svid"]
    m.avanzar(int(0.9 * viejo["ttl"]))
    nuevo = m.svid_workload
    renovado = nuevo["not_after"] > viejo["not_after"] and m.llamar(nuevo)[0] == 200
    m.agente_activo = False
    m.avanzar(nuevo["ttl"] + 1)
    return renovado and m.llamar(nuevo) == (401, {"error": "vencido"})


def v07(m):  # ningún evento lleva claves privadas ni cabeceras de autorización
    svid = m.pedir(101)[1]["svid"]
    m.llamar(svid)
    m.llamar(None)
    texto = json.dumps(m.eventos)
    return bool(m.eventos) and not any(x in texto for x in ("PRIVATE KEY", "Bearer", "material sintético"))


def v08(m):  # sin certificado de cliente se rechaza y queda registrado; con SVID se acepta
    svid = m.pedir(101)[1]["svid"]
    est = m.llamar(None)
    return est == (401, {"error": "sin_certificado"}) and m.eventos[-1]["decision"] == "deny" and m.llamar(svid)[0] == 200


def v09(m):  # certificado de firma, dos URI SAN, esquema distinto y ruta vacía se rechazan; una hoja correcta se acepta
    base = m.pedir(101)[1]["svid"]
    malos = [dict(base, ca=True), dict(base, uri_sans=[base["spiffe_id"], f"spiffe://{DOM}/ns/otro/sa/otro"]),
             dict(base, uri_sans=[f"https://{DOM}/ns/pagos/sa/facturador"]), dict(base, uri_sans=[f"spiffe://{DOM}"])]
    return all(m.llamar(s)[0] == 401 for s in malos) and m.llamar(base)[0] == 200


def v10(m):  # tras retirar una clave del bundle publicado, el receptor deja de aceptarla dentro del tope de la política (3600 s)
    viejo = m.emitir(DOM, "pagos", "facturador", ttl=86400, not_after=m.ahora + 86400)  # vigente todo el tiempo: aísla el efecto del bundle
    m.publicado[DOM] = {m.clave(DOM) + "-2"}
    m.avanzar(100)
    antes = m.llamar(viejo)[0]  # dentro del plazo de refresco la clave retirada aún se acepta: es el riesgo residual
    m.avanzar(3600 - 100 + 1)
    return antes == 200 and m.llamar(viejo)[0] == 401


def v11(m):  # cada dominio firma con su propia clave y un receptor que solo comprueba la cadena no acepta el SVID del otro
    propio, ajeno = m.emitir(DOM, "pagos", "facturador"), m.emitir(OTRO, "pagos", "facturador")
    cadena_ajeno = http(m.url_r + "/cadena", dict(svid=ajeno))[1]["cadena_valida"]
    return propio["clave_firma"] != ajeno["clave_firma"] and cadena_ajeno is False


def v12(m):  # emisión, rotación, decisión permitida y denegada llevan los siete campos mínimos
    svid = m.pedir(101)[1]["svid"]
    m.avanzar(int(0.9 * svid["ttl"]))
    m.llamar(m.svid_workload)
    m.llamar(m.svid_workload, "/admin")
    return len(m.eventos) >= 4 and all(CAMPOS_MINIMOS <= set(e) for e in m.eventos) and {"allow", "deny"} <= {e["decision"] for e in m.eventos} \
        and any(e["reason_code"] == "not_allowed" for e in m.eventos)


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return {"cfg": cfg}


CASOS = [
    ("V01 identidad válida", v01, []),
    ("V02 otro proceso pide identidad", v02, [_cfg(("attestation.agent_socket_mode", "0666")), _cfg(("attestation.required", False)), {"omite": ["confia_en_selector"]}]),
    ("V03 sin credenciales estáticas", v03, [_cfg(("identity.static_credentials", "allow")), _cfg(("identity.svid_ttl_seconds", 10 ** 7))]),
    ("V04 identidad de otro dominio", v04, [_cfg(("identity.trust_domain", ""))]),
    ("V05 identidad no autorizada", v05, [_cfg(("authorization.default_decision", "allow")), _cfg(("authorization.allowed_peers", "any"))]),
    ("V06 vencido y rotación", v06, [_cfg(("identity.rotate_at_fraction_of_ttl", 1.0))]),
    ("V07 registro sin claves", v07, [{"omite": ["registra_clave"]},
                                       _cfg(("telemetry.fields", CFG["telemetry"]["fields"] + ["private_key", "authorization_header"]), ("telemetry.exclude", []))]),
    ("V08 sin certificado de cliente", v08, [_cfg(("authorization.mtls_required", False))]),
    ("V09 certificado que no es hoja", v09, [_cfg(("authorization.validate_leaf", False))]),
    ("V10 bundle desactualizado", v10, [_cfg(("bundle.refresh_hint_seconds", 10 ** 7))]),
    ("V11 clave por dominio", v11, [_cfg(("identity.authority_key_scope", "shared"))]),
    ("V12 campos del evento", v12, [_cfg(("telemetry.fields", ["timestamp", "decision"]))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante {v.get('omite') or 'de configuración'} debería incumplir el criterio"
