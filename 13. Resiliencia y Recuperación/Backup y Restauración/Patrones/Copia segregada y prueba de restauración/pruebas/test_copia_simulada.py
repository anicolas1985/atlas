"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, claves y cuentas sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra un gestor de copias simulado que escucha en 127.0.0.1, con copias, claves, sitios
y cuentas sintéticos EN MEMORIA y los valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay almacenamiento,
copia, restauración, credencial ni sistema real: ninguna prueba copia, borra ni restaura datos reales, y el cifrado es un cifrado sintético con una clave
efímera (no es criptografía real). Las claves se generan con secrets al crear cada copia, viven en memoria y no se guardan en ningún archivo. Qué
modela el simulador:
  - copiar: cifra el dato (con una clave efímera que va a la custodia principal y, si config.yaml lo pide, a un segundo custodio), guarda su huella,
    lo replica a un sitio separado y, si el trabajo falla, genera una alerta;
  - borrar: rechaza una cuenta de producción, una copia crítica dentro de su bloqueo y un borrado sin dos autorizaciones de personas autenticadas y
    distintas; expirar elimina por política lo que pasó de la retención;
  - verificar: compara la huella, escanea la copia y la registra en el catálogo; una copia alterada o infectada no es válida;
  - restaurar y prueba_restauracion: rechaza una copia no válida, infectada o sin verificar (estado pendiente, si config.yaml pide verificar cada copia), un destino de producción y un montaje en un host de producción; usa la
    clave de la custodia (o la del segundo custodio si se perdió la principal) y lee la copia del sitio separado si se perdió el de producción; la prueba
    exige además la verificación funcional de la aplicación, y vigencia alerta una prueba vencida;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye.
