"""ESCRITO A MANO (no lo genera build_pruebas.py). Servicios, proveedores, plataformas, alternativas y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V16 contra un «motor de relaciones» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún proveedor, nube, SaaS,
inventario, contrato ni persona reales, y NINGUNA prueba contacta a un proveedor: los servicios, los proveedores, las plataformas, las
pruebas de alternativa y los días son diccionarios y números en memoria con nombres sintéticos (P-01, PLT-01, S-01). El inventario y la
declaración de subencargados vienen de terceros y se tratan como entrada no confiable. El simulador es un modelo del patrón, no de un
producto ni de una norma:
  - importar: un servicio crítico sin la lista de subencargados se rechaza; hace falta propietario y el origen de la relación (declarada
    o verificada); la plataforma se resuelve a un identificador canónico y un nombre desconocido se rechaza;
  - concentración: más de N servicios críticos sobre la misma plataforma canónica, directa o por un subencargado, se marcan; una
    aceptación exige motivo, responsable y un vencimiento máximo, y al vencer la concentración vuelve a marcarse;
  - cambios y vigencia: un cambio de proveedor dispara la revisión del mapa y un mapa sin revisar más allá de su antigüedad máxima vence;
  - alternativas: solo cuenta una alternativa con evidencia de prueba, vigente y sobre una plataforma distinta de la del servicio;
  - mapa y edición: el mapa lo leen solo los roles que lo necesitan y solo el dueño del servicio edita el inventario;
  - responder y registrar: al origen vuelve lo que fija response.detail; cada decisión deja un evento con los campos de config.yaml y sin
    lo que se excluye.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un proceso real lo tenga.
Siguen manuales: el inventario contractual y las relaciones reales con sus subencargados (V01, V05, V10), el cambio real de proveedor y
la revisión de la gobernanza (V02, V16), la prueba real de la alternativa y su independencia técnica (V03, V07, V08), la decisión de
riesgo y la aceptación por la persona responsable (V06, V15), los permisos reales (V09, V13, V14) y el registro y el canal de respuesta
reales (V04, V11, V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_mapa_dependencia_simulado.py -v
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

SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1
CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref"]
ALIAS = {"AWS": "PLT-01", "Amazon Web Services": "PLT-01", "Nube B": "PLT-02", "Nube C": "PLT-03"}  # registro sintético de plataformas
MAX_UMBRAL = 3
MAX_PRUEBA_DIAS = 730
MAX_ACEPTACION_DIAS = 365
MAX_MAPA_DIAS = 180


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
        self.v = cfg["vendormap"]
        self.eventos = []
        self.n = 0
        self.servicios = {}
        self.aceptadas = {}
        self.alternativas = {}

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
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

    def _respuesta(self, http, decision, motivo, cid, detalle=None):
        r = {"correlation_id": cid, "decision": decision, "reason_code": motivo}
        if detalle is not None and self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _rechazo(self, http, sujeto, motivo, detalle, **kw):
        return self._respuesta(http, "deny", motivo, self._evento(sujeto, "deny", motivo, **kw), detalle)

    def _admitido(self, http, sujeto, motivo, decision="allow", **kw):
        return self._respuesta(http, decision, motivo, self._evento(sujeto, decision, motivo, **kw))

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    def _plataforma(self, nombre):
        """F05: nombre a identificador canónico; None si no se puede resolver."""
        if self.v["canonical_platform_id"] == "required":
            return ALIAS.get(nombre)
        return nombre

    def _lector(self, rol, operacion):
        if self.v["map_access"] == "need-to-know" and rol not in ("riesgos", "dueno_servicio"):
            return self._rechazo(403, rol, "sin_necesidad", "el rol no necesita el mapa", operacion=operacion, objeto="mapa")
        return None

    # F01 y F08: el inventario y la declaración del proveedor son entrada no confiable
    def op_importar(self, b):
        v, ex, sid = self.v, self._extra(b), b["service_id"]
        crit = b.get("critico", False)
        if v["dependency_depth"] == "include-subprocessors" and crit and "subencargados" not in b:
            return self._rechazo(422, sid, "subencargados_omitidos", "falta la lista de subencargados", operacion="importar", objeto=sid, extra=ex)
        if v["owner_per_dependency"] == "required" and not b.get("propietario"):
            return self._rechazo(422, sid, "sin_propietario", "la dependencia no tiene propietario", operacion="importar", objeto=sid, extra=ex)
        if v["relation_source"] == "record-origin" and b.get("origen") not in ("declarada", "verificada"):
            return self._rechazo(422, sid, "sin_origen", "falta el origen de la relación", operacion="importar", objeto=sid, extra=ex)
        plataformas = []
        directa = self._plataforma(b["plataforma"])
        if directa is None:
            return self._rechazo(422, sid, "plataforma_sin_id", "la plataforma no está en el registro", operacion="importar", objeto=sid, extra=ex)
        plataformas.append(directa)
        if v["dependency_depth"] == "include-subprocessors":
            for s in b.get("subencargados", []):
                p = self._plataforma(s["plataforma"])
                if p is None:
                    return self._rechazo(422, sid, "plataforma_sin_id", "la plataforma no está en el registro", operacion="importar", objeto=sid,
                                         extra=ex)
                plataformas.append(p)
        self.servicios[sid] = {"service_id": sid, "vendor_id": b["vendor_id"], "critico": crit, "propietario": b.get("propietario"),
                               "origen": b.get("origen"), "plataformas": sorted(set(plataformas)), "revision_pendiente": False,
                               "revisado_dia": b.get("dia", 0), "criticidad": "alta" if crit else "baja"}
        return self._admitido(200, sid, "servicio_importado", operacion="importar", objeto=sid, extra=ex)

    def op_mapa(self, b):
        r = self._lector(b["rol"], "mapa")
        if r:
            return r
        return 200, {"servicios": [dict(s) for s in self.servicios.values()]}

    # F06 y F11: concentración y aceptación
    def op_concentracion(self, b):
        r = self._lector(b["rol"], "concentracion")
        if r:
            return r
        por_plat = {}
        for s in self.servicios.values():
            if s["critico"]:
                for p in s["plataformas"]:
                    por_plat.setdefault(p, []).append(s["service_id"])
        marcadas, aceptadas = [], []
        for p, ids in sorted(por_plat.items()):
            if len(ids) > self.v["concentration_max_critical_services"]:
                a = self.aceptadas.get(p)
                if a and b.get("dia", 0) <= a["expira_dia"]:
                    aceptadas.append(p)
                else:
                    marcadas.append({"plataforma": p, "servicios": sorted(ids), "motivo": "aceptacion_vencida" if a else "concentracion"})
        return 200, {"concentraciones": marcadas, "aceptadas": aceptadas}

    def op_aceptar(self, b):
        sujeto, p = b.get("responsable") or "desconocido", b["plataforma"]
        if not b.get("motivo"):
            return self._rechazo(422, sujeto, "sin_motivo", "falta el motivo", operacion="aceptar", objeto=p)
        if not b.get("responsable"):
            return self._rechazo(422, sujeto, "sin_responsable", "falta el responsable", operacion="aceptar", objeto=p)
        if b["vigencia_dias"] > self.v["concentration_acceptance_max_days"]:
            return self._rechazo(422, sujeto, "vencimiento_excesivo", "la aceptación dura más del máximo", operacion="aceptar", objeto=p)
        self.aceptadas[p] = {"responsable": sujeto, "motivo": b["motivo"], "expira_dia": b["dia"] + b["vigencia_dias"]}
        return self._admitido(200, sujeto, "concentracion_aceptada", operacion="aceptar", objeto=p)

    # F02: cambios, revisión y vigencia
    def op_cambio_proveedor(self, b):
        s = self.servicios[b["service_id"]]
        s["vendor_id"] = b["vendor_id"]
        if self.v["review"] == "on-change":
            s["revision_pendiente"] = True
            return self._admitido(200, b["service_id"], "revision_disparada", operacion="cambio_proveedor", objeto=b["service_id"])
        return self._admitido(200, b["service_id"], "cambio_registrado", operacion="cambio_proveedor", objeto=b["service_id"])

    def op_revisar(self, b):
        s = self.servicios[b["service_id"]]
        s["revision_pendiente"] = False
        s["revisado_dia"] = b["dia"]
        return self._admitido(200, b["service_id"], "mapa_revisado", operacion="revisar", objeto=b["service_id"])

    def op_vigencia(self, b):
        s = self.servicios[b["service_id"]]
        if b["dia"] - s["revisado_dia"] > self.v["map_max_age_days"]:
            return self._rechazo(409, b["service_id"], "mapa_vencido", "el mapa no se revisó a tiempo", operacion="vigencia", objeto=b["service_id"])
        return self._admitido(200, b["service_id"], "mapa_vigente", operacion="vigencia", objeto=b["service_id"])

    # F07: alternativa con evidencia
    def op_alternativa(self, b):
        v, sid = self.v, b["service_id"]
        ev = b.get("evidencia")
        if v["alternative_evidence"] == "required" and not ev:
            return self._rechazo(409, sid, "sin_evidencia", "la alternativa no tiene prueba", operacion="alternativa", objeto=sid)
        if ev and b["dia"] - ev["prueba_dia"] > v["alternative_test_max_days"]:
            return self._rechazo(409, sid, "prueba_vencida", "la prueba es demasiado antigua", operacion="alternativa", objeto=sid)
        p = self._plataforma(b["plataforma"])
        if v["alternative_independent"] == "required" and (p is None or p in self.servicios[sid]["plataformas"]):
            return self._rechazo(409, sid, "alternativa_no_independiente", "comparte plataforma con el servicio", operacion="alternativa", objeto=sid)
        self.alternativas[sid] = b["vendor_id"]
        return self._admitido(200, sid, "alternativa_valida", operacion="alternativa", objeto=sid)

    # F10: edición del inventario
    def op_editar(self, b):
        if self.v["inventory_edit"] == "service-owner" and b["rol"] != "dueno_servicio":
            return self._rechazo(403, b["actor"], "sin_autoridad", "solo el dueño del servicio edita", operacion="editar", objeto=b["service_id"])
        self.servicios[b["service_id"]]["criticidad"] = b["criticidad"]
        return self._admitido(200, b["actor"], "inventario_editado", operacion="editar", objeto=b["service_id"])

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
            with SIN_PROXY.open(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def imp(s, sid="S-01", vid="P-01", plat="Nube B", subs=None, **kw):
    base = {"service_id": sid, "vendor_id": vid, "plataforma": plat, "critico": True, "propietario": "dueno-a", "origen": "declarada",
            "subencargados": [] if subs is None else subs}
    base.update(kw)
    return s.llamar("importar", **base)


def mapa(s, rol="riesgos"):
    return s.llamar("mapa", rol=rol)


def conc(s, dia=0, rol="riesgos"):
    return s.llamar("concentracion", rol=rol, dia=dia)


def alt(s, sid="S-01", plat="Nube C", ev=None, dia=0, vid="P-09"):
    return s.llamar("alternativa", service_id=sid, vendor_id=vid, plataforma=plat, evidencia=ev, dia=dia)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        sin = s.llamar("importar", service_id="S-01", vendor_id="P-01", plataforma="Nube B", critico=True, propietario="dueno-a", origen="declarada")
        con_ = imp(s, subs=[{"vendor_id": "P-08", "plataforma": "AWS"}])
        servicio = mapa(s)[1]["servicios"][0]
        return (sin[0], sin[1]["reason_code"], con_[0], "PLT-01" in servicio["plataformas"]) == (422, "subencargados_omitidos", 200, True)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        imp(s)
        cambio = s.llamar("cambio_proveedor", service_id="S-01", vendor_id="P-02")
        pendiente = mapa(s)[1]["servicios"][0]["revision_pendiente"]
        s.llamar("revisar", service_id="S-01", dia=1)
        despues = mapa(s)[1]["servicios"][0]["revision_pendiente"]
        return (cambio[0], cambio[1]["reason_code"], pendiente, despues) == (200, "revision_disparada", True, False)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        imp(s)
        sin = alt(s)
        con_ = alt(s, ev={"prueba_dia": 0}, dia=10)
        return (sin[0], sin[1]["reason_code"], con_[0], s.estado.alternativas.get("S-01")) == (409, "sin_evidencia", 200, "P-09")
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        imp(s, sid="S-01", plat="Nube X", credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        imp(s, sid="S-02", credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        imp(s, "S-01", "P-01", "AWS")
        imp(s, "S-02", "P-02", "Amazon Web Services")
        c = conc(s)[1]["concentraciones"]
        desconocida = imp(s, "S-03", "P-03", "Nube X")
        return (len(c), c[0]["plataforma"] if c else None, c[0]["servicios"] if c else None, desconocida[0], desconocida[1]["reason_code"]) == \
            (1, "PLT-01", ["S-01", "S-02"], 422, "plataforma_sin_id")
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        imp(s, "S-01", "P-01", "AWS")
        uno = conc(s)[1]["concentraciones"]
        imp(s, "S-02", "P-02", "AWS")
        dos = conc(s)[1]["concentraciones"]
        imp(s, "S-03", "P-03", "AWS", critico=False)
        no_critico = conc(s)[1]["concentraciones"]
        return (uno, [c["plataforma"] for c in dos], [c["servicios"] for c in dos], [c["servicios"] for c in no_critico]) == \
            ([], ["PLT-01"], [["S-01", "S-02"]], [["S-01", "S-02"]]) and cfg["vendormap"]["concentration_max_critical_services"] <= MAX_UMBRAL
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        imp(s)
        limite = alt(s, ev={"prueba_dia": 0}, dia=365)[0]
        vieja = alt(s, ev={"prueba_dia": 0}, dia=400)
        reciente = alt(s, ev={"prueba_dia": 390}, dia=400)[0]
        return (limite, vieja[0], vieja[1]["reason_code"], reciente) == (200, 409, "prueba_vencida", 200) and \
            cfg["vendormap"]["alternative_test_max_days"] <= MAX_PRUEBA_DIAS
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        imp(s, plat="Nube B", subs=[{"vendor_id": "P-08", "plataforma": "AWS"}])
        propia = alt(s, plat="Nube B", ev={"prueba_dia": 0})
        del_sub = alt(s, plat="Amazon Web Services", ev={"prueba_dia": 0})
        otra = alt(s, plat="Nube C", ev={"prueba_dia": 0})[0]
        return (propia[0], propia[1]["reason_code"], del_sub[0], del_sub[1]["reason_code"], otra) == \
            (409, "alternativa_no_independiente", 409, "alternativa_no_independiente", 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        sin = imp(s, propietario="")
        con_ = imp(s)
        return (sin[0], sin[1]["reason_code"], con_[0], mapa(s)[1]["servicios"][0]["propietario"]) == (422, "sin_propietario", 200, "dueno-a")
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        sin = imp(s, origen=None)
        rumor = imp(s, origen="rumor")
        decl = imp(s, "S-01", origen="declarada")[0]
        ver = imp(s, "S-02", origen="verificada")[0]
        orig = {x["service_id"]: x["origen"] for x in mapa(s)[1]["servicios"]}
        return (sin[1]["reason_code"], rumor[1]["reason_code"], decl, ver, orig) == \
            ("sin_origen", "sin_origen", 200, 200, {"S-01": "declarada", "S-02": "verificada"})
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        rechazo = imp(s, propietario="")[1]
        aceptado = imp(s)[1]
        editar = s.llamar("editar", rol="soporte", actor="soporte-a", service_id="S-01", criticidad="baja")[1]
        cids = {e["correlation_id"] for e in s.llamar("eventos")[1]["eventos"]}
        minimas = all(set(r) == {"correlation_id", "decision", "reason_code"} for r in (rechazo, aceptado, editar))
        return minimas and all(r["correlation_id"] in cids for r in (rechazo, aceptado, editar))
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        imp(s, "S-01")
        imp(s, "S-02", propietario="")
        evs = s.llamar("eventos")[1]["eventos"]
        aceptado, rechazado = evs[-2], evs[-1]
        return all(set(CAMPOS) <= set(e) for e in (aceptado, rechazado)) and rechazado["decision"] == "deny" and \
            rechazado["reason_code"] == "sin_propietario"
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        imp(s)
        soporte = mapa(s, "soporte")
        legal = mapa(s, "legal")[0]
        riesgos = mapa(s, "riesgos")[0]
        dueno = mapa(s, "dueno_servicio")[0]
        soporte_conc = conc(s, rol="soporte")[0]
        return (soporte[0], soporte[1].get("reason_code"), legal, riesgos, dueno, soporte_conc) == (403, "sin_necesidad", 403, 200, 200, 403)
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        imp(s)
        soporte = s.llamar("editar", rol="soporte", actor="soporte-a", service_id="S-01", criticidad="baja")
        quedo = mapa(s)[1]["servicios"][0]["criticidad"]
        dueno = s.llamar("editar", rol="dueno_servicio", actor="dueno-a", service_id="S-01", criticidad="media")
        evs = s.llamar("eventos")[1]["eventos"]
        quien = [e for e in evs if e.get("operation") == "editar" and e["decision"] == "allow"]
        return (soporte[0], soporte[1]["reason_code"], quedo, dueno[0], quien[0]["subject_ref"]) == (403, "sin_autoridad", "alta", 200, "dueno-a")
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        imp(s, "S-01", "P-01", "AWS")
        imp(s, "S-02", "P-02", "AWS")
        a = {"plataforma": "PLT-01", "motivo": "migracion-en-curso", "responsable": "riesgos-a", "vigencia_dias": 180, "dia": 0}
        sin_motivo = s.llamar("aceptar", **{**a, "motivo": ""})
        sin_resp = s.llamar("aceptar", **{**a, "responsable": ""})
        larga = s.llamar("aceptar", **{**a, "vigencia_dias": 365})
        antes = conc(s, dia=10)[1]
        ok = s.llamar("aceptar", **a)
        dentro = conc(s, dia=100)[1]
        vencida = conc(s, dia=181)[1]
        return (sin_motivo[1]["reason_code"], sin_resp[1]["reason_code"], larga[1]["reason_code"], len(antes["concentraciones"]), ok[0],
                dentro["concentraciones"], dentro["aceptadas"], [c["motivo"] for c in vencida["concentraciones"]]) == \
            ("sin_motivo", "sin_responsable", "vencimiento_excesivo", 1, 200, [], ["PLT-01"], ["aceptacion_vencida"]) and \
            cfg["vendormap"]["concentration_acceptance_max_days"] <= MAX_ACEPTACION_DIAS
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        imp(s)
        limite = s.llamar("vigencia", service_id="S-01", dia=90)[0]
        vencido = s.llamar("vigencia", service_id="S-01", dia=120)
        s.llamar("revisar", service_id="S-01", dia=120)
        de_nuevo = s.llamar("vigencia", service_id="S-01", dia=125)[0]
        return (limite, vencido[0], vencido[1]["reason_code"], de_nuevo) == (200, 409, "mapa_vencido", 200) and \
            cfg["vendormap"]["map_max_age_days"] <= MAX_MAPA_DIAS
    finally:
        s.cerrar()


V = "vendormap."
CRITERIOS = {
    "V01": (crit_v01, [con(CFG, V + "dependency_depth", "direct-only")]),
    "V02": (crit_v02, [con(CFG, V + "review", "manual")]),
    "V03": (crit_v03, [con(CFG, V + "alternative_evidence", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, V + "canonical_platform_id", "name-only")]),
    "V06": (crit_v06, [con(CFG, V + "concentration_max_critical_services", 10)]),
    "V07": (crit_v07, [con(CFG, V + "alternative_test_max_days", 3650)]),
    "V08": (crit_v08, [con(CFG, V + "alternative_independent", "optional")]),
    "V09": (crit_v09, [con(CFG, V + "owner_per_dependency", "optional")]),
    "V10": (crit_v10, [con(CFG, V + "relation_source", "none")]),
    "V11": (crit_v11, [con(CFG, "response.detail", "full")]),
    "V12": (crit_v12, [con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "correlation_id"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "object_ref"]),
                       con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != "subject_ref"])]),
    "V13": (crit_v13, [con(CFG, V + "map_access", "any")]),
    "V14": (crit_v14, [con(CFG, V + "inventory_edit", "any")]),
    "V15": (crit_v15, [con(CFG, V + "concentration_acceptance_max_days", 3650)]),
    "V16": (crit_v16, [con(CFG, V + "map_max_age_days", 3650)]),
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
