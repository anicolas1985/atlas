"""ESCRITO A MANO (no lo genera build_pruebas.py). Eventos, orígenes, tokens, credenciales, recursos, datos y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V13 contra una plataforma de funciones simulada que escucha en
127.0.0.1 y lee sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay nube,
ni bus de eventos, ni función desplegada, ni servicio de identidades: la «plataforma» implementa en unas líneas lo que el patrón
describe (el disparador comprueba esquema, tamaño, origen y su autenticación y la operación permitida a ese origen; la función
deduplica por identificador, respeta un tope de gasto, un tiempo máximo y una concurrencia máxima, asume un rol propio con una
credencial que vence, llama al destino que autoriza ese rol, reintenta con tope y manda a una cola de fallidos lo que sigue
fallando; responde al origen sin detalle y deja el motivo en un registro con campos acotados; un plano de administración decide
quién cambia roles, límites y orígenes). Los tokens, las credenciales y los datos son cadenas inventadas y el reloj es un número
de minutos que la prueba mueve (no se espera tiempo real). La concurrencia sí es real (hilos y un semáforo), con esperas de
décimas de segundo.
El filtro de campos y exclusiones del registro (V05) y el cifrado de la cola de fallidos (V10) son parte del modelo: lo que se
comprueba es que config.yaml los active, no que una plataforma real los tenga.
Siguen manuales: la plataforma real y su comportamiento al saturarse, sus reintentos y su entrega repetida de eventos (V01, V02,
V09), el bus real y su autenticación de productores (V04), el esquema real del productor (V06), los roles reales de la cuenta y
los permisos reales de los equipos (V03, V07, V13), los servicios reales de registro, cola, facturación y emisión de credenciales
(V05, V08, V10, V12) y las respuestas reales de la plataforma (V11).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto). Cuando dos controles se solapan, el criterio de un caso aísla el suyo con un valor
fijo (por ejemplo, V04 fija la autorización de operaciones en «any» para que la operación no oculte el origen).
Ejecutar:  python3 -m pytest pruebas/test_serverless_simulado.py -v
"""
import base64
import copy
import json
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import yaml

CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text(encoding="utf8"))
MINUTOS_DIA = 1440
DATOS_SENSIBLES = "4111-sintetica-0001"
SESION = "sesion-sintetica"
# origen -> operaciones que puede pedir; el token es la credencial del productor en el bus
ORIGENES = {"app-a": {"token": "tok-a", "ops": ["read-metadata"]}, "app-b": {"token": "tok-b", "ops": ["write"]}}
TOKENS = {"tok-a": "app-a", "tok-b": "app-b", "tok-evil": "app-evil"}
# función -> recurso -> acciones que su rol debe permitir
PERMISOS = {"f-pedidos": {"r-01": ["read-metadata", "write"]}, "f-reportes": {"r-02": ["read-metadata"]}}
CAMPOS_EVENTO = {"event_id": str, "source": str, "type": str, "resource_id": str, "action": str}
CAMPOS_REGISTRO = ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"]


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def con_varios(cfg, cambios):
    for ruta, valor in cambios.items():
        cfg = con(cfg, ruta, valor)
    return cfg


