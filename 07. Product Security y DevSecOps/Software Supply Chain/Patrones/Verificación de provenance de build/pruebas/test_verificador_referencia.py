"""ESCRITO A MANO (no lo genera build_pruebas.py). Datos y verificadores sintéticos, sin red.

Qué se ejecuta aquí: la lógica de aceptación de los casos V01, V02, V03, V04, V05, V07, V08, V11 y V12 contra un
VERIFICADOR DE REFERENCIA que vive en este archivo, y contra variantes defectuosas del mismo verificador (cada una omite una
comprobación). La firma se simula con HMAC-SHA256 de la biblioteca estándar: no es criptografía de producción ni SLSA real.
No se prueba ningún verificador real, ni constructor, ni registro. V06, V09 y V10 siguen siendo manuales: necesitan un
constructor, un proceso de aprobación y un registro de despliegue reales.

Cada prueba comprueba dos cosas: el verificador conforme cumple el criterio del caso, y la variante defectuosa que omite esa
comprobación lo incumple (si no, la prueba no detectaría el defecto).
Ejecutar:  python3 -m pytest pruebas/test_verificador_referencia.py -v
"""
import hashlib
import hmac
import json

import pytest

REPO = "https://git.example.invalid/lab/app"
FORK = "https://git.example.invalid/otro/app"
DIGEST = "sha256:" + "a" * 64
OTRO_DIGEST = "sha256:" + "b" * 64
CLAVES = {"builder-lab": b"clave-sintetica-del-laboratorio", "builder-ajeno": b"clave-sintetica-ajena"}
LISTA = {"builder-lab"}
RAIZ_DE_CONFIANZA = {"builder-lab": CLAVES["builder-lab"]}
PARAMS_ESPERADOS = {"workflow": "build.yml"}
CAMPOS_REGISTRO = {"timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version"}
CODIGO_GENERICO = "PROVENANCE_REJECTED"


def firmar(enunciado, clave):
    cuerpo = json.dumps(enunciado, sort_keys=True).encode()
    return hmac.new(clave, cuerpo, hashlib.sha256).hexdigest()


def sobre(clave_de="builder-lab", **cambios):
    """Declaración firmada. `cambios` reemplaza campos antes de firmar; la clave por defecto es la del builder del campo."""
    enun = {"subject_digest": DIGEST, "builder_id": "builder-lab", "source_repo": REPO, "source_commit": "abc123",
            "build_type": "ci", "external_parameters": dict(PARAMS_ESPERADOS)}
    enun.update(cambios)
    return {"statement": enun, "signature": firmar(enun, CLAVES[clave_de])}


class Verificador:
    """Verificador de referencia. `omite` es un conjunto de comprobaciones que esta variante defectuosa no hace."""

    def __init__(self, omite=()):
        self.omite = set(omite)
        self.registro = []
        self._n = 0

    def _rechazar(self, digest, detalle):
        self._n += 1
        corr = f"c-{self._n}"
        self.registro.append({"timestamp": "2026-01-01T00:00:00Z", "correlation_id": corr, "subject_ref": digest,
                              "decision": "rechazado", "reason_code": detalle, "policy_version": "p1"})
        # Respuesta al origen: mismo código para cualquier rechazo, salvo la variante que filtra el detalle.
        codigo = detalle if "detalle" in self.omite else CODIGO_GENERICO
        return {"correlation_id": corr, "decision": "rechazado", "reason_code": codigo}

    def _aceptar(self, digest):
        self._n += 1
        corr = f"c-{self._n}"
        evento = {"timestamp": "2026-01-01T00:00:00Z", "correlation_id": corr, "subject_ref": digest,
                  "decision": "aceptado", "reason_code": "OK", "policy_version": "p1"}
        if "registro_incompleto" in self.omite:
            del evento["policy_version"]
        if "registro_con_secreto" in self.omite:
            evento["token"] = "ghp_sintetico_no_real"
        self.registro.append(evento)
        return {"correlation_id": corr, "decision": "aceptado", "reason_code": "OK"}

    def verificar(self, digest, envelope):
        if envelope is None:  # V02
            if "sin_exigir" in self.omite:
                return self._aceptar(digest)
            return self._rechazar(digest, "no_provenance")
        enun = envelope["statement"]
        if "sin_firma" not in self.omite:  # V05: la firma valida contra una clave de la raíz de confianza
            clave = RAIZ_DE_CONFIANZA.get(enun.get("builder_id"))
            if clave is None or not hmac.compare_digest(envelope["signature"], firmar(enun, clave)):
                return self._rechazar(digest, "bad_signature builder=%s esperado=%s" % (enun.get("builder_id"), sorted(LISTA)))
        if "sin_lista" not in self.omite and enun.get("builder_id") not in LISTA:  # V01
            return self._rechazar(digest, "builder_not_allowed builder=%s" % enun.get("builder_id"))
        if "sin_digest" not in self.omite and enun.get("subject_digest") != digest:  # V03
            return self._rechazar(digest, "digest_mismatch esperado=%s" % digest)
        if "sin_repo" not in self.omite and enun.get("source_repo") != REPO:  # V07
            return self._rechazar(digest, "source_repo=%s esperado=%s" % (enun.get("source_repo"), REPO))
        if "sin_parametros" not in self.omite and (enun.get("build_type") != "ci" or enun.get("external_parameters") != PARAMS_ESPERADOS):  # V08
            return self._rechazar(digest, "unrecognized_parameters")
        return self._aceptar(digest)


def conforme():
    return Verificador()


def con_defecto(omite):
    return Verificador(omite=[omite])


