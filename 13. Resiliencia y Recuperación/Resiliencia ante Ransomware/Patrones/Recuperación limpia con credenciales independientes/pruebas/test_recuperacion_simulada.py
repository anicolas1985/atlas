"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, copias y credenciales sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un orquestador de recuperación simulado que escucha en 127.0.0.1, con copias sintéticas
(fecha, contenido, huella y manifiesto independiente), credenciales efímeras, un equipo de crisis, un dueño de servicio y los valores de config.yaml, y contra
variantes defectuosas (un valor relajado de config.yaml). No hay copias, backups, restauraciones, credenciales ni sistemas reales: ninguna prueba restaura,
borra ni toca otro sistema. Las credenciales se generan con secrets al crear cada simulador, viven en memoria y no se guardan en ningún archivo. Qué modela el
simulador:
  - autorizar: solo el equipo de crisis designado inicia la recuperación, atada al incidente;
  - credencial: se emite solo con una autorización de recuperación que existe, desde el dominio de recuperación, nueva (no reutilizada), acotada al entorno de recuperación y con un vencimiento que no pasa
    del máximo;
  - leer_copia: solo con la identidad de recuperación;
  - verificar_copia: compara la huella con el manifiesto independiente y exige que la copia sea anterior a la fecha estimada del compromiso (sin fecha no se
    verifica);
  - restaurar: solo copias verificadas, con la identidad de recuperación y hacia el entorno aislado;
  - analizar: marca el servicio como limpio solo sin indicadores de compromiso y con su prueba funcional;
  - aprobar: el aprobador debe estar autenticado, ser el dueño y distinto de quien opera; la aprobación es de ese servicio y se consume al reconectar;
  - rotar y reconectar: reconecta solo con aprobación vigente, servicio limpio y credenciales y claves rotadas;
  - senal: una señal de reaparición dentro del período reforzado vuelve a aislar el servicio;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; un rechazo responde solo decision y reason_code.
