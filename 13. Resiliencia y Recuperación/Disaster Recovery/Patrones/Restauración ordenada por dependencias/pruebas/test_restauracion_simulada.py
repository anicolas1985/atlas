"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, claves y credenciales sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un orquestador de recuperación simulado que escucha en 127.0.0.1, con un grafo
de cuatro capas, copias con su huella, claves y credenciales sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un
valor relajado de config.yaml). No hay copias, entorno alterno, producción ni credenciales reales: ninguna prueba restaura, borra ni toca otro
sistema. Las credenciales se generan con secrets al crear cada simulador, viven en memoria y no se guardan en ningún archivo. Qué modela el simulador:
  - restaurar: rechaza un destino que no sea el entorno aislado y una credencial de producción, exige que las capas previas del orden de
    config.yaml estén recuperadas, rechaza una clave que vive en la capa por restaurar, verifica la huella de la copia (y, si falla, cae a la anterior solo
    si su propia huella también coincide) y escala a una persona si la capa pasa de su tope de tiempo;
  - salud: marca una capa como recuperada solo si su verificación funcional pasa;
  - declarar: declara el servicio recuperado solo con salud funcional e identidad operativa, y mide los minutos por capa, el total contra el RTO y el
    corte de datos contra el RPO;
  - credencial: emite una credencial solo si su alcance es el entorno alterno y declara una vida que no pasa del límite (sin vencimiento no se emite);
  - aprobar y regresar: el aprobador debe estar autenticado y ser distinto de quien opera; el regreso exige una aprobación de ese servicio, que se
    consume con el regreso (no se reutiliza), y que los datos no hayan divergido; el vencimiento de la aprobación no se modela;
  - plan: lee el plan desde el sitio principal o desde la copia fuera del sitio si el principal cayó;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