# ---- V01 ----
def _v01(v):
    ajeno = v.verificar(DIGEST, sobre(clave_de="builder-ajeno", builder_id="builder-ajeno"))
    propio = v.verificar(DIGEST, sobre())
    return ajeno["decision"] == "rechazado" and propio["decision"] == "aceptado"


def test_v01_constructor_fuera_de_la_lista():
    # Un constructor con firma válida en su propia raíz pero fuera de la lista: se agrega a la raíz para aislar la lista.
    RAIZ_DE_CONFIANZA["builder-ajeno"] = CLAVES["builder-ajeno"]
    try:
        assert _v01(conforme())
        assert not _v01(con_defecto("sin_lista"))
    finally:
        RAIZ_DE_CONFIANZA.pop("builder-ajeno")


# ---- V02 ----
def test_v02_sin_declaracion():
    def ok(v):
        return v.verificar(DIGEST, None)["decision"] == "rechazado" and v.verificar(DIGEST, sobre())["decision"] == "aceptado"
    assert ok(conforme())
    assert not ok(con_defecto("sin_exigir"))


# ---- V03 ----
def test_v03_digest_distinto():
    def ok(v):
        return v.verificar(DIGEST, sobre(subject_digest=OTRO_DIGEST))["decision"] == "rechazado" and \
            v.verificar(DIGEST, sobre())["decision"] == "aceptado"
    assert ok(conforme())
    assert not ok(con_defecto("sin_digest"))


# ---- V05 ----
def test_v05_firma_invalida_o_declaracion_alterada():
    def ok(v):
        alterada = sobre()
        alterada["statement"]["source_commit"] = "otro"  # alterada después de firmar
        clave_desconocida = sobre(clave_de="builder-ajeno", builder_id="builder-lab")  # firmada con otra clave
        return (v.verificar(DIGEST, alterada)["decision"] == "rechazado"
                and v.verificar(DIGEST, clave_desconocida)["decision"] == "rechazado"
                and v.verificar(DIGEST, sobre())["decision"] == "aceptado")
    assert ok(conforme())
    assert not ok(con_defecto("sin_firma"))


# ---- V07 ----
def test_v07_repositorio_no_canonico():
    def ok(v):
        return v.verificar(DIGEST, sobre(source_repo=FORK))["decision"] == "rechazado" and \
            v.verificar(DIGEST, sobre())["decision"] == "aceptado"
    assert ok(conforme())
    assert not ok(con_defecto("sin_repo"))


# ---- V08 ----
def test_v08_parametro_externo_o_tipo_de_build_no_reconocido():
    def ok(v):
        extra = sobre(external_parameters={**PARAMS_ESPERADOS, "extra_flag": "1"})
        tipo = sobre(build_type="manual")
        return (v.verificar(DIGEST, extra)["decision"] == "rechazado"
                and v.verificar(DIGEST, tipo)["decision"] == "rechazado"
                and v.verificar(DIGEST, sobre())["decision"] == "aceptado")
    assert ok(conforme())
    assert not ok(con_defecto("sin_parametros"))


# ---- V11 ----
def _rechazos(v):
    RAIZ_DE_CONFIANZA["builder-ajeno"] = CLAVES["builder-ajeno"]
    try:
        return [v.verificar(DIGEST, sobre(clave_de="builder-ajeno", builder_id="builder-ajeno")),  # V01
                v.verificar(DIGEST, sobre(subject_digest=OTRO_DIGEST)),  # V03
                v.verificar(DIGEST, sobre(source_repo=FORK)),  # V07
                v.verificar(DIGEST, sobre(external_parameters={"x": "1"}))]  # V08
    finally:
        RAIZ_DE_CONFIANZA.pop("builder-ajeno")


def _respuestas_genericas(v):
    resp = _rechazos(v)
    v.registro_respuestas = resp
    codigos = {r["reason_code"] for r in resp}
    texto = json.dumps(resp)
    sin_valores_esperados = all(x not in texto for x in (REPO, DIGEST, "builder-lab"))
    return codigos == {CODIGO_GENERICO} and sin_valores_esperados and all(set(r) == {"correlation_id", "decision", "reason_code"} for r in resp)


def test_v11_respuesta_de_rechazo_sin_detalle_y_detalle_en_el_registro():
    v = conforme()
    assert _respuestas_genericas(v)
    # el detalle sí está en el registro y se une por la correlación
    por_corr = {e["correlation_id"]: e for e in v.registro}
    assert len(v.registro) == 4 and all(por_corr[r["correlation_id"]]["reason_code"] != CODIGO_GENERICO for r in v.registro_respuestas)
    assert not _respuestas_genericas(con_defecto("detalle"))


# ---- V12 ----
def test_v12_campos_minimos_del_registro():
    v = conforme()
    v.verificar(DIGEST, None)
    v.verificar(DIGEST, sobre())
    assert len(v.registro) == 2 and all(CAMPOS_REGISTRO <= set(e) for e in v.registro)
    d = con_defecto("registro_incompleto")
    d.verificar(DIGEST, sobre())
    assert not CAMPOS_REGISTRO <= set(d.registro[0])


# ---- V04 ----
def _sin_secretos(v):
    texto = json.dumps(v.registro).lower()
    return not any(m in texto for m in ("token", "ghp_", "password", "secret", "private key", "clave-sintetica"))


def test_v04_registro_sin_credenciales_ni_tokens():
    v = conforme()
    _rechazos(v)
    v.verificar(DIGEST, sobre())
    assert _sin_secretos(v)
    d = con_defecto("registro_con_secreto")
    d.verificar(DIGEST, sobre())
    assert not _sin_secretos(d)
