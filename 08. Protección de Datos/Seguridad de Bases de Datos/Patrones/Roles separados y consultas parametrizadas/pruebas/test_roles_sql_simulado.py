"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos, identidades y credenciales sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V11 contra un servicio simulado que escucha en 127.0.0.1, consulta una base SQLite
EN MEMORIA y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay ninguna base de datos
de producción, ningún controlador de otra base ni red reales. Las credenciales son efímeras: se generan con secrets al crear cada simulador,
viven en memoria y no se guardan en ningún archivo. Qué modela el simulador:
  - ejecutar: cada rol (lectura, escritura, administración) tiene su conexión SQLite con un autorizador (sqlite3.set_authorizer) que aplica los
    permisos del rol: la lectura solo lee las tablas necesarias y no escribe, la escritura no hace DDL, la administración sí; la credencial es
    propia de cada servicio y rol;
  - buscar: arma la consulta con un parámetro (sentencia preparada de SQLite) o, en la variante defectuosa, por concatenación;
  - buscar_ordenado: la columna de orden sale de una lista permitida;
  - conectar: la verificación del servidor se modela comparando el nombre pedido con el del certificado (no ejecuta TLS);
  - migrar: el cambio de esquema exige una aprobación de una persona distinta del autor;
  - cada decisión deja un evento con los campos de config.yaml y sin lo que se excluye; el rechazo vuelve al origen según response.detail.
