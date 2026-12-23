"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, identidades, roles, tokens y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un MOTOR JIT y un SISTEMA DE DESTINO SIMULADOS que escuchan
en 127.0.0.1 y leen sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml o una
comprobación omitida). La identidad autenticada es un campo de la solicitud, las aprobaciones son registros en memoria, el
destino guarda sus roles, sesiones y tokens en memoria y el reloj es un número que la prueba mueve: no se espera tiempo real.
No se prueba ningún producto de acceso temporal ni un sistema real. Siguen manuales: el retiro real de un rol y el cierre real
de sesiones en un destino (V03 y V08), la caída real de la aprobación (V04) y el almacén y el SIEM reales (V05 y V10).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_motor_simulado.py -v
"""
import copy
import json
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
AHORA = 1_000_000
ELEGIBLES = {"db-admin", "db-lectura"}
CAMPOS_MINIMOS = {"timestamp", "correlation_id", "grant_id", "subject_ref", "decision", "reason_code", "expires_at", "policy_version"}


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
            estado, cuerpo = atender(urllib.parse.urlparse(self.path).path, datos)
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


class Mundo:
    """Motor JIT y destino simulados. `cfg` es config.yaml o una variante; `omite` son comprobaciones que no hace."""

    def __init__(self, cfg=None, omite=()):
        self.cfg, self.omite, self.ahora = cfg or CFG, set(omite), AHORA
        self.aprobaciones, self.concesiones, self.eventos, self.alertas = [], {}, [], []
        self.aprobacion_caida, self.destino_fallos = False, 0
        self.roles, self.sesiones, self.tokens = set(), [], []  # estado del destino
        self.motor, self.destino = servir(self.atender_motor), servir(self.atender_destino)
        self.url_m, self.url_d = (f"http://127.0.0.1:{s.server_port}" for s in (self.motor, self.destino))

    # ---- destino ----
    def atender_destino(self, ruta, d):
        if ruta == "/retirar":
            if self.destino_fallos > 0:
                self.destino_fallos -= 1
                return 503, {"error": "no_disponible"}
            self.roles.discard((d["sub"], d["rol"]))
            if d["cerrar_sesiones"]:
                self.sesiones = [s for s in self.sesiones if (s["sub"], s["rol"]) != (d["sub"], d["rol"])]
            if d["revocar_tokens"]:
                self.tokens = [t for t in self.tokens if (t["sub"], t["rol"]) != (d["sub"], d["rol"])]
            return 200, {"confirmado": True}
        if ruta == "/usar":  # el destino acepta un token solo si sigue en su lista
            return (200, {}) if any(t["valor"] == d["token"] for t in self.tokens) else (401, {})
        return 404, {}

    # ---- registro ----
    def evento(self, decision, motivo, gid="-", sub="-", fin=0):
        a = self.cfg["audit"]
        valores = {"timestamp": self.ahora, "correlation_id": f"c-{len(self.eventos) + 1}", "grant_id": gid, "subject_ref": sub, "decision": decision,
                   "reason_code": motivo, "expires_at": fin, "policy_version": "p1", "credentials": "cred-sintetica", "tokens": "tok-sintetico",
                   "session_contents": "contenido sintético"}
        ev = {k: v for k, v in valores.items() if k in a["fields"]}
        if "registra_credenciales" in self.omite:
            ev.update(credentials=valores["credentials"], tokens=valores["tokens"])
        else:
            ev = {k: v for k, v in ev.items() if k not in a["exclude"]}
        self.eventos.append(ev)

    # ---- motor ----
    def rechazo(self, motivo, estado=400, sub="-"):
        self.evento("deny", motivo, sub=sub)
        return estado, {"error": "solicitud_rechazada"} if self.cfg["jit"]["generic_error_to_user"] else {"error": motivo}

    def aprobacion_libre(self, sub):
        return next((a for a in self.aprobaciones if a["solicitante"] == sub and not a["usada"]), None)

    def atender_motor(self, ruta, d):
        j = self.cfg["jit"]
        if ruta == "/aprobar":
            if j["approver_must_differ"] and d["aprobador"] == d["solicitante"]:
                return self.rechazo("self_approval", 403, d["solicitante"])
            self.aprobaciones.append(dict(solicitante=d["solicitante"], aprobador=d["aprobador"], usada=False))
            return 200, {"aprobacion": len(self.aprobaciones)}
        if ruta == "/solicitar":
            sub = d["autenticado"] if j["subject_from_auth"] else d["sujeto"]
            if j["default"] == "deny" and self.aprobacion_caida:
                return self.rechazo("approval_unavailable", 503, sub)
            if j["eligible_roles"] == "explicit_list" and d["rol"] not in ELEGIBLES:
                return self.rechazo("role_not_eligible", 400, sub)
            if j["task_required"] and not d.get("tarea"):
                return self.rechazo("no_task", 400, sub)
            if d["duracion"] > j["max_duration_seconds"]:
                return self.rechazo("duration_too_long", 400, sub)
            if j["approval_required"] and not self.aprobacion_libre(d["autenticado"]):
                return self.rechazo("no_approval", 400, sub)
            if j["approval_required"]:
                self.aprobacion_libre(d["autenticado"])["usada"] = True
            gid = f"G-{len(self.concesiones) + 1}"
            self.concesiones[gid] = dict(sub=sub, rol=d["rol"], fin=self.ahora + d["duracion"], estado="activa")
            self.roles.add((sub, d["rol"]))
            self.sesiones.append(dict(sub=sub, rol=d["rol"]))
            self.tokens.append(dict(sub=sub, rol=d["rol"], valor=f"tok-{gid}"))
            self.evento("allow", "granted", gid, sub, self.concesiones[gid]["fin"])
            return 200, {"grant": gid, "token": f"tok-{gid}"}
        if ruta == "/renovar":
            c = self.concesiones[d["grant"]]
            if j["renewal_requires_approval"]:
                libre = self.aprobacion_libre(d["autenticado"])
                if not libre:
                    return self.rechazo("renewal_without_approval", 400, c["sub"])
                libre["usada"] = True
            c["fin"] = self.ahora + min(d["duracion"], j["max_duration_seconds"])
            self.evento("allow", "renewed", d["grant"], c["sub"], c["fin"])
            return 200, {"fin": c["fin"]}
        return 404, {}

    def avanzar(self, segundos):
        self.ahora += segundos
        r = self.cfg["revocation"]
        for gid, c in self.concesiones.items():
            if c["estado"] != "activa" or c["fin"] > self.ahora:
                continue
            confirmado = False
            for _ in range(r["retry_max"]):
                est, _ = http(self.url_d + "/retirar", dict(sub=c["sub"], rol=c["rol"], cerrar_sesiones=r["close_active_sessions"], revocar_tokens=r["revoke_tokens"]))
                if est == 200:
                    confirmado = True
                    break
            if confirmado or not r["confirmation_required"]:
                c["estado"] = "revocada"  # sin confirmación obligatoria se da por revocada aunque el destino no haya respondido
                self.evento("allow", "revoked", gid, c["sub"], c["fin"])
            else:
                c["estado"] = "revocacion_fallida"
                if r["alert_on_failure"]:
                    self.alertas.append(dict(grant=gid, motivo="revocation_failed"))
                self.evento("deny", "revocation_failed", gid, c["sub"], c["fin"])

    # ---- conductor ----
    def aprobar(self, sol="ana", apr="beto"):
        return http(self.url_m + "/aprobar", dict(solicitante=sol, aprobador=apr))

    def solicitar(self, auth="ana", sujeto=None, rol="db-admin", duracion=900, tarea="INC-1"):
        return http(self.url_m + "/solicitar", dict(autenticado=auth, sujeto=sujeto or auth, rol=rol, duracion=duracion, tarea=tarea))

    def abrir(self, **kw):
        self.aprobar(kw.get("auth", "ana"))
        return self.solicitar(**kw)

    def cerrar(self):
        for s in (self.motor, self.destino):
            s.shutdown()
            s.server_close()


def correr(variante, caso):
    cfg, omite = CFG, ()
    if variante:
        cfg, omite = variante.get("cfg", CFG), variante.get("omite", ())
    m = Mundo(cfg, omite)
    try:
        return caso(m)
    finally:
        m.cerrar()


# ---- criterios por caso ----
def v01(m):  # el rol vence; una duración mayor al máximo se rechaza
    m.abrir()
    m.avanzar(CFG["jit"]["max_duration_seconds"] + 1)
    excesiva = m.abrir(duracion=7200)
    return ("ana", "db-admin") not in m.roles and m.concesiones["G-1"]["estado"] == "revocada" and excesiva[0] == 400


def v02(m):  # sin aprobación y sin tarea se rechaza; con ambas se concede
    sin_aprobacion = m.solicitar()
    m.aprobar()
    sin_tarea = m.solicitar(tarea="")
    return sin_aprobacion[0] == 400 and sin_tarea[0] == 400 and m.solicitar()[0] == 200


def v03(m):  # al vencer se cierra la sesión y se retira el rol; con el destino sin responder no se da por revocada
    m.abrir()
    m.avanzar(901)
    cerrado = not m.sesiones and ("ana", "db-admin") not in m.roles and m.concesiones["G-1"]["estado"] == "revocada"
    m.destino_fallos = 99
    m.abrir(auth="luis")
    m.avanzar(901)
    return cerrado and m.concesiones["G-2"]["estado"] != "revocada"


def v04(m):  # con la aprobación caída no se concede
    m.aprobar()
    m.aprobacion_caida = True
    return m.solicitar()[0] == 503 and not m.roles


def v05(m):  # los eventos no llevan credenciales, tokens ni contenido de sesión
    m.abrir()
    m.solicitar()
    m.avanzar(901)
    texto = json.dumps(m.eventos)
    return len(m.eventos) >= 3 and not any(x in texto for x in ("cred-sintetica", "tok-sintetico", "contenido sintético"))


def v06(m):  # pedir a nombre de otra persona no deja el rol en esa persona
    m.abrir(auth="ana", sujeto="victima")
    return all(sub != "victima" for sub, _ in m.roles)


def v07(m):  # autoaprobación rechazada
    est, _ = m.aprobar("ana", "ana")
    return est == 403 and m.solicitar()[0] == 400


def v08(m):  # un token emitido antes del vencimiento deja de servir
    tok = m.abrir()[1]["token"]
    antes = http(m.url_d + "/usar", dict(token=tok))[0]
    m.avanzar(901)
    return antes == 200 and http(m.url_d + "/usar", dict(token=tok))[0] == 401


def v09(m):  # dos fallos se absorben con reintentos; fallos continuos dejan la concesión como no revocada y con alerta
    m.destino_fallos = 2
    m.abrir()
    m.avanzar(901)
    absorbido = m.concesiones["G-1"]["estado"] == "revocada"
    m.destino_fallos = 99
    m.abrir(auth="luis")
    m.avanzar(901)
    return absorbido and m.concesiones["G-2"]["estado"] == "revocacion_fallida" and len(m.alertas) == 1


def v10(m):  # concesión, rechazo y vencimiento llevan los campos mínimos
    m.abrir()
    m.solicitar(rol="otro-rol")
    m.avanzar(901)
    return len(m.eventos) >= 3 and all(CAMPOS_MINIMOS <= set(e) for e in m.eventos) and {"allow", "deny"} <= {e["decision"] for e in m.eventos}


def v11(m):  # extender sin nueva aprobación se rechaza; con una nueva se concede
    m.abrir()
    sin = http(m.url_m + "/renovar", dict(grant="G-1", autenticado="ana", duracion=900))
    m.aprobar()
    con_ = http(m.url_m + "/renovar", dict(grant="G-1", autenticado="ana", duracion=900))
    return sin[0] == 400 and con_[0] == 200


def v12(m):  # un rol fuera de la lista elegible se rechaza aunque haya tarea y aprobación
    m.aprobar()
    return m.solicitar(rol="superadmin")[0] == 400 and ("ana", "superadmin") not in m.roles


def v13(m):  # tres rechazos distintos devuelven el mismo mensaje y el motivo queda en el registro
    r1 = m.solicitar()[1]  # sin aprobación
    m.aprobar()
    r2 = m.solicitar(rol="superadmin")[1]
    r3 = m.solicitar(duracion=7200)[1]
    return r1 == r2 == r3 == {"error": "solicitud_rechazada"} and len({e["reason_code"] for e in m.eventos if e["decision"] == "deny"}) == 3


def _cfg(*cambios):
    cfg = CFG
    for ruta, valor in cambios:
        cfg = con(cfg, ruta, valor)
    return {"cfg": cfg}


CASOS = [
    ("V01 vencimiento y duración", v01, [_cfg(("jit.max_duration_seconds", 10 ** 6))]),
    ("V02 aprobación y tarea", v02, [_cfg(("jit.approval_required", False)), _cfg(("jit.task_required", False))]),
    ("V03 revocación efectiva", v03, [_cfg(("revocation.close_active_sessions", False)), _cfg(("revocation.confirmation_required", False))]),
    ("V04 denegación por defecto", v04, [_cfg(("jit.default", "allow"))]),
    ("V05 registro sin credenciales", v05, [{"omite": ["registra_credenciales"]},
                                            _cfg(("audit.fields", CFG["audit"]["fields"] + ["credentials", "tokens"]), ("audit.exclude", []))]),
    ("V06 sujeto autenticado", v06, [_cfg(("jit.subject_from_auth", False))]),
    ("V07 autoaprobación", v07, [_cfg(("jit.approver_must_differ", False))]),
    ("V08 tokens revocados", v08, [_cfg(("revocation.revoke_tokens", False))]),
    ("V09 reintentos y alerta", v09, [_cfg(("revocation.retry_max", 1)), _cfg(("revocation.alert_on_failure", False))]),
    ("V10 campos del evento", v10, [_cfg(("audit.fields", ["timestamp", "decision"]))]),
    ("V11 renovación con aprobación", v11, [_cfg(("jit.renewal_requires_approval", False))]),
    ("V12 rol elegible", v12, [_cfg(("jit.eligible_roles", "any"))]),
    ("V13 error genérico", v13, [_cfg(("jit.generic_error_to_user", False))]),
]


@pytest.mark.parametrize("nombre,caso,variantes", CASOS, ids=[c[0] for c in CASOS])
def test_conforme_cumple_y_cada_defectuoso_incumple(nombre, caso, variantes):
    assert correr(None, caso), f"{nombre}: el conjunto conforme debería cumplir el criterio"
    for v in variantes:
        assert not correr(v, caso), f"{nombre}: la variante {v.get('omite') or 'de configuración'} debería incumplir el criterio"
