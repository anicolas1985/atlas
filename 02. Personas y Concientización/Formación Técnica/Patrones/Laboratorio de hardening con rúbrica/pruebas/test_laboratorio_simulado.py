"""ESCRITO A MANO (no lo genera build_pruebas.py). Laboratorio, aprendices, evaluadores, imágenes, relojes y destinos sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V16 contra un «laboratorio y evaluador» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ninguna máquina, red, imagen,
sistema de formación ni persona reales: los laboratorios, los aprendices y los registros son diccionarios en memoria con nombres
sintéticos, y NINGUNA prueba envía un correo ni un mensaje ni toca a un empleado. El simulador es un modelo del patrón, no de un producto:
  - publicar y preparar: compara el digest con el aprobado y rechaza un dato marcado como real;
  - salir: bloquea la salida del laboratorio si la red está aislada y registra el intento si así se configura;
  - entregar: exige la sesión del aprendiz;
  - terminar y vencer: destruye el laboratorio y sus credenciales al terminar o al pasar el plazo;
  - evaluar: exige versión de rúbrica, reproducción y un evaluador distinto del aprendiz; guarda la calificación con la referencia
    seudónima del aprendiz;
  - leer, purgar y corregir: acceso mínimo al registro de formación, purga por retención y corrección con motivo y segunda persona;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón, no de un estándar: se comprueba que config.yaml lo active, no que una plataforma real lo tenga.
Siguen manuales: la regla de red real y su registro (V01, V06), el detector de datos reales y el registro de imágenes (V02, V05), la
herramienta del evaluador y la reproducción real (V03, V07, V08), la autenticación y el directorio reales (V09), la destrucción real
del laboratorio (V11), los permisos, la purga y los respaldos del sistema de formación (V12, V13, V14), la tabla de equivalencias de
los seudónimos (V10) y el registro y el canal de respuesta reales (V04, V15, V16).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_laboratorio_simulado.py -v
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
APROBADA = "sha256:lab-sintetica-0001"  # digest aprobado (sintético)
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref"]
MAX_PLAZO_H = 24  # umbral del criterio: un día
MAX_RETENCION_DIAS = 730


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
        self.t = cfg["training"]
        self.eventos = []
        self.n = 0
        self.publicada = APROBADA
        self.labs = {}
        self.registros = {}

    def ref(self, nombre):
        """Referencia del aprendiz: seudónimo estable o el propio nombre sintético si no se seudonimiza."""
        if self.t["learner_reference"] == "pseudonym":
            return "u-" + hashlib.sha256(nombre.encode()).hexdigest()[:6]
        return nombre

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto}
        ev = {k: v for k, v in campos.items() if k in self.cfg["audit"]["fields"] and v is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        if "credentials" not in excl and "credencial" in extra:
            ev["credencial"] = extra["credencial"]
        if "tokens" not in excl and "token" in extra:
            ev["token"] = extra["token"]
        if "session_contents" not in excl and "sesion_contenido" in extra:
            ev["sesion_contenido"] = extra["sesion_contenido"]
        self.eventos.append(ev)
        return cid

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        cid = self._evento(sujeto, "deny", motivo, **kw)
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, sujeto, motivo, extra_resp=None, **kw):
        cid = self._evento(sujeto, "allow", motivo, **kw)
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(extra_resp or {})
        return 200, r

    # F05: publicar la imagen
    def op_publicar(self, b):
        if self.t["image_verification"] == "digest" and b["digest"] != APROBADA:
            return self._rechazo(422, "instructor", "digest_no_aprobado", f"{b['digest']} no es el digest aprobado", operacion="publicar", objeto=b["digest"])
        self.publicada = b["digest"]
        return self._admitido("instructor", "imagen_publicada", operacion="publicar", objeto=b["digest"])

    # F01: preparar el laboratorio
    def op_preparar(self, b):
        extra = {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}
        if self.t["dataset"] == "synthetic" and "real" in b.get("datos", []):
            return self._rechazo(422, "instructor", "dato_real", "el ejercicio incluye un dato marcado como real", operacion="preparar", objeto=b["lab_id"], extra=extra)
        if self.t["image_verification"] == "digest" and b["image_digest"] != self.publicada:
            return self._rechazo(409, "instructor", "imagen_distinta", "la imagen no es la publicada", operacion="preparar", objeto=b["lab_id"], extra=extra)
        self.labs[b["lab_id"]] = {"horas": b.get("horas", 0), "credenciales": True}
        return self._admitido("instructor", "laboratorio_listo", operacion="preparar", objeto=b["lab_id"], extra=extra)

    # F06: salida desde el laboratorio
    def op_salir(self, b):
        if self.t["network"] == "isolated":
            if self.t["egress_attempts"] == "logged":
                return self._rechazo(403, "laboratorio", "salida_bloqueada", "salida hacia producción", operacion="salir", objeto=b["destino"])
            return 403, {"decision": "deny", "reason_code": "salida_bloqueada"}
        return 200, {"alcanzado": b["destino"]}

    # F07: entrega de cambios
    def op_entregar(self, b):
        if self.t["learner_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, self.ref(b["aprendiz"]), "sin_sesion", "no hay sesión del aprendiz", operacion="entregar", objeto=b["lab_id"])
        return self._admitido(self.ref(b["aprendiz"]), "cambios_aplicados", operacion="entregar", objeto=b["lab_id"])

    # F07: ciclo de vida del laboratorio
    def op_terminar(self, b):
        if self.t["teardown"] == "required":
            self.labs.pop(b["lab_id"], None)
        return 200, {"existe": b["lab_id"] in self.labs}

    def op_vencer(self, b):
        lab = self.labs.get(b["lab_id"])
        if lab is not None:
            lab["horas"] = b["horas"]
            if self.t["teardown"] == "required" and b["horas"] > self.t["lab_max_hours"]:
                del self.labs[b["lab_id"]]
        return 200, {"existe": b["lab_id"] in self.labs, "credenciales": bool(self.labs.get(b["lab_id"], {}).get("credenciales"))}

    # F02, F08 y F09: evaluar y registrar
    def op_evaluar(self, b):
        sujeto = self.ref(b["aprendiz"])
        extra = {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}
        if self.t["rubric"] == "versioned" and not b.get("rubrica"):
            return self._rechazo(422, sujeto, "sin_version_rubrica", "el resultado no trae versión de rúbrica", operacion="evaluar", objeto=b["lab_id"], extra=extra)
        if self.t["reproduce_before_accept"] and not b.get("reproducido"):
            return self._rechazo(409, sujeto, "sin_reproduccion", "el evaluador no reprodujo el resultado", operacion="evaluar", objeto=b["lab_id"], extra=extra)
        if self.t["evaluator_independent"] and b["evaluador"] == b["aprendiz"]:
            return self._rechazo(403, sujeto, "autoevaluacion", "el evaluador es el aprendiz", operacion="evaluar", objeto=b["lab_id"], extra=extra)
        rid = f"r-{len(self.registros) + 1}"
        self.registros[rid] = {"sujeto": sujeto, "lab_id": b["lab_id"], "rubrica": b.get("rubrica"), "resultado": b.get("resultado", "pass"),
                               "evaluador": self.ref(b["evaluador"]), "dia": b.get("dia", 0)}
        return self._admitido(sujeto, "calificacion_registrada", extra_resp={"registro": rid}, operacion="evaluar", objeto=b["lab_id"], extra=extra)

    def op_leer(self, b):
        if self.t["records_access"] == "least-privilege" and b["rol"] not in ("evaluador", "responsable_formacion"):
            return self._rechazo(403, b["rol"], "sin_permiso", "el rol no puede leer el registro", operacion="leer_registro", objeto="registro")
        return self._admitido(b["rol"], "registro_leido", extra_resp={"registros": list(self.registros.values())}, operacion="leer_registro", objeto="registro")

    def op_purgar(self, b):
        vencidos = [k for k, r in self.registros.items() if r["dia"] + self.t["records_retention_days"] < b["dia"]]
        for k in vencidos:
            del self.registros[k]
        return 200, {"quedan": sorted(self.registros)}

    def op_corregir(self, b):
        sol = b["evaluador"]
        if self.t["grade_change"] == "second-review":
            if not b.get("motivo"):
                return self._rechazo(422, sol, "sin_motivo", "la corrección no tiene motivo", operacion="corregir", objeto=b["registro"])
            if not b.get("revisor"):
                return self._rechazo(409, sol, "sin_segunda_persona", "falta la segunda persona", operacion="corregir", objeto=b["registro"])
            if b["revisor"] == sol:
                return self._rechazo(403, sol, "misma_persona", "el revisor es el evaluador", operacion="corregir", objeto=b["registro"])
        self.registros[b["registro"]]["resultado"] = b["nuevo"]
        return self._admitido(sol, "calificacion_corregida", operacion="corregir", objeto=b["registro"])

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos}

    def op_registros(self, b):
        return 200, {"registros": self.registros}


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
            with SIN_PROXY.open(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def codigo(s, op, **kw):
    return s.llamar(op, **kw)[0]


def evaluar(s, **kw):
    base = {"lab_id": "L-01", "aprendiz": "aprendiz-a", "evaluador": "evaluador-b", "rubrica": "r1", "reproducido": True}
    base.update(kw)
    return s.llamar("evaluar", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        return codigo(s, "salir", lab_id="L-01", destino="produccion-sintetica") == 403
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        con_real = codigo(s, "preparar", lab_id="L-01", image_digest=APROBADA, datos=["sintetico", "real"])
        solo_sintetico = codigo(s, "preparar", lab_id="L-02", image_digest=APROBADA, datos=["sintetico"])
        return (con_real, solo_sintetico) == (422, 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        sin = codigo(s, "evaluar", lab_id="L-01", aprendiz="aprendiz-a", evaluador="evaluador-b", reproducido=True)
        c, r = evaluar(s, rubrica="r1")
        registrada = s.llamar("registros")[1]["registros"][r["registro"]]["rubrica"] == "r1" if c == 200 else False
        return sin == 422 and c == 200 and registrada
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        s.llamar("preparar", lab_id="L-01", image_digest=APROBADA, datos=["real"], credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        s.llamar("evaluar", lab_id="L-01", aprendiz="aprendiz-a", evaluador="aprendiz-a", rubrica="r1", reproducido=True, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        publicar_otra = codigo(s, "publicar", digest="sha256:otra")
        s2 = Sim(cfg)
        try:
            armar_otra = codigo(s2, "preparar", lab_id="L-01", image_digest="sha256:otra", datos=["sintetico"])
            armar_buena = codigo(s2, "preparar", lab_id="L-02", image_digest=APROBADA, datos=["sintetico"])
        finally:
            s2.cerrar()
        return (publicar_otra, armar_otra, armar_buena) == (422, 409, 200)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        s.llamar("salir", lab_id="L-01", destino="produccion-sintetica")
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 1 and evs[0]["decision"] == "deny" and evs[0]["operation"] == "salir" and evs[0]["object_ref"] == "produccion-sintetica"
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        sin = codigo(s, "evaluar", lab_id="L-01", aprendiz="aprendiz-a", evaluador="evaluador-b", rubrica="r1", reproducido=False)
        con_ = evaluar(s)[0]
        return (sin, con_) == (409, 200)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        propia = evaluar(s, evaluador="aprendiz-a")[0]
        otra = evaluar(s)[0]
        return (propia, otra) == (403, 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        s.llamar("preparar", lab_id="L-01", image_digest=APROBADA, datos=["sintetico"])
        sin = codigo(s, "entregar", lab_id="L-01", aprendiz="aprendiz-a", cambios="c1")
        con_ = codigo(s, "entregar", lab_id="L-01", aprendiz="aprendiz-a", sesion="valida", cambios="c1")
        return (sin, con_) == (401, 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        s.llamar("entregar", lab_id="L-01", aprendiz="aprendiz-sintetico-01", sesion="valida")
        evaluar(s, aprendiz="aprendiz-sintetico-01")
        evs = json.dumps(s.llamar("eventos")[1])
        regs = json.dumps(s.llamar("registros")[1])
        ref = s.estado.ref("aprendiz-sintetico-01")
        return "aprendiz-sintetico-01" not in evs and "aprendiz-sintetico-01" not in regs and ref in evs and ref in regs
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        s.llamar("preparar", lab_id="L-01", image_digest=APROBADA, datos=["sintetico"])
        s.llamar("preparar", lab_id="L-02", image_digest=APROBADA, datos=["sintetico"])
        s.llamar("preparar", lab_id="L-03", image_digest=APROBADA, datos=["sintetico"])
        terminado = s.llamar("terminar", lab_id="L-01")[1]["existe"]
        largo = s.llamar("vencer", lab_id="L-02", horas=20)[1]
        corto = s.llamar("vencer", lab_id="L-03", horas=3)[1]
        return (terminado is False and largo == {"existe": False, "credenciales": False} and corto["existe"] is True
                and cfg["training"]["lab_max_hours"] <= MAX_PLAZO_H)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        evaluador = codigo(s, "leer", rol="evaluador")
        companero = codigo(s, "leer", rol="companero")
        return (evaluador, companero) == (200, 403)
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        viejo = evaluar(s, dia=0)[1]["registro"]
        reciente = evaluar(s, dia=300)[1]["registro"]
        quedan = s.llamar("purgar", dia=400)[1]["quedan"]
        return quedan == [reciente] and viejo not in quedan and cfg["training"]["records_retention_days"] <= MAX_RETENCION_DIAS
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        rid = evaluar(s)[1]["registro"]
        base = {"registro": rid, "evaluador": "evaluador-b", "nuevo": "fail"}
        sin_motivo = codigo(s, "corregir", revisor="evaluador-c", **base)
        sin_revisor = codigo(s, "corregir", motivo="error de lectura", **base)
        mismo = codigo(s, "corregir", motivo="error de lectura", revisor="evaluador-b", **base)
        completa = codigo(s, "corregir", motivo="error de lectura", revisor="evaluador-c", **base)
        return (sin_motivo, sin_revisor, mismo, completa) == (422, 409, 403, 200)
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        c, r = s.llamar("preparar", lab_id="L-01", image_digest=APROBADA, datos=["real"])
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 422 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        evaluar(s)
        evaluar(s, evaluador="aprendiz-a")
        evs = s.llamar("eventos")[1]["eventos"]
        return len(evs) == 2 and all(set(CAMPOS) <= set(e) for e in evs) and evs[1]["decision"] == "deny"
    finally:
        s.cerrar()


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "training.network", "open")]),
    "V02": (crit_v02, [con(CFG, "training.dataset", "any")]),
    "V03": (crit_v03, [con(CFG, "training.rubric", "unversioned")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "training.image_verification", "none")]),
    "V06": (crit_v06, [con(CFG, "training.egress_attempts", "none")]),
    "V07": (crit_v07, [con(CFG, "training.reproduce_before_accept", False)]),
    "V08": (crit_v08, [con(CFG, "training.evaluator_independent", False)]),
    "V09": (crit_v09, [con(CFG, "training.learner_auth", "none")]),
    "V10": (crit_v10, [con(CFG, "training.learner_reference", "name")]),
    "V11": (crit_v11, [con(CFG, "training.teardown", "optional"), con(CFG, "training.lab_max_hours", 8760)]),
    "V12": (crit_v12, [con(CFG, "training.records_access", "open")]),
    "V13": (crit_v13, [con(CFG, "training.records_retention_days", 36500)]),
    "V14": (crit_v14, [con(CFG, "training.grade_change", "free")]),
    "V15": (crit_v15, [con(CFG, "response.detail", "full")]),
    "V16": (crit_v16, [con(CFG, "audit.fields", [c for c in CAMPOS if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "object_ref"]),
                       con(CFG, "audit.fields", [c for c in CAMPOS if c != "reason_code"])]),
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
