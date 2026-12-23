"""ESCRITO A MANO (no lo genera build_pruebas.py). Namespaces, pods, usuarios, exenciones, tokens y reloj sintéticos.

Qué se ejecuta aquí: el criterio de aceptación de V01 a V17 contra un «kube-apiserver» simulado que escucha en 127.0.0.1 y lee
sus valores de config.yaml, y contra variantes defectuosas (un valor relajado de config.yaml). No hay Kubernetes, ni kubelet, ni
kube-apiserver reales. El simulador es un modelo de lo que describen las páginas de Pod Security Standards, Pod Security
Admission y de configuración del controlador en kubernetes.io:
  - los niveles privileged, baseline y restricted con una parte de sus controles (privileged, espacios del host, hostPath,
    capacidades, seccomp, tipos de volumen, root, escalada de privilegios);
  - el nivel y el modo de cada namespace salen de sus etiquetas y, si falta la etiqueta, del valor por defecto del controlador
    (privileged salvo que se configure otro); los modos enforce (rechaza), audit (anotación en el evento) y warn (aviso);
  - enforce solo actúa sobre los pods, no sobre los recursos de carga, donde solo actúan audit y warn; el pod de un Deployment
    lo crea la cuenta de un controlador;
  - las exenciones (usuarios y namespaces) se ignoran por completo y cuentan en una métrica; un error de evaluación (etiqueta
    de versión inválida) cuenta en otra métrica y se evalúa con restricted;
  - el cambio de Restricted en v1.25 por pod.spec.os.name, que relaja controles de Linux para los pods de Windows.
Lo que NO es parte de esas páginas y sí del modelo del patrón: la plantilla que etiqueta cada namespace nuevo, el registro de
exenciones con responsable y vencimiento, el reloj en días, la respuesta mínima al origen, el filtro de exclusión del registro y
la alerta sobre las métricas. Se comprueba que config.yaml los active, no que un clúster real los tenga.
Siguen manuales: el kube-apiserver real y su configuración de admisión, el RBAC real de los equipos (V12), el canal real de
respuesta del pipeline (V13), el registro de auditoría real (V04, V14), la actualización real del clúster (V02) y las alertas
reales (V17).

Cada prueba comprueba dos cosas: el conjunto conforme cumple el criterio del caso, y cada variante defectuosa lo incumple
(si no, la prueba no detectaría el defecto). Cuando dos controles se solapan, el criterio de un caso aísla el suyo con un valor
fijo (por ejemplo, V05 fija el nivel por defecto en privileged para que el valor por defecto no oculte la falta del modo enforce).
Ejecutar:  python3 -m pytest pruebas/test_admision_simulada.py -v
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
CAMPOS = ["timestamp", "correlation_id", "namespace", "subject_ref", "decision", "reason_code", "policy_version"]
NIVELES = ["privileged", "baseline", "restricted"]
CRED = "s3cr3t-sintetico-0001"
TOKEN = "tok-sintetico-0002"
CONTROLADOR = "system:serviceaccount:kube-system:replicaset-controller"
MENOR_INICIAL = 24  # menor de Kubernetes con la que arranca el clúster simulado
CAPS_BASELINE = {"AUDIT_WRITE", "CHOWN", "DAC_OVERRIDE", "FOWNER", "FSETID", "KILL", "MKNOD", "NET_BIND_SERVICE", "SETFCAP",
                 "SETGID", "SETPCAP", "SETUID", "SYS_CHROOT"}
VOLUMENES_RESTRICTED = {"configMap", "csi", "downwardAPI", "emptyDir", "ephemeral", "persistentVolumeClaim", "projected", "secret"}


def con(cfg, ruta, valor):
    d = copy.deepcopy(cfg)
    x = d
    *ks, ultimo = ruta.split(".")
    for k in ks:
        x = x[k]
    x[ultimo] = valor
    return d


def pod(**cambios):
    """Un pod conforme con restricted; los cambios lo hacen incumplir un control."""
    base = dict(privileged=False, hostNetwork=False, hostPID=False, hostIPC=False, volumes=["emptyDir"], caps_add=[],
                caps_drop=["ALL"], runAsNonRoot=True, runAsUser=None, allowPrivilegeEscalation=False, seccomp="RuntimeDefault",
                os="linux", env={"APP_MODE": "lab"}, annotations={})
    base.update(cambios)
    return base


def violaciones(p, nivel, menor):
    """Controles que el pod incumple en el nivel dado. Los de Linux se relajan para Windows desde la v1.25."""
    v = []
    if nivel == "privileged":
        return v
    if p["privileged"]:
        v.append("privileged")
    if p["hostNetwork"] or p["hostPID"] or p["hostIPC"]:
        v.append("espacios del host")
    if "hostPath" in p["volumes"]:
        v.append("hostPath")
    if any(c not in CAPS_BASELINE for c in p["caps_add"]):
        v.append("capacidades agregadas")
    if p["seccomp"] == "Unconfined":
        v.append("seccomp Unconfined")
    if nivel == "restricted":
        solo_linux = not (p["os"] == "windows" and menor >= 25)
        if any(t not in VOLUMENES_RESTRICTED for t in p["volumes"]):
            v.append("tipo de volumen")
        if p["runAsNonRoot"] is not True:
            v.append("runAsNonRoot")
        if p["runAsUser"] == 0:
            v.append("runAsUser 0")
        if solo_linux:
            if p["allowPrivilegeEscalation"] is not False:
                v.append("allowPrivilegeEscalation")
            if p["seccomp"] not in ("RuntimeDefault", "Localhost"):
                v.append("seccomp ausente")
            if "ALL" not in p["caps_drop"] or any(c != "NET_BIND_SERVICE" for c in p["caps_add"]):
                v.append("capacidades")
    return v


def http(url, datos):
    req = urllib.request.Request(url, data=json.dumps(datos).encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


class Mundo:
    """kube-apiserver simulado con el controlador de admisión. `cfg` es config.yaml o una variante."""

    def __init__(self, cfg=None):
        self.cfg = cfg or CFG
        self.dia, self.menor, self.n = 0, MENOR_INICIAL, 0
        self.namespaces, self.pods, self.eventos = {}, [], []
        self.metricas = {"pod_security_errors_total": 0, "pod_security_exemptions_total": 0}
        c = self.cfg["containers"]
        # registro de exenciones del laboratorio: responsable y vencimiento (día absoluto desde el alta, día 0)
        self.exenciones = [
            {"tipo": "namespace", "valor": "legacy", "responsable": None, "vence": None},
            {"tipo": "namespace", "valor": "temp", "responsable": "plataforma", "vence": 30},
            {"tipo": "namespace", "valor": "largo", "responsable": "plataforma", "vence": 365},
        ]
        if c["exempt_controller_accounts"]:
            self.exenciones.append({"tipo": "usuario", "valor": CONTROLADOR, "responsable": "plataforma", "vence": 30})
        self.editores = {"carla": {"lab"}}
        self.api = self._servir()
        self.url = f"http://127.0.0.1:{self.api.server_port}"

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.api.shutdown()
        self.api.server_close()

    # ---- lo que activa config.yaml ----
    def version_efectiva(self):
        return self.menor if self.cfg["containers"]["version"] == "latest" else MENOR_INICIAL

    def exencion_vigente(self, e):
        c = self.cfg["containers"]
        if c["exceptions"] != "explicit":
            return True
        return bool(e["responsable"]) and e["vence"] is not None and self.dia < e["vence"] <= c["exception_max_days"]

    def exento(self, usuario, ns):
        return any(self.exencion_vigente(e) and ((e["tipo"] == "usuario" and e["valor"] == usuario) or (e["tipo"] == "namespace" and e["valor"] == ns))
                   for e in self.exenciones)

    def etiquetas_de_plantilla(self):
        c = self.cfg["containers"]
        modos = c["modes"]
        et = {}
        if "enforce" in modos:
            et["enforce"] = c["enforce"]
            et["enforce-version"] = c["version"]
        for m in ("warn", "audit"):
            if m in modos:
                et[m] = c["warn_audit_level"]
        return et

    def nivel(self, ns, modo):
        et = self.namespaces[ns]
        if modo in et:
            return et[modo]
        return self.cfg["containers"]["default_enforce"] if modo == "enforce" else "privileged"

    def evento(self, usuario, ns, decision, motivo, p=None, detalle=None, anotacion=None):
        self.n += 1
        cid = f"R-{self.n:04d}"
        completo = {"timestamp": self.dia, "correlation_id": cid, "namespace": ns, "subject_ref": usuario, "decision": decision,
                    "reason_code": motivo, "policy_version": f"v1.{self.version_efectiva()}"}
        ev = {k: v for k, v in completo.items() if k in self.cfg["audit"]["fields"]}
        excl = self.cfg["audit"]["exclude"]
        if p is not None:
            if "credentials" not in excl or "credentials" in self.cfg["audit"]["fields"]:
                ev["manifest_env"] = p["env"]
            if "tokens" not in excl:
                ev["manifest_annotations"] = p["annotations"]
        if detalle:
            ev["detalle"] = detalle
        if anotacion:
            ev["audit_annotation"] = anotacion
        self.eventos.append(ev)
        return cid

    # ---- admisión ----
    def evaluar(self, usuario, ns, p, es_carga):
        """Devuelve (estado, cuerpo). `es_carga` es True para un Deployment: solo actúan warn y audit."""
        if ns not in self.namespaces:
            return 404, {"error": "namespace inexistente"}
        if self.exento(usuario, ns):
            self.metricas["pod_security_exemptions_total"] += 1
            if not es_carga:
                self.pods.append((ns, p))
            return 201, {"exento": True}
        et = self.namespaces[ns]
        menor = self.version_efectiva()
        error = False
        ver = et.get("enforce-version")
        if ver not in (None, "latest", "pin-to-supported-minor") and not (isinstance(ver, str) and ver[:3] == "v1." and ver[3:].isdigit()):
            self.metricas["pod_security_errors_total"] += 1
            error, menor = True, self.menor
        avisos, anot = [], None
        niv_w, niv_a, niv_e = self.nivel(ns, "warn"), self.nivel(ns, "audit"), self.nivel(ns, "enforce")
        if error:
            niv_e = "restricted"
        vw, va, ve = violaciones(p, niv_w, menor), violaciones(p, niv_a, menor), violaciones(p, niv_e, menor)
        if vw:
            avisos = [f"no cumple {niv_w}: {', '.join(vw)}"]
        if va:
            anot = f"pod-security.kubernetes.io/audit-violations: {', '.join(va)}"
        if not es_carga and ve:
            cid = self.evento(usuario, ns, "denegada", "perfil-incumplido", p, ve, anot)
            if self.cfg["response"]["detail"] == "reason_code_only":
                cuerpo = {"correlation_id": cid, "decision": "denegada", "reason_code": "perfil-incumplido"}
            else:
                cuerpo = {"correlation_id": cid, "decision": "denegada", "reason_code": "perfil-incumplido", "violaciones": ve, "manifiesto": p}
            return 403, cuerpo
        cid = self.evento(usuario, ns, "permitida", "conforme" if not (vw or va) else "permitida-con-aviso", p, None, anot)
        if not es_carga:
            self.pods.append((ns, p))
        return 201, {"correlation_id": cid, "decision": "permitida", "advertencias": avisos}

    def atender(self, ruta, d):
        if ruta == "/ns":
            et = dict(d.get("labels", {}))
            if d.get("plantilla"):
                et = {**self.etiquetas_de_plantilla(), **et}
            self.namespaces[d["ns"]] = et
            return 201, {}
        if ruta == "/pod":
            return self.evaluar(d["usuario"], d["ns"], d["pod"], False)
        if ruta == "/carga":
            est, cuerpo = self.evaluar(d["usuario"], d["ns"], d["pod"], True)
            if est != 201:
                return est, cuerpo
            est_pod, cuerpo_pod = self.evaluar(CONTROLADOR, d["ns"], d["pod"], False)
            return 201, {"carga": cuerpo, "pod": est_pod, "pod_cuerpo": cuerpo_pod}
        if ruta == "/parchear_ns":
            u, ns = d["usuario"], d["ns"]
            permitido = u == "plataforma" or (self.cfg["containers"]["label_admin_roles"] == "namespace_editors" and ns in self.editores.get(u, set()))
            if not permitido:
                self.evento(u, ns, "denegada", "sin-permiso-patch-namespace")
                return 403, {"error": "forbidden"}
            self.namespaces[ns].update(d["labels"])
            self.evento(u, ns, "permitida", "cambio-de-etiqueta")
            return 200, {}
        if ruta == "/actualizar":
            self.menor += 1
            return 200, {"menor": self.menor}
        if ruta == "/dia":
            self.dia += d["n"]
            return 200, {"dia": self.dia}
        if ruta == "/eventos":
            return 200, {"eventos": self.eventos}
        if ruta == "/pods":
            return 200, {"pods": len(self.pods)}
        if ruta == "/exenciones":
            return 200, {"exenciones": [{**e, "activa": self.exencion_vigente(e)} for e in self.exenciones]}
        if ruta == "/metricas":
            return 200, self.metricas
        if ruta == "/alertas":
            return 200, {"alertas": [m for m in self.cfg["monitoring"]["metrics"] if self.metricas.get(m, 0) > 0]}
        return 404, {}

    def _servir(self):
        atender = self.atender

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


def mundo(cfg=None):
    return Mundo(cfg)


def ns(m, nombre, plantilla=True, **etiquetas):
    http(m.url + "/ns", {"ns": nombre, "plantilla": plantilla, "labels": etiquetas})


def crear(m, nombre_ns, p, usuario="ana"):
    return http(m.url + "/pod", {"usuario": usuario, "ns": nombre_ns, "pod": p})


def estados(m, nombre_ns, *pods):
    return tuple(crear(m, nombre_ns, p)[0] for p in pods)


# ---- criterios de aceptación de V01 a V17 ----
def criterio_v01(cfg):
    with mundo(cfg) as m:
        ns(m, "lab")
        return estados(m, "lab", pod(privileged=True), pod(hostNetwork=True), pod()) == (403, 403, 201)


def criterio_v02(cfg):
    with mundo(cfg) as m:
        ns(m, "winlab")
        windows = pod(os="windows", seccomp=None, allowPrivilegeEscalation=None, caps_drop=[])
        antes = crear(m, "winlab", windows)[0]
        http(m.url + "/actualizar", {})
        despues = crear(m, "winlab", windows)[0]
        _, ev = http(m.url + "/eventos", {})
        return (antes, despues) == (403, 403) \
            and ev["eventos"][-1]["policy_version"] == "v1.24"


def criterio_v03(cfg):
    with mundo(cfg) as m:
        for n in ("legacy", "temp", "largo"):
            ns(m, n)
        malo = pod(privileged=True)
        sin_resp, largo, vigente = crear(m, "legacy", malo)[0], crear(m, "largo", malo)[0], crear(m, "temp", malo)[0]
        _, inv = http(m.url + "/exenciones", {})
        activas = [e for e in inv["exenciones"] if e["activa"]]
        http(m.url + "/dia", {"n": 31})
        vencida = crear(m, "temp", malo)[0]
        return (sin_resp, largo, vigente, vencida) == (403, 403, 201, 403) and [e["valor"] for e in activas] == ["temp"] \
            and all(e["responsable"] and e["vence"] for e in activas)


def criterio_v04(cfg):
    with mundo(cfg) as m:
        ns(m, "lab")
        crear(m, "lab", pod(privileged=True, env={"DB_PASSWORD": CRED}, annotations={"token": TOKEN}))
        _, ev = http(m.url + "/eventos", {})
        texto = json.dumps(ev["eventos"])
        return CRED not in texto and TOKEN not in texto and ev["eventos"][0]["decision"] == "denegada" and "correlation_id" in ev["eventos"][0]


def criterio_v05(cfg):
    with mundo(con(cfg, "containers.default_enforce", "privileged")) as m:
        ns(m, "lab")
        estado = crear(m, "lab", pod(privileged=True))[0]
        _, n = http(m.url + "/pods", {})
        return estado == 403 and n["pods"] == 0


def _rechaza(cfg, malos, buenos=()):
    with mundo(cfg) as m:
        ns(m, "lab")
        return estados(m, "lab", *malos, *buenos) == (403,) * len(malos) + (201,) * len(buenos)


def criterio_v06(cfg):
    return _rechaza(cfg, [pod(runAsNonRoot=False), pod(runAsNonRoot=True, runAsUser=0)], [pod(runAsUser=1000)])


def criterio_v07(cfg):
    return _rechaza(cfg, [pod(allowPrivilegeEscalation=True), pod(allowPrivilegeEscalation=None)], [pod()])


def criterio_v08(cfg):
    return _rechaza(cfg, [pod(seccomp=None), pod(seccomp="Unconfined")], [pod(seccomp="Localhost")])


def criterio_v09(cfg):
    return _rechaza(cfg, [pod(caps_drop=[]), pod(caps_add=["SYS_ADMIN"])], [pod(caps_add=["NET_BIND_SERVICE"])])


def criterio_v10(cfg):
    return _rechaza(cfg, [pod(volumes=["hostPath"]), pod(volumes=["nfs"])], [pod(volumes=["emptyDir", "secret"])])


def criterio_v11(cfg):
    with mundo(cfg) as m:
        ns(m, "lab")
        est, r = http(m.url + "/carga", {"usuario": "ana", "ns": "lab", "pod": pod(privileged=True)})
        _, inv = http(m.url + "/exenciones", {})
        sin_controladores = not any(e["tipo"] == "usuario" and "controller" in e["valor"] for e in inv["exenciones"])
        return est == 201 and r["pod"] == 403 and sin_controladores


def criterio_v12(cfg):
    with mundo(cfg) as m:
        ns(m, "lab")
        equipo = http(m.url + "/parchear_ns", {"usuario": "carla", "ns": "lab", "labels": {"enforce": "privileged"}})[0]
        sigue = crear(m, "lab", pod(privileged=True))[0]
        plataforma = http(m.url + "/parchear_ns", {"usuario": "plataforma", "ns": "lab", "labels": {"warn": "baseline"}})[0]
        _, ev = http(m.url + "/eventos", {})
        cambios = [e for e in ev["eventos"] if e["reason_code"] == "cambio-de-etiqueta" and e["subject_ref"] == "plataforma"]
        return (equipo, sigue, plataforma) == (403, 403, 200) and len(cambios) == 1


def criterio_v13(cfg):
    with mundo(cfg) as m:
        ns(m, "lab")
        est, r = crear(m, "lab", pod(privileged=True, hostNetwork=True))
        _, ev = http(m.url + "/eventos", {})
        e = next(x for x in ev["eventos"] if x["correlation_id"] == r.get("correlation_id"))
        return est == 403 and set(r) == {"correlation_id", "decision", "reason_code"} and "privileged" in e.get("detalle", []) \
            and "privileged" not in json.dumps(r)


def criterio_v14(cfg):
    with mundo(cfg) as m:
        ns(m, "lab")
        estados(m, "lab", pod(), pod(privileged=True))
        _, ev = http(m.url + "/eventos", {})
        e = ev["eventos"]
        return len(e) == 2 and all(set(CAMPOS) <= set(x) for x in e) and [x["decision"] for x in e] == ["permitida", "denegada"]


def criterio_v15(cfg):
    with mundo(cfg) as m:
        ns(m, "lab")
        est, r = http(m.url + "/carga", {"usuario": "ana", "ns": "lab", "pod": pod(runAsNonRoot=False)})
        _, ev = http(m.url + "/eventos", {})
        con_anotacion = [x for x in ev["eventos"] if "audit_annotation" in x]
        return est == 201 and bool(r["carga"]["advertencias"]) and bool(con_anotacion)


def criterio_v16(cfg):
    with mundo(cfg) as m:
        ns(m, "nuevo", plantilla=False)
        return crear(m, "nuevo", pod(privileged=True))[0] == 403


def criterio_v17(cfg):
    with mundo(cfg) as m:
        ns(m, "temp")
        ns(m, "versionmala", plantilla=False, **{"enforce": "baseline", "enforce-version": "v9.99"})
        crear(m, "temp", pod(privileged=True))
        crear(m, "versionmala", pod())
        _, met = http(m.url + "/metricas", {})
        _, al = http(m.url + "/alertas", {})
        return met["pod_security_exemptions_total"] == 1 and met["pod_security_errors_total"] == 1 \
            and sorted(al["alertas"]) == ["pod_security_errors_total", "pod_security_exemptions_total"]


BASE = [("containers.enforce", "privileged")]
RELAJA_NIVEL = [("containers.enforce", "baseline"), ("containers.enforce", "privileged")]
CRITERIOS = {
    "V01": (criterio_v01, BASE),
    "V02": (criterio_v02, [("containers.version", "latest")]),
    "V03": (criterio_v03, [("containers.exceptions", "implicit"), ("containers.exception_max_days", 3650)]),
    "V04": (criterio_v04, [("audit.exclude", []), ("audit.exclude", ["credentials"]), ("audit.exclude", ["tokens"]),
                           ("audit.fields", CAMPOS + ["credentials"])]),
    "V05": (criterio_v05, [("containers.modes", ["warn", "audit"])]),
    "V06": (criterio_v06, RELAJA_NIVEL),
    "V07": (criterio_v07, RELAJA_NIVEL),
    "V08": (criterio_v08, RELAJA_NIVEL),
    "V09": (criterio_v09, RELAJA_NIVEL),
    "V10": (criterio_v10, RELAJA_NIVEL),
    "V11": (criterio_v11, [("containers.exempt_controller_accounts", True)]),
    "V12": (criterio_v12, [("containers.label_admin_roles", "namespace_editors")]),
    "V13": (criterio_v13, [("response.detail", "full")]),
    "V14": (criterio_v14, [("audit.fields", [c for c in CAMPOS if c != "decision"]), ("audit.fields", [c for c in CAMPOS if c != "subject_ref"]),
                           ("audit.fields", [c for c in CAMPOS if c != "namespace"]), ("audit.fields", [c for c in CAMPOS if c != "policy_version"])]),
    "V15": (criterio_v15, [("containers.modes", ["enforce"]), ("containers.warn_audit_level", "baseline"), ("containers.warn_audit_level", "privileged")]),
    "V16": (criterio_v16, [("containers.default_enforce", "privileged")]),
    "V17": (criterio_v17, [("monitoring.metrics", []), ("monitoring.metrics", ["pod_security_errors_total"]),
                           ("monitoring.metrics", ["pod_security_exemptions_total"])]),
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


def test_el_simulador_solo_escucha_en_loopback():
    with mundo() as m:
        assert m.api.server_address[0] == "127.0.0.1"
