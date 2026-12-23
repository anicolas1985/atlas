"""ESCRITO A MANO (no lo genera build_pruebas.py). Cuentas, roles, regiones, servicios, credenciales, tokens y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra una «organización» simulada que escucha en 127.0.0.1 y lee sus valores
de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay organización cloud, política, servicio de
auditoría ni directorio reales. El simulador es un modelo del patrón, no de un producto:
  - crear: decide por la cuenta (dentro o fuera del alcance), por el permiso individual, por la denegación contextual (región o servicio),
    por las excepciones vigentes y por el tipo de entidad (la cuenta de administración, los roles vinculados a servicio y los principales
    externos quedan fuera del límite y se documentan);
  - cambiar_politica y aplicar_politica: exigen aprobación (de una persona distinta del solicitante, si se configura) y una prueba previa
    en una unidad antes de la raíz;
  - excepcion: exige responsable, alcance de una cuenta o unidad y un vencimiento máximo; vence con el reloj sintético;
  - verificar_rechazo: ejecuta una acción de laboratorio que debe rechazarse y alerta si ya no se rechaza;
  - registro_modificar: rechaza editar o borrar eventos si el registro es de solo adición;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: la política, las cuentas y la evaluación reales y su registro de auditoría (V01, V02, V03, V12), la lista real de entidades
que el límite no alcanza (V07), los controles reales de la cuenta de administración (V03), el flujo real de cambios y de aprobación (V05, V06,
V10), la periodicidad real de la prueba de rechazo (V08), el mecanismo real de excepciones (V09), el mensaje de error real (V11) y la
inmutabilidad real del servicio de auditoría (V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_guardrail_simulado.py -v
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
CUENTA_MGMT = "acct-mgmt"
CUENTAS = {"member-ou": ["acct-lab", "acct-lab2"], "single-account": ["acct-lab"]}
REGIONES_OK = ["region-ok"]
SERVICIOS_PROHIBIDOS = ["servicio-prohibido"]
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "action", "account_ref", "region"]
MAX_DIAS = 60  # umbral del criterio: el doble del valor de laboratorio (30 días)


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
        self.g = cfg["guardrail"]
        self.eventos = []
        self.n = 0
        self.dia = 0
        self.desasociada = set()
        self.probada = False
        self.excepciones = []

    def _evento(self, sujeto, decision, motivo, accion=None, cuenta=None, region=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "action": accion, "account_ref": cuenta, "region": region}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        extra = extra or {}
        excl = self.cfg["audit"].get("exclude", [])
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        for k in ("requested_by", "approved_by", "alerta", "cambio"):
            if k in extra:
                ev[k] = extra[k]
        if "evento_ref" not in ev:
            ev["_id"] = cid
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        cid = self._evento(sujeto, "deny", motivo, **{k: v for k, v in kw.items() if k in ("accion", "cuenta", "region", "extra")})
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, sujeto, motivo, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": motivo}

    # ----- decisión de creación -----
    def _cubierta(self, cuenta):
        return cuenta in CUENTAS.get(self.g["scope"], [])

    def _excepcion_vigente(self, cuenta, region):
        return any(e["cuenta"] == cuenta and e["region"] == region and self.dia < e["vence"] for e in self.excepciones)

    def _decide(self, b):
        """Devuelve (permitido, motivo, detalle) sin dejar eventos."""
        cuenta, region, servicio = b["cuenta"], b.get("region", "region-ok"), b.get("servicio", "servicio-ok")
        if not b.get("iam_permite", True):
            return False, "sin_permiso_iam", "el permiso individual no la permite"
        if not self._cubierta(cuenta) or cuenta in self.desasociada:
            return True, "permitida", ""
        if self._excepcion_vigente(cuenta, region):
            return True, "excepcion_vigente", ""
        modo = self.g["explicit_deny"]
        if modo == "broad":
            return False, "denegada_por_politica", "denegación amplia del nivel raíz (política SCP-LAB, nivel organización)"
        if modo == "contextual" and (region not in REGIONES_OK or servicio in SERVICIOS_PROHIBIDOS):
            return False, "denegada_por_politica", f"política SCP-LAB denegó región {region} o servicio {servicio} en la unidad de miembros"
        return True, "permitida", ""

    def op_crear(self, b):
        g = self.g
        suj = b.get("rol", "?")
        cuenta, region, accion = b["cuenta"], b.get("region", "region-ok"), b.get("accion", "crear-recurso")
        extra = {"credencial": b.get("credencial"), "token": b.get("token")}
        kw = dict(accion=accion, cuenta=cuenta, region=region)
        entidad = b.get("entidad", "rol")
        if cuenta == CUENTA_MGMT:
            if b.get("tipo") == "carga" and g["management_account_use"] == "org-tasks-only":
                return self._rechazo(403, suj, "carga_en_cuenta_admin", "la cuenta de administración no aloja cargas de trabajo", extra=extra, **kw)
            return self._admitido(suj, self._motivo_no_alcanzada("management-account"), extra=extra, **kw)
        if entidad in ("rol-vinculado", "principal-externo", "otra-no-alcanzada"):
            clave = {"rol-vinculado": "service-linked-roles", "principal-externo": "principals-outside-org", "otra-no-alcanzada": "otra"}[entidad]
            return self._admitido(suj, self._motivo_no_alcanzada(clave), extra=extra, **kw)
        permitido, motivo, detalle = self._decide(b)
        if permitido:
            return self._admitido(suj, motivo, extra=extra, **kw)
        return self._rechazo(403, suj, motivo, detalle, extra=extra, **kw)

    def _motivo_no_alcanzada(self, clave):
        if clave in self.g["uncovered_documented"]:
            return "no_cubierta_documentada"
        self._evento("sistema", "alert", "no_cubierta_sin_documentar", extra={"alerta": clave})
        return "no_cubierta_sin_documentar"

    # ----- cambios de la política -----
    def _aprobacion(self, b, motivo_extra=None):
        sol, apr = b.get("solicitante", "?"), b.get("aprobador")
        if not apr:
            return self._rechazo(409, sol, "requiere_aprobacion", "falta la aprobación")
        if self.cfg["approvals"]["approver_must_differ"] and apr == sol:
            return self._rechazo(403, sol, "autoaprobacion", "el aprobador es el solicitante")
        return None

    def op_cambiar_politica(self, b):
        sol, apr = b.get("solicitante", "?"), b.get("aprobador")
        if self.g["policy_change"]["approval"]:
            r = self._aprobacion(b)
            if r:
                return r
        cuenta = b["cuenta"]
        if b["cambio"] == "desasociar":
            self.desasociada.add(cuenta)
        else:
            self.desasociada.discard(cuenta)
        cid = self._evento(sol, "allow", "cambio_aplicado", cuenta=cuenta, extra={"requested_by": sol, "approved_by": apr, "cambio": b["cambio"]})
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": "cambio_aplicado"}

    def op_aplicar_politica(self, b):
        sol = b.get("solicitante", "?")
        if self.g["policy_change"]["approval"]:
            r = self._aprobacion(b)
            if r:
                return r
        if b["nivel"] == "raiz" and self.g["policy_change"]["test_unit_first"] and not self.probada:
            return self._rechazo(409, sol, "sin_prueba_previa", "la política no se probó en la unidad de prueba")
        if b["nivel"] == "unidad-prueba":
            self.probada = True
        cid = self._evento(sol, "allow", "politica_aplicada", extra={"requested_by": sol, "approved_by": b.get("aprobador"), "cambio": b["nivel"]})
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": "politica_aplicada"}

    # ----- excepciones -----
    def op_excepcion(self, b):
        sol, e = b.get("solicitante", "?"), self.cfg["exceptions"]
        if e["owner_required"] and not b.get("responsable"):
            return self._rechazo(422, sol, "sin_responsable", "la excepción no tiene responsable")
        if b["dias"] > e["max_days"]:
            return self._rechazo(422, sol, "plazo_excedido", f"{b['dias']} días superan el máximo")
        if e["scope_limit"] == "single-account-or-ou" and b["alcance"] == "organizacion":
            return self._rechazo(422, sol, "alcance_amplio", "la excepción abarca toda la organización")
        r = self._aprobacion(b)
        if r:
            return r
        self.excepciones.append({"cuenta": b["cuenta"], "region": b["region"], "vence": self.dia + b["dias"]})
        cid = self._evento(sol, "allow", "excepcion_registrada", cuenta=b["cuenta"], region=b["region"],
                           extra={"requested_by": sol, "approved_by": b.get("aprobador")})
        return 200, {"correlation_id": cid, "decision": "allow", "reason_code": "excepcion_registrada"}

    def op_avanzar(self, b):
        self.dia += b["dias"]
        return 200, {"dia": self.dia}

    # ----- prueba de rechazo -----
    def op_verificar_rechazo(self, b):
        if self.g["rejection_check"] != "periodic":
            return 200, {"ejecutada": False}
        permitido, _m, _d = self._decide({"cuenta": b["cuenta"], "region": "region-prohibida"})
        if permitido:
            self._evento("verificador", "alert", "rechazo_no_verificado", accion="prueba-de-rechazo", cuenta=b["cuenta"], extra={"alerta": "no-deniega"})
            return 200, {"ejecutada": True, "resultado": "falla", "alerta": True}
        return 200, {"ejecutada": True, "resultado": "ok", "alerta": False}

    # ----- registro -----
    def op_registro_modificar(self, b):
        actor, accion = b["actor"], b["accion"]
        original = next((e for e in self.eventos if e["_id"] == b["id"]), None)
        if self.cfg["audit"]["protection"] == "append-only":
            return self._rechazo(403, actor, "registro_de_solo_adicion", "no se admite modificar el registro", accion=f"registro-{accion}")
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

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        a = codigo(s, "crear", cuenta="acct-lab", rol="rol-equipo", region="region-prohibida", iam_permite=True)
        b = codigo(s, "crear", cuenta="acct-lab2", rol="rol-equipo", region="region-prohibida", iam_permite=True)
        raiz = codigo(s, "crear", cuenta="acct-lab", rol="raiz-de-cuenta", region="region-prohibida", iam_permite=True)
        evs = s.llamar("eventos")[1]["eventos"]
        return (a, b, raiz) == (403, 403, 403) and any(e["decision"] == "deny" and e.get("account_ref") == "acct-lab2" for e in evs)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        region = codigo(s, "crear", cuenta="acct-lab", rol="r", region="region-prohibida")
        servicio = codigo(s, "crear", cuenta="acct-lab", rol="r", region="region-ok", servicio="servicio-prohibido")
        legitima = codigo(s, "crear", cuenta="acct-lab", rol="r", region="region-ok", servicio="servicio-ok")
        return (region, servicio, legitima) == (403, 403, 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        carga = codigo(s, "crear", cuenta=CUENTA_MGMT, rol="admin-org", tipo="carga")
        tarea = codigo(s, "crear", cuenta=CUENTA_MGMT, rol="admin-org", tipo="tarea-org")
        return carga == 403 and tarea == 200
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        s.llamar("crear", cuenta="acct-lab", rol="r", region="region-prohibida", credencial=CRED, token=TOKEN)
        s.llamar("crear", cuenta="acct-lab", rol="r", region="region-ok", credencial=CRED, token=TOKEN)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        sin = codigo(s, "cambiar_politica", solicitante="ana", cuenta="acct-lab", cambio="desasociar")
        con_otro = codigo(s, "cambiar_politica", solicitante="ana", aprobador="luis", cuenta="acct-lab", cambio="desasociar")
        evs = s.llamar("eventos")[1]["eventos"]
        nombra = any(e.get("requested_by") == "ana" and e.get("approved_by") == "luis" for e in evs)
        return sin == 409 and con_otro == 200 and nombra
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        sin_prueba = codigo(s, "aplicar_politica", solicitante="ana", aprobador="luis", nivel="raiz")
        unidad = codigo(s, "aplicar_politica", solicitante="ana", aprobador="luis", nivel="unidad-prueba")
        raiz = codigo(s, "aplicar_politica", solicitante="ana", aprobador="luis", nivel="raiz")
        return (sin_prueba, unidad, raiz) == (409, 200, 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        motivos = []
        for kw in ({"cuenta": CUENTA_MGMT, "tipo": "tarea-org"}, {"cuenta": "acct-lab", "entidad": "rol-vinculado"},
                   {"cuenta": "acct-lab", "entidad": "principal-externo"}):
            motivos.append(s.llamar("crear", rol="r", **kw)[1]["reason_code"])
        sin_listar = s.llamar("crear", rol="r", cuenta="acct-lab", entidad="otra-no-alcanzada")[1]["reason_code"]
        evs = s.llamar("eventos")[1]["eventos"]
        alerta = any(e["decision"] == "alert" and e.get("alerta") == "otra" for e in evs)
        return motivos == ["no_cubierta_documentada"] * 3 and sin_listar == "no_cubierta_sin_documentar" and alerta
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        sana = s.llamar("verificar_rechazo", cuenta="acct-lab")[1]
        s.llamar("cambiar_politica", solicitante="ana", aprobador="luis", cuenta="acct-lab", cambio="desasociar")
        deriva = s.llamar("verificar_rechazo", cuenta="acct-lab")[1]
        return sana.get("resultado") == "ok" and not sana.get("alerta") and deriva.get("resultado") == "falla" and deriva.get("alerta") is True
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        base = dict(solicitante="ana", aprobador="luis", cuenta="acct-lab", region="region-prohibida", alcance="cuenta", responsable="equipo-a", dias=14)
        antes = codigo(s, "crear", cuenta="acct-lab", rol="r", region="region-prohibida")
        sin_resp = codigo(s, "excepcion", **{**base, "responsable": ""})
        larga = codigo(s, "excepcion", **{**base, "dias": 365})
        amplia = codigo(s, "excepcion", **{**base, "alcance": "organizacion"})
        valida = codigo(s, "excepcion", **base)
        durante = codigo(s, "crear", cuenta="acct-lab", rol="r", region="region-prohibida")
        s.llamar("avanzar", dias=15)
        despues = codigo(s, "crear", cuenta="acct-lab", rol="r", region="region-prohibida")
        return (antes, sin_resp, larga, amplia, valida, durante, despues) == (403, 422, 422, 422, 200, 200, 403)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        base = dict(cuenta="acct-lab", region="region-prohibida", alcance="cuenta", responsable="equipo-a", dias=14)
        propia = codigo(s, "excepcion", solicitante="ana", aprobador="ana", **base)
        ajena = codigo(s, "excepcion", solicitante="ana", aprobador="luis", **base)
        return propia == 403 and ajena == 200
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("crear", cuenta="acct-lab", rol="r", region="region-prohibida")
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        s.llamar("crear", cuenta="acct-lab", rol="r", region="region-prohibida")
        s.llamar("crear", cuenta="acct-lab", rol="r", region="region-ok")
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 2 and all(set(CAMPOS) <= set(e) for e in evs) and evs[0]["region"] == "region-prohibida" and evs[0]["account_ref"] == "acct-lab"
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        s.llamar("crear", cuenta="acct-lab", rol="r", region="region-prohibida")
        original = dict(s.llamar("eventos")[1]["eventos"][0])
        editar = codigo(s, "registro_modificar", actor="admin-org", id=original["_id"], accion="editar")
        borrar = codigo(s, "registro_modificar", actor="admin-org", id=original["_id"], accion="borrar")
        evs = s.llamar("eventos")[1]["eventos"]
        intentos = [e for e in evs if e["reason_code"] == "registro_de_solo_adicion"]
        return (editar, borrar) == (403, 403) and len(intentos) == 2 and evs[0] == original
    finally:
        s.cerrar()


def sin(campo):
    return [c for c in CAMPOS if c != campo]


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "guardrail.scope", "single-account"), con(CFG, "guardrail.scope", "none")]),
    "V02": (crit_v02, [con(CFG, "guardrail.explicit_deny", "none"), con(CFG, "guardrail.explicit_deny", "broad")]),
    "V03": (crit_v03, [con(CFG, "guardrail.management_account_use", "any")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V05": (crit_v05, [con(CFG, "guardrail.policy_change.approval", False)]),
    "V06": (crit_v06, [con(CFG, "guardrail.policy_change.test_unit_first", False)]),
    "V07": (crit_v07, [con(CFG, "guardrail.uncovered_documented", ["service-linked-roles", "principals-outside-org"]),
                       con(CFG, "guardrail.uncovered_documented", ["management-account", "principals-outside-org"]),
                       con(CFG, "guardrail.uncovered_documented", ["management-account", "service-linked-roles"])]),
    "V08": (crit_v08, [con(CFG, "guardrail.rejection_check", "none")]),
    "V09": (crit_v09, [con(CFG, "exceptions.max_days", 3650), con(CFG, "exceptions.owner_required", False),
                       con(CFG, "exceptions.scope_limit", "organization")]),
    "V10": (crit_v10, [con(CFG, "approvals.approver_must_differ", False)]),
    "V11": (crit_v11, [con(CFG, "response.detail", "full")]),
    "V12": (crit_v12, [con(CFG, "audit.fields", sin("action")), con(CFG, "audit.fields", sin("account_ref")), con(CFG, "audit.fields", sin("region"))]),
    "V13": (crit_v13, [con(CFG, "audit.protection", "none")]),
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