Todo esto es parte del modelo del patrón: se comprueba que config.yaml lo active, no que una base real lo tenga.
Siguen manuales: los permisos reales por columna, fila y vista, y los dueños de los objetos (V01, V05, V06), TLS real (V02), las consultas
reales del código de la aplicación (V03, V09), dónde se guardan las credenciales (V07), el flujo real de aprobación (V08), los mensajes
de error reales de la base (V10) y el registro real, incluido el registro de consultas lentas de la base (V04, V11).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso y cada variante defectuosa lo incumple (si no, la
prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_roles_sql_simulado.py -v
"""
import copy
import hashlib
import itertools
import json
import secrets
import sqlite3
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignora HTTP_PROXY: solo 127.0.0.1
CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
CLIENTE_1 = "cliente-sintetico-77"
CLIENTE_2 = "cliente-sintetico-88"
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-acceso-sintetico-0002"
SESION = "sesion-sintetica-0003"
CAMPOS = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "operation", "db_role", "query_ref"]
TABLAS_LECTURA = {"pedidos"}
COLUMNAS_PERMITIDAS = {"id", "estado", "total"}
PAR = {"svc-lectura": "lectura", "svc-escritura": "escritura", "svc-migrador": "administracion"}
_N = itertools.count()


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def _autorizador(rol, db):
    def f(accion, a1, a2, nombre_db, origen):
        if accion in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION):
            return sqlite3.SQLITE_OK
        if accion == sqlite3.SQLITE_READ:
            if rol == "lectura" and db["reader_scope"] == "needed-tables-only" and a1 not in TABLAS_LECTURA:
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK
        if accion in (sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE):
            if rol == "lectura":
                return sqlite3.SQLITE_DENY if db["reader_write"] == "deny" else sqlite3.SQLITE_OK
            return sqlite3.SQLITE_OK
        if rol == "administracion" or (rol == "escritura" and db["writer_ddl"] != "deny"):
            return sqlite3.SQLITE_OK  # el resto de las acciones es DDL y similares
        return sqlite3.SQLITE_DENY
    return f


class Estado:
    def __init__(self, cfg):
        self.cfg = cfg
        self.db = cfg["database"]
        self.eventos = []
        self.n = 0
        self.lock = threading.Lock()
        uri = f"file:sim{next(_N)}_{secrets.token_hex(4)}?mode=memory&cache=shared"
        self.base = sqlite3.connect(uri, uri=True, check_same_thread=False, isolation_level=None)  # mantiene viva la base en memoria
        self.base.executescript(
            "CREATE TABLE pedidos(id INTEGER PRIMARY KEY, cliente TEXT, estado TEXT, total INTEGER);"
            "CREATE TABLE clientes_privado(id INTEGER PRIMARY KEY, documento TEXT);"
            f"INSERT INTO pedidos VALUES (1,'{CLIENTE_1}','nuevo',10),(2,'{CLIENTE_2}','nuevo',20);"
            "INSERT INTO clientes_privado VALUES (1,'DOC-0000-1111');")
        self.con = {}
        for rol in ("lectura", "escritura", "administracion"):
            c = sqlite3.connect(uri, uri=True, check_same_thread=False, isolation_level=None)
            c.set_authorizer(_autorizador(rol, self.db))
            self.con[rol] = c
        # credenciales efímeras: una por servicio y rol, o una compartida en la variante defectuosa
        self.compartida = secrets.token_hex(16)
        self.creds = {(a, r): (secrets.token_hex(16) if self.db["credentials"] == "per-service-role" else self.compartida) for a, r in PAR.items()}

    # ---- eventos y respuestas ----
    def _evento(self, actor, decision, motivo, operacion, rol, ref, extra=None):
        self.n += 1
        cid = f"cid-{self.n:04d}"
        campos = {"timestamp": self.n, "correlation_id": cid, "subject_ref": actor, "decision": decision, "reason_code": motivo,
                  "policy_version": "p1", "operation": operacion, "db_role": rol, "query_ref": ref}
        ev = {k: x for k, x in campos.items() if k in self.cfg["audit"]["fields"] and x is not None}
        excl = self.cfg["audit"].get("exclude", [])
        extra = extra or {}
        for clave_excl, campo in (("credentials", "contrasena"), ("tokens", "token_acceso"), ("session_contents", "sesion_contenido"), ("sensitive_values", "nombre")):
            if clave_excl not in excl and extra.get(campo):
                ev[campo] = extra[campo]
        self.eventos.append(ev)
        return cid

    @staticmethod
    def _extra(b):
        return {k: b.get(k) for k in ("contrasena", "token_acceso", "sesion_contenido", "nombre")}

    def _rechazo(self, http, b, motivo, detalle, operacion, rol=None, ref=None):
        cid = self._evento(b.get("actor"), "deny", motivo, operacion, rol, ref, self._extra(b))
        r = {"correlation_id": cid, "decision": "deny", "reason_code": motivo}
        if self.cfg["response"]["detail"] != "reason_code_only":
            r["detalle"] = detalle
        return http, r

    def _admitido(self, b, motivo, operacion, rol, ref, resp=None):
        cid = self._evento(b.get("actor"), "allow", motivo, operacion, rol, ref, self._extra(b))
        r = {"correlation_id": cid, "decision": "allow", "reason_code": motivo}
        r.update(resp or {})
        return 200, r

    def _credencial(self, b, rol, op, ref):
        valida = self.creds.get((b.get("actor"), rol)) == b.get("credencial") if self.db["credentials"] == "per-service-role" else b.get("credencial") == self.compartida
        if not valida:
            return self._rechazo(401, b, "credencial_no_valida", "la credencial no es la de este servicio y rol", op, rol, ref)
        return None

    def _sql(self, b, rol, op, ref, sql, params=()):
        try:
            with self.lock:
                cur = self.con[rol].execute(sql, params)
                filas = cur.fetchall()
                rc = cur.rowcount
        except sqlite3.DatabaseError as e:
            if "not authorized" in str(e) or "prohibited" in str(e):
                return None, self._rechazo(403, b, "permiso_denegado", f"la base rechazó la operación: {e}", op, rol, ref)
            return None, self._rechazo(400, b, "consulta_invalida", f"error de la base: {e}", op, rol, ref)
        return (filas, rc), None

    # ---- F01, F07: ejecutar una sentencia con un rol ----
    def op_ejecutar(self, b):
        rol, sql = b["rol"], b["sql"]
        op = sql.split()[0].lower()
        ref = hashlib.sha256(sql.encode()).hexdigest()[:8]
        r = self._credencial(b, rol, op, ref)
        if r:
            return r
        res, err = self._sql(b, rol, op, ref, sql)
        if err:
            return err
        return self._admitido(b, "ejecutado", op, rol, ref, {"filas": len(res[0])})

    # ---- F01: buscar con un valor del usuario ----
    def op_buscar(self, b):
        r = self._credencial(b, "lectura", "select", "buscar-pedidos")
        if r:
            return r
        if self.db["parameterized"]:
            res, err = self._sql(b, "lectura", "select", "buscar-pedidos", "SELECT id, cliente FROM pedidos WHERE cliente = ?", (b["nombre"],))
        else:
            res, err = self._sql(b, "lectura", "select", "buscar-pedidos", f"SELECT id, cliente FROM pedidos WHERE cliente = '{b['nombre']}'")
        if err:
            return err
        return self._admitido(b, "consultado", "select", "lectura", "buscar-pedidos", {"filas": len(res[0])})

    # ---- F01: identificador elegido por el usuario ----
    def op_buscar_ordenado(self, b):
        r = self._credencial(b, "lectura", "select", "listar-pedidos")
        if r:
            return r
        if self.db["dynamic_identifiers"] == "allowlist" and b["columna"] not in COLUMNAS_PERMITIDAS:
            return self._rechazo(400, b, "identificador_no_permitido", "la columna no está en la lista permitida", "select", "lectura", "listar-pedidos")
        res, err = self._sql(b, "lectura", "select", "listar-pedidos", f"SELECT id, estado FROM pedidos ORDER BY {b['columna']}")
        if err:
            return err
        return self._admitido(b, "consultado", "select", "lectura", "listar-pedidos", {"filas": len(res[0])})

    # ---- F02: verificar al servidor ----
    def op_conectar(self, b):
        if self.db["tls_peer_verification"] == "required" and b["certificado_nombre"] != b["host"]:
            return self._rechazo(495, b, "certificado_no_valido", "el nombre del certificado no es el del servidor", "connect")
        return self._admitido(b, "conectado", "connect", None, None)

    # ---- F06: cambio de esquema ----
    def op_migrar(self, b):
        ref = "migracion-" + hashlib.sha256(b["sql"].encode()).hexdigest()[:8]
        r = self._credencial(b, "administracion", "migrate", ref)
        if r:
            return r
        if self.db["schema_change_approval"] == "second-person":
            ap = b.get("aprobador")
            if not ap or ap == b.get("autor"):
                return self._rechazo(403, b, "aprobacion_requerida", "el cambio exige la aprobación de otra persona", "migrate", "administracion", ref)
        res, err = self._sql(b, "administracion", "migrate", ref, b["sql"])
        if err:
            return err
        return self._admitido(b, "migrado", "migrate", "administracion", ref)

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
        for c in list(self.estado.con.values()) + [self.estado.base]:
            c.close()


def ejecutar(s, actor, sql, rol=None, **kw):
    rol = rol or PAR[actor]
    base = {"actor": actor, "rol": rol, "credencial": s.estado.creds.get((actor, rol)), "sql": sql}
    base.update(kw)
    return s.llamar("ejecutar", **base)


def buscar(s, nombre, actor="svc-lectura", **kw):
    base = {"actor": actor, "credencial": s.estado.creds.get((actor, "lectura")), "nombre": nombre}
    base.update(kw)
    return s.llamar("buscar", **base)


def estado_pedido(s, i):
    return s.estado.base.execute("SELECT estado FROM pedidos WHERE id=?", (i,)).fetchone()[0]


# ----- criterio de cada caso: True si se cumple -----
def crit_v01(cfg):
    s = Sim(cfg)
    try:
        upd = ejecutar(s, "svc-lectura", "UPDATE pedidos SET estado='x' WHERE id=1")
        sel = ejecutar(s, "svc-lectura", "SELECT id FROM pedidos")
        return (upd[0], upd[1]["reason_code"], sel[0]) == (403, "permiso_denegado", 200) and estado_pedido(s, 1) == "nuevo"
    finally:
        s.cerrar()


def crit_v02(cfg):
    s = Sim(cfg)
    try:
        otro = s.llamar("conectar", actor="svc-lectura", host="bd.lab", certificado_nombre="otro.lab")
        propio = s.llamar("conectar", actor="svc-lectura", host="bd.lab", certificado_nombre="bd.lab")
        return (otro[0], otro[1]["reason_code"], propio[0]) == (495, "certificado_no_valido", 200)
    finally:
        s.cerrar()


def crit_v03(cfg):
    s = Sim(cfg)
    try:
        inyeccion = buscar(s, "x' OR '1'='1")
        apostrofo = buscar(s, "O'Brien")
        propio = buscar(s, CLIENTE_1)
        return (inyeccion[0], inyeccion[1].get("filas"), apostrofo[0], apostrofo[1].get("filas"), propio[1].get("filas")) == (200, 0, 200, 0, 1)
    finally:
        s.cerrar()


def crit_v04(cfg):
    s = Sim(cfg)
    try:
        extra = {"contrasena": CRED, "token_acceso": TOKEN, "sesion_contenido": SESION}
        buscar(s, CLIENTE_1, credencial="mala", **extra)
        ejecutar(s, "svc-lectura", "UPDATE pedidos SET estado='x' WHERE id=1", nombre=CLIENTE_1, **extra)
        volcado = json.dumps(s.estado.eventos)
        return len(s.estado.eventos) == 2 and all(e["decision"] == "deny" for e in s.estado.eventos) and \
            all(x not in volcado for x in (CRED, TOKEN, SESION, CLIENTE_1, "mala"))
    finally:
        s.cerrar()


def crit_v05(cfg):
    s = Sim(cfg)
    try:
        ddl = ejecutar(s, "svc-escritura", "CREATE TABLE intruso(a)")
        upd = ejecutar(s, "svc-escritura", "UPDATE pedidos SET estado='enviado' WHERE id=2")
        return (ddl[0], ddl[1]["reason_code"], upd[0]) == (403, "permiso_denegado", 200) and estado_pedido(s, 2) == "enviado"
    finally:
        s.cerrar()


def crit_v06(cfg):
    s = Sim(cfg)
    try:
        ajena = ejecutar(s, "svc-lectura", "SELECT * FROM clientes_privado")
        propia = ejecutar(s, "svc-lectura", "SELECT id, estado FROM pedidos")
        return (ajena[0], ajena[1]["reason_code"], propia[0]) == (403, "permiso_denegado", 200)
    finally:
        s.cerrar()


def crit_v07(cfg):
    s = Sim(cfg)
    try:
        propia = ejecutar(s, "svc-lectura", "SELECT id FROM pedidos")
        con_admin = ejecutar(s, "svc-lectura", "CREATE TABLE intruso(a)", rol="administracion",
                             credencial=s.estado.creds[("svc-migrador", "administracion")])
        con_escritura = ejecutar(s, "svc-lectura", "UPDATE pedidos SET estado='x' WHERE id=1", rol="escritura",
                                 credencial=s.estado.creds[("svc-escritura", "escritura")])
        return (propia[0], con_admin[0], con_admin[1].get("reason_code"), con_escritura[0], con_escritura[1].get("reason_code")) == \
            (200, 401, "credencial_no_valida", 401, "credencial_no_valida")
    finally:
        s.cerrar()


def crit_v08(cfg):
    s = Sim(cfg)
    try:
        def migrar(**kw):
            base = {"actor": "svc-migrador", "credencial": s.estado.creds[("svc-migrador", "administracion")], "autor": "adm-1", "sql": "CREATE TABLE nueva(a)"}
            base.update(kw)
            return s.llamar("migrar", **base)
        mismo = migrar(aprobador="adm-1")
        sin = migrar()
        otro = migrar(aprobador="adm-2")
        existe = s.estado.base.execute("SELECT name FROM sqlite_master WHERE name='nueva'").fetchone() is not None
        return (mismo[0], mismo[1]["reason_code"], sin[0], sin[1]["reason_code"], otro[0]) == (403, "aprobacion_requerida", 403, "aprobacion_requerida", 200) and existe
    finally:
        s.cerrar()


def crit_v09(cfg):
    s = Sim(cfg)
    try:
        def ordenar(columna):
            return s.llamar("buscar_ordenado", actor="svc-lectura", credencial=s.estado.creds[("svc-lectura", "lectura")], columna=columna)
        ok = ordenar("estado")
        mala = ordenar("(SELECT 1)")
        return (ok[0], mala[0], mala[1]["reason_code"]) == (200, 400, "identificador_no_permitido")
    finally:
        s.cerrar()


def crit_v10(cfg):
    s = Sim(cfg)
    try:
        r = buscar(s, CLIENTE_1, credencial="mala")
        ev = [e for e in s.estado.eventos if e["correlation_id"] == r[1]["correlation_id"]]
        return set(r[1]) == {"correlation_id", "decision", "reason_code"} and len(ev) == 1 and ev[0]["reason_code"] == "credencial_no_valida"
    finally:
        s.cerrar()


def crit_v11(cfg):
    s = Sim(cfg)
    try:
        buscar(s, CLIENTE_1)
        ejecutar(s, "svc-lectura", "UPDATE pedidos SET estado='x' WHERE id=1")
        s.llamar("migrar", actor="svc-migrador", credencial=s.estado.creds[("svc-migrador", "administracion")], autor="adm-1", aprobador="adm-2",
                 sql="CREATE TABLE nueva(a)")
        ev = s.estado.eventos
        volcado = json.dumps(ev)
        return len(ev) == 3 and all(set(CAMPOS) <= set(e) for e in ev) and [e["db_role"] for e in ev] == ["lectura", "lectura", "administracion"] and \
            [e["decision"] for e in ev] == ["allow", "deny", "allow"] and CLIENTE_1 not in volcado and "estado='x'" not in volcado
    finally:
        s.cerrar()


def sin_campo(campo):
    return con(CFG, "audit.fields", [c for c in CFG["audit"]["fields"] if c != campo])


def sin_exclusion(x):
    return con(CFG, "audit.exclude", [e for e in CFG["audit"]["exclude"] if e != x])


CRITERIOS = {
    "V01": (crit_v01, [con(CFG, "database.reader_write", "allow")]),
    "V02": (crit_v02, [con(CFG, "database.tls_peer_verification", "optional")]),
    "V03": (crit_v03, [con(CFG, "database.parameterized", False)]),
    "V04": (crit_v04, [con(CFG, "audit.exclude", []), sin_exclusion("credentials"), sin_exclusion("tokens"), sin_exclusion("session_contents"),
                       sin_exclusion("sensitive_values")]),
    "V05": (crit_v05, [con(CFG, "database.writer_ddl", "allow")]),
    "V06": (crit_v06, [con(CFG, "database.reader_scope", "all-tables")]),
    "V07": (crit_v07, [con(CFG, "database.credentials", "shared")]),
    "V08": (crit_v08, [con(CFG, "database.schema_change_approval", "none")]),
    "V09": (crit_v09, [con(CFG, "database.dynamic_identifiers", "raw")]),
    "V10": (crit_v10, [con(CFG, "response.detail", "full")]),
    "V11": (crit_v11, [sin_campo("db_role"), sin_campo("operation"), sin_campo("correlation_id"), sin_campo("query_ref")]),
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


def test_la_base_vive_solo_en_memoria_y_las_credenciales_son_efimeras():
    a, b = Sim(CFG), Sim(CFG)
    try:
        assert a.estado.creds != b.estado.creds
        assert a.estado.base.execute("PRAGMA database_list").fetchone()[2] == ""  # sin archivo: base en memoria
    finally:
        a.cerrar()
        b.cerrar()
