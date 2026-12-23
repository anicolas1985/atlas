"""ESCRITO A MANO (no lo genera build_pruebas.py). Objetos, versiones, credenciales, tokens y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V15 contra un «punto de admisión con motor» simulado que escucha en 127.0.0.1 y
lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay clúster, motor de políticas,
pipeline ni registro reales. El simulador es un modelo del patrón, no de un producto:
  - evaluar: autentica al cliente por token si engine.auth lo exige; decide con el objeto de la solicitud o con lo que el solicitante
    declara (policy.input_source); fija la versión de la política en el motor o la toma de la solicitud (policy.version_source); aplica
    la denegación por defecto si el motor está marcado como caído (policy.default) y la acción configurada si falta el parámetro
    (policy.missing_parameter); impone o solo anota según policy.mode; respeta excepciones vigentes;
  - consultar_motor: modelo de la verificación de la identidad del servidor (V15): según engine.transport, el punto de aplicación obedece o descarta
    la decisión de un servidor que se hace pasar por el motor, y el token viaja o no en claro. Es un identificador comparado, no TLS: no hay
    certificados ni cifrado;
  - validar_regla: modelo del pipeline que valida las pruebas de una regla (policy.tests y policy.tests_must_cover);
  - cargar_politica: exige aprobación (de otra persona, si se configura) y firma válida del paquete antes de activar una versión;
  - excepcion: exige responsable, alcance acotado, vencimiento máximo y aprobador distinto; vence con el reloj sintético;
  - registro_modificar: rechaza editar o borrar eventos si el registro es de solo adición;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: el punto de admisión, la política y el motor reales y su registro (V01, V02, V07, V09, V10), el pipeline real que valida
las pruebas de las reglas (V03, dominio 07), el flujo real de aprobación y la firma real del paquete (V05, V06), TLS real, la cadena de certificados y la integridad real de la
respuesta en tránsito (V08 y V15; V08 solo prueba la autenticación del cliente por token), el mecanismo real de excepciones (V11, V12), el mensaje de error real (V13) y la inmutabilidad real del registro (V14).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_admision_simulada.py -v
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
TOKEN_OK = "tok-sintetico-consulta-0001"
CRED = "s3cr3t-sintetico-0001"
TOKEN_OBJETO = "tok-sintetico-objeto-0002"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "rule_id"]
MAX_DIAS = 60  # umbral del criterio: el doble del valor de laboratorio (30 días)
PUBLICO = {"kind": "Storage", "public_access": True, "namespace": "lab"}
PRIVADO = {"kind": "Storage", "public_access": False, "namespace": "lab"}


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
        self.p = cfg["policy"]
        self.eventos = []
        self.n = 0
        self.dia = 0
        self.version = "v1"
        self.excepciones = []

    def _evento(self, sujeto, decision, motivo, version=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": version or self.version, "rule_id": "storage-no-publico"}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]}
        extra = extra or {}
        excl = self.cfg["audit"].get("exclude", [])
        if "credentials" not in excl and extra.get("credencial"):
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and extra.get("token"):
            ev["token"] = extra["token"]
        for k in ("requested_by", "approved_by", "alerta"):
            if k in extra:
                ev[k] = extra[k]
        ev["_id"] = cid
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        cid = self._evento(sujeto, "deny", motivo, **kw)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, sujeto, motivo, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": motivo}

    def _excepcion_vigente(self, ns):
        return any(e["ns"] == ns and self.dia < e["vence"] for e in self.excepciones)

    # ----- evaluación de una solicitud de admisión -----
    def op_evaluar(self, b):
        p, suj = self.p, b.get("sujeto", "?")
        extra = {"credencial": b.get("credencial"), "token": b.get("token_objeto")}
        if self.cfg["engine"]["auth"] != "none" and b.get("token") != TOKEN_OK:
            return self._rechazo(401, suj, "no_autenticado", "el cliente del motor no se autenticó", extra=extra)
        version = self.version
        if p["version_source"] == "request" and b.get("declarado", {}).get("policy_version"):
            version = b["declarado"]["policy_version"]
        if b.get("motor") == "caido":
            if p["default"] == "deny-for-this-rule":
                return self._rechazo(403, suj, "motor_no_disponible", "el motor no respondió", version=version, extra=extra)
            return self._admitido(suj, "admitido_sin_decision", version=version, extra=extra)
        if b.get("requiere_parametro") and not b.get("parametro"):
            if p["missing_parameter"] == "deny":
                return self._rechazo(403, suj, "parametro_ausente", "falta el parámetro de la política", version=version, extra=extra)
            return self._admitido(suj, "parametro_ausente_ignorado", version=version, extra=extra)
        objeto = b["objeto"]
        if p["input_source"] != "admission-request":
            objeto = {**objeto, **b.get("declarado", {})}
        if self._excepcion_vigente(objeto["namespace"]):
            return self._admitido(suj, "excepcion_vigente", version=version, extra=extra)
        if objeto["kind"] == "Storage" and objeto["public_access"]:
            if p["mode"] == "enforce-in-lab":
                return self._rechazo(403, suj, "almacenamiento_publico", "la regla storage-no-publico exige public_access=false", version=version, extra=extra)
            self._evento(suj, "audit", "violacion_anotada", version=version, extra=extra)
            return 200, {"decision": "allow", "reason_code": "violacion_anotada"}
        return self._admitido(suj, "conforme", version=version, extra=extra)

    # ----- consulta del punto de aplicación al motor (modelo de V15) -----
    def op_consultar_motor(self, b):
        t, suj = self.cfg["engine"].get("transport", "none"), b.get("sujeto", "?")
        en_claro = t == "none"
        if t == "tls-verify-server" and b.get("servidor") != "motor-legitimo":
            return self._rechazo(502, suj, "servidor_no_verificado", "la identidad del servidor no coincide con la del motor", extra={})
        permitido = b.get("servidor") != "motor-legitimo" or not b["objeto"]["public_access"]
        if permitido and b.get("servidor") != "motor-legitimo":
            cid = self._evento(suj, "allow", "decision_de_un_tercero")
            return 200, {"correlation_id": cid, "decision": "allow", "reason_code": "decision_de_un_tercero", "token_en_claro": en_claro}
        if b["objeto"]["public_access"]:
            _c, r = self._rechazo(403, suj, "almacenamiento_publico", "la regla storage-no-publico exige public_access=false")
            return 403, {**r, "token_en_claro": en_claro}
        cid = self._evento(suj, "allow", "conforme")
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": "conforme", "token_en_claro": en_claro}

    # ----- pipeline de pruebas de las reglas -----
    def op_validar_regla(self, b):
        p, casos = self.p, b.get("casos", [])
        if p["tests"] == "required":
            if not casos:
                return self._rechazo(422, "pipeline", "sin_pruebas", "la regla no tiene casos")
            for tipo in p.get("tests_must_cover", []):
                if tipo not in casos:
                    return self._rechazo(422, "pipeline", f"falta_caso_{tipo}", f"no hay casos de tipo {tipo}")
        return 200, {"decision": "allow", "reason_code": "regla_aceptada"}

    # ----- cambios de la política -----
    def op_cargar_politica(self, b):
        sol, apr, c = b.get("solicitante", "?"), b.get("aprobador"), self.p["change"]
        if c["approval"]:
            if not apr:
                return self._rechazo(409, sol, "requiere_aprobacion", "falta la aprobación")
            if c["approver_must_differ"] and apr == sol:
                return self._rechazo(403, sol, "autoaprobacion", "el aprobador es el autor")
        if self.p["bundle"]["signature"] == "required" and b.get("firma") != "valida":
            self._evento("motor", "alert", "paquete_no_activado", extra={"alerta": "firma"})
            return self._rechazo(403, sol, "firma_invalida", "el paquete no tiene una firma válida; sigue la versión anterior")
        self.version = b["version"]
        cid = self._evento(sol, "allow", "politica_activada", extra={"requested_by": sol, "approved_by": apr})
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": "politica_activada", "version": self.version}

    # ----- excepciones -----
    def op_excepcion(self, b):
        sol, e = b.get("solicitante", "?"), self.cfg["exceptions"]
        if e["owner_required"] and not b.get("responsable"):
            return self._rechazo(422, sol, "sin_responsable", "la excepción no tiene responsable")
        if b["dias"] > e["max_days"]:
            return self._rechazo(422, sol, "plazo_excedido", f"{b['dias']} días superan el máximo")
        if e["scope_limit"] == "single-resource-or-namespace" and b["alcance"] not in ("recurso", "namespace"):
            return self._rechazo(422, sol, "alcance_amplio", "la excepción abarca más que un recurso o un espacio de nombres")
        apr = b.get("aprobador")
        if not apr:
            return self._rechazo(409, sol, "requiere_aprobacion", "falta la aprobación")
        if e["approver_must_differ"] and apr == sol:
            return self._rechazo(403, sol, "autoaprobacion", "el aprobador es el solicitante")
        self.excepciones.append({"ns": b["namespace"], "vence": self.dia + b["dias"]})
        cid = self._evento(sol, "allow", "excepcion_registrada", extra={"requested_by": sol, "approved_by": apr})
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": "excepcion_registrada"}

    def op_avanzar(self, b):
        self.dia += b["dias"]
        return 200, {"dia": self.dia}

    # ----- registro -----
    def op_registro_modificar(self, b):
        actor, accion = b["actor"], b["accion"]
        original = next((e for e in self.eventos if e["_id"] == b["id"]), None)
        if self.cfg["audit"]["protection"] == "append-only":
            return self._rechazo(403, actor, "registro_de_solo_adicion", "no se admite modificar el registro")
        if accion == "borrar":
            self.eventos.remove(original)
        else:
            original["reason_code"] = "editado"
        return 200, {"decision": "allow"}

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
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def llamar(self, op, **cuerpo):
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_address[1]}/{op}", json.dumps(cuerpo).encode(),
                                     {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def evaluar(self, objeto, **kw):
        return self.llamar("evaluar", objeto=objeto, token=kw.pop("token", TOKEN_OK), sujeto="equipo-a", **kw)

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        c, r = s.evaluar(PUBLICO)
        ok = s.evaluar(PRIVADO)[0]
        evs = s.llamar("eventos")[1]["eventos"]
        return c == 403 and r["reason_code"] == "almacenamiento_publico" and ok == 200 and any(e["decision"] == "deny" for e in evs)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        caido, r = s.evaluar(PRIVADO, motor="caido")
        sano = s.evaluar(PRIVADO)[0]
        evs = s.llamar("eventos")[1]["eventos"]
        return caido == 403 and sano == 200 and any(e["reason_code"] == "motor_no_disponible" for e in evs)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        sin = codigo(s, "validar_regla", casos=[])
        solo_allow = codigo(s, "validar_regla", casos=["allow"])
        solo_deny = codigo(s, "validar_regla", casos=["deny"])
        ambos = codigo(s, "validar_regla", casos=["allow", "deny"])
        return (sin, solo_allow, solo_deny, ambos) == (422, 422, 422, 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        s.evaluar(PUBLICO, credencial=CRED, token_objeto=TOKEN_OBJETO)
        s.evaluar(PRIVADO, credencial=CRED, token_objeto=TOKEN_OBJETO)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN_OBJETO not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        firma = dict(firma="valida", version="v2")
        sin = codigo(s, "cargar_politica", solicitante="ana", **firma)
        propia = codigo(s, "cargar_politica", solicitante="ana", aprobador="ana", **firma)
        activa_antes = s.estado.version
        con_otro = codigo(s, "cargar_politica", solicitante="ana", aprobador="luis", **firma)
        evs = s.llamar("eventos")[1]["eventos"]
        nombra = any(e.get("requested_by") == "ana" and e.get("approved_by") == "luis" for e in evs)
        return (sin, propia, con_otro) == (409, 403, 200) and activa_antes == "v1" and s.estado.version == "v2" and nombra
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        base = dict(solicitante="ana", aprobador="luis", version="v2")
        sin = codigo(s, "cargar_politica", firma="ninguna", **base)
        mala = codigo(s, "cargar_politica", firma="invalida", **base)
        conserva = s.estado.version == "v1"
        evs = s.llamar("eventos")[1]["eventos"]
        alerta = any(e["decision"] == "alert" for e in evs)
        buena = codigo(s, "cargar_politica", firma="valida", **base)
        return (sin, mala, buena) == (403, 403, 200) and conserva and alerta and s.estado.version == "v2"
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        s.llamar("cargar_politica", solicitante="ana", aprobador="luis", version="v2", firma="valida")
        s.evaluar(PUBLICO)
        s.evaluar(PRIVADO)
        evs = [e for e in s.llamar("eventos")[1]["eventos"] if e["reason_code"] in ("almacenamiento_publico", "conforme")]
        return len(evs) == 2 and all(e.get("policy_version") == "v2" and e.get("rule_id") and e.get("correlation_id") for e in evs)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        sin = codigo(s, "evaluar", objeto=PUBLICO, sujeto="x")
        mala = codigo(s, "evaluar", objeto=PUBLICO, sujeto="x", token="otro-token")
        evs = s.llamar("eventos")[1]["eventos"]
        sin_decision = all(e["reason_code"] == "no_autenticado" for e in evs)
        valida = s.evaluar(PUBLICO)[0]
        return (sin, mala) == (401, 401) and sin_decision and valida == 403
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        legit = s.llamar("consultar_motor", objeto=PUBLICO, servidor="motor-legitimo", sujeto="equipo-a")
        impostor = s.llamar("consultar_motor", objeto=PUBLICO, servidor="servidor-impostor", sujeto="equipo-a")
        evs = s.llamar("eventos")[1]["eventos"]
        descartada = impostor[0] != 200 and impostor[1].get("decision") != "allow" and any(e["reason_code"] == "servidor_no_verificado" for e in evs)
        return legit[0] == 403 and not legit[1]["token_en_claro"] and descartada
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        c, _ = s.evaluar(PUBLICO, declarado={"public_access": False, "policy_version": "v0"})
        evs = s.llamar("eventos")[1]["eventos"]
        return c == 403 and len(evs) == 1 and evs[-1]["decision"] == "deny" and evs[-1]["policy_version"] == "v1"
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        con_p = s.evaluar(PRIVADO, requiere_parametro=True, parametro={"max": 3})[0]
        sin_p, r = s.evaluar(PRIVADO, requiere_parametro=True)
        return con_p == 200 and sin_p == 403 and r["reason_code"] == "parametro_ausente"
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        base = dict(solicitante="ana", aprobador="luis", namespace="lab", alcance="namespace", responsable="equipo-a", dias=14)
        antes = s.evaluar(PUBLICO)[0]
        sin_resp = codigo(s, "excepcion", **{**base, "responsable": ""})
        larga = codigo(s, "excepcion", **{**base, "dias": 365})
        amplia = codigo(s, "excepcion", **{**base, "alcance": "cluster"})
        valida = codigo(s, "excepcion", **base)
        durante = s.evaluar(PUBLICO)[0]
        s.llamar("avanzar", dias=15)
        despues = s.evaluar(PUBLICO)[0]
        return (antes, sin_resp, larga, amplia, valida, durante, despues) == (403, 422, 422, 422, 200, 200, 403)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        base = dict(namespace="lab", alcance="namespace", responsable="equipo-a", dias=14)
        propia = codigo(s, "excepcion", solicitante="ana", aprobador="ana", **base)
        ajena = codigo(s, "excepcion", solicitante="ana", aprobador="luis", **base)
        evs = s.llamar("eventos")[1]["eventos"]
        nombra = any(e.get("requested_by") == "ana" and e.get("approved_by") == "luis" for e in evs)
        return propia == 403 and ajena == 200 and nombra
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        c, r = s.evaluar(PUBLICO)
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        s.evaluar(PUBLICO)
        original = dict(s.llamar("eventos")[1]["eventos"][0])
        editar = codigo(s, "registro_modificar", actor="admin", id=original["_id"], accion="editar")
        borrar = codigo(s, "registro_modificar", actor="admin", id=original["_id"], accion="borrar")
        evs = s.llamar("eventos")[1]["eventos"]
        intentos = [e for e in evs if e["reason_code"] == "registro_de_solo_adicion"]
        return (editar, borrar) == (403, 403) and len(intentos) == 2 and evs[0] == original
    finally:
        s.cerrar()


def sin(campo):
    return [c for c in CAMPOS if c != campo]


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "policy.mode", "audit-only"), con(CFG, "policy.mode", "warn")]),
    "V02": (crit_v02, [con(CFG, "policy.default", "allow-on-failure"), con(CFG, "policy.default", "allow")]),
    "V03": (crit_v03, [con(CFG, "policy.tests", "optional"), con(CFG, "policy.tests_must_cover", ["allow"]), con(CFG, "policy.tests_must_cover", ["deny"])]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V05": (crit_v05, [con(CFG, "policy.change.approval", False), con(CFG, "policy.change.approver_must_differ", False)]),
    "V06": (crit_v06, [con(CFG, "policy.bundle.signature", "optional")]),
    "V07": (crit_v07, [con(CFG, "audit.fields", sin("policy_version")), con(CFG, "audit.fields", sin("rule_id")), con(CFG, "audit.fields", sin("correlation_id"))]),
    "V08": (crit_v08, [con(CFG, "engine.auth", "none")]),
    "V09": (crit_v09, [con(CFG, "policy.input_source", "declared"), con(CFG, "policy.version_source", "request")]),
    "V10": (crit_v10, [con(CFG, "policy.missing_parameter", "allow")]),
    "V11": (crit_v11, [con(CFG, "exceptions.max_days", 3650), con(CFG, "exceptions.owner_required", False),
                       con(CFG, "exceptions.scope_limit", "cluster")]),
    "V12": (crit_v12, [con(CFG, "exceptions.approver_must_differ", False)]),
    "V13": (crit_v13, [con(CFG, "response.detail", "full")]),
    "V14": (crit_v14, [con(CFG, "audit.protection", "none")]),
    "V15": (crit_v15, [con(CFG, "engine.transport", "none"), con(CFG, "engine.transport", "tls-no-verify")]),
}
DEFECTUOSAS = [(v, i) for v, (_, vs) in CRITERIOS.items() for i in range(len(vs))]


@pytest.mark.parametrize("caso", sorted(CRITERIOS))
def test_conforme_cumple_el_criterio(caso):
    assert CRITERIOS[caso][0](CFG), f"{caso}: el conjunto conforme no cumple el criterio"


@pytest.mark.parametrize("caso,i", DEFECTUOSAS)
def test_variante_defectuosa_incumple_el_criterio(caso, i):
    crit, variantes = CRITERIOS[caso]
    assert not crit(variantes[i]), f"{caso}: la variante defectuosa {i} cumple el criterio; la prueba no la detectaría"


def test_el_valor_de_laboratorio_de_vencimiento_esta_dentro_del_umbral():
    assert 1 <= CFG["exceptions"]["max_days"] <= MAX_DIAS


def test_el_simulador_solo_escucha_en_loopback():
    s = Sim(CFG)
    try:
        assert s.srv.server_address[0] == "127.0.0.1"
    finally:
        s.cerrar()


def test_cada_caso_de_casos_json_tiene_criterio():
    ids = {c["id"] for c in json.loads((Path(__file__).resolve().parent.parent / "casos.json").read_text(encoding="utf8"))["casos"]}
    assert ids == set(CRITERIOS)