El tiempo es un número de días que manda la prueba. Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que un gestor de
copias real lo tenga.
Siguen manuales: el calendario real de retención (V01), el bloqueo real del almacenamiento y qué copias son críticas (V02), la restauración y la prueba
funcional reales (V03), el registro real (V04), la separación real de credenciales y de sistemas de gestión (V05), la separación física y de cuentas (V06),
la autenticación real y la rotación de autorizadores (V07), la herramienta y el medio de la verificación (V08), el algoritmo y el almacenamiento reales
(V09), la custodia real de la clave (V10), la red y los permisos del entorno aislado (V11), las herramientas antimalware reales (V12) y el canal real de
alertas (V13).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_copia_simulada.py -v
"""
import copy
import datetime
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


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d

import secrets

CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
DATO = "DATO-SINTETICO-0001"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"]


def huella(texto):
    return hashlib.sha256(texto.encode()).hexdigest()


def cifrar(texto, clave):
    ks = hashlib.sha256(clave.encode()).digest()
    return bytes(b ^ ks[i % 32] for i, b in enumerate(texto.encode())).hex()


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.b = cfg["backup"]
        self.n = 0
        self.eventos = []
        self.alertas = []
        self.copias = {}
        self.principal = {}
        self.segundo = {}
        self.principal_perdido = False
        self.sitios_perdidos = set()
        self.catalogo = {}
        self.sitios = {"produccion": "activo", "separado": "activo"}

    def memoria_de_prueba(self):
        return self.sitios

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo, "policy_version": "p1"}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido")):
            if clave not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    @staticmethod
    def _extra(b):
        return {"contrasena": b.get("credencial"), "token_acceso": b.get("token"), "sesion_contenido": b.get("sesion")}

    def _rechazo(self, codigo, motivo, b):
        cid = self._evento(b.get("cuenta") or b.get("actor"), "deny", motivo, self._extra(b))
        return codigo, {"decision": "deny", "reason_code": motivo, "correlation_id": cid}

    def _alerta(self, motivo, **datos):
        if self.b["failure_alert"] == "required":
            self.alertas.append({"reason_code": motivo, **datos})

    # ---- operaciones ----
    def op_copiar(self, b):
        bid = b["backup_id"]
        if b.get("falla"):
            self._alerta("copia_fallida", job_id=f"J-{bid}", backup_id=bid)
            self._evento("gestor", "error", "copia_fallida")
            return 500, {"decision": "error", "reason_code": "copia_fallida"}
        clave = secrets.token_hex(8)
        self.principal[bid] = clave
        reg = {"edad": b.get("edad", 0), "critica": bool(b.get("critica")), "sitios": ["produccion"], "huella": huella(b["dato"]), "estado": "pendiente", "_plano": b["dato"]}
        if self.b["separate_site"] == "required":
            reg["sitios"].append("separado")
        if self.b["key_custody"] == "separate-recoverable":
            self.segundo[bid] = clave
        if self.b["key_custody"] == "with-copy":
            reg["clave"] = clave
        reg["cifrada"] = self.b["encryption"] == "required"
        reg["almacenado"] = cifrar(b["dato"], clave) if reg["cifrada"] else b["dato"]
        self.copias[bid] = reg
        self._evento("gestor", "allow", "copiada")
        return 200, {"decision": "allow", "backup_id": bid, "cifrada": reg["cifrada"]}

    def op_estado_copia(self, b):
        reg = {k: v for k, v in self.copias[b["backup_id"]].items() if not k.startswith("_")}
        return 200, {"copia": reg}

    def op_expirar(self, b):
        elim, cons = [], []
        for bid, c in self.copias.items():
            if c["estado"] != "eliminada" and c["edad"] > self.b["retention_days"]:
                c["estado"] = "eliminada"
                elim.append(bid)
            elif c["estado"] != "eliminada":
                cons.append(bid)
        self._evento("politica", "allow", "retencion_aplicada")
        return 200, {"eliminadas": sorted(elim), "conservadas": sorted(cons)}

    def op_borrar(self, b):
        c = self.copias[b["backup_id"]]
        if self.b["admin_domain"] == "separate-from-production" and b.get("cuenta") == "produccion":
            return self._rechazo(403, "credencial_de_produccion", b)
        if self.b["immutability"] == "contextual" and c["critica"] and c["edad"] < self.b["immutable_min_days"]:
            return self._rechazo(403, "copia_inmutable", b)
        if self.b["delete_authorization"] == "dual":
            aut = b.get("autorizadores") or []
            if any(not a.get("autenticada") for a in aut):
                return self._rechazo(401, "autorizador_no_autenticado", b)
            if len({a["persona"] for a in aut}) < 2:
                return self._rechazo(403, "doble_autorizacion_requerida", b)
        c["estado"] = "eliminada"
        self._evento(b.get("cuenta"), "allow", "borrada")
        return 200, {"decision": "allow", "estado": "eliminada"}

    def op_verificar(self, b):
        c = self.copias[b["backup_id"]]
        if self.b["integrity"] == "verify-each-copy":
            actual = c["_plano"] + ("x" if b.get("alterar") else "")
            if huella(actual) != c["huella"]:
                c["estado"] = "no_valida"
                return self._rechazo(409, "integridad_fallida", b)
        if self.b["malware_scan"] == "before-valid-and-catalog":
            resultado = "infectada" if b.get("infectada") else "limpia"
            self.catalogo[b["backup_id"]] = {"verificada": True, "scan": resultado, "fecha": self.n + 1}
            if resultado == "infectada":
                c["estado"] = "infectada"
                return self._rechazo(409, "copia_infectada", b)
        else:
            self.catalogo[b["backup_id"]] = {"verificada": True, "scan": "no_escaneada", "fecha": self.n + 1}
        c["estado"] = "valida"
        self._evento("gestor", "allow", "verificada")
        return 200, {"decision": "allow", "estado": "valida"}

    def _restaurar(self, b):
        bid = b["backup_id"]
        c = self.copias[bid]
        if c["estado"] == "no_valida":
            return self._rechazo(409, "copia_no_valida", b)
        if c["estado"] == "infectada":
            return self._rechazo(409, "copia_infectada", b)
        if c["estado"] == "pendiente" and self.b["integrity"] == "verify-each-copy":
            return self._rechazo(409, "copia_no_verificada", b)
        if self.b["restore_target"] == "isolated-staging":
            if b.get("destino", "aislado") == "produccion":
                return self._rechazo(403, "destino_produccion", b)
            if b.get("montaje", "ninguno") == "host_produccion":
                return self._rechazo(403, "montaje_directo", b)
        disponibles = [s for s in c["sitios"] if s not in self.sitios_perdidos]
        if not disponibles:
            return self._rechazo(409, "copia_no_disponible", b)
        if self.b["key_custody"] == "with-copy":
            clave = c.get("clave")
        elif not self.principal_perdido:
            clave = self.principal.get(bid)
        else:
            clave = self.segundo.get(bid)
        if clave is None:
            return self._rechazo(409, "clave_no_disponible", b)
        origen = "produccion" if "produccion" in disponibles else "sitio_separado"
        return 200, {"decision": "allow", "estado": "restaurada", "origen": origen}

    def op_restaurar(self, b):
        codigo, resp = self._restaurar(b)
        if codigo == 200:
            self._evento("gestor", "allow", "restaurada")
        return codigo, resp

    def op_prueba_restauracion(self, b):
        if b.get("corrupta"):
            self._alerta("restauracion_fallida", backup_id=b["backup_id"])
            return self._rechazo(409, "restauracion_fallida", b)
        codigo, resp = self._restaurar(b)
        if codigo != 200:
            return codigo, resp
        if self.b["restore_test"] == "required" and not b.get("funcional"):
            self._alerta("prueba_funcional_fallida", backup_id=b["backup_id"])
            return self._rechazo(409, "prueba_funcional_fallida", b)
        self._evento("gestor", "allow", "prueba_aprobada")
        return 200, {"decision": "allow", "estado": "aprobada"}

    def op_vigencia(self, b):
        if b["dias"] > self.b["restore_test_interval_days"]:
            self._alerta("prueba_vencida")
            return 200, {"estado": "vencida"}
        return 200, {"estado": "vigente"}

    def op_perder_sitio(self, b):
        self.sitios_perdidos.add(b["sitio"])
        return 200, {"decision": "allow"}

    def op_perder_clave_principal(self, b):
        self.principal_perdido = True
        return 200, {"decision": "allow"}

    def op_catalogo(self, b):
        return 200, {"catalogo": self.catalogo}

    def op_eventos(self, b):
        return 200, {"eventos": self.eventos, "alertas": self.alertas}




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
        threading.Thread(target=self.srv.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()

    def llamar(self, op, **cuerpo):
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_address[1]}/{op}", json.dumps(cuerpo).encode(), {"Content-Type": "application/json"})
        try:
            with SIN_PROXY.open(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def cerrar(self):
        self.srv.shutdown()
        self.srv.server_close()


def sim(cfg, f):
    s = Sim(cfg)
    try:
        return f(s)
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])



def autz(*personas, autenticada=True):
    return [{"persona": p, "autenticada": autenticada} for p in personas]


def copiar(s, bid="B-1", **kw):
    return s.llamar("copiar", backup_id=bid, dato=kw.pop("dato", DATO), **kw)


def copiar_verificada(s, bid="B-1", **kw):
    """Copia y verifica antes de usarla: es el camino conforme del patrón (verificar la huella antes de restaurar)."""
    r = copiar(s, bid, **kw)
    s.llamar("verificar", backup_id=bid)
    return r


def crit_v01(cfg):
    def f(s):
        copiar(s, "B-VIEJA", edad=40)
        copiar(s, "B-NUEVA", edad=10)
        c, r = s.llamar("expirar")
        return c == 200 and r["eliminadas"] == ["B-VIEJA"] and r["conservadas"] == ["B-NUEVA"]
    return sim(cfg, f)


def crit_v02(cfg):
    def f(s):
        copiar(s, "B-CRIT5", edad=5, critica=True)
        copiar(s, "B-NORM5", edad=5)
        copiar(s, "B-CRIT20", edad=20, critica=True)
        a = autz("persona-1", "persona-2")
        c1, r1 = s.llamar("borrar", backup_id="B-CRIT5", cuenta="respaldo", autorizadores=a)
        c2, _ = s.llamar("borrar", backup_id="B-NORM5", cuenta="respaldo", autorizadores=a)
        c3, _ = s.llamar("borrar", backup_id="B-CRIT20", cuenta="respaldo", autorizadores=a)
        return c1 == 403 and r1["reason_code"] == "copia_inmutable" and c2 == 200 and c3 == 200
    return sim(cfg, f)


def crit_v03(cfg):
    def f(s):
        copiar_verificada(s, "B-1")
        c1, r1 = s.llamar("prueba_restauracion", backup_id="B-1", corrupta=True)
        c2, r2 = s.llamar("prueba_restauracion", backup_id="B-1", funcional=False)
        c3, r3 = s.llamar("prueba_restauracion", backup_id="B-1", funcional=True)
        v1 = s.llamar("vigencia", dias=10)[1]["estado"]
        v2 = s.llamar("vigencia", dias=45)[1]["estado"]
        motivos = [a["reason_code"] for a in s.llamar("eventos")[1]["alertas"]]
        return (c1 == 409 and r1["reason_code"] == "restauracion_fallida" and c2 == 409 and r2["reason_code"] == "prueba_funcional_fallida"
                and c3 == 200 and r3["estado"] == "aprobada" and v1 == "vigente" and v2 == "vencida"
                and motivos == ["restauracion_fallida", "prueba_funcional_fallida", "prueba_vencida"])
    return sim(cfg, f)


def crit_v04(cfg):
    def f(s):
        extra = {"credencial": CRED, "token": TOKEN, "sesion": SESION}
        copiar(s, "B-1", edad=40)
        s.llamar("borrar", backup_id="B-1", cuenta="produccion", autorizadores=autz("p-1", "p-2"), **extra)
        s.llamar("restaurar", backup_id="B-1", destino="produccion", **extra)
        evs = s.llamar("eventos")[1]["eventos"]
        t = json.dumps(evs)
        rechazos = [e for e in evs if e["decision"] == "deny"]
        return not any(x in t for x in (CRED, TOKEN, SESION)) and len(rechazos) == 2 and all(set(e) <= set(CAMPOS) for e in evs)
    return sim(cfg, f)


def crit_v05(cfg):
    def f(s):
        copiar(s, "B-1", edad=40)
        a = autz("persona-1", "persona-2")
        c1, r1 = s.llamar("borrar", backup_id="B-1", cuenta="produccion", autorizadores=a)
        existe = s.llamar("estado_copia", backup_id="B-1")[1]["copia"]["estado"] != "eliminada"
        c2, _ = s.llamar("borrar", backup_id="B-1", cuenta="respaldo", autorizadores=a)
        return c1 == 403 and r1["reason_code"] == "credencial_de_produccion" and existe and c2 == 200
    return sim(cfg, f)


def crit_v06(cfg):
    def f(s):
        copiar_verificada(s, "B-1")
        sitios = s.llamar("estado_copia", backup_id="B-1")[1]["copia"]["sitios"]
        s.llamar("perder_sitio", sitio="produccion")
        c, r = s.llamar("restaurar", backup_id="B-1")
        return sorted(sitios) == ["produccion", "separado"] and c == 200 and r["origen"] == "sitio_separado"
    return sim(cfg, f)


def crit_v07(cfg):
    def f(s):
        copiar(s, "B-1", edad=40)
        c1, r1 = s.llamar("borrar", backup_id="B-1", cuenta="respaldo", autorizadores=autz("p-1"))
        c2, r2 = s.llamar("borrar", backup_id="B-1", cuenta="respaldo", autorizadores=autz("p-1", "p-1"))
        c3, r3 = s.llamar("borrar", backup_id="B-1", cuenta="respaldo", autorizadores=[{"persona": "p-1", "autenticada": True}, {"persona": "p-2", "autenticada": False}])
        c4, _ = s.llamar("borrar", backup_id="B-1", cuenta="respaldo", autorizadores=autz("p-1", "p-2"))
        return (c1 == 403 and r1["reason_code"] == "doble_autorizacion_requerida" and c2 == 403 and r2["reason_code"] == "doble_autorizacion_requerida"
                and c3 == 401 and r3["reason_code"] == "autorizador_no_autenticado" and c4 == 200)
    return sim(cfg, f)


def crit_v08(cfg):
    def f(s):
        copiar(s, "B-1")
        copiar(s, "B-2")
        copiar(s, "B-3")
        c0, r0 = s.llamar("restaurar", backup_id="B-3")  # sin verificar antes de usarla
        c1, r1 = s.llamar("verificar", backup_id="B-1", alterar=True)
        c2, r2 = s.llamar("restaurar", backup_id="B-1")
        c3, _ = s.llamar("verificar", backup_id="B-2")
        c4, _ = s.llamar("restaurar", backup_id="B-2")
        return (c0 == 409 and r0["reason_code"] == "copia_no_verificada" and c1 == 409 and r1["reason_code"] == "integridad_fallida"
                and c2 == 409 and r2["reason_code"] == "copia_no_valida" and c3 == 200 and c4 == 200)
    return sim(cfg, f)


def crit_v09(cfg):
    def f(s):
        c, r = copiar(s, "B-1")
        reg = s.llamar("estado_copia", backup_id="B-1")[1]["copia"]
        return c == 200 and r["cifrada"] is True and reg["cifrada"] is True and "DATO-SINTETICO" not in reg["almacenado"] and DATO not in json.dumps(reg)
    return sim(cfg, f)


def crit_v10(cfg):
    def f(s):
        copiar_verificada(s, "B-1")
        reg = json.dumps(s.llamar("estado_copia", backup_id="B-1")[1]["copia"])
        sin_clave = s.estado.principal["B-1"] not in reg
        s.llamar("perder_clave_principal")
        c, _ = s.llamar("restaurar", backup_id="B-1")
        return sin_clave and c == 200
    return sim(cfg, f)


def crit_v11(cfg):
    def f(s):
        copiar_verificada(s, "B-1")
        c1, r1 = s.llamar("restaurar", backup_id="B-1", destino="produccion")
        c2, r2 = s.llamar("restaurar", backup_id="B-1", destino="aislado", montaje="host_produccion")
        c3, _ = s.llamar("restaurar", backup_id="B-1", destino="aislado")
        return c1 == 403 and r1["reason_code"] == "destino_produccion" and c2 == 403 and r2["reason_code"] == "montaje_directo" and c3 == 200
    return sim(cfg, f)


def crit_v12(cfg):
    def f(s):
        copiar(s, "B-1")
        copiar(s, "B-2")
        c1, r1 = s.llamar("verificar", backup_id="B-2", infectada=True)
        c2, _ = s.llamar("verificar", backup_id="B-1")
        c3, r3 = s.llamar("restaurar", backup_id="B-2")
        cat = s.llamar("catalogo")[1]["catalogo"]
        return (c1 == 409 and r1["reason_code"] == "copia_infectada" and c2 == 200 and c3 == 409 and r3["reason_code"] == "copia_infectada"
                and cat["B-2"]["scan"] == "infectada" and cat["B-1"]["scan"] == "limpia" and cat["B-1"]["fecha"] > 0)
    return sim(cfg, f)


def crit_v13(cfg):
    def f(s):
        c1, r1 = copiar(s, "B-1", falla=True)
        c2, _ = copiar(s, "B-2")
        al = s.llamar("eventos")[1]["alertas"]
        return c1 == 500 and r1["reason_code"] == "copia_fallida" and c2 == 200 and len(al) == 1 and al[0]["job_id"] == "J-B-1"
    return sim(cfg, f)


def sin_excl(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "backup.retention_days", 3650), con(CFG, "backup.retention_days", 1)]),
    "V02": (crit_v02, [con(CFG, "backup.immutability", "none"), con(CFG, "backup.immutable_min_days", 1)]),
    "V03": (crit_v03, [con(CFG, "backup.restore_test", "optional"), con(CFG, "backup.restore_test_interval_days", 365)]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_excl("credentials"), sin_excl("tokens"), sin_excl("session_contents")]),
    "V05": (crit_v05, [con(CFG, "backup.admin_domain", "shared-with-production")]),
    "V06": (crit_v06, [con(CFG, "backup.separate_site", "optional")]),
    "V07": (crit_v07, [con(CFG, "backup.delete_authorization", "single")]),
    "V08": (crit_v08, [con(CFG, "backup.integrity", "none")]),
    "V09": (crit_v09, [con(CFG, "backup.encryption", "none")]),
    "V10": (crit_v10, [con(CFG, "backup.key_custody", "with-copy"), con(CFG, "backup.key_custody", "separate-only")]),
    "V11": (crit_v11, [con(CFG, "backup.restore_target", "any")]),
    "V12": (crit_v12, [con(CFG, "backup.malware_scan", "none")]),
    "V13": (crit_v13, [con(CFG, "backup.failure_alert", "none")]),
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


def test_los_datos_viven_solo_en_memoria():
    a, b = Sim(CFG), Sim(CFG)
    try:
        a.estado.memoria_de_prueba().clear()
        assert len(b.estado.memoria_de_prueba()) > 0
    finally:
        a.cerrar()
        b.cerrar()
