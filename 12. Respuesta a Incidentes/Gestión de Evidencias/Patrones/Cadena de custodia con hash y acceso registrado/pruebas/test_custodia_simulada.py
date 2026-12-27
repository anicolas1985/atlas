"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, claves y cuentas sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un repositorio de evidencia simulado que escucha en 127.0.0.1, con evidencia,
casos, cuentas, claves y una autoridad de sello de tiempo SINTÉTICOS EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor
relajado de config.yaml). No hay evidencia, disco, memoria, sistema, cuenta, red ni autoridad de sellado reales: ninguna prueba toca evidencia real ni
notifica a nadie. Las firmas y los sellos son HMAC con claves efímeras generadas con secrets al crear cada simulador (no son criptografía de producción ni
un sello RFC 3161 real) y no se guardan en ningún archivo. Qué modela el simulador:
  - cargar: valida el manifiesto (campos y hora en UTC), el hash (lo recalcula y rechaza un algoritmo no admitido), la firma del recolector y el sello
    de la huella; la autoridad de sellado simulada solo recibe la huella;
  - leer, modificar, corregir_metadatos y eliminar: acceso por caso, original inmutable (una corrección crea una versión), bloqueo legal y retención
    vigente, y rechazo a una cuenta de administración;
  - transferir: el receptor recalcula el hash y confirma la recepción; si no coincide, la evidencia queda en disputa y se alerta;
  - registro de custodia: eventos de solo agregar, encadenados por hash; verificar_registro detecta una alteración hecha por fuera de la API;
  - cada decisión deja un evento de auditoría con los campos de config.yaml y sin lo que se excluye, y cada intento no autorizado genera una alerta.
