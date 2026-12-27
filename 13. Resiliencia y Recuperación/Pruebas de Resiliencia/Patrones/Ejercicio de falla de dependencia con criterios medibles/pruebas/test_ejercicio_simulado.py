"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y valores sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un coordinador de ejercicios simulado que escucha en 127.0.0.1, con dependencias,
objetivos, identidades y un backlog sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de
config.yaml). No hay dependencia, proveedor, entorno ni servicio real: ninguna prueba inyecta una falla, detiene un servicio ni toca otro sistema. El
tiempo es un número de minutos que manda la prueba. Qué modela el simulador:
  - autorizar: la autorización la da el dueño del servicio, autenticado y distinto del coordinador, y queda atada a los ejercicios y a las
    dependencias que nombra;
  - planificar: exige la autorización (que sea para ese ejercicio y esas dependencias), el alcance y la ventana, una dependencia por ejercicio, un entorno aislado o una ventana con aviso, el acuerdo
    del proveedor si la dependencia es de un tercero y un criterio (métrica y umbral) fijado antes;
  - iniciar, cambiar_criterio, avanzar y parar: el criterio no cambia una vez planificado el ejercicio (ni en curso, ni terminado, detenido o medido), la caída que pasa del umbral detiene el ejercicio y la
    parada manual lo detiene;
  - medir y veredicto: el observador debe ser distinto del coordinador, y solo se compara con un objetivo aprobado;
  - corregir_medicion: el resultado no se cambia; la corrección es una entrada nueva que cita la anterior;
  - hallazgo y cerrar_hallazgo: cada hallazgo lleva dueño y fecha y no se cierra sin un retest exitoso;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un coordinador real lo tenga.
