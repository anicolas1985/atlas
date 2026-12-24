"""ESCRITO A MANO (no lo genera build_pruebas.py). Activos, inventarios, personas, fuentes y días sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V21 contra un «servicio de cobertura» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ninguna herramienta de
telemetría, CMDB, GRC, directorio ni tablero reales: los activos, los heartbeats, los inventarios y los días son diccionarios y
números en memoria con nombres sintéticos. El simulador es un modelo del patrón, no de un producto, de una norma ni de un indicador
concreto:
  - publicar el inventario: lo hace solo su responsable, con una sesión; la foto lleva el día en que se publicó y vence;
  - recibir un heartbeat: exige una fuente registrada y una sesión, el corte aprobado y un último contacto que no sea posterior
    al corte (con una tolerancia en minutos); un registro sin asset_id se acepta y se cuenta como desconocido;
  - pedir y aprobar una exclusión: motivo, dueño y vencimiento dentro de un máximo; el aprobador es distinto del solicitante, entra con
    sesión y no puede superar el tope de exclusiones; al vencer, el activo vuelve al denominador;
  - definir la métrica: lo aprueba alguien distinto del dueño de la métrica, con sesión; un cambio de alcance exige una versión nueva,
    publica el denominador anterior y el nuevo y no reescribe la versión anterior;
  - calcular la cobertura: el denominador sale del inventario (no de quien reporta), un activo con varios registros cuenta una vez,
    el umbral de obsolescencia depende de la criticidad, se informa lo no inventariado y lo desconocido, y se publican la cifra bruta
    (inventario completo) y la neta (sin los excluidos);
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el registro no admite ediciones; el rechazo
    vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una organización real lo tenga.
Siguen manuales: la completitud real del inventario y la correspondencia de identificadores entre herramientas (V05, V06, V03), la
frecuencia real de actualización (V07), la autenticación real de agentes, del responsable del inventario y de los aprobadores
(V08, V11, V15, V16), la sincronización real de los relojes (V17), el proceso real de excepciones y su calendario (V09, V10, V12),
los umbrales reales por tipo de activo (V02), cómo lee un directivo el tablero (V13, V18) y el registro real y sus copias
(V04, V19, V20, V21).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no,
la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_cobertura_simulada.py -v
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
CORTE = "corte-1"
FUENTES = {"edr-1", "edr-2"}
RESPONSABLES_INVENTARIO = {"inv-owner"}
DUENO_METRICA = "metric-owner"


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
        self.m = cfg["metrics"]
        self.eventos = []
        self.n = 0
        self.inventario = None
        self.latidos = []
        self.exclusiones = {}
        self.metricas = {"M-1": {"alcance": "all"}}
        self.actual = "M-1"

    def _evento(self, sujeto, decision, motivo, operacion=None, objeto=None, aprobador=None, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": sujeto, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "object_ref": objeto, "approver_ref": aprobador}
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

    # F05: el responsable del inventario publica la foto del denominador
    def op_inventario(self, b):
        actor = b["actor"]
        kw = {"operacion": "publicar_inventario", "objeto": "inventario", "aprobador": actor, "extra": self._extra(b)}
        if self.m["inventory_publisher_auth"] == "required":
            if b.get("sesion") != "valida":
                return self._rechazo(401, actor, "sin_sesion", "no hay sesión del publicador", **kw)
            if actor not in RESPONSABLES_INVENTARIO:
                return self._rechazo(403, actor, "sin_autoridad_inventario", "quien publica no es el responsable del inventario", **kw)
        self.inventario = {"dia": b["dia"], "activos": {a["asset_id"]: {"critical": a.get("critical", False)} for a in b["activos"]}}
        return self._admitido(actor, "inventario_publicado", **kw)

    # F01: heartbeat de una fuente
    def op_heartbeat(self, b):
        fuente, aid = b["fuente"], b.get("asset_id")
        kw = {"operacion": "heartbeat", "objeto": aid or "sin-id", "extra": self._extra(b)}
        if self.m["source_auth"] == "required":
            if b.get("sesion") != "valida":
                return self._rechazo(401, fuente, "sin_sesion", "no hay sesión de la fuente", **kw)
            if fuente not in FUENTES:
                return self._rechazo(403, fuente, "fuente_no_registrada", "la fuente no está registrada", **kw)
        if self.m["window"] == "approved" and b.get("corte") != CORTE:
            return self._rechazo(409, fuente, "corte_distinto", "el dato es de otro corte", **kw)
        tolerancia = self.m["future_tolerance_minutes"] / 1440
        if b["last_seen"] > b["dia"] + tolerancia:
            return self._rechazo(422, fuente, "fecha_futura", "el último contacto es posterior al corte", **kw)
        self.latidos.append({"asset_id": aid, "last_seen": b["last_seen"], "fuente": fuente, "corte": b.get("corte")})
        return self._admitido(fuente, "heartbeat_aceptado", **kw)

    # F08: pedir una exclusión
    def op_excluir(self, b):
        sol, dia, vence = b["solicitante"], b["dia"], b.get("vence")
        kw = {"operacion": "pedir_exclusion", "objeto": b["asset_id"]}
        if self.m["exclusion_requires"] == "reason-owner-expiry":
            if not b.get("motivo"):
                return self._rechazo(422, sol, "sin_motivo", "la exclusión no tiene motivo", **kw)
            if not b.get("dueno"):
                return self._rechazo(422, sol, "sin_dueno", "la exclusión no tiene dueño", **kw)
            if vence is None:
                return self._rechazo(422, sol, "sin_vencimiento", "la exclusión no tiene vencimiento", **kw)
        if vence is not None and vence - dia > self.m["exclusion_max_days"]:
            return self._rechazo(422, sol, "vencimiento_excesivo", "el vencimiento supera el máximo", **kw)
        xid = f"X-{len(self.exclusiones) + 1:02d}"
        self.exclusiones[xid] = {"asset_id": b["asset_id"], "vence": vence, "solicitante": sol, "estado": "pendiente"}
        return self._admitido(sol, "exclusion_pedida", extra_resp={"exclusion_id": xid}, **kw)

    # F09: aprobar una exclusión
    def op_aprobar_exclusion(self, b):
        x = self.exclusiones[b["exclusion_id"]]
        aprobador, dia = b["aprobador"], b["dia"]
        kw = {"operacion": "aprobar_exclusion", "objeto": b["exclusion_id"], "aprobador": aprobador, "extra": self._extra(b)}
        sujeto = x["solicitante"]
        if self.m["exclusion_approver"] == "independent":
            if b.get("sesion") != "valida":
                return self._rechazo(401, sujeto, "sin_sesion", "no hay sesión del aprobador", **kw)
            if aprobador == x["solicitante"]:
                return self._rechazo(403, sujeto, "auto_aprobacion", "el aprobador pidió la exclusión", **kw)
        vigentes = [e for e in self.exclusiones.values() if e["estado"] == "aprobada" and (e["vence"] is None or dia <= e["vence"])]
        total = len(self.inventario["activos"])
        if 100 * (len(vigentes) + 1) / total > self.m["exclusion_cap_pct"]:
            return self._rechazo(409, sujeto, "tope_exclusiones", "se supera el tope de exclusiones", **kw)
        x["estado"] = "aprobada"
        return self._admitido(sujeto, "exclusion_aprobada", **kw)

    # F12: aprobar y versionar la definición de la métrica
    def op_definir_metrica(self, b):
        aprobador, version, alcance = b["aprobador"], b["version"], b["alcance"]
        kw = {"operacion": "definir_metrica", "objeto": version, "aprobador": aprobador, "extra": self._extra(b)}
        if self.m["metric_approver"] == "independent":
            if b.get("sesion") != "valida":
                return self._rechazo(401, aprobador, "sin_sesion", "no hay sesión del aprobador", **kw)
            if aprobador == DUENO_METRICA:
                return self._rechazo(403, aprobador, "auto_aprobacion", "el aprobador es el dueño de la métrica", **kw)
        previa = self.metricas.get(version)
        if self.m["denominator_change"] == "approved-versioned" and previa and previa["alcance"] != alcance:
            return self._rechazo(409, aprobador, "version_existente", "una versión publicada no se reescribe", **kw)
        extra = {}
        if self.m["denominator_change"] == "approved-versioned":
            extra = {"denominador_anterior": self._tam(self.actual), "denominador_nuevo": self._tam(alcance=alcance)}
        self.metricas[version] = {"alcance": alcance}
        self.actual = version
        return self._admitido(aprobador, "metrica_definida", extra_resp=extra, **kw)

    def _pool(self, alcance):
        return {a for a, d in self.inventario["activos"].items() if alcance == "all" or d["critical"]}

    def _tam(self, version=None, alcance=None):
        return len(self._pool(alcance or self.metricas[version]["alcance"]))

    # F02: cobertura
    def op_cobertura(self, b):
        dia, corte, version = b["dia"], b.get("corte", CORTE), b.get("version", self.actual)
        inv = self.inventario
        if inv is None:
            return self._rechazo(409, "tablero", "sin_inventario", "no hay inventario publicado", operacion="cobertura", objeto=version)
        if dia - inv["dia"] > self.m["inventory_max_age_days"]:
            return 200, {"metric_version": version, "estado": "denominador_vencido", "coverage": None}
        pool = self._pool(self.metricas[version]["alcance"])
        excluidas = {x["asset_id"] for x in self.exclusiones.values()
                     if x["estado"] == "aprobada" and (x["vence"] is None or dia <= x["vence"])}
        registros = [h for h in self.latidos if h["corte"] == corte]
        con_id = [h for h in registros if h["asset_id"]]
        sin_id = [h for h in registros if not h["asset_id"]]

        def fresco(h):
            if self.m["stale_threshold"] != "contextual":
                return True
            crit = inv["activos"].get(h["asset_id"], {}).get("critical", False)
            return (dia - h["last_seen"]) * 24 <= self.m["stale_hours"]["critical" if crit else "standard"]

        if self.m["deduplicate_by"] == "asset_id":
            ult = {}
            for h in con_id:
                if h["asset_id"] not in ult or h["last_seen"] > ult[h["asset_id"]]["last_seen"]:
                    ult[h["asset_id"]] = h
            lista = list(ult.values())
        else:
            lista = con_id
        frescos = [h for h in lista if fresco(h)]
        activos_frescos = {h["asset_id"] for h in frescos}
        reportan = {h["asset_id"] for h in con_id} & pool
        obsoletos = reportan - activos_frescos
        if self.m["deduplicate_by"] == "asset_id":
            num_bruto = len(activos_frescos & pool)
            num_neto = len((activos_frescos & pool) - excluidas)
        else:
            num_bruto = len([h for h in frescos if h["asset_id"] in pool])
            num_neto = len([h for h in frescos if h["asset_id"] in pool and h["asset_id"] not in excluidas])
        base = pool if self.m["denominator_source"] == "inventory" else reportan
        den_bruto = len(base)
        den_neto = len(base - excluidas)
        cob = round(num_neto / den_neto, 4) if den_neto else None
        r = {"metric_version": version, "cutoff": corte, "estado": "vigente", "numerator": num_neto, "denominator": den_neto, "coverage": cob}
        if self.m["publish_gross_and_net"]:
            r.update({"cobertura_bruta": round(num_bruto / den_bruto, 4) if den_bruto else None, "cobertura_neta": cob,
                      "excluidos": len(base & excluidas)})
        if self.m["reconcile"] == "required":
            r["no_inventariados"] = len({h["asset_id"] for h in con_id} - set(inv["activos"]))
        if self.m["unknown_display"] == "required":
            r.update({"obsoletos": len(obsoletos), "sin_id": len(sin_id), "desconocidos": len(obsoletos) + len(sin_id)})
        return 200, r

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


def activos(n, criticos=()):
    return [{"asset_id": f"a{i}", "critical": f"a{i}" in criticos} for i in range(1, n + 1)]


def publicar(s, n=4, dia=0, criticos=(), **kw):
    base = {"actor": "inv-owner", "sesion": "valida", "dia": dia, "activos": activos(n, criticos)}
    base.update(kw)
    return s.llamar("inventario", **base)


def latido(s, asset_id, last_seen=0, dia=0, **kw):
    base = {"fuente": "edr-1", "sesion": "valida", "asset_id": asset_id, "last_seen": last_seen, "dia": dia, "corte": CORTE}
    base.update(kw)
    return s.llamar("heartbeat", **base)


def cobertura(s, dia=0, **kw):
    return s.llamar("cobertura", dia=dia, **kw)[1]


def excluir(s, asset_id="a1", sol="owner-a", dia=0, vence=30, motivo="equipo-en-reparacion", dueno="owner-a", **kw):
    return s.llamar("excluir", solicitante=sol, asset_id=asset_id, dia=dia, vence=vence, motivo=motivo, dueno=dueno, **kw)


def aprobar(s, xid="X-01", aprobador="approver-1", dia=0, **kw):
    base = {"exclusion_id": xid, "aprobador": aprobador, "sesion": "valida", "dia": dia}
    base.update(kw)
    return s.llamar("aprobar_exclusion", **base)


def definir(s, version, alcance, aprobador="approver-1", **kw):
    base = {"aprobador": aprobador, "sesion": "valida", "version": version, "alcance": alcance}
    base.update(kw)
    return s.llamar("definir_metrica", **base)


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 2)
        otro = latido(s, "a2", corte="corte-2")
        ok = latido(s, "a1")[0]
        c = cobertura(s)
        return (otro[0], otro[1]["reason_code"], ok, c["numerator"]) == (409, "corte_distinto", 200, 1)
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 2, criticos=("a1",))
        latido(s, "a1")
        latido(s, "a2")
        dos_dias = cobertura(s, dia=2)
        publicar(s, 2, dia=7, criticos=("a1",))
        ocho_dias = cobertura(s, dia=8)
        return (dos_dias["numerator"], dos_dias.get("obsoletos"), ocho_dias["numerator"]) == (1, 1, 0)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 2)
        latido(s, "a1", fuente="edr-1")
        latido(s, "a1", fuente="edr-2")
        c = cobertura(s)
        return (c["numerator"], c["denominator"]) == (1, 2)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        latido(s, "a1", sesion=None, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        publicar(s, 2, sesion=None, credencial=CRED, token=TOKEN, sesion_contenido=SESION)
        texto = json.dumps(s.llamar("eventos")[1])
        return CRED not in texto and TOKEN not in texto and SESION not in texto and "decision" in texto and "reason_code" in texto
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 4)
        latido(s, "a1")
        latido(s, "a2")
        c = cobertura(s)
        return (c["denominator"], c["coverage"]) == (4, 0.5)
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 2)
        latido(s, "a1")
        latido(s, "zz-9")
        c = cobertura(s)
        return (c.get("no_inventariados"), c["numerator"], c["denominator"]) == (1, 1, 2)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 2)
        v = cfg["metrics"]["inventory_max_age_days"]
        ultimo = cobertura(s, dia=v)
        siguiente = cobertura(s, dia=v + 1)
        return ((ultimo["estado"], siguiente["estado"], siguiente["coverage"]) == ("vigente", "denominador_vencido", None) and 1 <= v <= 30)
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        sin = publicar(s, 2, sesion=None)
        ajeno = publicar(s, 2, actor="owner-a")
        responsable = publicar(s, 2)[0]
        return (sin[0], sin[1]["reason_code"], ajeno[0], ajeno[1]["reason_code"], responsable) == \
            (401, "sin_sesion", 403, "sin_autoridad_inventario", 200)
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        sin_motivo = excluir(s, motivo=None)
        sin_dueno = excluir(s, dueno=None)
        sin_vence = excluir(s, vence=None)
        completa = excluir(s)[0]
        return (sin_motivo[0], sin_motivo[1]["reason_code"], sin_dueno[0], sin_dueno[1]["reason_code"], sin_vence[0],
                sin_vence[1]["reason_code"], completa) == (422, "sin_motivo", 422, "sin_dueno", 422, "sin_vencimiento", 200)
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 10)
        largo = excluir(s, vence=100)
        excluir(s, vence=30)
        aprobar(s, "X-01")
        dentro = cobertura(s, dia=1)
        publicar(s, 10, dia=30)
        despues = cobertura(s, dia=31)
        v = cfg["metrics"]["exclusion_max_days"]
        return ((largo[0], largo[1]["reason_code"]) == (422, "vencimiento_excesivo") and (dentro["excluidos"], dentro["denominator"]) == (1, 9)
                and (despues["excluidos"], despues["denominator"]) == (0, 10) and 1 <= v <= 180)
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 10)
        excluir(s, sol="owner-a")
        propio = aprobar(s, aprobador="owner-a")
        sin = aprobar(s, sesion=None)
        distinto = aprobar(s)[0]
        return (propio[0], propio[1]["reason_code"], sin[0], sin[1]["reason_code"], distinto) == (403, "auto_aprobacion", 401, "sin_sesion", 200)
    finally:
        s.cerrar()


def crit_v12(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 100)
        tope = int(cfg["metrics"]["exclusion_cap_pct"])
        for i in range(1, tope + 2):
            excluir(s, asset_id=f"a{i}")
        hasta_el_tope = [aprobar(s, f"X-{i:02d}")[0] for i in range(1, tope + 1)]
        mas = aprobar(s, f"X-{tope + 1:02d}")
        return hasta_el_tope == [200] * tope and (mas[0], mas[1]["reason_code"]) == (409, "tope_exclusiones") and 0 <= tope <= 20
    finally:
        s.cerrar()


def crit_v13(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 10)
        for i in range(1, 9):
            latido(s, f"a{i}")
        excluir(s, asset_id="a10")
        aprobar(s)
        c = cobertura(s)
        return (c.get("cobertura_bruta"), c.get("cobertura_neta"), c.get("excluidos")) == (0.8, round(8 / 9, 4), 1)
    finally:
        s.cerrar()


def crit_v14(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 10, criticos=("a1", "a2", "a3", "a4", "a5"))
        for i in range(1, 6):
            latido(s, f"a{i}")
        antes = cobertura(s, version="M-1")
        reescribe = definir(s, "M-1", "critical")
        nueva = definir(s, "M-2", "critical")
        v1 = cobertura(s, version="M-1")
        v2 = cobertura(s, version="M-2")
        return ((antes["coverage"], reescribe[0], reescribe[1]["reason_code"], nueva[0], nueva[1].get("denominador_anterior"),
                 nueva[1].get("denominador_nuevo")) == (0.5, 409, "version_existente", 200, 10, 5)
                and (v1["coverage"], v1["denominator"], v2["coverage"], v2["denominator"]) == (0.5, 10, 1.0, 5))
    finally:
        s.cerrar()


def crit_v15(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 4)
        dueno = definir(s, "M-2", "all", aprobador=DUENO_METRICA)
        sin = definir(s, "M-2", "all", sesion=None)
        distinto = definir(s, "M-2", "all")[0]
        return (dueno[0], dueno[1]["reason_code"], sin[0], sin[1]["reason_code"], distinto) == (403, "auto_aprobacion", 401, "sin_sesion", 200)
    finally:
        s.cerrar()


def crit_v16(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 3)
        sin = latido(s, "a2", sesion=None)
        ajena = latido(s, "a3", fuente="edr-9")
        ok = latido(s, "a1")[0]
        c = cobertura(s)
        return (sin[0], sin[1]["reason_code"], ajena[0], ajena[1]["reason_code"], ok, c["numerator"]) == \
            (401, "sin_sesion", 403, "fuente_no_registrada", 200, 1)
    finally:
        s.cerrar()


def crit_v17(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 2)
        futuro = latido(s, "a1", last_seen=1)
        al_corte = latido(s, "a2", last_seen=0)[0]
        c = cobertura(s)
        t = cfg["metrics"]["future_tolerance_minutes"]
        return (futuro[0], futuro[1]["reason_code"], al_corte, c["numerator"]) == (422, "fecha_futura", 200, 1) and 0 <= t <= 60
    finally:
        s.cerrar()


def crit_v18(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 3, criticos=("a2",))
        latido(s, "a1", last_seen=2, dia=2)
        latido(s, "a2", last_seen=0, dia=2)
        latido(s, None, last_seen=2, dia=2)
        c = cobertura(s, dia=2)
        return (c.get("desconocidos"), c.get("obsoletos"), c.get("sin_id"), c["numerator"], c["denominator"]) == (2, 1, 1, 1, 3)
    finally:
        s.cerrar()


def crit_v19(cfg):
    s = Sim(cfg)
    try:
        c, r = latido(s, "a1", sesion=None)
        evs = s.llamar("eventos")[1]["eventos"]
        return (c == 401 and set(r) == {"correlation_id", "decision", "reason_code"}
                and any(e["correlation_id"] == r["correlation_id"] and e["reason_code"] == r["reason_code"] for e in evs))
    finally:
        s.cerrar()


def crit_v20(cfg):
    s = Sim(cfg)
    try:
        publicar(s, 10)
        excluir(s, sol="owner-a")
        aprobar(s, aprobador="owner-a")  # rechazo: auto aprobación
        aprobar(s, aprobador="approver-1")  # aprobación
        evs = s.llamar("eventos")[1]["eventos"]
        rechazo, aprobado = evs[-2], evs[-1]
        return (all(set(CAMPOS) <= set(e) for e in (rechazo, aprobado)) and aprobado.get("approver_ref") == "approver-1"
                and rechazo.get("approver_ref") == "owner-a" and aprobado["subject_ref"] == "owner-a" and rechazo["decision"] == "deny"
                and aprobado["decision"] == "allow")
    finally:
        s.cerrar()


def crit_v21(cfg):
    s = Sim(cfg)
    try:
        _, r = publicar(s, 2)
        editar = s.llamar("editar", correlation_id=r["correlation_id"], decision_nueva="deny", actor="owner-a")
        evs = s.llamar("eventos")[1]["eventos"]
        original = next(e for e in evs if e["correlation_id"] == r["correlation_id"])
        return (editar[0], editar[1]["reason_code"], original["decision"], evs[-1]["reason_code"]) == (409, "registro_inmutable", "allow", "registro_inmutable")
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "metrics.window", "any")]),
    "V02": (crit_v02, [con(CFG, "metrics.stale_hours.critical", 720), con(CFG, "metrics.stale_hours.standard", 1),
                       con(CFG, "metrics.stale_threshold", "none")]),
    "V03": (crit_v03, [con(CFG, "metrics.deduplicate_by", "none")]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), con(CFG, "audit.exclude", ["credentials"]), con(CFG, "audit.exclude", ["tokens"]),
                       con(CFG, "audit.exclude", ["credentials", "tokens"])]),
    "V05": (crit_v05, [con(CFG, "metrics.denominator_source", "reporters")]),
    "V06": (crit_v06, [con(CFG, "metrics.reconcile", "optional")]),
    "V07": (crit_v07, [con(CFG, "metrics.inventory_max_age_days", 3650)]),
    "V08": (crit_v08, [con(CFG, "metrics.inventory_publisher_auth", "none")]),
    "V09": (crit_v09, [con(CFG, "metrics.exclusion_requires", "none")]),
    "V10": (crit_v10, [con(CFG, "metrics.exclusion_max_days", 3650)]),
    "V11": (crit_v11, [con(CFG, "metrics.exclusion_approver", "requester")]),
    "V12": (crit_v12, [con(CFG, "metrics.exclusion_cap_pct", 100)]),
    "V13": (crit_v13, [con(CFG, "metrics.publish_gross_and_net", False)]),
    "V14": (crit_v14, [con(CFG, "metrics.denominator_change", "free")]),
    "V15": (crit_v15, [con(CFG, "metrics.metric_approver", "owner")]),
    "V16": (crit_v16, [con(CFG, "metrics.source_auth", "none")]),
    "V17": (crit_v17, [con(CFG, "metrics.future_tolerance_minutes", 10080)]),
    "V18": (crit_v18, [con(CFG, "metrics.unknown_display", "hidden")]),
    "V19": (crit_v19, [con(CFG, "response.detail", "full")]),
    "V20": (crit_v20, [sin_campo("approver_ref"), sin_campo("correlation_id"), sin_campo("object_ref")]),
    "V21": (crit_v21, [con(CFG, "audit.append_only", False)]),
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
