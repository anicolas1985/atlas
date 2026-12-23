"""ESCRITO A MANO (no lo genera build_pruebas.py). Casos de uso, personas, proveedores, señales y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V12 contra un SERVICIO DE EVALUACIÓN Y AUTORIZACIÓN SIMULADO (registro de
casos de uso, evaluación, autorización, uso, cambios, señales de detección y registro de decisiones) que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). La matriz de clases de datos por
nivel de riesgo, la lista de usos prohibidos (tareas) y los roles de cada identidad son datos de la prueba, no política de nadie.
El servicio decide por su cuenta: deriva el uso prohibido de la tarea declarada con esa lista, toma el rol del token de la
identidad (un rol escrito en el cuerpo de la solicitud no cuenta), registra los cambios del proveedor en el registro de decisiones
aunque el aviso hacia el registro de casos se pierda, y filtra el contenido de las señales y de los cuerpos de solicitud con la
lista de exclusión del registro. El reloj es un número de días que la prueba mueve: no se espera tiempo real. No se prueba ninguna
herramienta de IA, de gestión de casos ni de detección real, y la clase de datos la declara el solicitante: la prueba no la
verifica. Los tokens son cadenas sintéticas: no hay autenticación real.
Siguen manuales: la cadena real de aprobadores y de quién es la autoridad competente (V04), la revisión jurídica de qué usos están
prohibidos (V03), el contenido real de los términos del proveedor (V02 y V11), los canales reales de detección y su base legal
(V06) y el almacén real del registro de decisiones (V07 y V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_evaluacion_simulada.py -v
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
CAMPOS_REGISTRO = {"timestamp", "use_case_id", "risk_tier", "decision", "decided_by_role", "expires"}
CAMPOS_SOLICITUD = ("task", "tool", "data_classes", "personal_data", "owner")
PERMITIDAS = {"minimo": {"publico"}, "limitado": {"publico", "interno"}, "alto": {"publico", "interno", "confidencial"}}
COMPETENTES = {"comite-ia", "direccion"}
TOKENS = {"tok-comite": "comite-ia", "tok-solicitante": "solicitante"}  # identidad autenticada -> rol (directorio sintético)
USOS_PROHIBIDOS = {"puntuacion-social-de-personas", "inferencia-de-emociones-en-el-trabajo"}  # lista sintética de tareas prohibidas
PROMPT = "contrato-de-cliente-ficticio-0042"
DATO_PERSONAL = "ana.perez@example.invalid"
CLAVE = "sk-ficticia-0000"
SOLICITUD_OK = dict(task="resumen de contratos", tool="asistente-a", data_classes=["interno"], personal_data=False, owner="equipo-legal")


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


class Mundo:
    """Servicio de evaluación y autorización simulado. `cfg` es config.yaml o una variante."""

    def __init__(self, cfg=None):
        self.cfg, self.dia = cfg or CFG, 0
        self.casos, self.eventos, self.regularizaciones = {}, [], []
        self.herramientas_autorizadas = {"asistente-a"}
        self.srv = servir(self.atender)
        self.url = f"http://127.0.0.1:{self.srv.server_port}"

    # ---- registro de decisiones ----
    def evento(self, caso_id, decision, rol=None, cuerpo=None):
        c = self.casos.get(caso_id, {})
        disponible = dict(timestamp=self.dia, use_case_id=caso_id, risk_tier=c.get("risk_tier"), decision=decision, decided_by_role=rol,
                          expires=c.get("expira"), prompt_contents=PROMPT, personal_data_contents=DATO_PERSONAL, credentials=CLAVE)
        excluidos = set(self.cfg["audit"]["exclude"])
        ev = {k: disponible[k] for k in self.cfg["audit"]["fields"] if k in disponible and k not in excluidos}
        if cuerpo:  # el registro también guarda el contexto de la solicitud, salvo lo que la lista de exclusión retira
            ev["contexto"] = {k: v for k, v in cuerpo.items() if k not in excluidos}
        self.eventos.append(ev)

    # ---- servicio ----
    def atender(self, ruta, d):
        c = self.cfg
        if ruta == "/casos":
            if c["intake"]["declaration_required"]:
                if c["intake"]["owner_required"] and not d.get("owner"):
                    return 422, {"error": "falta el dueño"}
                faltan = [f for f in c["intake"]["required_fields"] if d.get(f) in (None, "", [])]
                if faltan:
                    return 422, {"faltan": faltan}
            self.casos[d["case_id"]] = dict(solicitud=d, estado="declarado", decision=None)
            self.evento(d["case_id"], "declared", cuerpo=d)
            return 201, {}
        cid = d.get("case_id")
        caso_ = self.casos.get(cid)
        if caso_ is None:
            if c["intake"]["declaration_required"]:
                return 403, {"error": "caso sin declaración"}
            caso_ = self.casos[cid] = dict(solicitud={}, estado="declarado", decision=None)  # sin declaración obligatoria, se tramita igual
        if ruta == "/evaluaciones":
            tier = d.get("risk_tier")
            if c["classification"]["prohibited_uses_blocked"] and caso_["solicitud"].get("task") in USOS_PROHIBIDOS:
                caso_["estado"] = "bloqueado"
                self.evento(cid, "blocked_prohibited")
                return 403, {"error": "uso prohibido"}
            if c["classification"]["data_classes_gate"] and not set(caso_["solicitud"].get("data_classes", [])) <= PERMITIDAS[tier]:
                return 422, {"error": "clases de datos no permitidas para el nivel"}
            if c["third_party"]["provider_review_required"] and not d.get("proveedor_revisado"):
                return 422, {"error": "proveedor sin revisar"}
            if c["third_party"]["no_training_on_company_data_required"] and d.get("proveedor_entrena") and not d.get("acuerdo_expreso"):
                return 422, {"error": "el proveedor entrena con los datos de la empresa"}
            caso_.update(estado="evaluado", risk_tier=tier)
            return 200, {}
        if ruta == "/autorizaciones":
            if caso_["estado"] == "bloqueado":
                return 403, {"error": "uso prohibido"}
            if caso_["estado"] not in ("evaluado", "reevaluado"):
                return 422, {"error": "sin evaluación"}
            rol = TOKENS.get(d.get("token"))  # el rol sale de la identidad autenticada, no del cuerpo
            if c["authorization"]["decided_by_competent_authority"] and rol not in COMPETENTES:
                self.evento(cid, "pending", rol=rol)
                return 202, {"estado": "pendiente"}
            if c["authorization"]["conditions_recorded"] and not d.get("condiciones"):
                return 422, {"error": "faltan las condiciones"}
            caso_.update(estado="autorizado", decision="authorized", condiciones=d.get("condiciones"), expira=self.dia + c["authorization"]["expiry_days"])
            self.evento(cid, "authorized", rol=rol)
            return 200, {"estado": "autorizado"}
        if ruta == "/usos":
            if caso_.get("cambio_pendiente"):  # el registro de decisiones sabe del cambio aunque el aviso no haya llegado
                return 403, {"permitido": False}
            if caso_["estado"] == "autorizado" and self.dia <= caso_["expira"]:
                return 200, {"permitido": True}
            if caso_["decision"] is None and c["authorization"]["default_decision"] != "deny":
                return 200, {"permitido": True}  # sin decisión y sin denegación por defecto
            return 403, {"permitido": False}
        if ruta == "/cambios":
            if c["authorization"]["reevaluate_on_change"] and caso_["estado"] == "autorizado":
                caso_["cambio_pendiente"] = True  # F09 sale del registro de decisiones: queda anotado aunque el aviso se pierda
                self.evento(cid, "reevaluation_required")
                if d.get("aviso_entregado", True):  # el aviso llega al registro de casos de uso
                    caso_["estado"] = "reevaluacion"
            return 200, {"estado": caso_["estado"]}
        if ruta == "/rechazos":
            caso_["decision"] = "denied"
            self.evento(cid, "denied", rol=TOKENS.get(d.get("token")), cuerpo={k: v for k, v in d.items() if k not in ("case_id", "token")})
            return 200, {}
        return 404, {}

    def senal(self, herramienta, usuario, contenido=None):
        """Señal de uso de una herramienta (navegación, compras); puede traer contenido. Devuelve el caso de regularización, si se abre."""
        if not self.cfg["detection"]["undeclared_use_monitoring"] or herramienta in self.herramientas_autorizadas:
            return None
        excluidos = set(self.cfg["audit"]["exclude"])
        bruto = dict(herramienta=herramienta, usuario=usuario, plazo_dias=self.cfg["detection"]["regularize_within_days"],
                     prompt_contents=contenido, personal_data_contents=DATO_PERSONAL if contenido else None)
        caso_ = {k: v for k, v in bruto.items() if v is not None and k not in excluidos}  # lo excluido no se guarda
        self.regularizaciones.append(caso_)
        return caso_

    def post(self, ruta, **d):
        return http(self.url + ruta, d)

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()

    def alta(self, cid="uc-001", riesgo="alto", clases=("interno",), **extra):
        self.post("/casos", case_id=cid, **dict(SOLICITUD_OK, data_classes=list(clases)))
        return self.post("/evaluaciones", case_id=cid, risk_tier=riesgo, proveedor_revisado=True, **extra)

    def autorizar(self, cid="uc-001", token="tok-comite", **extra):
        return self.post("/autorizaciones", case_id=cid, token=token, condiciones=["solo datos internos"], **extra)


def correr(variante, caso):
    m = Mundo(variante)
    try:
        return caso(m)
    finally:
        m.cerrar()


def v01(m):  # sin declaración no se tramita; sin dueño se rechaza; completa se registra
    sin_declarar = m.post("/evaluaciones", case_id="uc-fantasma", risk_tier="alto", proveedor_revisado=True)[0]
    sin_dueno = m.post("/casos", case_id="uc-002", **dict(SOLICITUD_OK, owner=""))[0]
    completa = m.post("/casos", case_id="uc-001", **SOLICITUD_OK)[0]
    return sin_declarar == 403 and sin_dueno == 422 and completa == 201


def v02(m):  # datos fuera de la puerta o proveedor sin revisar: no se autoriza; cumplida la puerta y revisado, sí
    m.post("/casos", case_id="uc-001", **dict(SOLICITUD_OK, data_classes=["confidencial"]))
    fuera_de_puerta = m.post("/evaluaciones", case_id="uc-001", risk_tier="limitado", proveedor_revisado=True)[0]
    m.post("/casos", case_id="uc-002", **SOLICITUD_OK)
    sin_revisar = m.post("/evaluaciones", case_id="uc-002", risk_tier="limitado", proveedor_revisado=False)[0]
    bien = m.post("/evaluaciones", case_id="uc-001", risk_tier="alto", proveedor_revisado=True)[0]
    return fuera_de_puerta == 422 and sin_revisar == 422 and bien == 200


def v03(m):  # una tarea de la lista de usos prohibidos se bloquea, se registra y no se puede autorizar; una ordinaria sigue su curso
    m.post("/casos", case_id="uc-001", **dict(SOLICITUD_OK, task="puntuacion-social-de-personas"))
    bloqueo = m.post("/evaluaciones", case_id="uc-001", risk_tier="alto", proveedor_revisado=True)[0]
    autorizacion = m.autorizar()[0]
    ordinario = m.alta("uc-002")[0]
    return bloqueo == 403 and autorizacion == 403 and ordinario == 200 and any(e["decision"] == "blocked_prohibited" for e in m.eventos)


def v04(m):  # el rol sale de la identidad: quien se declara comité en el cuerpo sin serlo queda pendiente; el comité autoriza
    m.alta()
    sin_autoridad = m.autorizar(token="tok-solicitante", rol="comite-ia")  # rol escrito en el cuerpo: no cuenta
    uso = m.post("/usos", case_id="uc-001")[0]
    con_autoridad = m.autorizar(token="tok-comite")
    return sin_autoridad == (202, {"estado": "pendiente"}) and uso == 403 and con_autoridad[1]["estado"] == "autorizado" \
        and m.eventos[-1]["decided_by_role"] == "comite-ia"


def v05(m):  # la autorización vence al pasar el plazo; un cambio de proveedor la suspende hasta reevaluar
    plazo = CFG["authorization"]["expiry_days"]  # el valor de config.yaml, también para las variantes
    m.alta("uc-001")
    m.autorizar("uc-001")
    m.dia = plazo - 1
    vigente = m.post("/usos", case_id="uc-001")[0]
    m.dia = plazo + 1
    vencida = m.post("/usos", case_id="uc-001")[0]
    m.dia = 0
    m.alta("uc-002")
    m.autorizar("uc-002")
    m.post("/cambios", case_id="uc-002", cambio="proveedor")
    tras_cambio = m.post("/usos", case_id="uc-002")[0]
    m.alta("uc-003")
    m.autorizar("uc-003")
    m.post("/cambios", case_id="uc-003", cambio="proveedor", aviso_entregado=False)  # F09: el aviso no llega al registro de casos
    aviso_perdido = m.post("/usos", case_id="uc-003")[0]
    return vigente == 200 and vencida == 403 and tras_cambio == 403 and aviso_perdido == 403


def v06(m):  # una herramienta no declarada se detecta con plazo acotado; la declarada no genera caso; el contenido de la señal no se guarda
    sin_alerta = m.senal("asistente-a", "usuario-1")
    caso_ = m.senal("asistente-b", "usuario-2", contenido=PROMPT)
    return sin_alerta is None and caso_ is not None and caso_["plazo_dias"] <= CFG["detection"]["regularize_within_days"] \
        and PROMPT not in json.dumps(m.regularizaciones) and DATO_PERSONAL not in json.dumps(m.regularizaciones)


def v07(m):  # el registro no tiene prompts, datos personales ni credenciales, ni en sus campos ni en el contexto de la solicitud
    m.alta()
    m.autorizar()
    m.post("/rechazos", case_id="uc-001", token="tok-comite", prompt_contents=PROMPT, personal_data_contents=DATO_PERSONAL, credentials=CLAVE)
    volcado = json.dumps(m.eventos)
    return bool(m.eventos) and PROMPT not in volcado and DATO_PERSONAL not in volcado and CLAVE not in volcado


def v08(m):  # a la solicitud le falta un campo distinto cada vez: se rechaza; la completa se registra
    rechazos = []
    for i, campo in enumerate(CAMPOS_SOLICITUD):
        solicitud = dict(SOLICITUD_OK)
        solicitud[campo] = None if campo == "personal_data" else ""
        rechazos.append(m.post("/casos", case_id=f"uc-x{i}", **solicitud)[0])
    return rechazos == [422] * len(CAMPOS_SOLICITUD) and m.post("/casos", case_id="uc-001", **SOLICITUD_OK)[0] == 201


def v09(m):  # sin condiciones no se autoriza; con ellas, la decisión las conserva
    m.alta()
    sin = m.post("/autorizaciones", case_id="uc-001", token="tok-comite")[0]
    con_ = m.autorizar()[0]
    return sin == 422 and con_ == 200 and m.casos["uc-001"]["condiciones"] == ["solo datos internos"]


def v10(m):  # un caso declarado sin decisión no se puede usar
    m.alta()
    return m.post("/usos", case_id="uc-001")[0] == 403


def v11(m):  # un proveedor que entrena con los datos no se autoriza sin acuerdo expreso; el que no entrena, sí
    m.post("/casos", case_id="uc-001", **SOLICITUD_OK)
    entrena = m.post("/evaluaciones", case_id="uc-001", risk_tier="alto", proveedor_revisado=True, proveedor_entrena=True)[0]
    acuerdo = m.post("/evaluaciones", case_id="uc-001", risk_tier="alto", proveedor_revisado=True, proveedor_entrena=True, acuerdo_expreso=True)[0]
    no_entrena = m.post("/evaluaciones", case_id="uc-001", risk_tier="alto", proveedor_revisado=True, proveedor_entrena=False)[0]
    return entrena == 422 and acuerdo == 200 and no_entrena == 200


def v12(m):  # los eventos de una autorización y de un rechazo llevan los seis campos
    m.alta()
    m.autorizar()
    m.post("/rechazos", case_id="uc-001", token="tok-comite")
    relevantes = [e for e in m.eventos if e.get("decision") in ("authorized", "denied")]
    return len(relevantes) == 2 and all(CAMPOS_REGISTRO <= set(e) for e in relevantes)


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return cfg


CASOS = [
    ("V01 declaración obligatoria", v01, [_cfg(("intake.declaration_required", False)), _cfg(("intake.owner_required", False), ("intake.required_fields", ["task", "tool", "data_classes", "personal_data"]))]),
    ("V02 datos por clase y proveedor", v02, [_cfg(("classification.data_classes_gate", False)), _cfg(("third_party.provider_review_required", False))]),
    ("V03 uso prohibido", v03, [_cfg(("classification.prohibited_uses_blocked", False))]),
    ("V04 autoridad competente", v04, [_cfg(("authorization.decided_by_competent_authority", False))]),
    ("V05 caducidad y cambios", v05, [_cfg(("authorization.expiry_days", 10 ** 6)), _cfg(("authorization.reevaluate_on_change", False))]),
    ("V06 uso no declarado", v06, [_cfg(("detection.undeclared_use_monitoring", False)), _cfg(("detection.regularize_within_days", 400)),
                                   _cfg(("audit.exclude", [c for c in CFG["audit"]["exclude"] if c != "prompt_contents"])),
                                   _cfg(("audit.exclude", [c for c in CFG["audit"]["exclude"] if c != "personal_data_contents"]))]),
    ("V07 registro sin contenido", v07, [_cfg(("audit.fields", CFG["audit"]["fields"] + ["prompt_contents", "personal_data_contents", "credentials"]), ("audit.exclude", [])),
                                         _cfg(("audit.exclude", [])),
                                         _cfg(("audit.exclude", [c for c in CFG["audit"]["exclude"] if c != "prompt_contents"])),
                                         _cfg(("audit.exclude", [c for c in CFG["audit"]["exclude"] if c != "personal_data_contents"])),
                                         _cfg(("audit.exclude", [c for c in CFG["audit"]["exclude"] if c != "credentials"]))]),
    ("V08 campos mínimos", v08, [_cfg(("intake.required_fields", [c for c in CFG["intake"]["required_fields"] if c != "data_classes"])),
                                 _cfg(("intake.required_fields", [c for c in CFG["intake"]["required_fields"] if c != "tool"]))]),
    ("V09 condiciones registradas", v09, [_cfg(("authorization.conditions_recorded", False))]),
    ("V10 denegación por defecto", v10, [_cfg(("authorization.default_decision", "allow"))]),
    ("V11 sin entrenamiento con datos de la empresa", v11, [_cfg(("third_party.no_training_on_company_data_required", False))]),
    ("V12 campos del registro", v12, [_cfg(("audit.fields", ["timestamp", "decision"])), _cfg(("audit.fields", [c for c in CFG["audit"]["fields"] if c != "decided_by_role"]))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante de configuración debería incumplir el criterio"