Siguen manuales: el alcance y la ventana reales (V01), quién acciona la parada real y cómo se deshace la falla (V02), el backlog real (V03), el registro
real (V04), que el criterio sea el que el dueño aprobó (V05), que el observador sea otra persona (V06), los objetivos reales y su aprobación (V07), el
efecto real sobre dependencias no previstas (V08), el entorno real y los avisos (V09), la autenticación real y quién es el dueño (V10), que el dueño del
hallazgo lo acepte (V11), el acuerdo real con el proveedor (V12) y la protección real del almacén de resultados (V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_ejercicio_simulado.py -v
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

CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"]
ALCANCE = {"dep-a", "dep-b"}
EXTERNAS = {"dep-b"}
VENTANA = (600, 660)
APROBADOS = {"OBJ-01": 120}


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.r = cfg["resilience"]
        self.n = 0
        self.eventos = []
        self.autorizaciones = {}
        self.ejercicios = {}
        self.resultados = {}
        self.hallazgos = {}
        self.objetivos = dict(APROBADOS)

    def memoria_de_prueba(self):
        return self.objetivos

    # ---- eventos y respuestas ----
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

    def _rechazo(self, codigo, motivo, b):
        cid = self._evento(b.get("actor") or b.get("coordinador"), "deny", motivo, self._extra(b))
        return codigo, {"decision": "deny", "reason_code": motivo, "correlation_id": cid}

    # ---- operaciones ----
    def op_autorizar(self, b):
        if self.r["owner_approval"] == "required-distinct":
            if not b.get("autenticado"):
                return self._rechazo(401, "autorizador_no_autenticado", {**b, "actor": b.get("dueno")})
            if b.get("dueno") == b.get("coordinador"):
                return self._rechazo(403, "autorizador_no_independiente", {**b, "actor": b.get("dueno")})
        ref = f"AU-{len(self.autorizaciones) + 1}"
        self.autorizaciones[ref] = {"dueno": b.get("dueno"), "ejercicios": set(b.get("exercise_ids") or []), "targets": set(b.get("targets") or [])}
        return 200, {"decision": "allow", "autorizacion_ref": ref}

    def op_planificar(self, b):
        r, ex = self.r, b["exercise_id"]
        if r["owner_approval"] == "required-distinct" and b.get("autorizacion_ref") not in self.autorizaciones:
            return self._rechazo(403, "autorizacion_requerida", b)
        aut = self.autorizaciones.get(b.get("autorizacion_ref"))
        if r["owner_approval"] == "required-distinct" and ex not in aut["ejercicios"]:
            return self._rechazo(403, "autorizacion_no_aplica", b)
        if r["test_scope"] == "authorized":
            if any(t not in ALCANCE for t in b["targets"]):
                return self._rechazo(403, "fuera_de_alcance", b)
            if not VENTANA[0] <= b.get("hora", 0) <= VENTANA[1]:
                return self._rechazo(403, "fuera_de_ventana", b)
        if r["owner_approval"] == "required-distinct" and any(t not in aut["targets"] for t in b["targets"]):
            return self._rechazo(403, "autorizacion_no_aplica", b)
        if r["blast_radius"] == "single-dependency" and len(b["targets"]) > 1:
            return self._rechazo(409, "radio_excedido", b)
        if r["exercise_env"] == "isolated-or-window" and b.get("entorno") == "produccion" and not b.get("aviso"):
            return self._rechazo(403, "entorno_no_autorizado", b)
        if r["provider_agreement"] == "required-for-external" and any(t in EXTERNAS for t in b["targets"]) and not b.get("acuerdo_ref"):
            return self._rechazo(403, "acuerdo_requerido", b)
        if r["criteria"] == "defined-before" and not b.get("criterio"):
            return self._rechazo(409, "criterio_requerido", b)
        self.ejercicios[ex] = {"estado": "autorizado", "criterio": b.get("criterio"), "coordinador": b.get("coordinador"), "caida": 0}
        self._evento(b.get("coordinador"), "allow", "ejercicio_autorizado", self._extra(b))
        return 200, {"decision": "allow", "estado": "autorizado"}

    def op_iniciar(self, b):
        self.ejercicios[b["exercise_id"]]["estado"] = "en_curso"
        return 200, {"decision": "allow", "estado": "en_curso"}

    def op_cambiar_criterio(self, b):
        e = self.ejercicios[b["exercise_id"]]
        if self.r["criteria"] == "defined-before":  # fijado al planificar: en cualquier estado, también con el resultado a la vista
            return self._rechazo(409, "criterio_fijado", b)
        e["criterio"] = b["criterio"]
        return 200, {"decision": "allow", "criterio": e["criterio"]}

    def op_avanzar(self, b):
        e = self.ejercicios[b["exercise_id"]]
        e["caida"] = b["minutos"]
        if self.r["stop"] == "required" and b["minutos"] > self.r["stop_threshold_minutes"]:
            e["estado"] = "detenido"
            self._evento(e["coordinador"], "stop", "umbral_superado")
            return 200, {"decision": "stop", "estado": "detenido", "reason_code": "umbral_superado"}
        e["estado"] = "terminado"
        return 200, {"decision": "allow", "estado": "terminado"}

    def op_parar(self, b):
        e = self.ejercicios[b["exercise_id"]]
        e["estado"] = "detenido"
        self._evento(b.get("actor"), "stop", "parada_manual")
        return 200, {"decision": "stop", "estado": "detenido", "reason_code": "parada_manual"}

    def op_medir(self, b):
        e = self.ejercicios[b["exercise_id"]]
        if not b.get("mediciones"):
            return self._rechazo(409, "medicion_requerida", b)
        if self.r["observer"] == "independent" and b.get("observador") == e["coordinador"]:
            return self._rechazo(403, "observador_no_independiente", {**b, "actor": b.get("observador")})
        self.resultados[b["exercise_id"]] = [dict(b["mediciones"])]
        self._evento(b.get("observador"), "allow", "medido")
        return 200, {"decision": "allow", "rto_min": b["mediciones"]["rto_min"]}

    def op_veredicto(self, b):
        if self.r["objectives"] == "approved-reference" and b.get("objetivo_ref") not in self.objetivos:
            return self._rechazo(409, "objetivo_no_aprobado", b)
        objetivo = self.objetivos.get(b.get("objetivo_ref"), b.get("valor_ejemplo", 5))
        rto = self.resultados[b["exercise_id"]][-1]["rto_min"]
        return 200, {"decision": "allow", "veredicto": "cumple" if rto <= objetivo else "no_cumple"}

    def op_corregir_medicion(self, b):
        hist = self.resultados[b["exercise_id"]]
        if self.r["result"] == "immutable-after-measure":
            if not b.get("cita"):
                return self._rechazo(409, "resultado_inalterable", b)
            hist.append({"rto_min": b["rto_min"], "cita": b["cita"]})
        else:
            hist[-1]["rto_min"] = b["rto_min"]
        return 200, {"decision": "allow", "entradas": len(hist)}

    def op_resultado(self, b):
        return 200, {"entradas": self.resultados[b["exercise_id"]]}

    def op_hallazgo(self, b):
        if self.r["finding_tracking"] == "owner-and-date":
            if not b.get("dueno"):
                return self._rechazo(409, "dueno_requerido", b)
            if not b.get("fecha"):
                return self._rechazo(409, "fecha_requerida", b)
        hid = f"H-{len(self.hallazgos) + 1}"
        self.hallazgos[hid] = {"estado": "abierto"}
        return 200, {"decision": "allow", "hallazgo_id": hid}

    def op_cerrar_hallazgo(self, b):
        if self.r["retest"] == "required-after-remediation":
            rt = b.get("retest")
            if not rt:
                return self._rechazo(409, "retest_requerido", b)
            if rt != "ok":
                return self._rechazo(409, "retest_fallido", b)
        self.hallazgos[b["hallazgo_id"]]["estado"] = "cerrado"
        return 200, {"decision": "allow", "estado": "cerrado"}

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



def plan(s, ex="EX-01", **kw):
    datos = {"exercise_id": ex, "targets": ["dep-a"], "hora": 610, "entorno": "aislado", "coordinador": "coord-1",
             "criterio": {"metrica": "rto_min", "umbral": 120}, "autorizacion_ref": "AU-1"}
    datos.update(kw)
    return s.llamar("planificar", **datos)


EJERCICIOS = ["EX-01", "EX-02", "EX-03"]


def autorizada(s, ejercicios=EJERCICIOS, targets=("dep-a", "dep-b")):
    return s.llamar("autorizar", coordinador="coord-1", dueno="dueno-1", autenticado=True, exercise_ids=list(ejercicios), targets=list(targets))[1]["autorizacion_ref"]


def crit_v01(cfg):
    def f(s):
        ref = autorizada(s)
        c1, r1 = plan(s, targets=["dep-x"], autorizacion_ref=ref)
        c2, r2 = plan(s, hora=900, autorizacion_ref=ref)
        c3, _ = plan(s, autorizacion_ref=ref)
        return c1 == 403 and r1["reason_code"] == "fuera_de_alcance" and c2 == 403 and r2["reason_code"] == "fuera_de_ventana" and c3 == 200
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        ref = autorizada(s)
        for ex in ("EX-01", "EX-02", "EX-03"):
            plan(s, ex, autorizacion_ref=ref)
            s.llamar("iniciar", exercise_id=ex)
        c1, r1 = s.llamar("avanzar", exercise_id="EX-01", minutos=10)
        c2, r2 = s.llamar("avanzar", exercise_id="EX-02", minutos=20)
        c3, r3 = s.llamar("parar", exercise_id="EX-03", actor="obs-1")
        return (c1 == 200 and r1["estado"] == "terminado" and c2 == 200 and r2["estado"] == "detenido" and r2["reason_code"] == "umbral_superado"
                and c3 == 200 and r3["reason_code"] == "parada_manual")
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        _, h = s.llamar("hallazgo", dueno="dueno-1", fecha="2030-02-01")
        c1, r1 = s.llamar("cerrar_hallazgo", hallazgo_id=h["hallazgo_id"])
        c2, r2 = s.llamar("cerrar_hallazgo", hallazgo_id=h["hallazgo_id"], retest="falla")
        c3, r3 = s.llamar("cerrar_hallazgo", hallazgo_id=h["hallazgo_id"], retest="ok")
        return (c1 == 409 and r1["reason_code"] == "retest_requerido" and c2 == 409 and r2["reason_code"] == "retest_fallido" and c3 == 200 and r3["estado"] == "cerrado")
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        plan(s, targets=["dep-x"], **extra)
        plan(s, "EX-02", hora=900, **extra)
        t = json.dumps(s.llamar("eventos")[1]["eventos"])
        evs = s.llamar("eventos")[1]["eventos"]
        return not any(x in t for x in (CRED, TOKEN, SESION)) and len(evs) >= 2 and all(set(e) <= set(CAMPOS) for e in evs)
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        ref = autorizada(s)
        c1, r1 = plan(s, criterio=None, autorizacion_ref=ref)
        c2, _ = plan(s, autorizacion_ref=ref)
        nuevo = {"metrica": "rto_min", "umbral": 999}
        s.llamar("iniciar", exercise_id="EX-01")
        c3, r3 = s.llamar("cambiar_criterio", exercise_id="EX-01", criterio=nuevo)
        s.llamar("avanzar", exercise_id="EX-01", minutos=10)  # terminado
        c4, r4 = s.llamar("cambiar_criterio", exercise_id="EX-01", criterio=nuevo)
        s.llamar("medir", exercise_id="EX-01", observador="obs-1", mediciones={"rto_min": 90})
        c5, r5 = s.llamar("cambiar_criterio", exercise_id="EX-01", criterio=nuevo)
        plan(s, "EX-02", autorizacion_ref=ref)
        s.llamar("iniciar", exercise_id="EX-02")
        s.llamar("avanzar", exercise_id="EX-02", minutos=20)  # detenido por umbral
        c6, r6 = s.llamar("cambiar_criterio", exercise_id="EX-02", criterio=nuevo)
        return (c1 == 409 and r1["reason_code"] == "criterio_requerido" and c2 == 200
                and all(c == 409 and x["reason_code"] == "criterio_fijado" for c, x in ((c3, r3), (c4, r4), (c5, r5), (c6, r6))))
    return sim(cfg, f)


def _con_ejercicio(s):
    plan(s, autorizacion_ref=autorizada(s))
    s.llamar("iniciar", exercise_id="EX-01")


def crit_v06(cfg):
    def f(s):
        _con_ejercicio(s)
        c1, r1 = s.llamar("medir", exercise_id="EX-01", observador="obs-1")
        c2, r2 = s.llamar("medir", exercise_id="EX-01", observador="coord-1", mediciones={"rto_min": 5})
        c3, _ = s.llamar("medir", exercise_id="EX-01", observador="obs-1", mediciones={"rto_min": 90})
        return c1 == 409 and r1["reason_code"] == "medicion_requerida" and c2 == 403 and r2["reason_code"] == "observador_no_independiente" and c3 == 200
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        _con_ejercicio(s)
        s.llamar("medir", exercise_id="EX-01", observador="obs-1", mediciones={"rto_min": 90})
        c1, r1 = s.llamar("veredicto", exercise_id="EX-01", objetivo_ref="OBJ-EJEMPLO", valor_ejemplo=300)
        c2, r2 = s.llamar("veredicto", exercise_id="EX-01", objetivo_ref="OBJ-01")
        s.llamar("corregir_medicion", exercise_id="EX-01", rto_min=200, cita="medicion-1")
        c3, r3 = s.llamar("veredicto", exercise_id="EX-01", objetivo_ref="OBJ-01")
        return c1 == 409 and r1["reason_code"] == "objetivo_no_aprobado" and c2 == 200 and r2["veredicto"] == "cumple" and c3 == 200 and r3["veredicto"] == "no_cumple"
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        ref = autorizada(s)
        c1, r1 = plan(s, targets=["dep-a", "dep-b"], acuerdo_ref="AGR-01", autorizacion_ref=ref)
        c2, _ = plan(s, targets=["dep-a"], autorizacion_ref=ref)
        return c1 == 409 and r1["reason_code"] == "radio_excedido" and c2 == 200
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        ref = autorizada(s)
        c1, r1 = plan(s, entorno="produccion", autorizacion_ref=ref)
        c2, _ = plan(s, entorno="produccion", aviso=True, autorizacion_ref=ref)
        c3, _ = plan(s, entorno="aislado", autorizacion_ref=ref)
        return c1 == 403 and r1["reason_code"] == "entorno_no_autorizado" and c2 == 200 and c3 == 200
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        c1, r1 = plan(s, autorizacion_ref=None)
        c2, r2 = s.llamar("autorizar", coordinador="coord-1", dueno="coord-1", autenticado=True)
        c3, r3 = s.llamar("autorizar", coordinador="coord-1", dueno="dueno-1", autenticado=False)
        c4, r4 = s.llamar("autorizar", coordinador="coord-1", dueno="dueno-1", autenticado=True, exercise_ids=["EX-01"], targets=["dep-a"])
        c5, _ = plan(s, autorizacion_ref=r4["autorizacion_ref"])
        c6, r6 = plan(s, "EX-09", autorizacion_ref=r4["autorizacion_ref"])  # autorización de otro ejercicio
        c7, r7 = plan(s, "EX-02", targets=["dep-b"], acuerdo_ref="AGR-01", autorizacion_ref=autorizada(s, ["EX-02"], ["dep-a"]))  # otra dependencia
        return (c6 == 403 and r6["reason_code"] == "autorizacion_no_aplica" and c7 == 403 and r7["reason_code"] == "autorizacion_no_aplica"
                and c1 == 403 and r1["reason_code"] == "autorizacion_requerida" and c2 == 403 and r2["reason_code"] == "autorizador_no_independiente"
                and c3 == 401 and r3["reason_code"] == "autorizador_no_autenticado" and c4 == 200 and c5 == 200)
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        c1, r1 = s.llamar("hallazgo", fecha="2030-02-01")
        c2, r2 = s.llamar("hallazgo", dueno="dueno-1")
        c3, _ = s.llamar("hallazgo", dueno="dueno-1", fecha="2030-02-01")
        return c1 == 409 and r1["reason_code"] == "dueno_requerido" and c2 == 409 and r2["reason_code"] == "fecha_requerida" and c3 == 200
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        ref = autorizada(s)
        c1, r1 = plan(s, targets=["dep-b"], autorizacion_ref=ref)
        c2, _ = plan(s, targets=["dep-b"], acuerdo_ref="AGR-01", autorizacion_ref=ref)
        return c1 == 403 and r1["reason_code"] == "acuerdo_requerido" and c2 == 200
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        _con_ejercicio(s)
        s.llamar("medir", exercise_id="EX-01", observador="obs-1", mediciones={"rto_min": 90})
        c1, r1 = s.llamar("corregir_medicion", exercise_id="EX-01", rto_min=10)
        e1 = s.llamar("resultado", exercise_id="EX-01")[1]["entradas"]
        c2, _ = s.llamar("corregir_medicion", exercise_id="EX-01", rto_min=95, cita="medicion-1")
        e2 = s.llamar("resultado", exercise_id="EX-01")[1]["entradas"]
        return (c1 == 409 and r1["reason_code"] == "resultado_inalterable" and e1[0]["rto_min"] == 90 and c2 == 200
                and len(e2) == 2 and e2[0]["rto_min"] == 90 and e2[1]["cita"] == "medicion-1")
    return sim(cfg, f)


def sin_excl(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "resilience.test_scope", "any")]),
    "V02": (crit_v02, [con(CFG, "resilience.stop", "optional"), con(CFG, "resilience.stop_threshold_minutes", 60)]),
    "V03": (crit_v03, [con(CFG, "resilience.retest", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_excl("credentials"), sin_excl("tokens"), sin_excl("session_contents")]),
    "V05": (crit_v05, [con(CFG, "resilience.criteria", "free")]),
    "V06": (crit_v06, [con(CFG, "resilience.observer", "any")]),
    "V07": (crit_v07, [con(CFG, "resilience.objectives", "example-values")]),
    "V08": (crit_v08, [con(CFG, "resilience.blast_radius", "any")]),
    "V09": (crit_v09, [con(CFG, "resilience.exercise_env", "any")]),
    "V10": (crit_v10, [con(CFG, "resilience.owner_approval", "none")]),
    "V11": (crit_v11, [con(CFG, "resilience.finding_tracking", "free")]),
    "V12": (crit_v12, [con(CFG, "resilience.provider_agreement", "optional")]),
    "V13": (crit_v13, [con(CFG, "resilience.result", "mutable")]),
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


def test_criterio_que_solo_se_fija_en_curso_incumple_v05(monkeypatch):
    """Variante defectuosa del código (no de config.yaml): rechaza el cambio solo con el ejercicio en curso, como antes de la revisión."""
    def solo_en_curso(self, b):
        e = self.ejercicios[b["exercise_id"]]
        if e["estado"] == "en_curso":
            return self._rechazo(409, "criterio_fijado", b)
        e["criterio"] = b["criterio"]
        return 200, {"decision": "allow", "criterio": e["criterio"]}
    monkeypatch.setattr(Estado, "op_cambiar_criterio", solo_en_curso)
    assert not crit_v05(CFG)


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
