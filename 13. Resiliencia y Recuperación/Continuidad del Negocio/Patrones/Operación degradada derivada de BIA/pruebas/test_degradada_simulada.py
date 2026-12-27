"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un coordinador de continuidad simulado que escucha en 127.0.0.1, con un análisis
de impacto (BIA) sintético, un procedimiento con su versión y su huella, una autoridad de activación, un registro manual de transacciones y los valores
de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay procesos, sistemas, personas ni registros reales: ninguna prueba
toca otro sistema. Todo vive en memoria. Qué modela el simulador:
  - declarar: acepta la declaración solo del dueño del proceso, autenticado, con un análisis aprobado y revisado dentro del plazo y una dependencia que
    figura en él; marca si la duración esperada supera el RTO;
  - autorizar: solo la autoridad designada o su sucesor, y solo si la declaración cumple el criterio; la autorización queda atada al proceso;
  - activar: exige una autorización de ese proceso, que se consume, un procedimiento cuya huella coincide con la aprobada y cuyo último ejercicio es de
    la versión vigente y no es más viejo que el máximo;
  - operar: solo las funciones de la operación mínima del BIA, cada una con un control alternativo;
  - registrar y conciliar: anota cada transacción con número consecutivo y detecta las diferencias contra el sistema principal;
  - transcurrido: escala al superar el MTD del BIA;
  - aprobar_cierre y cerrar: el cierre exige conciliar sin diferencias y una aprobación del dueño, distinta de quien operó, de ese proceso y de un solo uso;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; un rechazo responde solo decision y reason_code.