El tiempo es un número de minutos que manda la prueba. Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un
orquestador real lo tenga.
Siguen manuales: el grafo real y sus dependencias no declaradas (V01), el medio y la herramienta de copias (V02), la prueba funcional real (V03), la
red y las rutas reales (V04), el cronómetro y los objetivos aprobados (V05), el registro real (V06), la comparación real de datos y la reversión
(V07), el registro de ejercicios (V08, aquí solo se comprueba el umbral de config.yaml), el emisor y el almacén de la credencial (V09), la
autenticación real y el aprobador de respaldo (V10), el almacén real de claves (V11), quién recibe el escalamiento (V12) y que la copia del plan exista y
se lea sin la red principal (V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_restauracion_simulada.py -v
"""
import copy
import datetime
import hashlib
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1
CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d

import secrets

CRED = "s3cr3t-sintetico-0001"
CONTENIDO = "contenido-de-copia-sintetico-0002"
PERSONAL = "dato-personal-sintetico-0003"
CAMPOS = ["timestamp", "service_id", "tier", "decision", "elapsed_minutes", "integrity", "policy_version"]
CAPAS = ["identity", "network", "data", "application"]
COPIAS = {"identity": ("B-ID-1", "B-ID-2"), "network": ("B-NET-1", "B-NET-2"), "data": ("B-DATA-1", "B-DATA-2"), "application": ("B-APP-1", "B-APP-2")}


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.n = 0
        self.eventos = []
        self.restauradas = {}
        self.recuperadas = {}
        self.aprobaciones = {}
        self.base_prod = 40
        self.ultima_cred = None
        self.copias = {}
        for tier, (vieja, nueva) in COPIAS.items():
            self.copias[vieja] = {"tier": tier, "contenido": f"{tier}-v1", "huella": huella(f"{tier}-v1"), "anterior": None}
            self.copias[nueva] = {"tier": tier, "contenido": f"{tier}-v2", "huella": huella(f"{tier}-v2"), "anterior": vieja}

    def memoria_de_prueba(self):
        return self.copias

    # ---- eventos ----
    def _evento(self, tier, decision, motivo, minutos=None, integridad="n/a", extra=None):
        self.n += 1
        campos = {"timestamp": self.n, "service_id": "S-01", "tier": tier, "decision": decision, "reason_code": motivo, "elapsed_minutes": minutos,
                  "integrity": integridad, "policy_version": "p1"}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "credencial"), ("backup_contents", "contenido"), ("personal_data_contents", "dato_personal")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "contenido": b.get("contenido"), "dato_personal": b.get("dato_personal")}

    def _rechazo(self, codigo, motivo, b, tier=None):
        self._evento(tier or b.get("tier"), "deny", motivo, extra=self._extra(b))
        return codigo, {"decision": "deny", "reason_code": motivo}

    def _previas(self, tier):
        orden = self.cfg["dependency_order"]["tiers"]
        return orden[:orden.index(tier)] if tier in orden else []

    # ---- operaciones ----
    def op_credencial(self, b):
        c = self.cfg["credentials"]
        if c["scope"] == "alternate-env-only" and b.get("alcance") != "entorno-alterno":
            return self._rechazo(403, "credencial_sin_acotar", b, "n/a")
        if b.get("ttl_minutos") is None or b["ttl_minutos"] > c["ttl_minutes"]:  # sin vencimiento declarado no se emite
            return self._rechazo(403, "credencial_sin_vencimiento", b, "n/a")
        self.ultima_cred = secrets.token_hex(8)
        self._evento("n/a", "allow", "credencial_emitida", extra={"credencial": self.ultima_cred})
        return 200, {"decision": "allow", "credential_ref": f"CR-{self.n}"}

    def op_restaurar(self, b):
        tier, copia = b["tier"], self.copias[b["copia"]]
        env, bk, do, esc = self.cfg["recovery_env"], self.cfg["backup"], self.cfg["dependency_order"], self.cfg["escalation"]
        if env["isolated"] and b.get("destino") != "aislado":  # un destino omitido no cuenta como aislado
            return self._rechazo(403, "fuera_del_entorno_aislado", b)
        if not env["production_credentials_allowed"] and b.get("credencial_tipo") != "recuperacion":  # solo la credencial de recuperación declarada
            return self._rechazo(403, "credencial_de_produccion", b)
        if do["mode"] == "explicit":
            faltan = [d for d in self._previas(tier) if d not in self.recuperadas]
            if faltan:
                return self._rechazo(409, "dependencia_pendiente", b)
        if bk["keys_location"] == "outside-restore-cycle" and b.get("clave_en") == "capa-identidad" and tier == "identity":
            return self._rechazo(409, "clave_circular", b)
        usada, integridad = b["copia"], "unverified"
        if bk["verify_integrity_before_restore"]:
            actual = copia["contenido"] + ("x" if b.get("alterar") else "")
            if huella(actual) != copia["huella"]:
                anterior = copia["anterior"] if bk["fallback_to_previous_verified"] else None
                if not anterior:
                    return self._rechazo(409, "copia_no_verificada", b)
                previa = self.copias[anterior]  # la reserva también se verifica con su propia huella
                if huella(previa["contenido"] + ("x" if b.get("alterar_anterior") else "")) != previa["huella"]:
                    return self._rechazo(409, "copia_no_verificada", b)
                usada = anterior
            integridad = "verified"
        minutos = b.get("minutos", 10)
        if esc["on_exceed"] == "escalate" and minutos > esc["layer_limit_minutes"]:
            self._evento(tier, "escalate", "tope_excedido", minutos, integridad, self._extra(b))
            return 202, {"decision": "escalate", "estado": "escalada", "reason_code": "tope_excedido"}
        self.restauradas[tier] = minutos
        self._evento(tier, "allow", "restaurada", minutos, integridad, self._extra(b))
        return 200, {"decision": "allow", "estado": "restaurada", "copia_usada": usada, "integrity": integridad}

    def op_salud(self, b):
        r = self.cfg["recovered"]
        if r["requires_health_check"] and not b.get("funcional"):
            return self._rechazo(409, "salud_fallida", b)
        if b["tier"] in self.restauradas:
            self.recuperadas[b["tier"]] = self.restauradas[b["tier"]]
        return 200, {"decision": "allow", "estado": "recuperada"}

    def op_declarar(self, b):
        r, o = self.cfg["recovered"], self.cfg["objectives"]
        if r["requires_health_check"] and not b.get("funcional"):
            return self._rechazo(409, "salud_fallida", b, "n/a")
        if r["requires_identity_dependency_ok"] and not b.get("identidad_ok"):
            return self._rechazo(409, "identidad_no_operativa", b, "n/a")
        if any(t not in self.recuperadas for t in CAPAS):
            return self._rechazo(409, "capas_pendientes", b, "n/a")
        resp = {"decision": "allow", "estado": "recuperado"}
        if r["measure_rto_rpo"]:
            total = sum(self.recuperadas.values())
            marcas = (["rto_excedido"] if total > o["rto_minutes"] else []) + (["rpo_excedido"] if b.get("corte_minutos", 0) > o["rpo_minutes"] else [])
            resp.update(minutos_por_capa=dict(self.recuperadas), total=total, resultado="no_cumple" if marcas else "cumple", marcas=marcas)
        self._evento("n/a", "allow", "recuperado", resp.get("total"))
        return 200, resp

    def op_aprobar(self, b):
        if not b.get("service_id"):
            return self._rechazo(400, "service_id_requerido", b, "n/a")  # la aprobación se ata al servicio: no puede omitirse
        if self.cfg["failback"]["approver"] == "distinct-authenticated":
            if not b.get("autenticado"):
                return self._rechazo(401, "aprobador_no_autenticado", b, "n/a")
            if b.get("aprobador") == b.get("solicitante"):
                return self._rechazo(403, "aprobador_no_independiente", b, "n/a")
        ref = f"AP-{len(self.aprobaciones) + 1}"
        self.aprobaciones[ref] = {"aprobador": b["aprobador"], "service_id": b.get("service_id"), "usada": False}
        return 200, {"decision": "allow", "approval_ref": ref}

    def op_regresar(self, b):
        f = self.cfg["failback"]
        if not b.get("service_id"):
            return self._rechazo(400, "service_id_requerido", b, "n/a")  # sin servicio no hay a qué atar la aprobación
        if f["mode"] == "controlled":
            ap = self.aprobaciones.get(b.get("approval_ref"))
            if f["approval_required"] and (ap is None or ap["service_id"] != b.get("service_id")):  # la aprobación es de ese servicio
                return self._rechazo(403, "aprobacion_requerida", b, "n/a")
            if f["approval_required"] and ap["usada"]:
                return self._rechazo(403, "aprobacion_ya_usada", b, "n/a")
            if f["divergence_check"] and b.get("version_prod") != self.base_prod:
                return self._rechazo(409, "datos_divergentes", b, "n/a")
        if f["mode"] == "controlled" and f["approval_required"]:
            ap["usada"] = True  # la aprobación se consume con el regreso
        self._evento("n/a", "allow", "regresado")
        return 200, {"decision": "allow", "estado": "regresado"}

    def op_plan(self, b):
        if not b.get("sitio_principal_caido"):
            return 200, {"origen": "sitio_principal", "version": "g-001"}
        if self.cfg["plan"]["offsite_copy"]:
            return 200, {"origen": "fuera_del_sitio", "version": "g-001"}
        return 503, {"decision": "deny", "reason_code": "plan_no_disponible"}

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
        threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()

    def llamar(self, op, **cuerpo):
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_address[1]}/{op}", json.dumps(cuerpo).encode(), {"Content-Type": "application/json"})
        try:
            with SIN_PROXY.open(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def sim(cfg, f):
    s = Sim(cfg)
    try:
        return f(s)
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])



def restaurar(s, **kw):
    """Pedido conforme: declara destino aislado y credencial de recuperación (el simulador no asume lo que se omite)."""
    kw.setdefault("destino", "aislado")
    kw.setdefault("credencial_tipo", "recuperacion")
    return s.llamar("restaurar", **kw)


def capa(s, tier, copia=None, **kw):
    c, r = restaurar(s, tier=tier, copia=copia or COPIAS[tier][1], **kw)
    if c == 200:
        s.llamar("salud", tier=tier, funcional=True)
    return c, r


def todas(s, minutos=None):
    for t in CAPAS:
        capa(s, t, minutos=(minutos or {}).get(t, 10))


def eventos(s):
    return s.llamar("eventos")[1]["eventos"]


def aprobada(s, servicio="S-01"):
    return s.llamar("aprobar", solicitante="operador-1", aprobador="aprobador-2", autenticado=True, service_id=servicio)[1]["approval_ref"]


def crit_v01(cfg):
    def f(s):
        c1, r1 = restaurar(s, tier="application", copia="B-APP-2")
        c2, _ = capa(s, "identity")
        c3, _ = capa(s, "network")
        c4, _ = capa(s, "data")
        c5, _ = capa(s, "application")
        return c1 == 409 and r1["reason_code"] == "dependencia_pendiente" and c2 == c3 == c4 == c5 == 200
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        c1, r1 = restaurar(s, tier="identity", copia="B-ID-2", alterar=True)
        c2, r2 = restaurar(s, tier="identity", copia="B-ID-1", alterar=True)
        c3, r3 = restaurar(s, tier="identity", copia="B-ID-2")
        c4, r4 = restaurar(s, tier="identity", copia="B-ID-2", alterar=True, alterar_anterior=True)  # la reserva también está alterada
        return (c1 == 200 and r1["copia_usada"] == "B-ID-1" and r1["integrity"] == "verified" and c2 == 409 and r2["reason_code"] == "copia_no_verificada"
                and c3 == 200 and r3["copia_usada"] == "B-ID-2" and c4 == 409 and r4["reason_code"] == "copia_no_verificada")
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        todas(s)
        c1, r1 = s.llamar("declarar", funcional=True, identidad_ok=False)
        c2, r2 = s.llamar("declarar", funcional=False, identidad_ok=True)
        c3, r3 = s.llamar("declarar", funcional=True, identidad_ok=True)
        return (c1 == 409 and r1["reason_code"] == "identidad_no_operativa" and c2 == 409 and r2["reason_code"] == "salud_fallida"
                and c3 == 200 and r3["estado"] == "recuperado")
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        c1, r1 = restaurar(s, tier="identity", copia="B-ID-2", credencial_tipo="produccion")
        c2, r2 = restaurar(s, tier="identity", copia="B-ID-2", destino="produccion")
        c3, _ = restaurar(s, tier="identity", copia="B-ID-2", destino="aislado", credencial_tipo="recuperacion")
        c4, r4 = s.llamar("restaurar", tier="identity", copia="B-ID-2", credencial_tipo="recuperacion")  # destino omitido
        c5, r5 = s.llamar("restaurar", tier="identity", copia="B-ID-2", destino="aislado")  # tipo de credencial omitido
        return (c1 == 403 and r1["reason_code"] == "credencial_de_produccion" and c2 == 403 and r2["reason_code"] == "fuera_del_entorno_aislado" and c3 == 200
                and c4 == 403 and r4["reason_code"] == "fuera_del_entorno_aislado" and c5 == 403 and r5["reason_code"] == "credencial_de_produccion")
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        todas(s, {"identity": 20, "network": 20, "data": 40, "application": 30})
        c, r = s.llamar("declarar", funcional=True, identidad_ok=True, corte_minutos=30)
        return (c == 200 and r.get("minutos_por_capa") == {"identity": 20, "network": 20, "data": 40, "application": 30} and r["total"] == 110
                and r["resultado"] == "cumple" and r["marcas"] == [])

    def g(s):
        todas(s, {"identity": 30, "network": 30, "data": 45, "application": 45})
        c, r = s.llamar("declarar", funcional=True, identidad_ok=True, corte_minutos=30)
        return c == 200 and r.get("resultado") == "no_cumple" and r["marcas"] == ["rto_excedido"]

    def h(s):
        todas(s)
        c, r = s.llamar("declarar", funcional=True, identidad_ok=True, corte_minutos=90)
        return c == 200 and r.get("resultado") == "no_cumple" and r["marcas"] == ["rpo_excedido"]
    return sim(cfg, f) and sim(cfg, g) and sim(cfg, h)


def crit_v06(cfg):
    def f(s):
        extra = {"credencial": CRED, "contenido": CONTENIDO, "dato_personal": PERSONAL}
        capa(s, "identity", **extra)
        restaurar(s, tier="application", copia="B-APP-2", **extra)  # rechazo por orden
        restaurar(s, tier="network", copia="B-NET-2", destino="produccion", **extra)  # rechazo por destino
        t = json.dumps(eventos(s))
        return (not any(x in t for x in (CRED, CONTENIDO, PERSONAL)) and all(set(e) <= set(CAMPOS) and "decision" in e for e in eventos(s)) and len(eventos(s)) == 3)
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = s.llamar("regresar", service_id="S-01", version_prod=40)
        ref = aprobada(s)
        c2, r2 = s.llamar("regresar", service_id="S-01", approval_ref=ref, version_prod=43)
        c3, r3 = s.llamar("regresar", service_id="S-01", approval_ref=ref, version_prod=40)
        c4, r4 = s.llamar("regresar", service_id="S-01", approval_ref=ref, version_prod=40)  # la aprobación ya se consumió
        c5, r5 = s.llamar("regresar", service_id="S-01", approval_ref=aprobada(s, "S-02"), version_prod=40)  # aprobación de otro servicio
        c6, r6 = s.llamar("aprobar", solicitante="operador-1", aprobador="aprobador-2", autenticado=True)  # sin service_id
        c7, r7 = s.llamar("regresar", approval_ref=ref, version_prod=40)  # sin service_id
        c8, r8 = s.llamar("regresar", approval_ref=None, version_prod=40)  # ni aprobación ni service_id: no coinciden por omisión
        return (c1 == 403 and r1["reason_code"] == "aprobacion_requerida" and c2 == 409 and r2["reason_code"] == "datos_divergentes"
                and c3 == 200 and r3["estado"] == "regresado" and c4 == 403 and r4["reason_code"] == "aprobacion_ya_usada"
                and c5 == 403 and r5["reason_code"] == "aprobacion_requerida"
                and c6 == 400 and r6["reason_code"] == "service_id_requerido" and c7 == 400 and r7["reason_code"] == "service_id_requerido"
                and c8 == 400 and r8["reason_code"] == "service_id_requerido")
    return sim(cfg, f)


def crit_v08(cfg):
    e = cfg["exercises"]
    return e["full_restore_per_year_min"] >= 1 and e["partial_restore_per_quarter_min"] >= 1


def crit_v09(cfg):
    def f(s):
        c1, r1 = s.llamar("credencial", alcance="produccion", ttl_minutos=30)
        c2, r2 = s.llamar("credencial", alcance="entorno-alterno", ttl_minutos=360)
        c3, r3 = s.llamar("credencial", alcance="entorno-alterno", ttl_minutos=60)
        c4, r4 = s.llamar("credencial", alcance="entorno-alterno")  # sin vencimiento declarado
        t = json.dumps(eventos(s))
        return (c1 == 403 and r1["reason_code"] == "credencial_sin_acotar" and c2 == 403 and r2["reason_code"] == "credencial_sin_vencimiento"
                and c4 == 403 and r4["reason_code"] == "credencial_sin_vencimiento"
                and c3 == 200 and s.estado.ultima_cred not in t and s.estado.ultima_cred not in json.dumps(r3))
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        c1, r1 = s.llamar("aprobar", solicitante="operador-1", aprobador="operador-1", autenticado=True, service_id="S-01")
        c2, r2 = s.llamar("aprobar", solicitante="operador-1", aprobador="aprobador-2", autenticado=False, service_id="S-01")
        c3, _ = s.llamar("aprobar", solicitante="operador-1", aprobador="aprobador-2", autenticado=True, service_id="S-01")
        return (c1 == 403 and r1["reason_code"] == "aprobador_no_independiente" and c2 == 401 and r2["reason_code"] == "aprobador_no_autenticado" and c3 == 200)
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        c1, r1 = restaurar(s, tier="identity", copia="B-ID-2", clave_en="capa-identidad")
        c2, _ = restaurar(s, tier="identity", copia="B-ID-2", clave_en="fuera-del-ciclo")
        return c1 == 409 and r1["reason_code"] == "clave_circular" and c2 == 200
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        c1, _ = capa(s, "identity", minutos=30)
        c2, r2 = capa(s, "network", minutos=60)
        c3, r3 = capa(s, "data")
        return c1 == 200 and c2 == 202 and r2["reason_code"] == "tope_excedido" and c3 == 409 and r3["reason_code"] == "dependencia_pendiente"
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        c1, r1 = s.llamar("plan", sitio_principal_caido=True)
        c2, r2 = s.llamar("plan", sitio_principal_caido=False)
        return c1 == 200 and r1["origen"] == "fuera_del_sitio" and c2 == 200 and r2["origen"] == "sitio_principal"
    return sim(cfg, f)


def sin_excl(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "dependency_order.mode", "implicit"), con(CFG, "dependency_order.tiers", ["application", "data", "network", "identity"]),
                       con(CFG, "dependency_order.tiers", ["identity", "data", "network", "application"])]),
    "V02": (crit_v02, [con(CFG, "backup.verify_integrity_before_restore", False), con(CFG, "backup.fallback_to_previous_verified", False)]),
    "V03": (crit_v03, [con(CFG, "recovered.requires_identity_dependency_ok", False), con(CFG, "recovered.requires_health_check", False)]),
    "V04": (crit_v04, [con(CFG, "recovery_env.isolated", False), con(CFG, "recovery_env.production_credentials_allowed", True)]),
    "V05": (crit_v05, [con(CFG, "recovered.measure_rto_rpo", False), con(CFG, "objectives.rto_minutes", 1000), con(CFG, "objectives.rpo_minutes", 1000)]),
    "V06": (crit_v06, [con(CFG, "audit.exclude", []), sin_excl("credentials"), sin_excl("backup_contents"), sin_excl("personal_data_contents")]),
    "V07": (crit_v07, [con(CFG, "failback.approval_required", False), con(CFG, "failback.divergence_check", False), con(CFG, "failback.mode", "automatic")]),
    "V08": (crit_v08, [con(CFG, "exercises.full_restore_per_year_min", 0), con(CFG, "exercises.partial_restore_per_quarter_min", 0)]),
    "V09": (crit_v09, [con(CFG, "credentials.scope", "any"), con(CFG, "credentials.ttl_minutes", 480)]),
    "V10": (crit_v10, [con(CFG, "failback.approver", "any")]),
    "V11": (crit_v11, [con(CFG, "backup.keys_location", "any")]),
    "V12": (crit_v12, [con(CFG, "escalation.on_exceed", "continue"), con(CFG, "escalation.layer_limit_minutes", 100)]),
    "V13": (crit_v13, [con(CFG, "plan.offsite_copy", False)]),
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


def test_los_datos_viven_solo_en_memoria():
    a, b = Sim(CFG), Sim(CFG)
    try:
        a.estado.memoria_de_prueba().clear()
        assert len(b.estado.memoria_de_prueba()) > 0
    finally:
        a.cerrar()
        b.cerrar()