El tiempo es un número de días que manda la prueba. Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un
repositorio real lo tenga.
Siguen manuales: la asignación real de roles y el almacén real (V01), la herramienta y el medio de cálculo del hash (V02), el bloqueo real del almacenamiento
(V03), los plazos y bloqueos reales que fija el responsable legal (V04), el registro real y su retención (V05), la plantilla real del manifiesto (V06), la
emisión y custodia reales de las claves (V07), una autoridad de sellado real con su certificado y su política (V08), el registro real y la custodia física
de medios (V09), el almacenamiento de solo agregar real (V10), la asignación real de privilegios (V11), el canal real de transferencia (V12) y el canal real
de alertas (V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_custodia_simulada.py -v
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

import hmac
import secrets

CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
DATO = "EVIDENCIA-SINTETICA-0001"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"]
ALG_OK = ("SHA-256", "SHA-384", "SHA-512")
OBLIGATORIOS = ["evidence_id", "case_id", "hash_algorithm", "origin", "collector_ref", "collected_at", "clock_offset_s"]


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


def firma(manifiesto, clave):
    return hmac.new(clave.encode(), json.dumps(manifiesto, sort_keys=True).encode(), hashlib.sha256).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.e = cfg["evidence"]
        self.n = 0
        self.eventos = []
        self.alertas = []
        self.ev = {}
        self.custodia = []
        self.tsa_recibido = []
        self.claves = {"recolector-1": secrets.token_hex(8), "otra-identidad": secrets.token_hex(8)}
        self.clave_tsa = secrets.token_hex(8)
        self.asig = {"recolector-1": {"C-01", "C-02"}, "analista-1": {"C-01"}, "analista-2": {"C-02"}, "custodio-1": {"C-01", "C-02"}, "admin-1": set()}
        self.rol = {"recolector-1": "recolector", "analista-1": "analista", "analista-2": "analista", "custodio-1": "custodio", "admin-1": "administracion"}

    def memoria_de_prueba(self):
        return self.asig

    # ---- eventos, alertas y respuestas ----
    def _evento(self, actor, decision, motivo, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo, "policy_version": "p1"}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    @staticmethod
    def _extra(b):
        return {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion")}

    def _rechazo(self, codigo, motivo, b, alerta=False, **datos):
        actor = b.get("actor")
        cid = self._evento(actor, "deny", motivo, self._extra(b))
        if alerta:
            self._alerta(motivo, actor, b.get("evidence_id"))
        return codigo, {"decision": "deny", "reason_code": motivo, "correlation_id": cid, **datos}

    def _alerta(self, motivo, actor, eid, fuerza=False):
        if fuerza or self.e["unauthorized_alert"] == "required":
            self.alertas.append({"reason_code": motivo, "actor_ref": actor, "evidence_id": eid})

    def _cust(self, actor, accion, eid, motivo, **extra):
        if self.e["access_log"] != "every-access-and-transfer" and accion in ("lectura", "lectura_rechazada"):
            return
        self.n += 1
        previo = self.custodia[-1]["hash"] if self.custodia else ""
        reg = {"i": len(self.custodia), "actor": actor, "accion": accion, "evidence_id": eid, "motivo": motivo, "hora": self.n, **extra}
        reg["prev"] = previo
        reg["hash"] = huella(previo + json.dumps(reg, sort_keys=True)) if self.e["custody_log"] == "append-only-chained" else None
        self.custodia.append(reg)

    # ---- autoridad de sello de tiempo simulada: solo recibe la huella ----
    def _tsa(self, imprint, algoritmo, defecto):
        nonce = secrets.token_hex(4)
        self.tsa_recibido.append({"imprint": imprint, "hash_algorithm": algoritmo, "nonce": nonce})
        sellada = huella("otra-huella") if defecto == "otra_huella" else imprint
        token = hmac.new(self.clave_tsa.encode(), f"{sellada}|{nonce}".encode(), hashlib.sha256).hexdigest()
        return {"imprint": sellada, "nonce": nonce, "token": token}

    def _sello_valido(self, sello, imprint):
        esperado = hmac.new(self.clave_tsa.encode(), f"{sello['imprint']}|{sello['nonce']}".encode(), hashlib.sha256).hexdigest()
        return sello["imprint"] == imprint and hmac.compare_digest(esperado, sello["token"])

    # ---- operaciones ----
    def op_cargar(self, b):
        m, dato = b["manifiesto"], b["dato"]
        if self.e["manifest"] == "complete-utc":
            for campo in OBLIGATORIOS:
                if campo not in m or m[campo] in (None, ""):
                    return self._rechazo(422, "manifiesto_incompleto", b, campo=campo)
            if not str(m["collected_at"]).endswith("Z"):
                return self._rechazo(422, "hora_no_utc", b)
        if self.e["hash_required"]:
            if self.e["hash_algorithm"] in ALG_OK and m.get("hash_algorithm") not in ALG_OK:
                return self._rechazo(422, "algoritmo_no_admitido", b)
            if not m.get("sha256"):
                return self._rechazo(422, "hash_ausente", b)
            if huella(dato) != m["sha256"]:
                return self._rechazo(409, "hash_distinto", b)
        if self.e["manifest_signature"] == "required":
            if not b.get("firma"):
                return self._rechazo(401, "firma_ausente", b)
            clave = self.claves.get(b.get("firmante"))
            if clave is None or not hmac.compare_digest(firma(m, clave), b["firma"]) or b.get("firmante") != m.get("collector_ref"):
                return self._rechazo(401, "firma_invalida", b)
        sello = None
        if self.e["time_stamp"] == "required":
            sello = self._tsa(huella(dato), m.get("hash_algorithm"), b.get("tsa"))
            if not self._sello_valido(sello, huella(dato)):
                return self._rechazo(422, "sello_invalido", b)
        eid = m["evidence_id"]
        self.ev[eid] = {"case": m["case_id"], "original": dato, "sha256": huella(dato), "versiones": [{"v": 1, "meta": dict(m)}], "estado": "registrada",
                        "edad": b.get("edad", 0), "retencion": b.get("retencion_dias", 365), "bloqueo": bool(b.get("bloqueo")), "sello": sello}
        self._cust(b.get("actor"), "carga", eid, b.get("motivo", "carga"))
        self._evento(b.get("actor"), "allow", "cargada")
        return 201, {"decision": "allow", "evidence_id": eid, "sello": bool(sello)}

    def _acceso(self, b, accion):
        """Devuelve None si el actor puede actuar sobre la evidencia, o la respuesta de rechazo."""
        actor, eid = b.get("actor"), b["evidence_id"]
        if self.e["admin_access"] == "separate-from-custody" and self.rol.get(actor) == "administracion":
            self._cust(actor, accion + "_rechazada" if accion == "lectura" else "administracion_rechazada", eid, "administrador_sin_acceso_a_evidencia")
            return self._rechazo(403, "administrador_sin_acceso_a_evidencia", b, alerta=True)
        if self.e["access"] == "case-scoped" and self.ev[eid]["case"] not in self.asig.get(actor, set()):
            self._cust(actor, "lectura_rechazada", eid, "acceso_otro_caso")
            return self._rechazo(403, "acceso_otro_caso", b, alerta=True)
        return None

    def op_leer(self, b):
        r = self._acceso(b, "lectura")
        if r:
            return r
        ev = self.ev[b["evidence_id"]]
        self._cust(b.get("actor"), "lectura", b["evidence_id"], b.get("motivo", "revision"))
        self._evento(b.get("actor"), "allow", "leida")
        return 200, {"decision": "allow", "sha256": ev["sha256"], "version": len(ev["versiones"])}

    def op_modificar(self, b):
        r = self._acceso(b, "modificacion")
        if r:
            return r
        ev = self.ev[b["evidence_id"]]
        if self.e["immutable"]:
            self._cust(b.get("actor"), "modificacion_rechazada", b["evidence_id"], "original_inmutable")
            return self._rechazo(403, "original_inmutable", b, alerta=True)
        ev["original"] = b["dato"]
        ev["sha256"] = huella(b["dato"])
        return 200, {"decision": "allow"}

    def op_corregir_metadatos(self, b):
        r = self._acceso(b, "correccion")
        if r:
            return r
        ev = self.ev[b["evidence_id"]]
        ev["versiones"].append({"v": len(ev["versiones"]) + 1, "meta": b["meta"]})
        self._cust(b.get("actor"), "correccion_de_metadatos", b["evidence_id"], b.get("motivo", "correccion"))
        return 200, {"decision": "allow", "version": len(ev["versiones"])}

    def op_estado(self, b):
        ev = self.ev[b["evidence_id"]]
        return 200, {"sha256": ev["sha256"], "original_intacto": huella(ev["original"]) == ev["sha256"], "estado": ev["estado"], "versiones": len(ev["versiones"])}

    def op_eliminar(self, b):
        r = self._acceso(b, "eliminacion")
        if r:
            return r
        ev = self.ev[b["evidence_id"]]
        if self.e["legal_hold"] == "blocks-delete" and ev["bloqueo"]:
            return self._rechazo(409, "bloqueo_legal", b)
        if self.e["retention"] == "legal-and-case" and ev["edad"] < ev["retencion"]:
            return self._rechazo(409, "retencion_vigente", b)
        ev["estado"] = "eliminada"
        self._cust(b.get("actor"), "disposicion", b["evidence_id"], b.get("motivo", "vencimiento"))
        self._evento(b.get("actor"), "allow", "eliminada")
        return 200, {"decision": "allow", "estado": "eliminada"}

    def op_transferir(self, b):
        eid, actor, destino = b["evidence_id"], b.get("actor"), b["a"]
        ev = self.ev[eid]
        if self.e["access"] == "case-scoped" and ev["case"] not in self.asig.get(destino, set()):
            return self._rechazo(403, "receptor_no_autorizado", b, alerta=True)
        recibido = b.get("dato_recibido", ev["original"])
        if self.e["transfer"] == "receiver-verifies" and huella(recibido) != ev["sha256"]:
            ev["estado"] = "en_disputa"
            self._alerta("transferencia_alterada", actor, eid, fuerza=True)
            self._cust(actor, "transferencia_rechazada", eid, "hash_distinto_en_recepcion", de=actor, a=destino)
            return self._rechazo(409, "hash_distinto_en_recepcion", b)
        self._cust(actor, "transferencia", eid, b.get("motivo", "traspaso"), de=actor, a=destino, acuse=self.e["transfer"] == "receiver-verifies")
        self._evento(actor, "allow", "transferida")
        return 200, {"decision": "allow", "estado": "recibida"}

    def op_registro(self, b):
        return 200, {"registro": self.custodia}

    def op_verificar_registro(self, b):
        if self.e["custody_log"] != "append-only-chained":
            return 200, {"decision": "allow", "cadena": "sin_cadena"}
        previo = ""
        for reg in self.custodia:
            cuerpo = {k: v for k, v in reg.items() if k != "hash"}
            if cuerpo["prev"] != previo or huella(previo + json.dumps(cuerpo, sort_keys=True)) != reg["hash"]:
                return 409, {"decision": "deny", "reason_code": "cadena_rota", "indice": reg["i"]}
            previo = reg["hash"]
        return 200, {"decision": "allow", "cadena": "integra"}

    def op_alterar_registro_por_fuera(self, b):
        """Simula a quien edita el almacenamiento sin pasar por la API."""
        self.custodia[b["indice"]]["motivo"] = "editado"
        return 200, {"decision": "allow"}

    def op_borrar_evento(self, b):
        actor = b.get("actor")
        if self.e["admin_access"] == "separate-from-custody" and self.rol.get(actor) == "administracion":
            return self._rechazo(403, "administrador_sin_acceso_a_evidencia", b, alerta=True)
        if self.e["custody_log"] == "append-only-chained":
            return self._rechazo(403, "registro_solo_agregar", b, alerta=True)
        self.custodia.pop(b["indice"])
        return 200, {"decision": "allow"}

    def op_configurar(self, b):
        actor = b.get("actor")
        if self.e["admin_access"] == "separate-from-custody" and self.rol.get(actor) != "administracion":
            return self._rechazo(403, "custodio_sin_administracion", b)
        self._cust(actor, "configuracion", "plataforma", b.get("motivo", "mantenimiento"))
        return 200, {"decision": "allow"}

    def op_tsa_recibido(self, b):
        return 200, {"recibido": self.tsa_recibido}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "alertas": self.alertas}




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



def manifiesto(eid="EV-01", caso="C-01", dato=DATO, **ovr):
    m = {"evidence_id": eid, "case_id": caso, "sha256": huella(dato), "hash_algorithm": "SHA-256", "origin": "host-lab-01",
         "collector_ref": "recolector-1", "collected_at": "2030-01-01T00:00:00Z", "clock_offset_s": 0}
    for k, v in ovr.items():
        if v is None:
            m.pop(k, None)
        else:
            m[k] = v
    return m


def cargar(s, eid="EV-01", caso="C-01", dato=DATO, firmante="recolector-1", con_firma=True, m=None, **extra):
    m = m if m is not None else manifiesto(eid, caso, dato)
    cuerpo = {"actor": "recolector-1", "manifiesto": m, "dato": dato, "firmante": firmante, **extra}
    if con_firma:
        cuerpo["firma"] = firma(m, s.estado.claves[firmante])
    return s.llamar("cargar", **cuerpo)


def leer(s, actor, eid="EV-01", **extra):
    return s.llamar("leer", actor=actor, evidence_id=eid, **extra)


def crit_v01(cfg):
    def f(s):
        cargar(s)
        c1, _ = leer(s, "analista-1")
        c2, r2 = leer(s, "analista-2")
        return c1 == 200 and c2 == 403 and r2["reason_code"] == "acceso_otro_caso"
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        c1, r1 = cargar(s, "EV-1", m=manifiesto("EV-1", sha256=None))
        c2, r2 = cargar(s, "EV-2", m=manifiesto("EV-2", sha256=huella("otro dato")))
        c3, r3 = cargar(s, "EV-3", m=manifiesto("EV-3", hash_algorithm="MD5"))
        c4, r4 = cargar(s, "EV-4")
        return (c1 == 422 and r1["reason_code"] == "hash_ausente" and c2 == 409 and r2["reason_code"] == "hash_distinto"
                and c3 == 422 and r3["reason_code"] == "algoritmo_no_admitido" and c4 == 201)
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        cargar(s)
        antes = s.llamar("estado", evidence_id="EV-01")[1]["sha256"]
        c1, r1 = s.llamar("modificar", actor="analista-1", evidence_id="EV-01", dato="dato alterado")
        est = s.llamar("estado", evidence_id="EV-01")[1]
        c2, r2 = s.llamar("corregir_metadatos", actor="custodio-1", evidence_id="EV-01", meta={"origin": "host-lab-02"})
        est2 = s.llamar("estado", evidence_id="EV-01")[1]
        return (c1 == 403 and r1["reason_code"] == "original_inmutable" and est["sha256"] == antes and est["original_intacto"]
                and c2 == 200 and r2["version"] == 2 and est2["original_intacto"] and est2["sha256"] == antes)
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        cargar(s, "EV-1", bloqueo=True, edad=400, retencion_dias=365)
        cargar(s, "EV-2", edad=10, retencion_dias=365)
        cargar(s, "EV-3", edad=400, retencion_dias=365)
        c1, r1 = s.llamar("eliminar", actor="custodio-1", evidence_id="EV-1")
        c2, r2 = s.llamar("eliminar", actor="custodio-1", evidence_id="EV-2")
        c3, r3 = s.llamar("eliminar", actor="custodio-1", evidence_id="EV-3")
        disp = [r for r in s.llamar("registro")[1]["registro"] if r["accion"] == "disposicion"]
        return (c1 == 409 and r1["reason_code"] == "bloqueo_legal" and c2 == 409 and r2["reason_code"] == "retencion_vigente"
                and c3 == 200 and len(disp) == 1 and disp[0]["evidence_id"] == "EV-3")
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        cargar(s)
        leer(s, "analista-2", **extra)
        s.llamar("modificar", actor="analista-1", evidence_id="EV-01", dato="x", **extra)
        evs = s.llamar("eventos")[1]["eventos"]
        t = json.dumps(evs) + json.dumps(s.llamar("registro")[1]["registro"])
        rechazos = [e for e in evs if e["decision"] == "deny"]
        return not any(x in t for x in (CRED, TOKEN, SESION)) and len(rechazos) == 2 and all(set(e) <= set(CAMPOS) for e in evs)
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        res = []
        for campo in ("origin", "collector_ref", "clock_offset_s"):
            c, r = cargar(s, "EV-" + campo, m=manifiesto("EV-" + campo, **{campo: None}))
            res.append(c == 422 and r["reason_code"] == "manifiesto_incompleto" and r["campo"] == campo)
        c, r = cargar(s, "EV-L", m=manifiesto("EV-L", collected_at="2030-01-01T00:00:00"))
        res.append(c == 422 and r["reason_code"] == "hora_no_utc")
        c, _ = cargar(s, "EV-OK")
        return all(res) and c == 201
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = cargar(s, "EV-1", con_firma=False)
        c2, r2 = cargar(s, "EV-2", firmante="otra-identidad")
        c3, _ = cargar(s, "EV-3")
        return c1 == 401 and r1["reason_code"] == "firma_ausente" and c2 == 401 and r2["reason_code"] == "firma_invalida" and c3 == 201
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        c1, r1 = cargar(s, "EV-1")
        c2, r2 = cargar(s, "EV-2", tsa="otra_huella")
        recibido = s.llamar("tsa_recibido")[1]["recibido"]
        return (c1 == 201 and r1["sello"] is True and s.estado.ev["EV-1"]["sello"] is not None and c2 == 422 and r2["reason_code"] == "sello_invalido"
                and len(recibido) == 2 and all(set(x) == {"imprint", "hash_algorithm", "nonce"} for x in recibido) and DATO not in json.dumps(recibido))
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        cargar(s)
        leer(s, "analista-1", motivo="revision")
        leer(s, "analista-2", motivo="curiosidad")
        s.llamar("transferir", actor="recolector-1", evidence_id="EV-01", a="custodio-1", motivo="traspaso")
        reg = s.llamar("registro")[1]["registro"]
        acciones = [r["accion"] for r in reg]
        tr = [r for r in reg if r["accion"] == "transferencia"]
        return (acciones == ["carga", "lectura", "lectura_rechazada", "transferencia"] and all(r["actor"] and r["hora"] and r["motivo"] for r in reg)
                and len(tr) == 1 and tr[0]["de"] == "recolector-1" and tr[0]["a"] == "custodio-1")
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        cargar(s)
        leer(s, "analista-1")
        c1, _ = s.llamar("verificar_registro")
        s.llamar("alterar_registro_por_fuera", indice=1)
        c2, r2 = s.llamar("verificar_registro")
        c3, r3 = s.llamar("borrar_evento", actor="custodio-1", indice=0)
        return c1 == 200 and c2 == 409 and r2["reason_code"] == "cadena_rota" and r2["indice"] == 1 and c3 == 403 and r3["reason_code"] == "registro_solo_agregar"
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        cargar(s, "EV-1", edad=400, retencion_dias=365)
        c1, r1 = leer(s, "admin-1", "EV-1")
        c2, r2 = s.llamar("eliminar", actor="admin-1", evidence_id="EV-1")
        c3, r3 = s.llamar("borrar_evento", actor="admin-1", indice=0)
        c4, _ = s.llamar("configurar", actor="admin-1")
        c5, r5 = s.llamar("configurar", actor="custodio-1")
        motivo = "administrador_sin_acceso_a_evidencia"
        return (c1 == 403 and r1["reason_code"] == motivo and c2 == 403 and r2["reason_code"] == motivo and c3 == 403 and r3["reason_code"] == motivo
                and c4 == 200 and c5 == 403 and r5["reason_code"] == "custodio_sin_administracion" and s.llamar("estado", evidence_id="EV-1")[1]["estado"] != "eliminada")
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        cargar(s, "EV-1")
        cargar(s, "EV-2")
        c1, r1 = s.llamar("transferir", actor="recolector-1", evidence_id="EV-1", a="custodio-1")
        c2, r2 = s.llamar("transferir", actor="recolector-1", evidence_id="EV-2", a="custodio-1", dato_recibido=DATO + "x")
        c3, r3 = s.llamar("transferir", actor="recolector-1", evidence_id="EV-1", a="analista-2")
        reg = s.llamar("registro")[1]["registro"]
        acuse = [r for r in reg if r["accion"] == "transferencia"]
        al = [a["reason_code"] for a in s.llamar("eventos")[1]["alertas"]]
        return (c1 == 200 and r1["estado"] == "recibida" and len(acuse) == 1 and acuse[0]["acuse"] is True
                and c2 == 409 and r2["reason_code"] == "hash_distinto_en_recepcion" and s.llamar("estado", evidence_id="EV-2")[1]["estado"] == "en_disputa"
                and "transferencia_alterada" in al and c3 == 403 and r3["reason_code"] == "receptor_no_autorizado")
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        cargar(s)
        leer(s, "analista-2", credencial=CRED)
        s.llamar("modificar", actor="analista-1", evidence_id="EV-01", dato="x")
        leer(s, "analista-1")
        al = s.llamar("eventos")[1]["alertas"]
        return (len(al) == 2 and all(a["evidence_id"] == "EV-01" and a["actor_ref"] for a in al) and CRED not in json.dumps(al)
                and [a["reason_code"] for a in al] == ["acceso_otro_caso", "original_inmutable"])
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "evidence.access", "any")]),
    "V02": (crit_v02, [con(CFG, "evidence.hash_required", False), con(CFG, "evidence.hash_algorithm", "MD5")]),
    "V03": (crit_v03, [con(CFG, "evidence.immutable", False)]),
    "V04": (crit_v04, [con(CFG, "evidence.legal_hold", "ignore"), con(CFG, "evidence.retention", "none")]),
    "V05": (crit_v05, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents")]),
    "V06": (crit_v06, [con(CFG, "evidence.manifest", "optional")]),
    "V07": (crit_v07, [con(CFG, "evidence.manifest_signature", "optional")]),
    "V08": (crit_v08, [con(CFG, "evidence.time_stamp", "none")]),
    "V09": (crit_v09, [con(CFG, "evidence.access_log", "writes-only")]),
    "V10": (crit_v10, [con(CFG, "evidence.custody_log", "mutable")]),
    "V11": (crit_v11, [con(CFG, "evidence.admin_access", "shared")]),
    "V12": (crit_v12, [con(CFG, "evidence.transfer", "none")]),
    "V13": (crit_v13, [con(CFG, "evidence.unauthorized_alert", "none")]),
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