El tiempo es un número (meses u horas) que manda la prueba. Esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un
coordinador real lo tenga.
Siguen manuales: que el BIA real refleje el proceso (V01 y V09), el ejercicio real y su resultado (V02), el formato real del registro manual (V03), el
registro real y su protección (V04), la designación real de la autoridad (V05), la estimación real de la duración (V06), que el control alternativo
compense al que falta (V07), quién recibe el escalamiento (V08), el control de cambios real del procedimiento (V10), la autenticación real (V11) y la
resolución real de diferencias y el vencimiento de la aprobación, que no se modela (V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_degradada_simulada.py -v
"""
import copy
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

CRED = "s3cr3t-sintetico-0001"
TOKEN = "token-sintetico-0002"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"]
AUTORIDADES = ("autoridad-1", "sucesor-1")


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
        self.bia = {
            "P-01": {"dueno": "dueno-1", "dependencias": ["sistema-cobro"], "rto_h": 4, "mtd_h": 24, "aprobado_por": "dueno-1", "revisado_mes": 0,
                     "operacion_minima": ["cobro-manual"], "plan": "PL-01"},
            "P-02": {"dueno": "dueno-2", "dependencias": ["sistema-nomina"], "rto_h": 8, "mtd_h": 48, "aprobado_por": None, "revisado_mes": 0,
                     "operacion_minima": ["pago-manual"], "plan": "PL-02"},
        }
        self.proc = {p: {"version": 3, "huella": huella(f"{p}-v3"), "huella_aprobada": huella(f"{p}-v3"), "ejercitado_version": 3, "ejercitado_mes": 0}
                     for p in ("PL-01", "PL-02")}
        self.decls, self.activaciones, self.aprobaciones = {}, {}, {}
        self.modo, self.registro, self.conciliado = {}, {}, {}

    def memoria_de_prueba(self):
        return self.bia

    # ---- eventos ----
    def _evento(self, decision, motivo, b=None):
        self.n += 1
        campos = {"timestamp": self.n, "correlation_id": f"R-{self.n}", "subject_ref": (b or {}).get("process_id", "n/a"), "decision": decision,
                  "reason_code": motivo, "policy_version": "p1"}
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

    def _modo_activo(self, b):
        if b["process_id"] not in self.modo:
            return self._rechazo(409, "modo_no_activo", b)
        return None

    # ---- operaciones ----
    def op_declarar(self, b):
        r = self._faltan(b, "process_id", "declarante", "dependency", "duracion_esperada_h", "mes")
        if r:
            return r
        if not b.get("autenticado"):
            return self._rechazo(401, "declarante_no_autenticado", b)
        bia = self.bia.get(b["process_id"])
        if bia is None:
            return self._rechazo(404, "proceso_desconocido", b)
        c, a = self.cfg["continuity"], self.cfg["activation"]
        if c["rto"] == "approved-by-BIA" and bia["aprobado_por"] is None:
            return self._rechazo(409, "bia_sin_aprobar", b)
        if a["declarant"] == "process-owner" and b["declarante"] != bia["dueno"]:
            return self._rechazo(403, "declarante_no_autorizado", b)
        if b["mes"] - bia["revisado_mes"] > c["bia_review_months"]:
            return self._rechazo(409, "bia_vencido", b)
        if c["dependencies"] == "identified-in-BIA" and b["dependency"] not in bia["dependencias"]:
            return self._rechazo(409, "dependencia_no_identificada", b)
        cumple = b["duracion_esperada_h"] > bia["rto_h"] if a["criterion"] == "expected-outage-exceeds-rto" else True
        ref = f"D-{len(self.decls) + 1}"
        self.decls[ref] = {"process_id": b["process_id"], "cumple": cumple}
        self._evento("allow", "declaracion_recibida", b)
        return 200, {"decision": "allow", "declaration_ref": ref, "criterio_cumplido": cumple}

    def op_autorizar(self, b):
        r = self._faltan(b, "declaration_ref", "process_id", "autoridad")
        if r:
            return r
        d = self.decls.get(b["declaration_ref"])
        if d is None or d["process_id"] != b["process_id"]:  # la autorización es de esa declaración y de ese proceso
            return self._rechazo(403, "autorizacion_no_aplica", b)
        if self.cfg["activation"]["authority"] == "designated-with-successor" and b["autoridad"] not in AUTORIDADES:
            return self._rechazo(403, "autoridad_no_designada", b)
        if not d["cumple"]:
            return self._rechazo(409, "criterio_no_cumplido", b)
        ref = f"AC-{len(self.activaciones) + 1}"
        self.activaciones[ref] = {"process_id": b["process_id"], "usada": False}
        self._evento("allow", "activacion_autorizada", b)
        return 200, {"decision": "allow", "activation_ref": ref}

    def op_activar(self, b):
        r = self._faltan(b, "activation_ref", "process_id", "plan_ref", "mes")
        if r:
            return r
        a = self.activaciones.get(b["activation_ref"])
        if a is None or a["process_id"] != b["process_id"]:
            return self._rechazo(403, "autorizacion_no_aplica", b)
        if a["usada"]:
            return self._rechazo(409, "activacion_ya_usada", b)
        p = self.proc[b["plan_ref"]]
        if self.cfg["procedure"]["integrity"] == "approved-version" and p["huella"] != p["huella_aprobada"]:
            return self._rechazo(409, "procedimiento_no_aprobado", b)
        c = self.cfg["continuity"]
        if c["fallback"] == "exercised" and (p["ejercitado_version"] != p["version"] or b["mes"] - p["ejercitado_mes"] > c["exercise_max_age_months"]):
            return self._rechazo(409, "procedimiento_no_ejercitado", b)
        a["usada"] = True
        self.modo[b["process_id"]] = True
        self._evento("allow", "modo_degradado_activado", b)
        return 200, {"decision": "allow", "mode": "degraded"}

    def op_operar(self, b):
        r = self._faltan(b, "process_id", "funcion")
        if r:
            return r
        r = self._modo_activo(b)
        if r:
            return r
        d = self.cfg["degraded_mode"]
        if d["scope"] == "minimum-operations" and b["funcion"] not in self.bia[b["process_id"]]["operacion_minima"]:
            return self._rechazo(403, "funcion_fuera_de_la_operacion_minima", b)
        if d["alternative_controls"] == "required" and not b.get("control_alterno"):
            return self._rechazo(409, "control_alterno_requerido", b)
        self._evento("allow", "funcion_realizada", b)
        return 200, {"decision": "allow"}

    def op_registrar(self, b):
        r = self._faltan(b, "process_id", "transaction_ref", "operador")
        if r:
            return r
        r = self._modo_activo(b)
        if r:
            return r
        reg = self.registro.setdefault(b["process_id"], [])
        if self.cfg["continuity"]["log"] == "required":
            reg.append({"n": len(reg) + 1, "ref": b["transaction_ref"], "operador": b["operador"], "hora": self.n + 1})
        self._evento("allow", "transaccion_anotada", b)
        return 200, {"decision": "allow", "n": len(reg)}

    def op_conciliar(self, b):
        r = self._faltan(b, "process_id", "refs_sistema")
        if r:
            return r
        anotadas = [e["ref"] for e in self.registro.get(b["process_id"], [])]
        faltan = sorted(set(b["refs_sistema"]) - set(anotadas))
        sobran = sorted(set(anotadas) - set(b["refs_sistema"]))
        duplicadas = sorted({x for x in anotadas if anotadas.count(x) > 1})
        dif = len(faltan) + len(sobran) + len(duplicadas)
        self.conciliado[b["process_id"]] = dif == 0
        self._evento("allow", "conciliacion", b)
        return 200, {"decision": "allow", "diferencias": dif, "faltan": faltan, "sobran": sobran, "duplicadas": duplicadas, "conciliado": dif == 0}

    def op_registro(self, b):
        return 200, {"registro": self.registro.get(b["process_id"], [])}

    def op_transcurrido(self, b):
        r = self._faltan(b, "process_id", "horas")
        if r:
            return r
        r = self._modo_activo(b)
        if r:
            return r
        if self.cfg["degraded_mode"]["on_exceed"] == "escalate" and b["horas"] > self.bia[b["process_id"]]["mtd_h"]:
            self._evento("escalate", "tope_excedido", b)
            return 202, {"decision": "escalate", "reason_code": "tope_excedido"}
        self._evento("allow", "dentro_del_mtd", b)
        return 200, {"decision": "allow"}

    def op_aprobar_cierre(self, b):
        r = self._faltan(b, "process_id", "aprobador", "operador")
        if r:
            return r
        if not b.get("autenticado"):
            return self._rechazo(401, "aprobador_no_autenticado", b)
        if self.cfg["close"]["approval"] == "process-owner-distinct":
            if b["aprobador"] == b["operador"]:
                return self._rechazo(403, "aprobador_no_independiente", b)
            if b["aprobador"] != self.bia[b["process_id"]]["dueno"]:
                return self._rechazo(403, "aprobador_no_autorizado", b)
        ref = f"AP-{len(self.aprobaciones) + 1}"
        self.aprobaciones[ref] = {"process_id": b["process_id"], "usada": False}
        return 200, {"decision": "allow", "approval_ref": ref}

    def op_cerrar(self, b):
        r = self._faltan(b, "process_id")
        if r:
            return r
        cl = self.cfg["close"]
        ap = self.aprobaciones.get(b.get("approval_ref"))
        if cl["approval"] != "any":
            if ap is None or ap["process_id"] != b["process_id"]:  # la aprobación es de ese proceso
                return self._rechazo(403, "aprobacion_requerida", b)
            if cl["approval_single_use"] and ap["usada"]:
                return self._rechazo(403, "aprobacion_ya_usada", b)
        if cl["reconciliation"] == "required" and not self.conciliado.get(b["process_id"]):
            return self._rechazo(409, "diferencias_sin_resolver", b)
        if ap is not None:
            ap["usada"] = True  # la aprobación se consume con el cierre
        self.modo.pop(b["process_id"], None)
        self._evento("allow", "modo_degradado_cerrado", b)
        return 200, {"decision": "allow", "estado": "cerrado"}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos}

    # ---- ayudas de la prueba: preparan el estado, no son parte del patrón ----
    def op_alterar_procedimiento(self, b):
        self.proc[b["plan_ref"]]["huella"] = huella("alterado")
        return 200, {}

    def op_revertir_procedimiento(self, b):
        p = self.proc[b["plan_ref"]]
        p["huella"] = p["huella_aprobada"]
        return 200, {}

    def op_nueva_version(self, b):
        p = self.proc[b["plan_ref"]]
        p["version"] += 1
        p["huella"] = p["huella_aprobada"] = huella(f"{b['plan_ref']}-v{p['version']}")
        return 200, {}

    def op_ejercitar(self, b):
        p = self.proc[b["plan_ref"]]
        p["ejercitado_version"], p["ejercitado_mes"] = p["version"], b["mes"]
        return 200, {}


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


def declarar(s, **kw):
    """Pedido conforme: dueño autenticado, dependencia del BIA y duración mayor que el RTO (el simulador no asume lo que se omite)."""
    base = {"process_id": "P-01", "declarante": "dueno-1", "autenticado": True, "dependency": "sistema-cobro", "duracion_esperada_h": 6, "mes": 3}
    base.update({k: v for k, v in kw.items() if v is not None})
    base.update({k: None for k, v in kw.items() if v is None})
    return s.llamar("declarar", **{k: v for k, v in base.items() if v is not None})


def autorizada(s, pid="P-01", **kw):
    ref = declarar(s, process_id=pid, **kw)[1]["declaration_ref"]
    return s.llamar("autorizar", declaration_ref=ref, process_id=pid, autoridad="autoridad-1")[1]["activation_ref"]


def activada(s, pid="P-01", plan="PL-01"):
    ref = autorizada(s, pid)
    return s.llamar("activar", activation_ref=ref, process_id=pid, plan_ref=plan, mes=3)


def eventos(s):
    return s.llamar("eventos")[1]["eventos"]


def crit_v01(cfg):
    def f(s):
        c1, r1 = declarar(s, process_id="P-02", declarante="dueno-2", dependency="sistema-nomina")  # análisis sin aprobar
        c2, r2 = declarar(s, dependency="sistema-desconocido")
        c3, r3 = declarar(s)
        return (c1 == 409 and r1["reason_code"] == "bia_sin_aprobar" and c2 == 409 and r2["reason_code"] == "dependencia_no_identificada"
                and c3 == 200 and r3["criterio_cumplido"] is True)
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        ref = autorizada(s)
        s.llamar("nueva_version", plan_ref="PL-01")  # versión nueva, aún sin ejercicio
        c1, r1 = s.llamar("activar", activation_ref=ref, process_id="P-01", plan_ref="PL-01", mes=3)
        s.llamar("ejercitar", plan_ref="PL-01", mes=3)
        c2, _ = s.llamar("activar", activation_ref=ref, process_id="P-01", plan_ref="PL-01", mes=3)
        ref2 = autorizada(s)
        c3, r3 = s.llamar("activar", activation_ref=ref2, process_id="P-01", plan_ref="PL-01", mes=16)  # el último ejercicio es de hace 13 meses
        return (c1 == 409 and r1["reason_code"] == "procedimiento_no_ejercitado" and c2 == 200
                and c3 == 409 and r3["reason_code"] == "procedimiento_no_ejercitado")
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        activada(s)
        for t in ("T-1", "T-2", "T-3"):
            s.llamar("registrar", process_id="P-01", transaction_ref=t, operador="equipo-1")
        reg = s.llamar("registro", process_id="P-01")[1]["registro"]
        c1, r1 = s.llamar("conciliar", process_id="P-01", refs_sistema=["T-1", "T-2", "T-3", "T-4"])  # T-4 nunca se anotó
        c2, r2 = s.llamar("conciliar", process_id="P-01", refs_sistema=["T-1", "T-2", "T-3"])
        c3, r3 = s.llamar("conciliar", process_id="P-01", refs_sistema=["T-1", "T-2"])  # T-3 se anotó y el sistema principal no la tiene
        s.llamar("registrar", process_id="P-01", transaction_ref="T-2", operador="equipo-1")  # T-2 anotada dos veces
        c4, r4 = s.llamar("conciliar", process_id="P-01", refs_sistema=["T-1", "T-2", "T-3"])
        return ([e["n"] for e in reg] == [1, 2, 3] and all(e["operador"] == "equipo-1" and e["hora"] for e in reg)
                and r1["diferencias"] == 1 and r1["faltan"] == ["T-4"] and r2["diferencias"] == 0 and r2["conciliado"] is True
                and r3["diferencias"] == 1 and r3["sobran"] == ["T-3"] and r3["conciliado"] is False
                and r4["diferencias"] == 1 and r4["duplicadas"] == ["T-2"] and r4["conciliado"] is False)
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        declarar(s, credencial=CRED, token=TOKEN)
        activada(s)
        s.llamar("registrar", process_id="P-01", transaction_ref="T-1", operador="equipo-1", credencial=CRED, token=TOKEN)
        c, r = declarar(s, dependency="sistema-desconocido", credencial=CRED)
        t = json.dumps(eventos(s))
        return (CRED not in t and TOKEN not in t and all(set(e) <= set(CAMPOS) and "decision" in e for e in eventos(s)) and len(eventos(s)) > 0
                and c == 409 and set(r) == {"decision", "reason_code"})
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        ref = declarar(s)[1]["declaration_ref"]
        c1, r1 = s.llamar("autorizar", declaration_ref=ref, process_id="P-01", autoridad="usuario-9")
        c2, _ = s.llamar("autorizar", declaration_ref=ref, process_id="P-01", autoridad="autoridad-1")
        c3, _ = s.llamar("autorizar", declaration_ref=ref, process_id="P-01", autoridad="sucesor-1")
        c4, r4 = s.llamar("autorizar", declaration_ref=ref, process_id="P-01")  # omite quién autoriza
        c5, r5 = s.llamar("autorizar", declaration_ref=ref, process_id="P-02", autoridad="autoridad-1")  # la declaración es de P-01
        act = s.llamar("autorizar", declaration_ref=ref, process_id="P-01", autoridad="autoridad-1")[1]["activation_ref"]
        c6, r6 = s.llamar("activar", activation_ref=act, process_id="P-02", plan_ref="PL-02", mes=3)  # la autorización es de P-01
        c7, _ = s.llamar("activar", activation_ref=act, process_id="P-01", plan_ref="PL-01", mes=3)
        c8, r8 = s.llamar("activar", activation_ref=act, process_id="P-01", plan_ref="PL-01", mes=3)  # ya se consumió
        return (c1 == 403 and r1["reason_code"] == "autoridad_no_designada" and c2 == 200 and c3 == 200 and c4 == 400 and r4["reason_code"] == "campo_requerido"
                and c5 == 403 and r5["reason_code"] == "autorizacion_no_aplica" and c6 == 403 and r6["reason_code"] == "autorizacion_no_aplica"
                and c7 == 200 and c8 == 409 and r8["reason_code"] == "activacion_ya_usada")
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        corta = declarar(s, duracion_esperada_h=2)[1]["declaration_ref"]
        igual = declarar(s, duracion_esperada_h=4)[1]["declaration_ref"]  # igual al RTO: no lo supera
        larga = declarar(s, duracion_esperada_h=6)[1]["declaration_ref"]
        c1, r1 = s.llamar("autorizar", declaration_ref=corta, process_id="P-01", autoridad="autoridad-1")
        c2, _ = s.llamar("autorizar", declaration_ref=igual, process_id="P-01", autoridad="autoridad-1")
        c3, _ = s.llamar("autorizar", declaration_ref=larga, process_id="P-01", autoridad="autoridad-1")
        c4, r4 = declarar(s, duracion_esperada_h=None)  # omite la duración
        return (c1 == 409 and r1["reason_code"] == "criterio_no_cumplido" and c2 == 409 and c3 == 200 and c4 == 400 and r4["reason_code"] == "campo_requerido")
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        activada(s)
        c1, r1 = s.llamar("operar", process_id="P-01", funcion="emitir-credito", control_alterno="doble-firma")
        c2, r2 = s.llamar("operar", process_id="P-01", funcion="cobro-manual")
        c3, _ = s.llamar("operar", process_id="P-01", funcion="cobro-manual", control_alterno="doble-firma")
        return (c1 == 403 and r1["reason_code"] == "funcion_fuera_de_la_operacion_minima" and c2 == 409 and r2["reason_code"] == "control_alterno_requerido" and c3 == 200)
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        activada(s)
        c1, _ = s.llamar("transcurrido", process_id="P-01", horas=10)
        c2, r2 = s.llamar("transcurrido", process_id="P-01", horas=30)
        c3, _ = s.llamar("transcurrido", process_id="P-01", horas=24)  # igual al MTD: no lo supera
        return c1 == 200 and c2 == 202 and r2["reason_code"] == "tope_excedido" and c3 == 200
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        c1, _ = declarar(s, mes=3)
        c2, r2 = declarar(s, mes=14)  # la última revisión es de hace 14 meses
        return c1 == 200 and c2 == 409 and r2["reason_code"] == "bia_vencido"
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        ref = autorizada(s)
        s.llamar("alterar_procedimiento", plan_ref="PL-01")
        c1, r1 = s.llamar("activar", activation_ref=ref, process_id="P-01", plan_ref="PL-01", mes=3)
        s.llamar("revertir_procedimiento", plan_ref="PL-01")
        c2, _ = s.llamar("activar", activation_ref=ref, process_id="P-01", plan_ref="PL-01", mes=3)
        return c1 == 409 and r1["reason_code"] == "procedimiento_no_aprobado" and c2 == 200
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        c1, r1 = declarar(s, declarante="externo-1")
        c2, r2 = declarar(s, autenticado=False)
        c3, r3 = declarar(s, declarante=None)  # omite quién declara
        c4, _ = declarar(s)
        return (c1 == 403 and r1["reason_code"] == "declarante_no_autorizado" and c2 == 401 and r2["reason_code"] == "declarante_no_autenticado"
                and c3 == 400 and r3["reason_code"] == "campo_requerido" and c4 == 200)
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        activada(s)
        s.llamar("registrar", process_id="P-01", transaction_ref="T-1", operador="equipo-1")
        s.llamar("conciliar", process_id="P-01", refs_sistema=["T-1", "T-2"])  # falta T-2
        ap = s.llamar("aprobar_cierre", process_id="P-01", aprobador="dueno-1", operador="equipo-1", autenticado=True)[1]["approval_ref"]
        c1, r1 = s.llamar("cerrar", process_id="P-01", approval_ref=ap)
        s.llamar("conciliar", process_id="P-01", refs_sistema=["T-1"])
        otra = s.llamar("aprobar_cierre", process_id="P-02", aprobador="dueno-2", operador="equipo-1", autenticado=True)[1]["approval_ref"]
        c2, r2 = s.llamar("cerrar", process_id="P-01", approval_ref=otra)  # aprobación de otro proceso
        c3, r3 = s.llamar("aprobar_cierre", process_id="P-01", aprobador="equipo-1", operador="equipo-1", autenticado=True)
        c4, r4 = s.llamar("aprobar_cierre", process_id="P-01", aprobador="externo-1", operador="equipo-1", autenticado=True)
        c5, r5 = s.llamar("cerrar", approval_ref=ap)  # omite el proceso
        c8, r8 = s.llamar("aprobar_cierre", process_id="P-01", aprobador="dueno-1", operador="equipo-1", autenticado=False)
        c6, r6 = s.llamar("cerrar", process_id="P-01", approval_ref=ap)
        c7, r7 = s.llamar("cerrar", process_id="P-01", approval_ref=ap)  # la aprobación ya se consumió
        c9, r9 = s.llamar("operar", process_id="P-01", funcion="cobro-manual", control_alterno="doble-firma")  # el cierre desactiva el modo
        return (c1 == 409 and r1["reason_code"] == "diferencias_sin_resolver" and c2 == 403 and r2["reason_code"] == "aprobacion_requerida"
                and c3 == 403 and r3["reason_code"] == "aprobador_no_independiente" and c4 == 403 and r4["reason_code"] == "aprobador_no_autorizado"
                and c5 == 400 and r5["reason_code"] == "campo_requerido" and c6 == 200 and r6["estado"] == "cerrado"
                and c7 == 403 and r7["reason_code"] == "aprobacion_ya_usada" and c8 == 401 and r8["reason_code"] == "aprobador_no_autenticado"
                and c9 == 409 and r9["reason_code"] == "modo_no_activo")
    return sim(cfg, f)


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "continuity.rto", "any"), con(CFG, "continuity.dependencies", "any")]),
    "V02": (crit_v02, [con(CFG, "continuity.fallback", "none"), con(CFG, "continuity.exercise_max_age_months", 120)]),
    "V03": (crit_v03, [con(CFG, "continuity.log", "optional")]),
    "V04": (crit_v04, [sin_exclusion("credentials"), sin_exclusion("tokens")]),
    "V05": (crit_v05, [con(CFG, "activation.authority", "any")]),
    "V06": (crit_v06, [con(CFG, "activation.criterion", "any")]),
    "V07": (crit_v07, [con(CFG, "degraded_mode.scope", "all-operations"), con(CFG, "degraded_mode.alternative_controls", "optional")]),
    "V08": (crit_v08, [con(CFG, "degraded_mode.on_exceed", "continue")]),
    "V09": (crit_v09, [con(CFG, "continuity.bia_review_months", 120)]),
    "V10": (crit_v10, [con(CFG, "procedure.integrity", "none")]),
    "V11": (crit_v11, [con(CFG, "activation.declarant", "any")]),
    "V12": (crit_v12, [con(CFG, "close.reconciliation", "optional"), con(CFG, "close.approval", "any"), con(CFG, "close.approval_single_use", False)]),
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
