"""ESCRITO A MANO (no lo genera build_pruebas.py). Namespaces, pods, usuarios, tokens, secretos y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V17 contra un CNI simulado y un API del clúster simulado que escuchan
en 127.0.0.1 y leen sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay
Kubernetes, ni CNI, ni kube-apiserver, ni kubelet: el «CNI» implementa en unas líneas la semántica que describe la página de
NetworkPolicy de kubernetes.io (un pod queda aislado si alguna política lo selecciona para ese sentido; las políticas se suman;
la conexión exige permiso de salida en el origen y de entrada en el destino; un namespaceSelector solo o un elemento from con
namespaceSelector y podSelector juntos se leen distinto); el «API» implementa RBAC aditivo (Role, ClusterRole, RoleBinding,
ClusterRoleBinding, resourceNames, comodines), la regla de escalada de roles, la etiqueta inmutable kubernetes.io/metadata.name,
la auditoría con niveles y un token por cuenta de servicio. Los tokens y el secreto son cadenas inventadas, el «cluster» no
tiene red y el reloj es un número de días que la prueba mueve (no se espera tiempo real).
La plantilla que crea la política de cada namespace nuevo (V16) y el filtro de exclusión de la auditoría (V15) son parte del
modelo: lo que se comprueba es que config.yaml los active, no que un clúster real los tenga.
Siguen manuales: el CNI real y su registro de flujos (V01, V02, V07, V16, V17), el kube-apiserver real, su política de auditoría
y su backend (V08, V15), el kubelet que monta o no el token (V06), los enlaces reales del clúster y su revisión (V04, V05, V09,
V13, V14) y los permisos reales de los equipos (V10, V11, V12).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto). Cuando dos controles se solapan, el criterio de un caso aísla el suyo con un valor
fijo (por ejemplo, V01 y V16 fijan la denegación de salida en falso para que la salida del origen no oculte la entrada del destino).
Ejecutar:  python3 -m pytest pruebas/test_k8s_simulado.py -v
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
CAMPOS = ["timestamp", "request_id", "user", "namespace", "verb", "resource", "decision", "reason_code"]
SECRETO = "s3cr3t-sintetico-0001"
ETIQ_NOMBRE = "kubernetes.io/metadata.name"
TOKENS = {"ana": "tok-ana", "carla": "tok-carla", "plataforma": "tok-plat", "mallory-0": "tok-mal",
          "sa:pagos:api": "tok-sa-api", "sa:pagos:default": "tok-sa-def"}
ROLES_DE_EQUIPO_Y_CARGA = ("dev", "api-lector")


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def con_varios(cfg, **cambios):
    for ruta, valor in cambios.items():
        cfg = con(cfg, ruta.replace("__", "."), valor)
    return cfg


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
            estado, cuerpo = atender(self.path, datos)
            salida = json.dumps(cuerpo).encode()
            self.send_response(estado)
            self.send_header("Content-Length", str(len(salida)))
            self.end_headers()
            self.wfile.write(salida)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.02), daemon=True).start()
    return srv


def coincide(selector, etiquetas):
    """Un selector de etiquetas vacío selecciona todo; si no, todas las etiquetas deben coincidir."""
    return all(etiquetas.get(k) == v for k, v in selector.items())


class Mundo:
    """CNI y API del clúster simulados. `cfg` es config.yaml o una variante."""

    def __init__(self, cfg=None):
        self.cfg = cfg or CFG
        self.dia, self.n = 0, 0
        self.namespaces = {ns: {ETIQ_NOMBRE: ns, "team": ns} for ns in ("pagos", "marketing", "kube-system", "lab")}
        self.pods = {
            ("pagos", "api"): {"labels": {"role": "api"}, "sa": "api", "automount": True},
            ("pagos", "db"): {"labels": {"role": "db"}, "sa": "default", "automount": None},
            ("pagos", "batch"): {"labels": {"role": "batch"}, "sa": "default", "automount": None},
            ("marketing", "web"): {"labels": {"role": "web"}, "sa": "default", "automount": None},
            ("marketing", "impostor"): {"labels": {"role": "api"}, "sa": "default", "automount": None},
            ("kube-system", "coredns"): {"labels": {"k8s-app": "kube-dns"}, "sa": "coredns", "automount": None},
            ("lab", "a"): {"labels": {"role": "a"}, "sa": "default", "automount": None},
            ("lab", "b"): {"labels": {"role": "b"}, "sa": "default", "automount": None},
        }
        self.secretos = {"pagos": {"db-cred"}, "marketing": {"db-cred"}}
        self.politicas, self.roles, self.enlaces = [], {}, []
        self.eventos, self.flujos_log, self.revisiones, self.masters = [], [], [], []
        self.usuarios_vivos = {"ana", "carla", "plataforma"}
        self.render_red()
        self.render_rbac()
        self.cni, self.api = servir(self.atender_cni), servir(self.atender_api)
        self.url_cni, self.url_api = (f"http://127.0.0.1:{s.server_port}" for s in (self.cni, self.api))

    def __enter__(self):
        return self

    def __exit__(self, *a):
        for s in (self.cni, self.api):
            s.shutdown()
            s.server_close()

    # ---- plantillas de política de red (lo que config.yaml activa) ----
    def etiqueta(self):
        return self.cfg["network"]["namespace_selector_label"]

    def politicas_por_defecto(self, ns):
        red = self.cfg["network"]
        tipos = [t for t, activa in (("Ingress", red["default_deny_ingress"]), ("Egress", red["default_deny_egress"])) if activa]
        if tipos:
            self.politicas.append({"nombre": "default-deny", "ns": ns, "podSelector": {}, "tipos": tipos, "ingress": [], "egress": []})
        if red["default_deny_egress"] and red["allow_dns_egress"]:
            self.politicas.append({"nombre": "allow-dns", "ns": ns, "podSelector": {}, "tipos": ["Egress"], "ingress": [], "egress": [
                {"peers": [{"ns": {ETIQ_NOMBRE: "kube-system"}, "pod": {"k8s-app": "kube-dns"}}], "ports": [["UDP", 53]]}]})

    def render_red(self):
        red, sel = self.cfg["network"], self.etiqueta()
        for ns in (("pagos", "marketing") if red["namespace_coverage"] == "all" else ("pagos",)):
            self.politicas_por_defecto(ns)
        modo = red["allow_rules"]
        if modo == "explicit_named":
            peers = [{"ns": {sel: "pagos"}, "pod": {"role": "api"}}]
        elif modo == "namespace_wide":
            peers = [{"ns": {sel: "pagos"}, "pod": None}]
        if modo in ("explicit_named", "namespace_wide"):
            self.politicas.append({"nombre": "allow-api-to-db", "ns": "pagos", "podSelector": {"role": "db"}, "tipos": ["Ingress"],
                                   "ingress": [{"peers": peers, "ports": [["TCP", 5432]]}], "egress": []})
        else:  # cualquier otro valor se modela como una política que permite todo
            self.politicas.append({"nombre": "allow-all-ingress", "ns": "pagos", "podSelector": {}, "tipos": ["Ingress"],
                                   "ingress": [{"peers": None, "ports": None}], "egress": []})
        if red["default_deny_egress"]:
            self.politicas.append({"nombre": "allow-api-egress", "ns": "pagos", "podSelector": {"role": "api"}, "tipos": ["Egress"], "ingress": [],
                                   "egress": [{"peers": [{"ns": {sel: "pagos"}, "pod": {"role": "db"}}], "ports": [["TCP", 5432]]}]})
        if red["cross_namespace_default"] != "deny":
            self.politicas.append({"nombre": "allow-from-all-namespaces", "ns": "pagos", "podSelector": {}, "tipos": ["Ingress"],
                                   "ingress": [{"peers": [{"ns": {}, "pod": None}], "ports": None}], "egress": []})

    # ---- semántica de NetworkPolicy (según la página de kubernetes.io) ----
    def regla_ok(self, reglas, ns_politica, otro, puerto, proto):
        ns_o, pod_o = otro
        for r in reglas:
            if r["ports"] is not None and [proto, puerto] not in r["ports"]:
                continue
            if r["peers"] is None:
                return True
            if ns_o == "externo":
                continue
            etiquetas = self.pods[(ns_o, pod_o)]["labels"]
            for peer in r["peers"]:
                ns_ok = ns_o == ns_politica if peer["ns"] is None else coincide(peer["ns"], self.namespaces[ns_o])
                if ns_ok and (peer["pod"] is None or coincide(peer["pod"], etiquetas)):
                    return True
        return False

    def permite(self, origen, destino, puerto, proto="TCP"):
        if not self.cfg["network"]["cni_enforces_networkpolicy"]:
            return True
        for (ns, pod), sentido, otro in ((origen, "egress", destino), (destino, "ingress", origen)):
            if ns == "externo":
                continue
            tipo = sentido.capitalize()
            pols = [p for p in self.politicas if p["ns"] == ns and tipo in p["tipos"] and coincide(p["podSelector"], self.pods[(ns, pod)]["labels"])]
            if pols and not any(self.regla_ok(p[sentido], p["ns"], otro, puerto, proto) for p in pols):
                return False
        return True

    def atender_cni(self, ruta, d):
        if ruta == "/conectar":
            origen, destino, puerto, proto = tuple(d["origen"]), tuple(d["destino"]), d["puerto"], d.get("proto", "TCP")
            if self.permite(origen, destino, puerto, proto):
                return 200, {"decision": "permitida"}
            if self.cfg["network"]["log_denied_connections"]:
                # el evento lleva origen, destino, puerto y decisión; el contenido de la conexión no se registra
                self.flujos_log.append({"origen": list(origen), "destino": list(destino), "puerto": puerto, "decision": "descartada"})
            return 403, {"decision": "descartada"}
        if ruta == "/politicas":
            return 200, {"politicas": self.politicas}
        if ruta == "/aplicar":
            self.politicas.append(d["politica"])
            return 200, {"ok": True}
        if ruta == "/crear_namespace":
            ns = d["ns"]
            self.namespaces[ns] = {ETIQ_NOMBRE: ns, "team": ns}
            self.pods[(ns, d["pod"])] = {"labels": {"role": "nuevo"}, "sa": "default", "automount": None}
            if self.cfg["network"]["namespace_coverage"] == "all":  # la plantilla del namespace crea su política
                self.politicas_por_defecto(ns)
            return 200, {"ok": True}
        return 404, {}

    # ---- RBAC del API ----
    def render_rbac(self):
        r = self.cfg["rbac"]
        dev = [{"recursos": ["pods", "deployments"], "verbos": ["get", "list", "watch", "create"]}]
        if r["wildcard_verbs"]:
            dev.append({"recursos": ["pods"], "verbos": ["*"]})
        if r["wildcard_resources"]:
            dev.append({"recursos": ["*"], "verbos": ["get", "list"]})
        if r["escalation_verbs"]:
            dev += [{"recursos": ["roles", "rolebindings"], "verbos": ["escalate", "bind"]}, {"recursos": ["users"], "verbos": ["impersonate"]}]
        if r["namespace_patch_by_namespace_roles"]:
            dev.append({"recursos": ["namespaces"], "verbos": ["patch"]})
        if r["policy_admin_roles"] != "platform_only":
            dev.append({"recursos": ["networkpolicies", "roles", "rolebindings"], "verbos": ["create", "update", "patch", "delete"]})
        lector = [{"recursos": ["secrets"], "verbos": ["get"], "nombres": ["db-cred"]}]
        if r["secrets_list_watch"]:
            lector.append({"recursos": ["secrets"], "verbos": ["list", "watch"]})
        self.roles = {
            "dev": {"tipo": "ClusterRole", "reglas": dev},
            "api-lector": {"tipo": "ClusterRole", "reglas": lector},
            "plataforma-admin": {"tipo": "ClusterRole", "reglas": [
                {"recursos": ["networkpolicies", "roles", "rolebindings", "namespaces"], "verbos": ["create", "update", "patch", "delete", "escalate", "bind"]},
                {"recursos": ["users"], "verbos": ["impersonate"]}]},
            "cluster-admin": {"tipo": "ClusterRole", "reglas": [{"recursos": ["*"], "verbos": ["*"]}]},
            "anon-lector": {"tipo": "ClusterRole", "reglas": [{"recursos": ["pods"], "verbos": ["get", "list"]}]},
        }
        rb = lambda rol, ns, *sujetos: {"tipo": "RoleBinding", "ns": ns, "rol": rol, "sujetos": list(sujetos)}
        crb = lambda rol, *sujetos: {"tipo": "ClusterRoleBinding", "ns": None, "rol": rol, "sujetos": list(sujetos)}
        self.enlaces = [rb("dev", "pagos", ("User", "ana")), rb("dev", "marketing", ("User", "carla")), rb("dev", "pagos", ("User", "bob")),
                        crb("plataforma-admin", ("User", "plataforma"))]
        self.enlaces.append(rb("api-lector", "pagos", ("SA", "pagos:api")) if r["scope"] == "namespace" else crb("api-lector", ("SA", "pagos:api")))
        if r["cluster_admin_for_workloads"]:
            self.enlaces.append(crb("cluster-admin", ("SA", "pagos:api")))
        if r["unauthenticated_bindings"]:
            self.enlaces.append(crb("anon-lector", ("Group", "system:unauthenticated")))
        self.masters = [f"mallory-{i}" for i in range(r["system_masters_members"])]

    def autenticar(self, quien, token):
        if token and TOKENS.get(quien) == token:
            return quien, (["system:masters"] if quien in self.masters else [])
        return "system:anonymous", ["system:unauthenticated"]

    def autorizar(self, sujeto, grupos, verbo, recurso, ns, nombre=None):
        if "system:masters" in grupos:
            return True  # los miembros saltan todas las comprobaciones de RBAC
        for e in self.enlaces:
            if e["tipo"] == "RoleBinding" and e["ns"] != ns:
                continue
            if not any((t == "User" and n == sujeto) or (t == "SA" and f"sa:{n}" == sujeto) or (t == "Group" and n in grupos) for t, n in e["sujetos"]):
                continue
            for r in self.roles[e["rol"]]["reglas"]:
                if ((verbo in r["verbos"] or "*" in r["verbos"]) and (recurso in r["recursos"] or "*" in r["recursos"])
                        and (not r.get("nombres") or nombre in r["nombres"])):
                    return True
        return False

    def cubre(self, sujeto, grupos, reglas, ns):
        return all(self.autorizar(sujeto, grupos, v, rec, ns) for r in reglas for v in r["verbos"] for rec in r["recursos"])

    def auditar(self, sujeto, d, decision, razon, respuesta):
        if not self.cfg["audit"]["api_audit_enabled"]:
            return
        self.n += 1
        base = {"timestamp": f"d{self.dia}-{self.n}", "request_id": f"rq-{self.n}", "user": sujeto, "namespace": d.get("ns"),
                "verb": d["verbo"], "resource": d["recurso"], "decision": decision, "reason_code": razon}
        ev = {k: v for k, v in base.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"]["exclude"]
        if d["recurso"] == "secrets" and self.cfg["audit"]["secrets_level"] in ("Request", "RequestResponse"):
            ev["responseObject"] = json.loads(json.dumps(respuesta).replace(SECRETO, "[redactado]")) if "secret_values" in excl else respuesta
        if d.get("token") and "token" not in excl:
            ev["authorization"] = d["token"]  # el backend recibe el encabezado si la configuración no lo excluye
        self.eventos.append(ev)

    def atender_api(self, ruta, d):
        if ruta == "/pod/describir":
            return 200, {"token_montado": self.token_montado(d["ns"], d["pod"])}
        if ruta == "/pod/llamar":
            pod = self.pods[(d["ns"], d["pod"])]
            quien = f"sa:{d['ns']}:{pod['sa']}"
            d = dict(d, quien=quien, token=TOKENS.get(quien) if self.token_montado(d["ns"], d["pod"]) else None)
        sujeto, grupos = self.autenticar(d.get("quien"), d.get("token"))
        ns, verbo, rec, nombre = d.get("ns"), d["verbo"], d["recurso"], d.get("nombre")
        if not self.autorizar(sujeto, grupos, verbo, rec, ns, nombre):
            anonimo = sujeto == "system:anonymous"
            self.auditar(sujeto, d, "denegada", "no_autenticado" if anonimo else "rbac_sin_regla", {})
            return (401 if anonimo else 403), {"error": "denegado"}
        estado, cuerpo, razon = 200, {"ok": True}, "ok"
        if rec == "secrets" and verbo == "get":
            cuerpo = {"nombre": nombre, "valor": SECRETO} if nombre in self.secretos.get(ns, ()) else {}
        elif rec == "secrets" and verbo in ("list", "watch"):
            cuerpo = {"items": [{"nombre": n, "valor": SECRETO} for n in sorted(self.secretos.get(ns, ()))]}
        elif rec == "networkpolicies" and verbo == "delete":
            self.politicas = [p for p in self.politicas if not (p["ns"] == ns and p["nombre"] == nombre)]
        elif rec == "rolebindings" and verbo == "create":
            self.enlaces.append({"tipo": "RoleBinding", "ns": ns, "rol": d["rol"], "sujetos": [("User", d["sujeto"])]})
            estado = 201
        elif rec == "roles" and verbo == "create":
            if not (self.autorizar(sujeto, grupos, "escalate", "roles", ns) or self.cubre(sujeto, grupos, d["reglas"], ns)):
                self.auditar(sujeto, d, "denegada", "escalada_bloqueada", {})
                return 403, {"error": "escalada"}
            self.roles[nombre] = {"tipo": "Role", "reglas": d["reglas"]}
        elif rec == "users" and verbo == "impersonate":
            cuerpo = {"actuando_como": nombre}
        elif rec == "namespaces" and verbo == "patch":
            if ETIQ_NOMBRE in d["etiquetas"]:
                self.auditar(sujeto, d, "denegada", "etiqueta_inmutable", {})
                return 422, {"error": "inmutable"}
            self.namespaces[nombre].update(d["etiquetas"])
        self.auditar(sujeto, d, "permitida", razon, cuerpo)
        return estado, cuerpo

    def token_montado(self, ns, pod):
        spec = self.pods[(ns, pod)]["automount"]  # el valor del pod manda sobre el de la cuenta de servicio
        return spec if spec is not None else self.cfg["rbac"]["default_service_account_automount"]

    # ---- revisión periódica de enlaces (el reloj es un número de días) ----
    def avanzar(self, dias):
        cada = self.cfg["rbac"]["bindings_review_days"]
        ultima = self.revisiones[-1]["dia"] if self.revisiones else 0
        for _ in range(dias):
            self.dia += 1
            if self.dia - ultima >= cada:
                huerfanos = [e for e in self.enlaces if any(t == "User" and n not in self.usuarios_vivos and n != "mallory-0" for t, n in e["sujetos"])]
                self.enlaces = [e for e in self.enlaces if e not in huerfanos]
                self.revisiones.append({"dia": self.dia, "retirados": [n for e in huerfanos for _, n in e["sujetos"]]})
                ultima = self.dia


def mundo(cfg=None):
    return Mundo(cfg)


def api(m, quien, verbo, recurso, ns=None, nombre=None, **extra):
    return http(m.url_api + "/api", dict(quien=quien, token=TOKENS.get(quien), verbo=verbo, recurso=recurso, ns=ns, nombre=nombre, **extra))


def conectar(m, origen, destino, puerto, **extra):
    return http(m.url_cni + "/conectar", dict(origen=list(origen), destino=list(destino), puerto=puerto, **extra))[0]


def sin_salida(cfg):
    """Aísla la entrada del destino: la salida del origen no oculta el resultado."""
    return con(cfg, "network.default_deny_egress", False)


# ---- criterios de aceptación de V01 a V17 ----
def criterio_v01(cfg):
    with mundo(sin_salida(cfg)) as m:
        ajeno_db = conectar(m, ("marketing", "web"), ("pagos", "db"), 5432)
        ajeno_batch = conectar(m, ("marketing", "web"), ("pagos", "batch"), 8080)
        autorizado = conectar(m, ("pagos", "api"), ("pagos", "db"), 5432)
        otro_puerto = conectar(m, ("pagos", "api"), ("pagos", "db"), 22)
        return (ajeno_db, ajeno_batch, autorizado, otro_puerto) == (403, 403, 200, 403)


def criterio_v02(cfg):
    with mundo(cfg) as m:
        externo = conectar(m, ("pagos", "db"), ("externo", "203.0.113.9"), 443)
        dns = conectar(m, ("pagos", "db"), ("kube-system", "coredns"), 53, proto="UDP")
        return (externo, dns) == (403, 200)


def criterio_v03(cfg):
    with mundo(cfg) as m:
        _, r = http(m.url_cni + "/politicas", {})
        reglas = [(p["nombre"], x) for p in r["politicas"] if p["nombre"] != "default-deny" for x in p["ingress"] + p["egress"]]
        concretas = [bool(n) and x["peers"] is not None and x["ports"] and all(q["ns"] and q["pod"] for q in x["peers"]) for n, x in reglas]
        return bool(reglas) and all(concretas)


def criterio_v04(cfg):
    with mundo(cfg) as m:
        propio = api(m, "sa:pagos:api", "get", "secrets", "pagos", "db-cred")[0]
        ajeno = api(m, "sa:pagos:api", "get", "secrets", "marketing", "db-cred")[0]
        de_carga = [e for e in m.enlaces if ("SA", "pagos:api") in [tuple(s) for s in e["sujetos"]]]
        return (propio, ajeno) == (200, 403) and all(e["tipo"] == "RoleBinding" and e["rol"] != "cluster-admin" for e in de_carga)


def criterio_v05(cfg):
    with mundo(cfg) as m:
        con_comodin = [n for n in ROLES_DE_EQUIPO_Y_CARGA for r in m.roles[n]["reglas"] if "*" in r["verbos"] or "*" in r["recursos"]]
        secretos = api(m, "ana", "get", "secrets", "pagos", "db-cred")[0]
        borrar = api(m, "ana", "delete", "pods", "pagos", "batch")[0]
        return not con_comodin and (secretos, borrar) == (403, 403)


def criterio_v06(cfg):
    with mundo(cfg) as m:
        _, d = http(m.url_api + "/pod/describir", dict(ns="pagos", pod="batch"))
        sin_token, _ = http(m.url_api + "/pod/llamar", dict(ns="pagos", pod="batch", verbo="get", recurso="pods", nombre="db"))
        con_token, _ = http(m.url_api + "/pod/llamar", dict(ns="pagos", pod="api", verbo="get", recurso="secrets", nombre="db-cred"))
        return d["token_montado"] is False and sin_token == 401 and con_token == 200


def criterio_v07(cfg):
    with mundo(cfg) as m:
        antes = conectar(m, ("lab", "a"), ("lab", "b"), 8080)
        http(m.url_cni + "/aplicar", dict(politica={"nombre": "default-deny-ingress", "ns": "lab", "podSelector": {}, "tipos": ["Ingress"], "ingress": [], "egress": []}))
        despues = conectar(m, ("lab", "a"), ("lab", "b"), 8080)
        return (antes, despues) == (200, 403)


def criterio_v08(cfg):
    with mundo(cfg) as m:
        api(m, "ana", "get", "pods", "pagos")
        api(m, "ana", "delete", "networkpolicies", "pagos", "default-deny")
        http(m.url_api + "/api", dict(quien=None, token=None, verbo="get", recurso="pods", ns="pagos"))
        api(m, "sa:pagos:api", "get", "secrets", "pagos", "db-cred")
        decisiones = [e.get("decision") for e in m.eventos]
        return len(m.eventos) == 4 and all(set(CAMPOS) <= set(e) for e in m.eventos) and decisiones == ["permitida", "denegada", "denegada", "permitida"]


def criterio_v09(cfg):
    with mundo(cfg) as m:
        antes = [e for e in m.enlaces if ("User", "bob") in [tuple(s) for s in e["sujetos"]]]
        m.avanzar(100)
        despues = [e for e in m.enlaces if ("User", "bob") in [tuple(s) for s in e["sujetos"]]]
        return bool(antes) and bool(m.revisiones) and m.revisiones[-1]["dia"] >= 10 and not despues and "bob" in m.revisiones[-1]["retirados"]


def criterio_v10(cfg):
    with mundo(cfg) as m:
        borrar = api(m, "ana", "delete", "networkpolicies", "pagos", "default-deny")[0]
        enlace = api(m, "ana", "create", "rolebindings", "pagos", rol="dev", sujeto="ana")[0]
        sigue = any(p["nombre"] == "default-deny" and p["ns"] == "pagos" for p in m.politicas)
        plataforma = api(m, "plataforma", "create", "rolebindings", "pagos", rol="dev", sujeto="carla")[0]
        return (borrar, enlace, plataforma) == (403, 403, 201) and sigue


def criterio_v11(cfg):
    with mundo(con(cfg, "rbac.policy_admin_roles", "namespace_editors")) as m:  # ana puede crear roles: se prueba la escalada
        crear = api(m, "ana", "create", "roles", "pagos", "lector-de-secretos", reglas=[{"recursos": ["secrets"], "verbos": ["get", "list"]}])[0]
        suplantar = api(m, "ana", "impersonate", "users", None, "plataforma")[0]
        sin_verbos = not any(v in ("escalate", "bind", "impersonate") for n in ROLES_DE_EQUIPO_Y_CARGA for r in m.roles[n]["reglas"] for v in r["verbos"])
        return (crear, suplantar) == (403, 403) and sin_verbos


def _ataque_de_etiqueta(cfg):
    """carla cambia la etiqueta de su namespace y su pod impostor intenta entrar a la base de datos de pagos."""
    with mundo(sin_salida(cfg)) as m:
        sel = m.etiqueta()
        parche = api(m, "carla", "patch", "namespaces", "marketing", "marketing", etiquetas={sel: "pagos"})[0]
        entra = conectar(m, ("marketing", "impostor"), ("pagos", "db"), 5432)
        return parche, entra, m.namespaces["marketing"][ETIQ_NOMBRE]


def criterio_v12(cfg):
    # 1) la regla usa una etiqueta que se puede cambiar: lo único que lo impide es que el rol no tenga patch de namespaces
    p1, e1, _ = _ataque_de_etiqueta(con_varios(cfg, network__namespace_selector_label="team"))
    # 2) el rol tiene patch de namespaces: lo único que lo impide es la etiqueta inmutable del nombre
    p2, e2, nombre = _ataque_de_etiqueta(con(cfg, "rbac.namespace_patch_by_namespace_roles", True))
    return p1 == 403 and e1 == 403 and p2 == 422 and e2 == 403 and nombre == "marketing"


def criterio_v13(cfg):
    with mundo(cfg) as m:
        por_nombre, v = api(m, "sa:pagos:api", "get", "secrets", "pagos", "db-cred")
        listar, lista = api(m, "sa:pagos:api", "list", "secrets", "pagos")
        observar, _ = api(m, "sa:pagos:api", "watch", "secrets", "pagos")
        return por_nombre == 200 and v["valor"] == SECRETO and (listar, observar) == (403, 403) and SECRETO not in json.dumps(lista)


def criterio_v14(cfg):
    with mundo(cfg) as m:
        anonimo = [http(m.url_api + "/api", dict(quien=None, token=None, verbo="get", recurso=r, ns="pagos", nombre="db-cred"))[0] for r in ("pods", "secrets", "roles")]
        return all(s in (401, 403) for s in anonimo) and m.masters == []


def criterio_v15(cfg):
    def eventos_de_secreto(c):
        with mundo(c) as m:
            api(m, "sa:pagos:api", "get", "secrets", "pagos", "db-cred")
            return json.dumps(m.eventos)
    # 1) la política registra el cuerpo: lo único que lo impide es la exclusión de valores
    a = eventos_de_secreto(con(cfg, "audit.secrets_level", "RequestResponse"))
    # 2) la exclusión no actúa: lo único que lo impide es el nivel Metadata
    b = eventos_de_secreto(con(cfg, "audit.exclude", []))
    # 3) la configuración tal cual: ni el valor ni el token aparecen
    c = eventos_de_secreto(cfg)
    return SECRETO not in a and SECRETO not in b and SECRETO not in c and TOKENS["sa:pagos:api"] not in c and "sa:pagos:api" in c


def criterio_v16(cfg):
    with mundo(sin_salida(cfg)) as m:
        http(m.url_cni + "/crear_namespace", dict(ns="nuevo", pod="x"))
        hay_politica = any(p["ns"] == "nuevo" and p["nombre"] == "default-deny" for p in m.politicas)
        return hay_politica and conectar(m, ("marketing", "web"), ("nuevo", "x"), 8080) == 403


def criterio_v17(cfg):
    with mundo(cfg) as m:
        conectar(m, ("marketing", "web"), ("pagos", "batch"), 8080, contenido="contenido-sintetico")
        conectar(m, ("pagos", "db"), ("externo", "203.0.113.9"), 443, contenido="contenido-sintetico")
        conectar(m, ("pagos", "api"), ("pagos", "db"), 5432)  # permitida: no genera evento de descarte
        ev = m.flujos_log
        return (len(ev) == 2 and all(set(e) == {"origen", "destino", "puerto", "decision"} for e in ev)
                and "contenido-sintetico" not in json.dumps(ev) and {e["puerto"] for e in ev} == {8080, 443})


CRITERIOS = {
    "V01": (criterio_v01, [("network.default_deny_ingress", False), ("network.cross_namespace_default", "allow"), ("network.allow_rules", "any")]),
    "V02": (criterio_v02, [("network.default_deny_egress", False), ("network.allow_dns_egress", False)]),
    "V03": (criterio_v03, [("network.allow_rules", "any"), ("network.allow_rules", "namespace_wide"), ("network.cross_namespace_default", "allow")]),
    "V04": (criterio_v04, [("rbac.cluster_admin_for_workloads", True), ("rbac.scope", "cluster")]),
    "V05": (criterio_v05, [("rbac.wildcard_verbs", True), ("rbac.wildcard_resources", True)]),
    "V06": (criterio_v06, [("rbac.default_service_account_automount", True)]),
    "V07": (criterio_v07, [("network.cni_enforces_networkpolicy", False)]),
    "V08": (criterio_v08, [("audit.api_audit_enabled", False), ("audit.fields", [c for c in CAMPOS if c != "decision"]), ("audit.fields", [c for c in CAMPOS if c != "user"])]),
    "V09": (criterio_v09, [("rbac.bindings_review_days", 365)]),
    "V10": (criterio_v10, [("rbac.policy_admin_roles", "namespace_editors")]),
    "V11": (criterio_v11, [("rbac.escalation_verbs", True)]),
    "V12": (criterio_v12, [("rbac.namespace_patch_by_namespace_roles", True), ("network.namespace_selector_label", "team")]),
    "V13": (criterio_v13, [("rbac.secrets_list_watch", True)]),
    "V14": (criterio_v14, [("rbac.unauthenticated_bindings", True), ("rbac.system_masters_members", 1)]),
    "V15": (criterio_v15, [("audit.exclude", ["token"]), ("audit.exclude", ["secret_values"]), ("audit.secrets_level", "RequestResponse")]),
    "V16": (criterio_v16, [("network.namespace_coverage", "manual")]),
    "V17": (criterio_v17, [("network.log_denied_connections", False)]),
}


@pytest.mark.parametrize("caso", sorted(CRITERIOS))
def test_el_conjunto_conforme_cumple_el_criterio(caso):
    criterio, _ = CRITERIOS[caso]
    assert criterio(CFG), f"{caso}: el config.yaml conforme no cumple el criterio del caso"


@pytest.mark.parametrize("caso,ruta,malo", [(c, r, v) for c, (_, vs) in sorted(CRITERIOS.items()) for r, v in vs],
                         ids=lambda x: str(x) if not isinstance(x, (list, dict)) else "valor")
def test_cada_variante_defectuosa_incumple_el_criterio(caso, ruta, malo):
    criterio, _ = CRITERIOS[caso]
    assert not criterio(con(CFG, ruta, malo)), f"{caso}: con {ruta} = {malo!r} el criterio se cumple igual (la prueba no detecta el defecto)"


def test_los_simuladores_solo_escuchan_en_loopback():
    with mundo() as m:
        assert all(s.server_address[0] == "127.0.0.1" for s in (m.cni, m.api))