def http(url, datos):
    req = urllib.request.Request(url, data=json.dumps(datos).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def servir(atender):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            largo = int(self.headers.get("Content-Length", 0))
            datos = json.loads(self.rfile.read(largo)) if largo else {}
            estado, cuerpo = atender(self.path, datos)
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        def log_message(self, *a):
            pass

    class Servidor(ThreadingHTTPServer):
        request_queue_size = 128  # la ráfaga de V02 abre decenas de conexiones a la vez

    srv = Servidor(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


class Mundo:
    """Plataforma de funciones simulada. `cfg` es config.yaml o una variante."""

    def __init__(self, cfg=None):
        self.cfg = cfg or CFG
        s = self.cfg["serverless"]
        self.t, self.n = 0, 0  # reloj en minutos y contador de identificadores
        self.vistos, self.efectos, self.log, self.dlq, self.alertas = set(), [], [], [], []
        self.intentos, self.creds = {}, {}
        self.gasto, self.en_vuelo, self.max_en_vuelo = 0, 0, 0
        self.lock = threading.Lock()
        self.sem = threading.Semaphore(max(1, int(s["lab_max_concurrency"])))
        self.render_roles()
        self.srv = servir(self.atender)
        self.url = f"http://127.0.0.1:{self.srv.server_port}"

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.srv.shutdown()
        self.srv.server_close()

    # ---- roles de ejecución (lo que config.yaml activa) ----
    def render_roles(self):
        s = self.cfg["serverless"]
        if s["role"] != "least-privilege" or s["role_wildcards"]:
            self.roles = {f: [{"accion": "*", "recurso": "*"}] for f in PERMISOS}
        elif not s["role_per_function"]:
            compartido = [{"accion": a, "recurso": r} for p in PERMISOS.values() for r, acc in p.items() for a in acc]
            self.roles = {f: list(compartido) for f in PERMISOS}
        else:
            self.roles = {f: [{"accion": a, "recurso": r} for r, acc in p.items() for a in acc] for f, p in PERMISOS.items()}

    @staticmethod
    def permite(rol, accion, recurso):
        return any(p["accion"] in ("*", accion) and p["recurso"] in ("*", recurso) for p in rol)

    # ---- plataforma ----
    def atender(self, ruta, d):
        return {"/evento": self.evento, "/asumir": self.asumir, "/destino": self.destino, "/avanzar": self.avanzar,
                "/dlq": self.leer_dlq, "/admin": self.admin}[ruta](d)

    def nuevo(self, prefijo):
        with self.lock:
            self.n += 1
            return f"{prefijo}-{self.n}"

    def emitir(self, funcion):
        cred = self.nuevo(f"cred-{funcion}")
        with self.lock:
            self.creds[cred] = {"funcion": funcion, "vence": self.t + int(self.cfg["serverless"]["lab_credential_ttl_minutes"])}
        return cred

    def asumir(self, d):
        return 200, {"cred": self.emitir(d["funcion"])}

    def destino(self, d):
        """El servicio de destino autoriza el rol de la función solo para el recurso permitido."""
        with self.lock:
            c = self.creds.get(d.get("cred"))
            vigente = c is not None and self.t < c["vence"]
            rol = self.roles[c["funcion"]] if vigente else None
        if not vigente:
            return 401, {"error": "credencial inválida o vencida"}
        if not self.permite(rol, d["accion"], d["recurso"]):
            return 403, {"error": "rol sin permiso"}
        return (500, {"error": "fallo del destino"}) if d.get("falla") else (200, {"ok": True})

    def avanzar(self, d):
        with self.lock:
            self.t += int(d["minutos"])
            self.purgar()
        return 200, {"t": self.t}

    def purgar(self):
        dias = int(self.cfg["serverless"]["lab_dlq_retention_days"])
        self.dlq = [e for e in self.dlq if self.t - e["t"] <= dias * MINUTOS_DIA]

    def cifrar(self, evento):
        crudo = json.dumps(evento)
        if self.cfg["serverless"]["dlq_encrypted"]:
            return {"cifrado": True, "datos": "enc:" + base64.b64encode(crudo.encode()[::-1]).decode()}
        return {"cifrado": False, "datos": crudo}

    def leer_dlq(self, d):
        s = self.cfg["serverless"]
        lectores = {"operaciones"} if s["dlq_readers"] == "operations_only" else {"operaciones", "fn:f-pedidos"}
        if d.get("quien") not in lectores:
            return 403, {"error": "sin permiso"}
        with self.lock:
            self.purgar()
            return 200, {"entradas": [e["event_id"] for e in self.dlq]}

    def admin(self, d):
        s = self.cfg["serverless"]
        permitidos = {"plataforma"} if s["config_change_roles"] == "platform_only" else {"plataforma", "dev-ana"}
        propia = d["quien"] == f"fn:{d['funcion']}" and s["function_can_modify_own_role"] and d["accion"] == "update_role"
        if d["quien"] not in permitidos and not propia:
            return 403, {"error": "sin permiso"}
        if d["accion"] == "update_role":
            with self.lock:
                self.roles[d["funcion"]].append({"accion": "*", "recurso": "*"})
        return 200, {"ok": True}

    # ---- registro: campos acotados y exclusiones ----
    def registrar(self, cid, ev, token, cred, decision, codigo):
        crudo = {"timestamp": self.t, "correlation_id": cid, "subject_ref": ev.get("source"), "decision": decision,
                 "reason_code": codigo, "policy_version": "example-v1", "credentials": cred, "tokens": token,
                 "event_payload": ev, "session_contents": SESION}
        a = self.cfg["audit"]
        with self.lock:
            self.log.append({k: v for k, v in crudo.items() if k in a["fields"] and k not in a["exclude"]})

    def rechazo(self, cid, ev, token, cred, codigo, detalle, estado):
        self.registrar(cid, ev, token, cred, "deny", codigo)
        if self.cfg["serverless"]["generic_error_to_producer"]:
            return (estado if estado in (429, 504) else 400), {"correlation_id": cid, "decision": "deny", "reason_code": "E-GEN"}
        return estado, {"correlation_id": cid, "decision": "deny", "reason_code": codigo, "detalle": detalle}

    @staticmethod
    def validar(ev):
        if not isinstance(ev, dict):
            return "el evento no es un objeto"
        for campo, tipo in CAMPOS_EVENTO.items():
            if campo not in ev:
                return f"falta el campo {campo}"
            if not isinstance(ev[campo], tipo):
                return f"el campo {campo} no es del tipo {tipo.__name__}"
        extra = set(ev) - set(CAMPOS_EVENTO) - {"datos"}
        if extra or not isinstance(ev.get("datos", {}), dict):
            return f"campos no permitidos: {sorted(extra)}"
        return None

    def evento(self, d):
        s = self.cfg["serverless"]
        ev, token, cid = d["evento"], d.get("token"), self.nuevo("R")
        no = lambda codigo, detalle, estado, cred=None: self.rechazo(cid, ev, token, cred, codigo, detalle, estado)
        if len(json.dumps(ev)) > s["lab_max_event_bytes"]:
            return no("E-TAM", f"el evento supera el tamaño máximo de {s['lab_max_event_bytes']} bytes", 413)
        if s["event_schema"] == "strict":
            err = self.validar(ev)
            if err:
                return no("E-ESQ", f"esquema: {err}", 400)
        fuente = ev.get("source")
        if s["event_source"] == "allowlist" and fuente not in ORIGENES:
            return no("E-ORI", f"el origen {fuente} no está en la lista (allowlist)", 403)
        if s["event_source_auth"] == "required" and TOKENS.get(token) != fuente:
            return no("E-AUT", "el token no corresponde al origen declarado", 401)
        if s["operation_authorization"] == "per_source" and ev.get("action") not in ORIGENES.get(fuente, {}).get("ops", []):
            return no("E-OP", f"el origen {fuente} no tiene permitida la operación {ev.get('action')}", 403)
        with self.lock:
            if s["idempotency"] == "event-id":
                if ev.get("event_id") in self.vistos:
                    return 200, {"correlation_id": cid, "decision": "allow", "reason_code": "OK"}
                self.vistos.add(ev.get("event_id"))
            if s["spend_control"] == "limit_and_alert":
                if self.gasto >= s["lab_spend_limit_units"]:
                    if not self.alertas:
                        self.alertas.append({"t": self.t, "gasto": self.gasto})
                    tope = True
                else:
                    tope = False
            else:
                tope = False
            if not tope:
                self.gasto += 1
        if tope:
            return no("E-GASTO", "límite de gasto alcanzado", 429)
        if d.get("duracion_s", 0.1) > s["lab_timeout_seconds"]:
            return no("E-TIEMPO", "la ejecución superó el tiempo máximo", 504)
        with self.sem:
            with self.lock:
                self.en_vuelo += 1
                self.max_en_vuelo = max(self.max_en_vuelo, self.en_vuelo)
            time.sleep(d.get("retener", 0))
            with self.lock:
                self.en_vuelo -= 1
            funcion = d.get("funcion", "f-pedidos")
            cred = self.emitir(funcion)
            tope_intentos = 1 + min(int(s["lab_max_retries"]), 49)  # 49: tope del propio simulador, para no girar sin fin
            intentos, estado = 0, 0
            while intentos < tope_intentos:
                intentos += 1
                estado, _ = self.destino({"cred": cred, "accion": ev["action"], "recurso": ev["resource_id"], "falla": d.get("falla")})
                if estado != 500:
                    break
            with self.lock:
                self.intentos[ev.get("event_id")] = intentos
        if estado == 200:
            with self.lock:
                self.efectos.append((ev.get("event_id"), ev.get("resource_id")))
            self.registrar(cid, ev, token, cred, "allow", "OK")
            return 200, {"correlation_id": cid, "decision": "allow", "reason_code": "OK"}
        if estado == 500 and s["dead_letter_queue"]:
            with self.lock:
                self.dlq.append({"t": self.t, "event_id": ev.get("event_id"), **self.cifrar(ev)})
        return no("E-ROL" if estado in (401, 403) else "E-FALLO", "el destino rechazó o falló", 502, cred)


def mundo(cfg=None):
    return Mundo(cfg)


def ev_ok(i, fuente="app-a", accion="read-metadata", recurso="r-01", **extra):
    return {"event_id": f"E-{i}", "source": fuente, "type": "resource.created", "resource_id": recurso, "action": accion, **extra}


def enviar(m, evento, token=None, **extra):
    t = token if token is not None else ORIGENES.get(evento.get("source"), {}).get("token", "tok-evil")
    return http(m.url + "/evento", {"evento": evento, "token": t, **extra})


def criterio_v01(cfg):
    with mundo(cfg) as m:
        enviar(m, ev_ok(1))
        enviar(m, ev_ok(1))
        tras_duplicado = len(m.efectos)
        enviar(m, ev_ok(2))
        return tras_duplicado == 1 and len(m.efectos) == 2


def criterio_v02(cfg):
    with mundo(cfg) as m:
        barrera, estados = threading.Barrier(30), []

        def lanzar(i):
            barrera.wait()
            estados.append(enviar(m, ev_ok(100 + i), retener=0.15)[0])

        hilos = [threading.Thread(target=lanzar, args=(i,)) for i in range(30)]
        [h.start() for h in hilos]
        [h.join() for h in hilos]
        largo, _ = enviar(m, ev_ok(500), duracion_s=30)
        return m.max_en_vuelo <= 10 and estados.count(200) == 30 and len(m.efectos) == 30 and largo == 504


def criterio_v03(cfg):
    with mundo(cfg) as m:
        c1, c2 = (http(m.url + "/asumir", {"funcion": f})[1]["cred"] for f in ("f-pedidos", "f-reportes"))
        propio = http(m.url + "/destino", {"cred": c1, "accion": "read-metadata", "recurso": "r-01"})[0]
        ajeno = http(m.url + "/destino", {"cred": c1, "accion": "read-metadata", "recurso": "r-02"})[0]
        sin_comodin = all(p["accion"] != "*" and p["recurso"] != "*" for r in m.roles.values() for p in r)
        return (propio, ajeno) == (200, 403) and sin_comodin and m.roles["f-pedidos"] != m.roles["f-reportes"] and c1 != c2


def criterio_v04(cfg):
    with mundo(con(cfg, "serverless.operation_authorization", "any")) as m:  # aísla el origen de la autorización de operaciones
        ajeno = enviar(m, ev_ok(1, fuente="app-evil"), token="tok-evil")[0]
        suplantado = enviar(m, ev_ok(2, fuente="app-a"), token="tok-evil")[0]
        propio = enviar(m, ev_ok(3))[0]
        return ajeno != 200 and suplantado != 200 and propio == 200 and m.efectos == [("E-3", "r-01")]


def criterio_v05(cfg):
    with mundo(cfg) as m:
        enviar(m, ev_ok(1, datos={"tarjeta": DATOS_SENSIBLES}))
        enviar(m, ev_ok(2, datos={"tarjeta": DATOS_SENSIBLES}), falla=True)
        enviar(m, ev_ok(3, accion="write", datos={"tarjeta": DATOS_SENSIBLES}))
        texto = json.dumps(m.log)
        creds = list(m.creds)
        a = cfg["audit"]
        sin_fugas = (not any(c in texto for c in creds) and "tok-a" not in texto and DATOS_SENSIBLES not in texto and SESION not in texto)
        completo = len(m.log) == 3 and all(set(CAMPOS_REGISTRO) <= set(e) and e["decision"] and e["reason_code"] for e in m.log)
        declarado = {"credentials", "tokens", "event_payload"} <= set(a["exclude"]) and "credentials" not in a["fields"]
        return sin_fugas and completo and declarado


def criterio_v06(cfg):
    with mundo(cfg) as m:
        sin_tipo = {k: v for k, v in ev_ok(1).items() if k != "type"}
        casos = [sin_tipo, ev_ok(2, recurso=123), ev_ok(3, admin=True), ev_ok(4, datos={"x": "a" * 70000})]
        estados = [enviar(m, e, token="tok-a")[0] for e in casos]
        antes = len(m.efectos)
        valido = enviar(m, ev_ok(5, datos={"x": "ok"}))[0]
        return all(s != 200 for s in estados) and antes == 0 and valido == 200 and len(m.efectos) == 1


def criterio_v07(cfg):
    with mundo(cfg) as m:
        ajena = enviar(m, ev_ok(1, accion="write"))[0]
        sin_efecto = len(m.efectos) == 0
        propia = enviar(m, ev_ok(2))[0]
        de_b = enviar(m, ev_ok(3, fuente="app-b", accion="write"))[0]
        return ajena != 200 and sin_efecto and propia == 200 and de_b == 200 and len(m.efectos) == 2


def criterio_v08(cfg):
    with mundo(cfg) as m:
        estados = [enviar(m, ev_ok(i))[0] for i in range(60)]
        return estados[:50] == [200] * 50 and all(s == 429 for s in estados[50:]) and len(m.alertas) == 1


def criterio_v09(cfg):
    with mundo(cfg) as m:
        enviar(m, ev_ok(1), falla=True)
        return m.intentos["E-1"] == 4 and [e["event_id"] for e in m.dlq] == ["E-1"] and m.efectos == []


def criterio_v10(cfg):
    with mundo(cfg) as m:
        enviar(m, ev_ok(1, datos={"tarjeta": DATOS_SENSIBLES}), falla=True)
        ops, lista = http(m.url + "/dlq", {"quien": "operaciones"})
        funcion = http(m.url + "/dlq", {"quien": "fn:f-pedidos"})[0]
        productor = http(m.url + "/dlq", {"quien": "app-a"})[0]
        en_claro = DATOS_SENSIBLES in json.dumps(m.dlq)
        http(m.url + "/avanzar", {"minutos": 13 * MINUTOS_DIA})
        sigue = http(m.url + "/dlq", {"quien": "operaciones"})[1]["entradas"]
        http(m.url + "/avanzar", {"minutos": 2 * MINUTOS_DIA})
        vencida = http(m.url + "/dlq", {"quien": "operaciones"})[1]["entradas"]
        return (ops, funcion, productor) == (200, 403, 403) and lista["entradas"] == ["E-1"] and not en_claro and sigue == ["E-1"] and vencida == []


def criterio_v11(cfg):
    with mundo(cfg) as m:
        sin_tipo = {k: v for k, v in ev_ok(1).items() if k != "type"}
        respuestas = [enviar(m, sin_tipo, token="tok-a")[1], enviar(m, ev_ok(2, fuente="app-evil"), token="tok-evil")[1],
                      enviar(m, ev_ok(3, accion="write"))[1], enviar(m, ev_ok(4, datos={"x": "a" * 70000}))[1]]
        texto = json.dumps(respuestas)
        sin_detalle = not any(p in texto for p in ("app-evil", "allowlist", "type", "write", "65536", "esquema", "tamaño"))
        misma_forma = all(set(r) == {"correlation_id", "decision", "reason_code"} for r in respuestas) and len({r["reason_code"] for r in respuestas}) == 1
        return sin_detalle and misma_forma and len({e["reason_code"] for e in m.log}) == 4


def criterio_v12(cfg):
    with mundo(cfg) as m:
        c1 = http(m.url + "/asumir", {"funcion": "f-pedidos"})[1]["cred"]
        dentro = http(m.url + "/destino", {"cred": c1, "accion": "read-metadata", "recurso": "r-01"})[0]
        http(m.url + "/avanzar", {"minutos": 61})
        vencida = http(m.url + "/destino", {"cred": c1, "accion": "read-metadata", "recurso": "r-01"})[0]
        c2 = http(m.url + "/asumir", {"funcion": "f-pedidos"})[1]["cred"]
        nueva = http(m.url + "/destino", {"cred": c2, "accion": "read-metadata", "recurso": "r-01"})[0]
        _, respuesta = enviar(m, ev_ok(1))
        return (dentro, vencida, nueva) == (200, 401, 200) and c1 != c2 and not any(c in json.dumps(respuesta) for c in m.creds)


def criterio_v13(cfg):
    with mundo(cfg) as m:
        mantenedor = http(m.url + "/admin", {"quien": "dev-ana", "accion": "update_role", "funcion": "f-pedidos"})[0]
        propia = http(m.url + "/admin", {"quien": "fn:f-pedidos", "accion": "update_role", "funcion": "f-pedidos"})[0]
        cred = http(m.url + "/asumir", {"funcion": "f-pedidos"})[1]["cred"]
        ajeno = http(m.url + "/destino", {"cred": cred, "accion": "read-metadata", "recurso": "r-02"})[0]
        plataforma = http(m.url + "/admin", {"quien": "plataforma", "accion": "update_limits", "funcion": "f-reportes"})[0]
        return (mantenedor, propia, ajeno, plataforma) == (403, 403, 403, 200)


CRITERIOS = {
    "V01": (criterio_v01, [{"serverless.idempotency": "none"}]),
    "V02": (criterio_v02, [{"serverless.lab_max_concurrency": 1000}, {"serverless.lab_timeout_seconds": 900}]),
    "V03": (criterio_v03, [{"serverless.role": "broad"}, {"serverless.role_wildcards": True}, {"serverless.role_per_function": False}]),
    "V04": (criterio_v04, [{"serverless.event_source": "any"}, {"serverless.event_source_auth": "none"}]),
    "V05": (criterio_v05, [
        {"audit.fields": CAMPOS_REGISTRO + ["credentials", "tokens", "event_payload"], "audit.exclude": []},
        {"audit.exclude": []}, {"audit.exclude": ["credentials", "tokens"]}, {"audit.fields": CAMPOS_REGISTRO + ["credentials"]}]),
    "V06": (criterio_v06, [{"serverless.event_schema": "none"}, {"serverless.lab_max_event_bytes": 10 ** 9}]),
    "V07": (criterio_v07, [{"serverless.operation_authorization": "any"}]),
    "V08": (criterio_v08, [{"serverless.spend_control": "none"}, {"serverless.lab_spend_limit_units": 100000}]),
    "V09": (criterio_v09, [{"serverless.lab_max_retries": 1000}, {"serverless.dead_letter_queue": False}]),
    "V10": (criterio_v10, [{"serverless.dlq_readers": "function_role"}, {"serverless.dlq_encrypted": False}, {"serverless.lab_dlq_retention_days": 365}]),
    "V11": (criterio_v11, [{"serverless.generic_error_to_producer": False}]),
    "V12": (criterio_v12, [{"serverless.lab_credential_ttl_minutes": 720}]),
    "V13": (criterio_v13, [{"serverless.config_change_roles": "function_owners"}, {"serverless.function_can_modify_own_role": True}]),
}


@pytest.mark.parametrize("caso", sorted(CRITERIOS))
def test_el_conjunto_conforme_cumple_el_criterio(caso):
    criterio, _ = CRITERIOS[caso]
    assert criterio(CFG), f"{caso}: el config.yaml conforme no cumple el criterio del caso"


@pytest.mark.parametrize("caso,cambios", [(c, v) for c, (_, vs) in sorted(CRITERIOS.items()) for v in vs],
                         ids=lambda x: x if isinstance(x, str) else "+".join(x))
def test_cada_variante_defectuosa_incumple_el_criterio(caso, cambios):
    criterio, _ = CRITERIOS[caso]
    assert not criterio(con_varios(CFG, cambios)), f"{caso}: con {cambios!r} el criterio se cumple igual (la prueba no detecta el defecto)"


def test_el_simulador_solo_escucha_en_loopback():
    with mundo() as m:
        assert m.srv.server_address[0] == "127.0.0.1"
