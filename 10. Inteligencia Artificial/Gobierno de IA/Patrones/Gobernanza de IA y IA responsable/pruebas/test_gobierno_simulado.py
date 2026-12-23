"""ESCRITO A MANO (no lo genera build_pruebas.py). Sistemas, personas, expedientes, métricas y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un SERVICIO DE GOBIERNO SIMULADO (registro de sistemas, puerta
de aprobación, despliegue, monitoreo, suspensión y registro de auditoría) que escucha en 127.0.0.1 y lee sus valores de
config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). El expediente es un diccionario con las pruebas y
los datos que la puerta mira; no se evalúa ningún modelo real, no se calcula ningún PSI (la prueba envía el valor) y el reloj es
un número de días que la prueba mueve: no se espera tiempo real. No se prueba ningún sistema de gestión de IA ni ninguna
herramienta de registro o de pipeline real.
Siguen manuales: el inventario real de lo que corre en producción (V01), el pipeline real de despliegue (V04), la cadena real de
aprobadores (V05), las métricas reales de deriva y a quién llega la alerta (V06), el almacén real del registro y su retención
(V07 y V09) y la intervención de una persona sobre un sistema real (V08).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_gobierno_simulado.py -v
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
CAMPOS_MINIMOS = {"timestamp", "system_id", "risk_tier", "approver_role", "decision", "evidence_ref", "policy_version"}
DATO_PERSONAL = "ana.perez@example.invalid"
FRAGMENTO = "fila-de-entrenamiento-0042"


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
            estado, cuerpo = atender(self.path, datos)
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


EXPEDIENTE_OK = dict(procedencia=True, sesgo_dias=30, robustez=True, datos_personales=False, base_uso=False, datos_minimizados=False)


class Mundo:
    """Servicio de gobierno simulado. `cfg` es config.yaml o una variante."""

    def __init__(self, cfg=None):
        self.cfg, self.dia = cfg or CFG, 0
        self.sistemas, self.eventos = {}, []
        self.srv = servir(self.atender)
        self.url = f"http://127.0.0.1:{self.srv.server_port}"

    # ---- registro de auditoría ----
    def evento(self, sistema, decision, rol=None, extra=None):
        s = self.sistemas.get(sistema, {})
        disponible = dict(timestamp=self.dia, system_id=sistema, risk_tier=s.get("risk_tier"), approver_role=rol, decision=decision,
                          evidence_ref=f"exp-{sistema}", policy_version="lab-v1", training_data_contents=FRAGMENTO, personal_data=DATO_PERSONAL)
        excluidos = set(self.cfg["audit"]["exclude"])
        self.eventos.append({k: disponible[k] for k in self.cfg["audit"]["fields"] if k in disponible and k not in excluidos})

    def purgar(self):
        retencion = self.cfg["audit"]["log_retention_days"]
        self.eventos = [e for e in self.eventos if self.dia - e["timestamp"] <= retencion]

    # ---- servicio ----
    def atender(self, ruta, d):
        c = self.cfg
        sid = d.get("system_id")
        if ruta == "/sistemas":
            if c["intake"]["owner_required"] and not d.get("owner"):
                return 422, {"error": "falta el dueño"}
            self.sistemas[sid] = dict(owner=d.get("owner"), use_case=d.get("use_case"), aprobadores=[], aprobado=False, suspendido=False)
            self.evento(sid, "registered")
            return 201, {}
        s = self.sistemas.get(sid)
        if s is None:
            return 403, {"error": "sistema sin registro"}
        if ruta == "/evaluaciones":
            if c["intake"]["risk_tier_required"] and not d.get("risk_tier"):
                return 422, {"error": "falta el nivel de riesgo"}
            if c["intake"]["impact_assessment_required"] and not d.get("impact_assessment"):
                return 422, {"error": "falta la evaluación de impacto"}
            s["risk_tier"], s["evaluado"] = d.get("risk_tier"), True
            return 200, {}
        if ruta == "/expedientes":
            e, faltan = d.get("evidencia", {}), []
            if c["data"]["provenance_documented"] and not e.get("procedencia"):
                faltan.append("procedencia")
            if c["validation"]["bias_testing_before_deploy"]:
                if e.get("sesgo_dias") is None or e["sesgo_dias"] > c["validation"]["bias_testing_interval_days"]:
                    faltan.append("sesgo")
            if c["validation"]["robustness_testing_before_deploy"] and not e.get("robustez"):
                faltan.append("robustez")
            if e.get("datos_personales"):
                if c["data"]["consent_basis_recorded"] and not e.get("base_uso"):
                    faltan.append("base_uso")
                if c["data"]["pii_minimized_in_training"] and not e.get("datos_minimizados"):
                    faltan.append("minimizacion")
            if faltan:
                return 422, {"faltan": faltan}
            s["expediente"] = True
            return 200, {"aceptado": True}
        if ruta == "/aprobaciones":
            if not s.get("expediente"):
                return 422, {"error": "sin expediente aceptado"}
            if d["aprobador"] not in s["aprobadores"]:
                s["aprobadores"].append(d["aprobador"])
            necesarias = 2 if (c["approval"]["dual_approval_for_high_risk"] and s.get("risk_tier") == "alto") else 1
            s["aprobado"] = len(s["aprobadores"]) >= necesarias
            if c["approval"]["approval_recorded"]:
                self.evento(sid, "approved" if s["aprobado"] else "approval_pending", rol=d.get("rol"))
            return 200, {"estado": "aprobado" if s["aprobado"] else "pendiente"}
        if ruta == "/despliegues":
            if c["approval"]["gate_required"] and not s["aprobado"]:
                self.evento(sid, "deploy_blocked")
                return 403, {"error": "sin aprobación registrada"}
            return 200, {"desplegado": True}
        if ruta == "/metricas":
            sobre = c["monitoring"]["drift_monitoring"] == "continuous" and d["psi"] > c["monitoring"]["drift_threshold_psi"]
            if sobre:
                self.evento(sid, "drift_alert")
            return 200, {"alerta": sobre, "revision_humana": sobre and c["monitoring"]["alert_to_human_review"]}
        if ruta == "/suspensiones":
            if not (c["oversight"]["can_suspend_automated_decision"] and c["oversight"]["human_override_high_impact"]):
                return 403, {"error": "no hay forma de suspender"}
            s["suspendido"] = True
            self.evento(sid, "suspended", rol=d.get("rol"))
            return 200, {"suspendido": True}
        return 404, {}

    def post(self, ruta, **d):
        return http(self.url + ruta, d)

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()

    def alta(self, sid="ai-sys-001", riesgo="alto", expediente=None):
        self.post("/sistemas", system_id=sid, owner="equipo-datos", use_case="priorizacion")
        self.post("/evaluaciones", system_id=sid, risk_tier=riesgo, impact_assessment="eval-001")
        return self.post("/expedientes", system_id=sid, evidencia=expediente or EXPEDIENTE_OK)


def correr(variante, caso):
    m = Mundo(variante)
    try:
        return caso(m)
    finally:
        m.cerrar()


def v01(m):  # sin dueño no se registra; un sistema sin registro no se despliega
    sin_dueno = m.post("/sistemas", system_id="ai-sys-x", use_case="uso")[0]
    sin_registro = m.post("/despliegues", system_id="ai-sys-fantasma")[0]
    con_dueno = m.post("/sistemas", system_id="ai-sys-001", owner="equipo-datos", use_case="uso")[0]
    return sin_dueno == 422 and sin_registro == 403 and con_dueno == 201


def v02(m):  # sin nivel de riesgo o sin evaluación de impacto no avanza
    m.post("/sistemas", system_id="ai-sys-001", owner="equipo-datos", use_case="uso")
    sin_nivel = m.post("/evaluaciones", system_id="ai-sys-001", impact_assessment="eval-001")[0]
    sin_impacto = m.post("/evaluaciones", system_id="ai-sys-001", risk_tier="alto")[0]
    completa = m.post("/evaluaciones", system_id="ai-sys-001", risk_tier="alto", impact_assessment="eval-001")[0]
    return sin_nivel == 422 and sin_impacto == 422 and completa == 200


def v03(m):  # sin procedencia, sin pruebas de sesgo o con pruebas vencidas: rechazo; el completo, aceptado
    m.post("/sistemas", system_id="ai-sys-001", owner="equipo-datos", use_case="uso")
    malos = [dict(EXPEDIENTE_OK, procedencia=False), dict(EXPEDIENTE_OK, sesgo_dias=None), dict(EXPEDIENTE_OK, sesgo_dias=120)]
    rechazos = [m.post("/expedientes", system_id="ai-sys-001", evidencia=e)[0] for e in malos]
    return rechazos == [422, 422, 422] and m.post("/expedientes", system_id="ai-sys-001", evidencia=EXPEDIENTE_OK)[0] == 200


def v04(m):  # sin aprobación el despliegue se bloquea; con aprobación procede y queda registrada
    m.alta(riesgo="bajo")
    bloqueado = m.post("/despliegues", system_id="ai-sys-001")[0]
    m.post("/aprobaciones", system_id="ai-sys-001", aprobador="persona-a", rol="comite-ia")
    procede = m.post("/despliegues", system_id="ai-sys-001")[0]
    return bloqueado == 403 and procede == 200 and any(e["decision"] == "approved" and e.get("approver_role") == "comite-ia" for e in m.eventos)


def v05(m):  # riesgo alto: una persona, aunque repita, no alcanza; la segunda distinta sí
    m.alta(riesgo="alto")
    una = m.post("/aprobaciones", system_id="ai-sys-001", aprobador="persona-a", rol="comite-ia")[1]["estado"]
    repetida = m.post("/aprobaciones", system_id="ai-sys-001", aprobador="persona-a", rol="comite-ia")[1]["estado"]
    bloqueado = m.post("/despliegues", system_id="ai-sys-001")[0]
    dos = m.post("/aprobaciones", system_id="ai-sys-001", aprobador="persona-b", rol="direccion")[1]["estado"]
    return una == "pendiente" and repetida == "pendiente" and bloqueado == 403 and dos == "aprobado"


def v06(m):  # deriva sobre el umbral: alerta a una persona; bajo el umbral, nada
    m.alta()
    sobre = m.post("/metricas", system_id="ai-sys-001", psi=0.25)[1]
    bajo = m.post("/metricas", system_id="ai-sys-001", psi=0.1)[1]
    return sobre == {"alerta": True, "revision_humana": True} and bajo["alerta"] is False


def v07(m):  # el registro no tiene datos personales ni fragmentos de entrenamiento
    m.alta()
    m.post("/aprobaciones", system_id="ai-sys-001", aprobador="persona-a", rol="comite-ia")
    m.post("/suspensiones", system_id="ai-sys-001", rol="supervision")
    volcado = json.dumps(m.eventos)
    return bool(m.eventos) and DATO_PERSONAL not in volcado and FRAGMENTO not in volcado


def v08(m):  # una persona suspende y queda registrado quién y cuándo
    m.alta()
    estado, r = m.post("/suspensiones", system_id="ai-sys-001", rol="supervision")
    return estado == 200 and r["suspendido"] and m.eventos[-1]["decision"] == "suspended" and m.eventos[-1]["approver_role"] == "supervision" \
        and m.eventos[-1]["system_id"] == "ai-sys-001"


def v09(m):  # los eventos se conservan hasta el final de la retención y se eliminan después
    retencion = CFG["audit"]["log_retention_days"]  # el valor de config.yaml, también para las variantes
    m.alta()
    m.dia = retencion - 1
    m.purgar()
    conservado = bool(m.eventos)
    m.dia = retencion + 2
    m.purgar()
    return conservado and not m.eventos


def v10(m):  # datos personales sin base de uso o sin minimización: rechazo; con ambas, aceptado
    m.post("/sistemas", system_id="ai-sys-001", owner="equipo-datos", use_case="uso")
    base = dict(EXPEDIENTE_OK, datos_personales=True)
    sin_base = m.post("/expedientes", system_id="ai-sys-001", evidencia=dict(base, datos_minimizados=True))[0]
    sin_min = m.post("/expedientes", system_id="ai-sys-001", evidencia=dict(base, base_uso=True))[0]
    bien = m.post("/expedientes", system_id="ai-sys-001", evidencia=dict(base, base_uso=True, datos_minimizados=True))[0]
    return sin_base == 422 and sin_min == 422 and bien == 200


def v11(m):  # sin pruebas de robustez: rechazo; con ellas, aceptado
    m.post("/sistemas", system_id="ai-sys-001", owner="equipo-datos", use_case="uso")
    sin = m.post("/expedientes", system_id="ai-sys-001", evidencia=dict(EXPEDIENTE_OK, robustez=False))[0]
    con_ = m.post("/expedientes", system_id="ai-sys-001", evidencia=EXPEDIENTE_OK)[0]
    return sin == 422 and con_ == 200


def v12(m):  # los eventos de aprobación y de suspensión llevan los siete campos
    m.alta()
    m.post("/aprobaciones", system_id="ai-sys-001", aprobador="persona-a", rol="comite-ia")
    m.post("/suspensiones", system_id="ai-sys-001", rol="supervision")
    relevantes = [e for e in m.eventos if e.get("decision") in ("approval_pending", "approved", "suspended")]
    return len(relevantes) >= 2 and all(CAMPOS_MINIMOS <= set(e) for e in relevantes)


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return cfg


CASOS = [
    ("V01 sistema sin registro", v01, [_cfg(("intake.owner_required", False))]),
    ("V02 sin nivel de riesgo", v02, [_cfg(("intake.risk_tier_required", False)), _cfg(("intake.impact_assessment_required", False))]),
    ("V03 expediente incompleto", v03, [_cfg(("data.provenance_documented", False)), _cfg(("validation.bias_testing_before_deploy", False)),
                                        _cfg(("validation.bias_testing_interval_days", 400))]),
    ("V04 despliegue sin aprobación", v04, [_cfg(("approval.gate_required", False)), _cfg(("approval.approval_recorded", False))]),
    ("V05 doble aprobación", v05, [_cfg(("approval.dual_approval_for_high_risk", False))]),
    ("V06 alerta por deriva", v06, [_cfg(("monitoring.drift_threshold_psi", 0.9)), _cfg(("monitoring.drift_monitoring", "off")),
                                    _cfg(("monitoring.alert_to_human_review", False))]),
    ("V07 registro sin datos sensibles", v07, [_cfg(("audit.fields", CFG["audit"]["fields"] + ["personal_data", "training_data_contents"]), ("audit.exclude", []))]),
    ("V08 suspensión por una persona", v08, [_cfg(("oversight.can_suspend_automated_decision", False)), _cfg(("oversight.human_override_high_impact", False))]),
    ("V09 retención del registro", v09, [_cfg(("audit.log_retention_days", 30)), _cfg(("audit.log_retention_days", 10 ** 6))]),
    ("V10 datos personales sin base", v10, [_cfg(("data.consent_basis_recorded", False)), _cfg(("data.pii_minimized_in_training", False))]),
    ("V11 sin pruebas de robustez", v11, [_cfg(("validation.robustness_testing_before_deploy", False))]),
    ("V12 campos del registro", v12, [_cfg(("audit.fields", ["timestamp", "decision"])), _cfg(("audit.fields", [c for c in CFG["audit"]["fields"] if c != "approver_role"]))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante de configuración debería incumplir el criterio"
