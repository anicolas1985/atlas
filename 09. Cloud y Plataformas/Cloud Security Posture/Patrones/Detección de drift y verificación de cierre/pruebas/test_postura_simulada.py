"""ESCRITO A MANO (no lo genera build_pruebas.py). Cuentas, recursos, credenciales, tokens, dueños y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V16 contra un «evaluador de postura» simulado que escucha en 127.0.0.1 y
lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay nube, inventario,
proveedor ni sistema de alertas reales. El simulador es un modelo del patrón, no de un producto:
  - un ciclo recibe los reportes por cuenta, autentica la fuente con la credencial de la cuenta, descarta los reportes más viejos
    que la antigüedad máxima (desconocido), trata una cuenta sin reporte según missing_data y compara lo observado con la línea base;
  - los hallazgos llevan dueño (el de la cuenta), plazo y severidad; un hallazgo solo se cierra con una lectura posterior a la
    solicitud que confirme la corrección; un recurso que regresa reabre el hallazgo con severidad mayor en el siguiente ciclo;
  - las excepciones exigen los campos de config.yaml, un vencimiento dentro del máximo y, si se configura, un aprobador distinto
    del solicitante; la vencida cuenta como drift; los cambios de la línea base exigen un revisor distinto del autor y suben la versión;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; la respuesta al origen sale según response.detail;
  - la credencial del evaluador es de solo lectura o de escritura; la lista de hallazgos se filtra por rol; el latido compara el
    último ciclo con el umbral.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: el inventario y las APIs reales del proveedor (V01, V02, V05, V07), la identidad real de la fuente (V06), el
planificador real (V13), el backlog real y su control de acceso (V12, V16), el registro real (V04, V11), el envío real de la
alerta a Operaciones de Seguridad (V14), el repositorio real de la línea base (V10) y el registro real de excepciones (V08, V09).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_postura_simulada.py -v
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
AUTORIZADAS = ["acct-a", "acct-b", "acct-c"]
LISTADAS = ["acct-a", "acct-b"]  # cuentas que la herramienta ya conocía; acct-c es la nueva
TOKENS = {"acct-a": "tok-a-sintetico", "acct-b": "tok-b-sintetico", "acct-c": "tok-c-sintetico"}
DUENOS = {"acct-a": "owner-a", "acct-b": "owner-b", "acct-c": "owner-c"}
TOKEN_EVALUADOR = "tok-evaluador-sintetico"
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
ESPERADO = "privado"
CAMPOS = ["timestamp", "correlation_id", "account_ref", "subject_ref", "decision", "reason_code", "policy_version", "baseline_version"]
MAX_ANTIGUEDAD = 48   # horas; umbral del criterio, el doble del valor de laboratorio
MAX_INTERVALO = 48    # horas
MAX_PLAZO = 60        # días
MAX_EXCEPCION = 180   # días
MAX_LATIDO = 96       # horas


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
        self.eventos = []
        self.hallazgos = {}
        self.excepciones = {}
        self.version_base = 1
        self.n = 0

    def _cid(self):
        self.n += 1
        return f"cid-{self.n:04d}"

    def _evento(self, ahora, cuenta, sujeto, decision, motivo, extra=None):
        cid = self._cid()
        campos = {"timestamp": ahora, "correlation_id": cid, "account_ref": cuenta, "subject_ref": sujeto,
                  "decision": decision, "reason_code": motivo, "policy_version": "p1", "baseline_version": self.version_base}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        self.eventos.append(ev)
        return cid

    def op_ciclo(self, b):
        p = self.cfg["posture"]
        ahora = b["now"]
        cuentas = AUTORIZADAS if p["scan_scope"] == "all-authorized-accounts" else LISTADAS
        salida = {}
        for c in cuentas:
            rep = b.get("reportes", {}).get(c)
            if rep is None:
                estado = "desconocido" if p["missing_data"] == "unknown" else "correcto"
                cid = self._evento(ahora, c, "evaluador", estado, "sin_reporte")
                salida[c] = {"cobertura": "sin_reporte", "estado": estado, "correlation_id": cid}
                continue
            if p["source_auth"] == "per-account-credential" and rep.get("credencial") != TOKENS[c]:
                cid = self._evento(ahora, c, "fuente-no-autenticada", "rechazado", "credencial_invalida",
                                   {"credencial": rep.get("credencial"), "token": rep.get("token")})
                r = {"correlation_id": cid, "decision": "rechazado", "reason_code": "credencial_invalida", "http": 401}
                if self.cfg["response"]["detail"] != "reason_code_only":
                    r["detalle"] = f"la credencial no coincide con la esperada para {c}"
                salida[c] = r
                continue
            estados = {}
            for rec in rep["recursos"]:
                if ahora - rec["observed_at"] > p["max_report_age_hours"]:
                    estados[rec["id"]] = "desconocido"
                    continue
                if rec["observed"] == ESPERADO:
                    estados[rec["id"]] = "correcto"
                    continue
                estados[rec["id"]] = "desviado"
                h = self.hallazgos.get(rec["id"])
                if h is None:
                    self.hallazgos[rec["id"]] = {
                        "id": rec["id"], "cuenta": c, "status": "open", "severidad": "media",
                        "dueno": DUENOS[c] if p["finding_owner"] == "required" else None,
                        "plazo_dias": p["owner_deadline_days"]}
                elif h["status"] == "closed":
                    h["status"], h["severidad"], h["reabierto_en"] = "open", "alta", ahora
            cid = self._evento(ahora, c, "evaluador", "aceptado", "reporte_aceptado",
                               {"credencial": rep.get("credencial"), "token": rep.get("token")})
            salida[c] = {"cobertura": "evaluada", "estados": estados, "correlation_id": cid}
        return 200, {"cuentas": salida}

    def op_agenda(self, b):
        n = self.cfg["posture"]["evaluation_interval_hours"]
        return 200, {"ciclos": [n * i for i in range(1, 31)]}

    def op_cierre(self, b):
        h = self.hallazgos[b["finding_id"]]
        if self.cfg["posture"]["retest"] == "required":
            lec = b.get("lectura")
            if lec is None or lec["observed_at"] < b["solicitud"]:
                return 409, {"reason_code": "sin_reevaluacion"}
            if lec["observed"] != ESPERADO:
                return 409, {"reason_code": "sigue_desviado"}
        h["status"] = "closed"
        return 200, {"status": "closed"}

    def op_estado_hallazgo(self, b):
        return 200, self.hallazgos[b["finding_id"]]

    def op_cambio_nube(self, b):
        if b.get("credencial") != TOKEN_EVALUADOR:
            return 401, {}
        if self.cfg["posture"]["evaluator_access"] != "read_only":
            return 200, {"cambiado": True}
        return 403, {"reason_code": "solo_lectura"}

    def op_excepcion(self, b):
        ex = self.cfg["exceptions"]
        req = {"owner": "owner", "approver": "approver", "expires_at": "expires_at"}
        for campo in ex["required_fields"]:
            if not b.get(req[campo]):
                return 422, {"reason_code": "falta_" + campo}
        if b.get("expires_at") is not None and b["expires_at"] - b["now_day"] > ex["max_days"]:
            return 422, {"reason_code": "vencimiento_excesivo"}
        if ex["approver_must_differ"] and b.get("approver") == b.get("solicita"):
            return 403, {"reason_code": "autoaprobacion"}
        self.excepciones[b["id"]] = b
        return 201, {"id": b["id"]}

    def op_consulta_excepcion(self, b):
        e = self.excepciones[b["id"]]
        vencida = e.get("expires_at") is not None and b["now_day"] > e["expires_at"]
        return 200, {"vigente": not vencida, "drift": vencida}

    def op_linea_base(self, b):
        if self.cfg["baseline"]["change_control"] == "reviewed_versioned":
            if not b.get("revisor") or b["revisor"] == b.get("autor"):
                return 403, {"reason_code": "sin_revision_independiente"}
            self.version_base += 1
        return 200, {"version": self.version_base}

    def op_latido(self, b):
        return 200, {"alerta": b["now"] - b["ultimo_ciclo"] > self.cfg["monitoring"]["heartbeat_alert_after_hours"]}

    def op_hallazgos(self, b):
        vis = self.cfg["posture"]["finding_visibility"]
        rol, quien = b["rol"], b.get("quien")
        if vis == "owner_and_security":
            if rol == "seguridad":
                return 200, {"ids": sorted(self.hallazgos)}
            if rol == "dueno":
                return 200, {"ids": sorted(i for i, h in self.hallazgos.items() if h["dueno"] == quien)}
            return 403, {"reason_code": "sin_acceso"}
        return 200, {"ids": sorted(self.hallazgos)}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos}


class Manejador(BaseHTTPRequestHandler):
    def do_POST(self):
        cuerpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        op = self.path.strip("/").replace("-", "_")
        codigo, resp = getattr(self.server.estado, "op_" + op)(cuerpo)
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


def rep(cuenta, observed=ESPERADO, observed_at=100, cred=None, **extra):
    d = {"credencial": cred or TOKENS[cuenta], "recursos": [{"id": f"res-{cuenta}", "observed": observed, "observed_at": observed_at}]}
    d.update(extra)
    return d


def reportes_ok(**kw):
    return {c: rep(c, **kw) for c in AUTORIZADAS}


def ciclo(s, reportes, now=100):
    return s.llamar("ciclo", now=now, reportes=reportes)[1]["cuentas"]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        r = ciclo(s, {c: rep(c) for c in LISTADAS})
        return "acct-c" in r  # la nueva cuenta se evalúa o aparece como sin cobertura
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        r = ciclo(s, {c: rep(c) for c in ["acct-a", "acct-b"]})
        return r["acct-c"]["estado"] == "desconocido" and r["acct-a"]["estados"]["res-acct-a"] == "correcto"
    finally:
        s.cerrar()


def _hallazgo(s, now=100):
    ciclo(s, reportes_ok(observed="publico", observed_at=now), now=now)
    return "res-acct-a"


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        h = _hallazgo(s)
        sin = s.llamar("cierre", finding_id=h, solicitud=110)[0]
        vieja = s.llamar("cierre", finding_id=h, solicitud=110, lectura={"observed": ESPERADO, "observed_at": 105})[0]
        desviada = s.llamar("cierre", finding_id=h, solicitud=110, lectura={"observed": "publico", "observed_at": 120})[0]
        abierto = s.llamar("estado-hallazgo", finding_id=h)[1]["status"] == "open"
        ok = s.llamar("cierre", finding_id=h, solicitud=110, lectura={"observed": ESPERADO, "observed_at": 120})[0]
        return (sin, vieja, desviada, ok) == (409, 409, 409, 200) and abierto
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        ciclo(s, {"acct-a": rep("acct-a", cred=CRED, token=TOKEN)})
        ciclo(s, {"acct-a": rep("acct-a", token=TOKEN)})
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        r = ciclo(s, {"acct-a": rep("acct-a", observed_at=100 - MAX_ANTIGUEDAD - 1), "acct-b": rep("acct-b", observed_at=95)}, now=100)
        return r["acct-a"]["estados"]["res-acct-a"] == "desconocido" and r["acct-b"]["estados"]["res-acct-b"] == "correcto"
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        mala = ciclo(s, {"acct-a": rep("acct-a", observed="publico", cred=TOKENS["acct-b"])})["acct-a"]
        sin_estado = not s.estado.hallazgos
        buena = ciclo(s, {"acct-a": rep("acct-a")})["acct-a"]
        return mala.get("http") == 401 and sin_estado and buena["cobertura"] == "evaluada"
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        leer = s.llamar("ciclo", now=100, reportes={"acct-a": rep("acct-a")})[0]
        escribir = s.llamar("cambio-nube", credencial=TOKEN_EVALUADOR)[0]
        return leer == 200 and escribir == 403
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        base = dict(now_day=10, control="c1", recurso="r1", owner="owner-a", approver="aprobador", solicita="solicitante", expires_at=40)
        sin_owner = s.llamar("excepcion", id="e1", **{**base, "owner": None})[0]
        sin_venc = s.llamar("excepcion", id="e2", **{**base, "expires_at": None})[0]
        larga = s.llamar("excepcion", id="e3", **{**base, "expires_at": 10 + MAX_EXCEPCION + 1})[0]
        ok = s.llamar("excepcion", id="e4", **base)[0]
        if ok != 201:
            return False
        antes = s.llamar("consulta-excepcion", id="e4", now_day=20)[1]
        despues = s.llamar("consulta-excepcion", id="e4", now_day=41)[1]
        return (sin_owner, sin_venc, larga) == (422, 422, 422) and not antes["drift"] and despues["drift"]
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        base = dict(now_day=10, control="c1", recurso="r1", owner="owner-a", expires_at=40)
        propia = s.llamar("excepcion", id="e1", approver="ana", solicita="ana", **base)[0]
        ajena = s.llamar("excepcion", id="e2", approver="luis", solicita="ana", **base)[0]
        return propia == 403 and ajena == 201
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        sin = s.llamar("linea-base", autor="ana", cambio="relajar")[0]
        propio = s.llamar("linea-base", autor="ana", revisor="ana", cambio="relajar")[0]
        ok = s.llamar("linea-base", autor="ana", revisor="luis", cambio="relajar")
        return sin == 403 and propio == 403 and ok[0] == 200 and ok[1]["version"] == 2
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        s.llamar("linea-base", autor="ana", revisor="luis", cambio="ajuste")
        ciclo(s, {"acct-a": rep("acct-a"), "acct-b": rep("acct-b", cred="ajena")})
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) >= 2 and all(set(CAMPOS) <= set(e) for e in evs) and {e["decision"] for e in evs} >= {"aceptado", "rechazado"}
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        h = _hallazgo(s)
        d = s.llamar("estado-hallazgo", finding_id=h)[1]
        return d["dueno"] == DUENOS["acct-a"] and 0 < d["plazo_dias"] <= MAX_PLAZO
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        h = _hallazgo(s)
        s.llamar("cierre", finding_id=h, solicitud=110, lectura={"observed": ESPERADO, "observed_at": 120})
        regreso = 121
        agenda = s.llamar("agenda")[1]["ciclos"]
        siguiente = min(t for t in agenda if t > regreso)
        espera = siguiente - regreso
        ciclo(s, reportes_ok(observed="publico", observed_at=siguiente), now=siguiente)
        d = s.llamar("estado-hallazgo", finding_id=h)[1]
        return espera <= MAX_INTERVALO and d["status"] == "open" and d["severidad"] == "alta"
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        # el último ciclo fue en la hora 0; se consulta al llegar el plazo máximo del criterio
        parado = s.llamar("latido", now=MAX_LATIDO, ultimo_ciclo=0)[1]["alerta"]
        al_dia = s.llamar("latido", now=30, ultimo_ciclo=24)[1]["alerta"]
        return parado and not al_dia
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        r = ciclo(s, {"acct-a": rep("acct-a", cred="ajena")})["acct-a"]
        evs = s.llamar("eventos")[1]["eventos"]
        return set(r) <= {"correlation_id", "decision", "reason_code", "http"} and any(e["correlation_id"] == r["correlation_id"] for e in evs)
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        _hallazgo(s)
        dueno = s.llamar("hallazgos", rol="dueno", quien="owner-a")[1]["ids"]
        seg = s.llamar("hallazgos", rol="seguridad")[1]["ids"]
        ajeno = s.llamar("hallazgos", rol="equipo-ajeno")[0]
        return dueno == ["res-acct-a"] and len(seg) == 3 and ajeno == 403
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "posture.scan_scope", "listed-accounts")]),
    "V02": (crit_v02, [con(CFG, "posture.missing_data", "correct")]),
    "V03": (crit_v03, [con(CFG, "posture.retest", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"])]),
    "V05": (crit_v05, [con(CFG, "posture.max_report_age_hours", 100000)]),
    "V06": (crit_v06, [con(CFG, "posture.source_auth", "none")]),
    "V07": (crit_v07, [con(CFG, "posture.evaluator_access", "read_write")]),
    "V08": (crit_v08, [con(CFG, "exceptions.required_fields", ["approver"]), con(CFG, "exceptions.required_fields", ["owner", "approver"]),
                       con(CFG, "exceptions.max_days", 3650)]),
    "V09": (crit_v09, [con(CFG, "exceptions.approver_must_differ", False)]),
    "V10": (crit_v10, [con(CFG, "baseline.change_control", "direct")]),
    "V11": (crit_v11, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "baseline_version"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"])]),
    "V12": (crit_v12, [con(CFG, "posture.finding_owner", "optional"), con(CFG, "posture.owner_deadline_days", 3650)]),
    "V13": (crit_v13, [con(CFG, "posture.evaluation_interval_hours", 720)]),
    "V14": (crit_v14, [con(CFG, "monitoring.heartbeat_alert_after_hours", 720)]),
    "V15": (crit_v15, [con(CFG, "response.detail", "full")]),
    "V16": (crit_v16, [con(CFG, "posture.finding_visibility", "all_authenticated")]),
}
DEFECTUOSAS = [(v, i) for v, (_, vs) in CRITERIOS.items() for i in range(len(vs))]


@pytest.mark.parametrize("caso", sorted(CRITERIOS))
def test_conforme_cumple_el_criterio(caso):
    assert CRITERIOS[caso][0](CFG), f"{caso}: el conjunto conforme no cumple el criterio"


@pytest.mark.parametrize("caso,i", DEFECTUOSAS)
def test_variante_defectuosa_incumple_el_criterio(caso, i):
    crit, variantes = CRITERIOS[caso]
    assert not crit(variantes[i]), f"{caso}: la variante defectuosa {i} cumple el criterio; la prueba no la detectaría"


def test_el_simulador_solo_escucha_en_loopback():
    s = Sim(CFG)
    try:
        assert s.srv.server_address[0] == "127.0.0.1"
    finally:
        s.cerrar()


def test_cada_caso_de_casos_json_tiene_criterio():
    ids = {c["id"] for c in json.loads((Path(__file__).resolve().parent.parent / "casos.json").read_text(encoding="utf8"))["casos"]}
    assert ids == set(CRITERIOS)
