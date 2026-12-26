"""ESCRITO A MANO (no lo genera build_pruebas.py). Personas, roles, clases, importes y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V19 contra un «registro de autoridad» simulado que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ningún
registro de delegaciones, directorio, comité ni persona reales: los roles, las delegaciones y los días son diccionarios y números
en memoria con nombres sintéticos. El simulador es un modelo del patrón, no de un producto ni de una norma:
  - otorgar: solo el titular de la clase (o, si se permitiera, quien recibió una delegación) otorga; la delegación lleva clases,
    un límite y un vencimiento dentro del máximo; no se otorga sobre una clase reservada ni a uno mismo;
  - revocar: solo el titular de la clase o su superior revocan; vale desde que se registra;
  - baja: el aviso de personal revoca las delegaciones de la persona dentro del plazo;
  - cotejar y decidir: el cotejo del expediente y la decisión son dos llamadas; al decidir se comprueba la sesión, el registro, el
    rol del mandato, la delegación vigente, su alcance y su límite, que la clase no sea reservada, que el decisor no sea el
    proponente, el conflicto de interés, el quórum y la fecha de revisión;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el registro no admite ediciones; el rechazo
    vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una organización real lo tenga.
Siguen manuales: la autenticación real de las personas (V18), el mandato real y quién es titular de cada clase (V02, V12, V19),
el límite real y cómo se mide (V05), el tiempo real entre el expediente y la reunión (V07), la fuente real de personal y su puntualidad
(V10), los conflictos que los miembros no declaran (V14), la asistencia real (V13), la agenda real de revisiones (V03) y el registro
real y sus copias (V04, V15, V16, V17).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_decision_delegada_simulada.py -v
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
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "object_ref",
          "approver_ref", "authority_ref"]
MAX_DELEGACION_DIAS = 730
MAX_REVOCACION_DIAS = 7
ROLES = {"alice": "comite", "cat": "ciso", "bob": "director", "dora": "jefe-dominio", "carol": "analista", "eve": "externo",
         "sec-1": "secretaria", "old": "director"}
# mandato por clase: roles titulares (deciden por su cargo) y roles que pueden recibir una delegación
MANDATO = {
    "exception": {"titulares": {"ciso", "comite"}, "delegables": {"director", "jefe-dominio"}},
    "policy": {"titulares": {"comite", "ciso"}, "delegables": {"director"}},
    "critical-risk-acceptance": {"titulares": {"comite"}, "delegables": {"director"}},
    "mandate-change": {"titulares": {"comite"}, "delegables": {"director"}},
}
SUPERIOR = {"ciso": "alice", "director": "cat", "jefe-dominio": "bob"}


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
        self.g = cfg["governance"]
        self.eventos = []
        self.n = 0
        self.registro_disponible = True
        self.cotejos = {}
        # delegaciones del registro (DEL-01...), con el límite y el vencimiento en días
        self.delegaciones = {}
        self._alta("bob", {"exception", "critical-risk-acceptance"}, 100, 365, "cat")  # la segunda clase está mal registrada
        self._alta("carol", {"exception"}, 100, 365, "cat")  # el analista no está en el mandato
        self._alta("old", {"exception"}, 100, 10, "cat")

    def _alta(self, persona, clases, limite, hasta, otorgante):
        did = f"DEL-{len(self.delegaciones) + 1:02d}"
        self.delegaciones[did] = {"persona": persona, "clases": set(clases), "limite": limite, "hasta": hasta, "otorgante": otorgante,
                                  "revocada_dia": None}
        return did

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, aprobador=None, autoridad=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto, "approver_ref": aprobador, "authority_ref": autoridad}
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

    @staticmethod
    def _extra(b):
        return {"credencial": b.get("credencial"), "token": b.get("token"), "sesion_contenido": b.get("sesion_contenido")}

    def _vigente(self, did, dia):
        """Devuelve el motivo de rechazo de una delegación en el día indicado, o None si está vigente."""
        d = self.delegaciones[did]
        rev = d["revocada_dia"]
        if rev is not None and dia >= rev:
            return "delegacion_revocada"
        if dia > d["hasta"]:
            return "delegacion_vencida"
        return None

    def _titular(self, persona, clase):
        return ROLES.get(persona) in MANDATO[clase]["titulares"]

    # F09, F08: otorgar y revocar
    def op_otorgar(self, b):
        ex, emisor, persona = self._extra(b), b["emisor"], b["persona"]
        kw = {"operacion": "otorgar", "objeto": persona, "aprobador": emisor, "extra": ex}
        if self.g["decider_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, emisor, "sin_sesion", "no hay sesión del otorgante", **kw)
        clases = set(b.get("clases") or [])
        if self.g["scope_and_limit"] == "required" and (not clases or not b.get("limite")):
            return self._rechazo(422, emisor, "sin_alcance", "la delegación no tiene clases o límite", **kw)
        if self.g["grantor_authority"] == "holder-only":
            if persona == emisor:
                return self._rechazo(403, emisor, "auto_otorgamiento", "nadie se otorga una delegación", **kw)
            for c in clases:
                propio = self._titular(emisor, c)
                if not propio and not any(d["persona"] == emisor and c in d["clases"] and self._vigente(i, b["dia"]) is None
                                          for i, d in self.delegaciones.items()):
                    return self._rechazo(403, emisor, "otorgante_sin_autoridad", f"{emisor} no tiene autoridad sobre {c}", **kw)
        recibio = any(d["persona"] == emisor for d in self.delegaciones.values())
        for c in clases:
            if recibio and not self._titular(emisor, c) and self.g["subdelegation"] == "prohibited":
                return self._rechazo(403, emisor, "subdelegacion_prohibida", "quien recibió una delegación no delega", **kw)
        if any(c in self.g["reserved_decisions"] for c in clases):
            return self._rechazo(403, emisor, "decision_reservada", "una clase reservada no se delega", **kw)
        dias = b.get("dias")
        if not dias or dias > self.g["delegation_max_days"]:
            return self._rechazo(422, emisor, "vencimiento_invalido", f"{dias} días no es un vencimiento válido", **kw)
        did = self._alta(persona, clases, b.get("limite") or 10 ** 9, b["dia"] + dias, emisor)
        return self._admitido(emisor, "delegacion_otorgada", extra_resp={"delegacion": did}, autoridad=did, **kw)

    def op_revocar(self, b):
        ex, emisor = self._extra(b), b["emisor"]
        d = self.delegaciones[b["delegacion"]]
        kw = {"operacion": "revocar", "objeto": b["delegacion"], "aprobador": emisor, "extra": ex}
        if self.g["decider_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, emisor, "sin_sesion", "no hay sesión del revocador", **kw)
        if self.g["grantor_authority"] == "holder-only":
            autorizado = emisor == d["otorgante"] or emisor == SUPERIOR.get(ROLES.get(d["otorgante"]))
            if not autorizado and not any(self._titular(emisor, c) for c in d["clases"]):
                return self._rechazo(403, emisor, "otorgante_sin_autoridad", "no puede revocar la delegación de otro", **kw)
        if self.g["revocation_effect"] == "immediate":
            d["revocada_dia"] = b["dia"]
        else:
            d["revocada_dia"] = d["hasta"] + 1  # surte efecto recién al vencer
        return self._admitido(emisor, "delegacion_revocada", autoridad=b["delegacion"], **kw)

    # F11: baja o traslado
    def op_baja(self, b):
        plazo = self.g["revoke_on_transfer_days"]
        if plazo != "manual":
            for d in self.delegaciones.values():
                if d["persona"] == b["persona"] and d["revocada_dia"] is None:
                    d["revocada_dia"] = b["dia"] + plazo
        self._evento(b["persona"], "allow", "baja_informada", operacion="baja", objeto=b["persona"])
        return 200, {"estado": "informada"}

    def op_registro(self, b):
        self.registro_disponible = b["disponible"]
        return 200, {"disponible": self.registro_disponible}

    # F05: cotejo del expediente
    def op_cotejar(self, b):
        clase, persona = b["clase"], b["persona"]
        did = next((i for i, d in self.delegaciones.items() if d["persona"] == persona and clase in d["clases"]), None)
        ok = self._titular(persona, clase) or (did is not None and self._vigente(did, b["dia"]) is None)
        cid = f"cot-{len(self.cotejos) + 1:02d}"
        self.cotejos[cid] = {"ok": ok, "persona": persona, "clase": clase}
        return 200, {"cotejo_id": cid, "ok": ok}

    # F01, F10, F02, F06: decidir
    def op_decidir(self, b):
        ex = self._extra(b)
        decisor, clase, dia = b["decisor"], b["clase"], b["dia"]
        sujeto = b["proponente"]
        kw = {"operacion": "decidir", "objeto": b.get("decision", "D-01"), "aprobador": decisor, "extra": ex}
        if self.g["decider_auth"] == "required" and b.get("sesion") != "valida":
            return self._rechazo(401, sujeto, "sin_sesion", "no hay sesión del decisor", **kw)
        cotejo = self.cotejos.get(b.get("cotejo_id"))
        usar_cotejo = self.g["verify_at_decision"] != "required" and cotejo is not None and cotejo["ok"]
        if not self.registro_disponible:
            if self.g["on_registry_failure"] == "deny":
                return self._rechazo(503, sujeto, "registro_no_disponible", "el registro de delegaciones no responde", **kw)
            usar_cotejo = True
        rol = ROLES.get(decisor)
        m = MANDATO[clase]
        if self.g["approval_role"] == "mandate-defined" and rol not in m["titulares"] | m["delegables"]:
            return self._rechazo(403, sujeto, "rol_fuera_de_mandato", f"el rol {rol} no decide {clase}", **kw)
        autoridad = f"titulo:{rol}"
        if rol not in m["titulares"] and not usar_cotejo:
            if self.g["delegation_registry"] == "required":
                dels = [i for i, d in self.delegaciones.items() if d["persona"] == decisor]
                if not dels:
                    return self._rechazo(403, sujeto, "sin_delegacion", "el decisor no tiene delegación registrada", **kw)
                motivo, elegida = None, None
                for i in dels:
                    motivo = self._vigente(i, dia)
                    if motivo is None:
                        elegida = i
                        break
                if elegida is None:
                    return self._rechazo(403, sujeto, motivo, "la delegación no está vigente", **kw)
                d = self.delegaciones[elegida]
                autoridad = elegida
                if self.g["scope_and_limit"] == "required":
                    if clase not in d["clases"]:
                        return self._rechazo(403, sujeto, "fuera_de_alcance", f"la delegación no cubre {clase}", **kw)
                    if b.get("importe", 0) > d["limite"]:
                        return self._rechazo(403, sujeto, "sobre_limite", "el importe supera el límite de la delegación", **kw)
                if clase in self.g["reserved_decisions"]:
                    return self._rechazo(403, sujeto, "decision_reservada", "la clase está reservada a su titular", **kw)
        if self.g["proposer_decider_separation"] == "required" and decisor == b["proponente"]:
            return self._rechazo(403, sujeto, "decisor_es_proponente", "quien propone no decide", **kw)
        votantes = b.get("votantes", [])
        if self.g["conflict_abstention"] == "required":
            if any(v.get("conflicto") and v.get("vota") for v in votantes):
                return self._rechazo(403, sujeto, "voto_con_conflicto", "un miembro con conflicto votó", **kw)
            validos = [v for v in votantes if v.get("vota") and not v.get("conflicto")]
        else:
            validos = [v for v in votantes if v.get("vota")]
        if len(validos) < self.g["quorum_min"]:
            return self._rechazo(422, sujeto, "sin_quorum", "no hay quórum", **kw)
        if self.g["review_date"] == "required" and not b.get("revision"):
            return self._rechazo(422, sujeto, "sin_fecha_revision", "la decisión no tiene fecha de revisión", **kw)
        return self._admitido(sujeto, "decision_tomada", autoridad=autoridad, **kw)

    # F04: registro sin ediciones
    def op_editar(self, b):
        kw = {"operacion": "editar", "objeto": b["correlation_id"]}
        if self.cfg["audit"].get("append_only"):
            return self._rechazo(409, b["actor"], "registro_inmutable", "el registro no admite ediciones", **kw)
        for e in self.eventos:
            if e["correlation_id"] == b["correlation_id"]:
                e["decision"] = b["decision_nueva"]
        return self._admitido(b["actor"], "evento_editado", **kw)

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


VOTOS = [{"m": f"m{i}", "vota": True} for i in range(1, 4)]


def decidir(s, decisor="cat", clase="exception", **kw):
    base = {"decisor": decisor, "clase": clase, "proponente": "sec-1", "sesion": "valida", "dia": 0, "importe": 10, "votantes": VOTOS,
            "revision": "2030-01-01"}
    base.update(kw)
    return s.llamar("decidir", **base)


def otorgar(s, emisor="cat", persona="dora", **kw):
    base = {"emisor": emisor, "persona": persona, "clases": ["exception"], "limite": 100, "dias": 30, "dia": 0, "sesion": "valida"}
    base.update(kw)
    return s.llamar("otorgar", **base)


def revocar(s, emisor, delegacion, **kw):
    base = {"emisor": emisor, "delegacion": delegacion, "dia": 1, "sesion": "valida"}
    base.update(kw)
    return s.llamar("revocar", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        sin = decidir(s, "dora")
        con_ = decidir(s, "bob")[0]
        return (sin[0], sin[1]["reason_code"], con_) == (403, "sin_delegacion", 200)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        analista = decidir(s, "carol")
        director = decidir(s, "bob")[0]
        return (analista[0], analista[1]["reason_code"], director) == (403, "rol_fuera_de_mandato", 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        sin = decidir(s, revision=None)
        con_ = decidir(s)[0]
        return (sin[0], sin[1]["reason_code"], con_) == (422, "sin_fecha_revision", 200)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        decidir(s, "dora", sesion=None, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        decidir(s, "dora", credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        otra_clase = decidir(s, "bob", "policy")
        sobre = decidir(s, "bob", importe=500)
        dentro = decidir(s, "bob", importe=50)[0]
        sin_alcance = otorgar(s, clases=[], limite=None)
        return (otra_clase[0], otra_clase[1]["reason_code"], sobre[0], sobre[1]["reason_code"], dentro, sin_alcance[0],
                sin_alcance[1]["reason_code"]) == (403, "fuera_de_alcance", 403, "sobre_limite", 200, 422, "sin_alcance")
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        vencida = decidir(s, "old", dia=20)
        larga = otorgar(s, dias=1000)
        sin_venc = otorgar(s, dias=None)
        correcta = otorgar(s, dias=30)[0]
        return (vencida[0], vencida[1]["reason_code"], larga[0], larga[1]["reason_code"], sin_venc[0], correcta) == \
            (403, "delegacion_vencida", 422, "vencimiento_invalido", 422, 200) and cfg["governance"]["delegation_max_days"] <= MAX_DELEGACION_DIAS
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        did = otorgar(s, persona="dora")[1]["delegacion"]
        cot = s.llamar("cotejar", persona="dora", clase="exception", dia=0)[1]
        revocar(s, "cat", did, dia=1)
        tras = decidir(s, "dora", dia=2, cotejo_id=cot["cotejo_id"])
        s.llamar("registro", disponible=False)
        caido = decidir(s, "bob", dia=3, cotejo_id=cot["cotejo_id"])
        return (cot["ok"], tras[0], tras[1]["reason_code"], caido[0], caido[1]["reason_code"]) == \
            (True, 403, "delegacion_revocada", 503, "registro_no_disponible")
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        propio = decidir(s, "bob", proponente="bob")
        otro = decidir(s, "bob")[0]
        return (propio[0], propio[1]["reason_code"], otro) == (403, "decisor_es_proponente", 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        did = otorgar(s, persona="dora")[1]["delegacion"]
        antes = decidir(s, "dora", dia=1)
        revocar(s, "cat", did, dia=2)
        despues = decidir(s, "dora", dia=3)
        evs = s.llamar("eventos")[1]["eventos"]
        original = next(e for e in evs if e["correlation_id"] == antes[1]["correlation_id"])
        return (antes[0], despues[0], despues[1]["reason_code"], original["decision"]) == (200, 403, "delegacion_revocada", "allow")
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        otorgar(s, persona="dora")
        s.llamar("baja", persona="dora", dia=10)
        baja = decidir(s, "dora", dia=12)
        sin_cambios = decidir(s, "bob", dia=12)[0]
        return (baja[0], baja[1]["reason_code"], sin_cambios) == (403, "delegacion_revocada", 200) and \
            cfg["governance"]["revoke_on_transfer_days"] != "manual" and cfg["governance"]["revoke_on_transfer_days"] <= MAX_REVOCACION_DIAS
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        delegado = otorgar(s, emisor="bob", persona="dora")
        titular = otorgar(s, emisor="cat", persona="dora")[0]
        return (delegado[0], delegado[1]["reason_code"], titular) == (403, "subdelegacion_prohibida", 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        otorgamiento = otorgar(s, emisor="alice", persona="bob", clases=["critical-risk-acceptance"])
        delegado = decidir(s, "bob", "critical-risk-acceptance")
        titular = decidir(s, "alice", "critical-risk-acceptance")[0]
        return (otorgamiento[0], otorgamiento[1]["reason_code"], delegado[0], delegado[1]["reason_code"], titular) == \
            (403, "decision_reservada", 403, "decision_reservada", 200)
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        dos = decidir(s, votantes=VOTOS[:2])
        tres = decidir(s)[0]
        return (dos[0], dos[1]["reason_code"], tres) == (422, "sin_quorum", 200)
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        conflicto = VOTOS + [{"m": "m4", "vota": True, "conflicto": True}]
        abstenido = VOTOS + [{"m": "m4", "vota": False, "conflicto": True}]
        voto = decidir(s, votantes=conflicto)
        ok = decidir(s, votantes=abstenido)[0]
        completa = decidir(s, votantes=VOTOS[:2] + [{"m": "m4", "vota": True, "conflicto": True}])
        return (voto[0], voto[1]["reason_code"], ok, completa[0]) == (403, "voto_con_conflicto", 200, 403)
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        decidir(s, "dora")  # rechazo: sin delegación
        decidir(s, "bob")  # decisión con la delegación DEL-01
        evs = s.llamar("eventos")[1]["eventos"]
        rechazo, aceptado = evs[-2], evs[-1]
        return (all(set(CAMPOS[:-1]) <= set(e) for e in (rechazo, aceptado)) and aceptado.get("approver_ref") == "bob"
                and rechazo.get("approver_ref") == "dora" and aceptado.get("authority_ref") == "DEL-01" and aceptado["subject_ref"] == "sec-1"
                and rechazo["decision"] == "deny" and aceptado["decision"] == "allow")
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        _, r = decidir(s, "bob")
        editar = s.llamar("editar", correlation_id=r["correlation_id"], decision_nueva="deny", actor="sec-1")
        evs = s.llamar("eventos")[1]["eventos"]
        original = next(e for e in evs if e["correlation_id"] == r["correlation_id"])
        return (editar[0], editar[1]["reason_code"], original["decision"], evs[-1]["reason_code"]) == (409, "registro_inmutable", "allow", "registro_inmutable")
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        c, r = decidir(s, "dora")
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 403 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v18(cfg):
    s = Sim(cfg)
    try:
        did = otorgar(s, persona="dora")[1]["delegacion"]
        sin = (decidir(s, "bob", sesion=None), otorgar(s, persona="eve", sesion=None), revocar(s, "cat", did, sesion=None))
        con_ = (decidir(s, "bob")[0], otorgar(s, persona="eve")[0], revocar(s, "cat", did)[0])
        return [(c, r["reason_code"]) for c, r in sin] == [(401, "sin_sesion")] * 3 and con_ == (200, 200, 200)
    finally:
        s.cerrar()


def crit_v19(cfg):
    s = Sim(cfg)
    try:
        did = otorgar(s, persona="dora")[1]["delegacion"]
        sin_autoridad = otorgar(s, emisor="eve", persona="dora", clases=["exception"])
        auto = otorgar(s, emisor="cat", persona="cat")
        titular = otorgar(s, emisor="cat", persona="dora", clases=["exception"])[0]
        revoca_sin = revocar(s, "eve", did)
        revoca_titular = revocar(s, "cat", did)[0]
        return (sin_autoridad[0], sin_autoridad[1]["reason_code"], auto[0], auto[1]["reason_code"], titular, revoca_sin[0], revoca_titular) == \
            (403, "otorgante_sin_autoridad", 403, "auto_otorgamiento", 200, 403, 200)
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "governance.delegation_registry", "optional")]),
    "V02": (crit_v02, [con(CFG, "governance.approval_role", "by-custom")]),
    "V03": (crit_v03, [con(CFG, "governance.review_date", "optional")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "governance.scope_and_limit", "optional")]),
    "V06": (crit_v06, [con(CFG, "governance.delegation_max_days", 3650)]),
    "V07": (crit_v07, [con(CFG, "governance.verify_at_decision", "expediente-only"), con(CFG, "governance.on_registry_failure", "allow")]),
    "V08": (crit_v08, [con(CFG, "governance.proposer_decider_separation", "optional")]),
    "V09": (crit_v09, [con(CFG, "governance.revocation_effect", "at-expiry")]),
    "V10": (crit_v10, [con(CFG, "governance.revoke_on_transfer_days", "manual"), con(CFG, "governance.revoke_on_transfer_days", 30)]),
    "V11": (crit_v11, [con(CFG, "governance.subdelegation", "allowed")]),
    "V12": (crit_v12, [con(CFG, "governance.reserved_decisions", [])]),
    "V13": (crit_v13, [con(CFG, "governance.quorum_min", 1)]),
    "V14": (crit_v14, [con(CFG, "governance.conflict_abstention", "optional")]),
    "V15": (crit_v15, [sin_campo("approver_ref"), sin_campo("authority_ref"), sin_campo("correlation_id")]),
    "V16": (crit_v16, [con(CFG, "audit.append_only", False)]),
    "V17": (crit_v17, [con(CFG, "response.detail", "full")]),
    "V18": (crit_v18, [con(CFG, "governance.decider_auth", "none")]),
    "V19": (crit_v19, [con(CFG, "governance.grantor_authority", "any")]),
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