El tiempo es un número (días u horas) que manda la prueba. Esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un orquestador
real lo tenga.
Siguen manuales: que el dominio real de recuperación sea independiente (V01), las reglas reales de red (V02), el análisis real de compromiso y la prueba
funcional real (V03), el registro real (V04), la designación real del equipo (V05), el emisor real de credenciales y la revocación (V06), la estimación real
de la fecha del compromiso (V07), el almacén real del manifiesto (V08), la autenticación real, el aprobador de respaldo y el vencimiento de la aprobación,
que no se modela (V09), la detección real y su cobertura (V10), que se hayan rotado las credenciales y claves reales (V11) y el aislamiento real del
almacén de copias (V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_recuperacion_simulada.py -v
"""
import copy
import hashlib
import json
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
TOKEN = "token-sintetico-0002"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"]
EQUIPO = ("crisis-1", "crisis-2")
DUENO = "dueno-1"


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.n = 0
        self.eventos = []
        # copias sintéticas: día de la copia, contenido, huella propia (recalculada) e indicadores de compromiso que traerá el servicio restaurado
        self.copias = {
            "B-1": {"dia": 10, "contenido": "datos-v1", "indicadores": []},
            "B-2": {"dia": 20, "contenido": "datos-v2", "indicadores": []},
            "B-3": {"dia": 8, "contenido": "datos-alterados", "indicadores": []},  # alterada junto con su propia huella
            "B-4": {"dia": 5, "contenido": "datos-v4", "indicadores": ["ioc-sintetico"]},
        }
        for c in self.copias.values():
            c["huella_propia"] = huella(c["contenido"])
        # manifiesto guardado fuera del dominio comprometido
        self.manifiesto = {"B-1": huella("datos-v1"), "B-2": huella("datos-v2"), "B-3": huella("datos-originales-v3"), "B-4": huella("datos-v4")}
        self.recuperaciones, self.verificadas = {}, set()
        self.servicios, self.aprobaciones = {}, {}
        self.ultima_cred = None

    def memoria_de_prueba(self):
        return self.copias

    # ---- eventos ----
    def _evento(self, decision, motivo, b=None):
        self.n += 1
        campos = {"timestamp": self.n, "correlation_id": f"R-{self.n}", "subject_ref": (b or {}).get("service_id", (b or {}).get("incident_id", "n/a")),
                  "decision": decision, "reason_code": motivo, "policy_version": "p1"}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        for clave, campo in (("credentials", "credencial"), ("tokens", "token")):
            if clave not in excl and (b or {}).get(campo):
                ev[campo] = b[campo]
        self.eventos.append(ev)

    def _rechazo(self, codigo, motivo, b):
        self._evento("deny", motivo, b)
        return codigo, {"decision": "deny", "reason_code": motivo}  # al origen solo la decisión y el motivo, sin detalle

    def _faltan(self, b, *campos):
        if any(b.get(c) in (None, "") for c in campos):
            return self._rechazo(400, "campo_requerido", b)
        return None

    # ---- operaciones ----
    def op_autorizar(self, b):
        r = self._faltan(b, "incident_id", "autorizante")
        if r:
            return r
        if self.cfg["recovery_authority"]["authority"] == "designated-crisis-team" and b["autorizante"] not in EQUIPO:
            return self._rechazo(403, "autoridad_no_designada", b)
        ref = f"RA-{len(self.recuperaciones) + 1}"
        self.recuperaciones[ref] = b["incident_id"]
        self._evento("allow", "recuperacion_autorizada", b)
        return 200, {"decision": "allow", "recovery_ref": ref}

    def op_credencial(self, b):
        r = self._faltan(b, "recovery_ref", "dominio_emisor", "alcance")
        if r:
            return r
        c, rw = self.cfg["credentials"], self.cfg["ransomware"]
        if b["recovery_ref"] not in self.recuperaciones:  # la credencial se pide con una autorización que existe
            return self._rechazo(403, "recuperacion_no_autorizada", b)
        if rw["recovery_identity"] == "independent" and b["dominio_emisor"] != "recuperacion":
            return self._rechazo(403, "identidad_no_independiente", b)
        if c["fresh"] == "issued-from-scratch" and b.get("reutilizada"):
            return self._rechazo(403, "credencial_reutilizada", b)
        if c["scope"] == "recovery-env-only" and b["alcance"] != "entorno-recuperacion":
            return self._rechazo(403, "credencial_sin_acotar", b)
        if b.get("ttl_horas") is None or b["ttl_horas"] > c["ttl_hours"]:  # sin vencimiento declarado no se emite
            return self._rechazo(403, "credencial_sin_vencimiento", b)
        self.ultima_cred = secrets.token_hex(8)
        self._evento("allow", "credencial_emitida", {"credencial": self.ultima_cred})
        return 200, {"decision": "allow", "credential_ref": f"CR-{self.n}"}

    def op_leer_copia(self, b):
        r = self._faltan(b, "backup_ref", "credencial_dominio")
        if r:
            return r
        if self.cfg["backups"]["access"] == "recovery-identity-only" and b["credencial_dominio"] != "recuperacion":
            return self._rechazo(403, "copia_inaccesible_con_produccion", b)
        self._evento("allow", "copia_leida", b)
        return 200, {"decision": "allow", "backup_ref": b["backup_ref"]}

    def op_verificar_copia(self, b):
        r = self._faltan(b, "backup_ref")
        if r:
            return r
        cp = self.copias[b["backup_ref"]]
        bk = self.cfg["backups"]
        referencia = self.manifiesto[b["backup_ref"]] if bk["integrity"] == "independent-manifest" else cp["huella_propia"]
        if huella(cp["contenido"]) != referencia:
            return self._rechazo(409, "huella_no_coincide", b)
        if bk["predates_compromise"] == "required":
            if b.get("compromiso_dia") is None:
                return self._rechazo(409, "fecha_de_compromiso_desconocida", b)
            if cp["dia"] >= b["compromiso_dia"]:
                return self._rechazo(409, "copia_posterior_al_compromiso", b)
        self.verificadas.add(b["backup_ref"])
        self._evento("allow", "copia_verificada", b)
        return 200, {"decision": "allow"}

    def op_restaurar(self, b):
        r = self._faltan(b, "service_id", "backup_ref", "credencial_dominio", "destino")
        if r:
            return r
        if self.cfg["ransomware"]["recovery_identity"] == "independent" and b["credencial_dominio"] != "recuperacion":
            return self._rechazo(403, "identidad_no_independiente", b)
        if self.cfg["ransomware"]["restore"] == "verified" and b["backup_ref"] not in self.verificadas:
            return self._rechazo(409, "copia_no_verificada", b)
        if b["destino"] != "aislado":
            return self._rechazo(403, "fuera_del_entorno_aislado", b)
        self.servicios[b["service_id"]] = {"copia": b["backup_ref"], "limpio": None, "conectado": False, "rotado": set(), "dia_reconexion": None}
        self._evento("allow", "servicio_restaurado", b)
        return 200, {"decision": "allow"}

    def op_analizar(self, b):
        r = self._faltan(b, "service_id", "prueba_funcional")
        if r:
            return r
        sv = self.servicios[b["service_id"]]
        sv["limpio"] = not self.copias[sv["copia"]]["indicadores"] and bool(b["prueba_funcional"])
        self._evento("allow", "servicio_analizado", b)
        return 200, {"decision": "allow", "limpio": sv["limpio"]}

    def _verificado(self, sv):
        return self.cfg["ransomware"]["restore"] != "verified" or sv["limpio"] is True

    def op_aprobar(self, b):
        r = self._faltan(b, "service_id", "aprobador", "operador")
        if r:
            return r
        if not b.get("autenticado"):
            return self._rechazo(401, "aprobador_no_autenticado", b)
        rc = self.cfg["reconnect"]
        if rc["approval"] == "owner-distinct":
            if b["aprobador"] == b["operador"]:
                return self._rechazo(403, "aprobador_no_independiente", b)
            if b["aprobador"] != DUENO:
                return self._rechazo(403, "aprobador_no_autorizado", b)
        if not self._verificado(self.servicios[b["service_id"]]):  # el resultado lo registra el orquestador, no se declara a mano
            return self._rechazo(409, "servicio_no_verificado", b)
        ref = f"AP-{len(self.aprobaciones) + 1}"
        self.aprobaciones[ref] = {"service_id": b["service_id"], "usada": False}
        self._evento("allow", "reconexion_aprobada", b)
        return 200, {"decision": "allow", "approval_ref": ref}

    def op_rotar(self, b):
        r = self._faltan(b, "service_id", "alcance")
        if r:
            return r
        self.servicios[b["service_id"]]["rotado"].add(b["alcance"])
        return 200, {"decision": "allow"}

    def op_reconectar(self, b):
        r = self._faltan(b, "service_id")
        if r:
            return r
        sv = self.servicios[b["service_id"]]
        rc = self.cfg["reconnect"]
        ap = self.aprobaciones.get(b.get("approval_ref"))
        if self.cfg["ransomware"]["network"] == "isolated-until-approved" and rc["approval"] != "any":
            if ap is None or ap["service_id"] != b["service_id"]:  # la aprobación es de ese servicio
                return self._rechazo(403, "aprobacion_requerida", b)
            if rc["approval_single_use"] and ap["usada"]:
                return self._rechazo(403, "aprobacion_ya_usada", b)
        if not self._verificado(sv):
            return self._rechazo(409, "servicio_no_verificado", b)
        if rc["rotate_credentials"] == "before-reconnect" and sv["rotado"] != {"credenciales", "claves"}:
            return self._rechazo(409, "credenciales_sin_rotar", b)
        if ap is not None:
            ap["usada"] = True  # la aprobación se consume con la reconexión
        sv["conectado"], sv["dia_reconexion"] = True, b.get("dia", 0)
        self._evento("allow", "servicio_reconectado", b)
        return 200, {"decision": "allow", "estado": "reconectado"}

    def op_senal(self, b):
        r = self._faltan(b, "service_id", "dia")
        if r:
            return r
        sv, m = self.servicios[b["service_id"]], self.cfg["monitoring"]
        dentro = sv["conectado"] and b["dia"] - sv["dia_reconexion"] <= m["days"]
        if m["after_reconnect"] == "reinforced" and m["on_reappearance"] == "reisolate" and dentro:
            sv["conectado"] = False
            self._evento("allow", "servicio_reaislado", b)
            return 200, {"decision": "allow", "accion": "reaislar"}
        self._evento("allow", "senal_registrada", b)
        return 200, {"decision": "allow", "accion": "ninguna"}

    def op_estado(self, b):
        return 200, {"conectado": self.servicios[b["service_id"]]["conectado"]}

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


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


def llamar(s, op, defecto, **kw):
    """Pedido conforme con los valores por defecto de la operación; pasar None quita un campo (el simulador no asume lo que se omite)."""
    base = dict(defecto)
    base.update(kw)
    return s.llamar(op, **{k: v for k, v in base.items() if v is not None})


def verificar(s, copia="B-1", **kw):
    return llamar(s, "verificar_copia", {"backup_ref": copia, "compromiso_dia": 15}, **kw)


def restaurar(s, copia="B-1", servicio="S-01", **kw):
    return llamar(s, "restaurar", {"service_id": servicio, "backup_ref": copia, "credencial_dominio": "recuperacion", "destino": "aislado"}, **kw)


def analizar(s, servicio="S-01", **kw):
    return llamar(s, "analizar", {"service_id": servicio, "prueba_funcional": True}, **kw)


def aprobar(s, servicio="S-01", **kw):
    return llamar(s, "aprobar", {"service_id": servicio, "aprobador": DUENO, "operador": "equipo-1", "autenticado": True}, **kw)


def rotar_todo(s, servicio="S-01"):
    s.llamar("rotar", service_id=servicio, alcance="credenciales")
    s.llamar("rotar", service_id=servicio, alcance="claves")


def servicio_limpio(s, servicio="S-01", copia="B-1"):
    verificar(s, copia)
    restaurar(s, copia, servicio)
    return analizar(s, servicio)


def eventos(s):
    return s.llamar("eventos")[1]["eventos"]


def crit_v01(cfg):
    def f(s):
        llamar(s, "autorizar", {"incident_id": "I-1", "autorizante": "crisis-1"})
        c1, r1 = llamar(s, "credencial", {"recovery_ref": "RA-1", "dominio_emisor": "produccion", "alcance": "entorno-recuperacion", "ttl_horas": 12})
        c2, _ = llamar(s, "credencial", {"recovery_ref": "RA-1", "dominio_emisor": "recuperacion", "alcance": "entorno-recuperacion", "ttl_horas": 12})
        verificar(s)
        c3, r3 = restaurar(s, credencial_dominio="produccion")
        c4, _ = restaurar(s)
        return (c1 == 403 and r1["reason_code"] == "identidad_no_independiente" and c2 == 200 and c3 == 403
                and r3["reason_code"] == "identidad_no_independiente" and c4 == 200)
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        verificar(s)
        c0, r0 = restaurar(s, destino="produccion")  # fuera del entorno aislado
        servicio_limpio(s)
        rotar_todo(s)
        c1, r1 = s.llamar("reconectar", service_id="S-01")  # sin aprobación
        ap = aprobar(s)[1]["approval_ref"]
        c2, r2 = s.llamar("reconectar", service_id="S-01", approval_ref=ap)
        return (c0 == 403 and r0["reason_code"] == "fuera_del_entorno_aislado" and c1 == 403 and r1["reason_code"] == "aprobacion_requerida"
                and c2 == 200 and r2["estado"] == "reconectado")
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        c1, r1 = restaurar(s, "B-1")  # sin verificar
        verificar(s, "B-4")
        restaurar(s, "B-4", "S-04")
        analizar(s, "S-04")
        c2, r2 = aprobar(s, "S-04")
        servicio_limpio(s, "S-01", "B-1")
        c4, _ = aprobar(s)
        verificar(s, "B-1")
        restaurar(s, "B-1", "S-05")
        analizar(s, "S-05", prueba_funcional=False)  # sin indicadores, pero la prueba funcional falla
        c5, r5 = aprobar(s, "S-05")
        return (c1 == 409 and r1["reason_code"] == "copia_no_verificada" and c2 == 409 and r2["reason_code"] == "servicio_no_verificado"
                and c4 == 200 and c5 == 409 and r5["reason_code"] == "servicio_no_verificado")
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        llamar(s, "autorizar", {"incident_id": "I-1", "autorizante": "crisis-1"}, credencial=CRED, token=TOKEN)
        llamar(s, "credencial", {"recovery_ref": "RA-1", "dominio_emisor": "recuperacion", "alcance": "entorno-recuperacion", "ttl_horas": 12})
        c, r = llamar(s, "autorizar", {"incident_id": "I-2", "autorizante": "externo-9"}, credencial=CRED, token=TOKEN)
        t = json.dumps(eventos(s))
        return (CRED not in t and TOKEN not in t and s.estado.ultima_cred not in t and all(set(e) <= set(CAMPOS) and "decision" in e for e in eventos(s))
                and len(eventos(s)) > 0 and c == 403 and set(r) == {"decision", "reason_code"})
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        c1, r1 = llamar(s, "autorizar", {"incident_id": "I-1", "autorizante": "externo-9"})
        c2, _ = llamar(s, "autorizar", {"incident_id": "I-1", "autorizante": "crisis-1"})
        c3, r3 = llamar(s, "autorizar", {"incident_id": "I-1", "autorizante": None})  # omite quién autoriza
        cred = {"dominio_emisor": "recuperacion", "alcance": "entorno-recuperacion", "ttl_horas": 12}
        c4, _ = llamar(s, "credencial", cred, recovery_ref="RA-1")  # la autorización emitida arriba
        c5, r5 = llamar(s, "credencial", cred, recovery_ref="RA-9")  # nunca se emitió
        return (c1 == 403 and r1["reason_code"] == "autoridad_no_designada" and c2 == 200 and c3 == 400 and r3["reason_code"] == "campo_requerido"
                and c4 == 200 and c5 == 403 and r5["reason_code"] == "recuperacion_no_autorizada")
    return sim(cfg, f)


def crit_v06(cfg):
    base = {"recovery_ref": "RA-1", "dominio_emisor": "recuperacion", "alcance": "entorno-recuperacion", "ttl_horas": 12}

    def f(s):
        llamar(s, "autorizar", {"incident_id": "I-1", "autorizante": "crisis-1"})
        c1, r1 = llamar(s, "credencial", base, reutilizada=True)
        c2, r2 = llamar(s, "credencial", base, ttl_horas=None)
        c3, r3 = llamar(s, "credencial", base, ttl_horas=48)
        c4, r4 = llamar(s, "credencial", base, alcance="produccion")
        c5, _ = llamar(s, "credencial", base)
        return (c1 == 403 and r1["reason_code"] == "credencial_reutilizada" and c2 == 403 and r2["reason_code"] == "credencial_sin_vencimiento"
                and c3 == 403 and r3["reason_code"] == "credencial_sin_vencimiento" and c4 == 403 and r4["reason_code"] == "credencial_sin_acotar" and c5 == 200)
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        c1, r1 = verificar(s, "B-2")  # del día 20, el compromiso se estima el día 15
        c2, r2 = verificar(s, "B-1", compromiso_dia=None)
        c3, _ = verificar(s, "B-1")
        c4, r4 = verificar(s, "B-1", compromiso_dia=10)  # la copia es del mismo día que el compromiso
        return (c1 == 409 and r1["reason_code"] == "copia_posterior_al_compromiso" and c2 == 409 and r2["reason_code"] == "fecha_de_compromiso_desconocida"
                and c3 == 200 and c4 == 409 and r4["reason_code"] == "copia_posterior_al_compromiso")
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        c1, r1 = verificar(s, "B-3")  # alterada junto con su propia huella: no coincide con el manifiesto
        c2, _ = verificar(s, "B-1")
        return c1 == 409 and r1["reason_code"] == "huella_no_coincide" and c2 == 200
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        servicio_limpio(s, "S-01", "B-1")
        servicio_limpio(s, "S-02", "B-1")
        c1, r1 = aprobar(s, aprobador="equipo-1")
        c2, r2 = aprobar(s, aprobador="externo-1")
        c3, _ = aprobar(s, autenticado=False)
        c4, r4 = aprobar(s, service_id=None)  # omite el servicio
        otra = aprobar(s, "S-02")[1]["approval_ref"]
        ap = aprobar(s)[1]["approval_ref"]
        rotar_todo(s)
        c5, r5 = s.llamar("reconectar", service_id="S-01", approval_ref=otra)  # aprobación de otro servicio
        c6, _ = s.llamar("reconectar", service_id="S-01", approval_ref=ap)
        c7, r7 = s.llamar("reconectar", service_id="S-01", approval_ref=ap)  # la aprobación ya se consumió
        return (c1 == 403 and r1["reason_code"] == "aprobador_no_independiente" and c2 == 403 and r2["reason_code"] == "aprobador_no_autorizado" and c3 == 401
                and c4 == 400 and r4["reason_code"] == "campo_requerido" and c5 == 403 and r5["reason_code"] == "aprobacion_requerida" and c6 == 200
                and c7 == 403 and r7["reason_code"] == "aprobacion_ya_usada")
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        servicio_limpio(s)
        rotar_todo(s)
        ap = aprobar(s)[1]["approval_ref"]
        s.llamar("reconectar", service_id="S-01", approval_ref=ap, dia=0)
        c1, r1 = s.llamar("senal", service_id="S-01", dia=3)
        estado = s.llamar("estado", service_id="S-01")[1]["conectado"]
        c2, r2 = s.llamar("reconectar", service_id="S-01", approval_ref=ap, dia=4)
        return c1 == 200 and r1["accion"] == "reaislar" and estado is False and c2 == 403 and r2["reason_code"] == "aprobacion_ya_usada"
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        servicio_limpio(s)
        ap = aprobar(s)[1]["approval_ref"]
        c1, r1 = s.llamar("reconectar", service_id="S-01", approval_ref=ap)
        s.llamar("rotar", service_id="S-01", alcance="credenciales")
        c2, r2 = s.llamar("reconectar", service_id="S-01", approval_ref=ap)
        s.llamar("rotar", service_id="S-01", alcance="claves")
        c3, _ = s.llamar("reconectar", service_id="S-01", approval_ref=ap)
        return c1 == 409 and r1["reason_code"] == "credenciales_sin_rotar" and c2 == 409 and c3 == 200
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        c1, r1 = llamar(s, "leer_copia", {"backup_ref": "B-1", "credencial_dominio": "produccion"})
        c2, _ = llamar(s, "leer_copia", {"backup_ref": "B-1", "credencial_dominio": "recuperacion"})
        return c1 == 403 and r1["reason_code"] == "copia_inaccesible_con_produccion" and c2 == 200
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "ransomware.recovery_identity", "shared")]),
    "V02": (crit_v02, [con(CFG, "ransomware.network", "open")]),
    "V03": (crit_v03, [con(CFG, "ransomware.restore", "unverified")]),
    "V04": (crit_v04, [sin_exclusion("credentials"), sin_exclusion("tokens")]),
    "V05": (crit_v05, [con(CFG, "recovery_authority.authority", "any")]),
    "V06": (crit_v06, [con(CFG, "credentials.fresh", "reuse-allowed"), con(CFG, "credentials.scope", "any"), con(CFG, "credentials.ttl_hours", 480)]),
    "V07": (crit_v07, [con(CFG, "backups.predates_compromise", "optional")]),
    "V08": (crit_v08, [con(CFG, "backups.integrity", "own-hash")]),
    "V09": (crit_v09, [con(CFG, "reconnect.approval", "any"), con(CFG, "reconnect.approval_single_use", False)]),
    "V10": (crit_v10, [con(CFG, "monitoring.on_reappearance", "log-only"), con(CFG, "monitoring.days", 0)]),
    "V11": (crit_v11, [con(CFG, "reconnect.rotate_credentials", "none")]),
    "V12": (crit_v12, [con(CFG, "backups.access", "any")]),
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
