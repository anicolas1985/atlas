# Security baseline — TLS 1.3 con validación de nombre

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se alineó con `config.yaml` en la ola 6; la fuente de verdad es `config.yaml`.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `tls.preferred_version` | 1.3 | Cliente TLS y servidor TLS |
| `tls.peer_verification` | required | Cliente TLS y servidor TLS |
| `tls.legacy_exception` | explicit | Cliente TLS y servidor TLS |
| `tls.legacy_exception_max_days` | 90 | Cliente TLS y servidor TLS |
| `tls.name_check` | expected-name | Cliente TLS y servidor TLS |
| `tls.downgrade_signal` | abort | Cliente TLS y servidor TLS |
| `tls.plaintext_fallback` | forbidden | Cliente TLS y servidor TLS |
| `tls.unrecognized_name` | abort | Cliente TLS y servidor TLS |
| `tls.wildcard` | leftmost-single-label | Cliente TLS y servidor TLS |
| `tls.revocation_check` | hard-fail | Cliente TLS y servidor TLS |
| `tls.trust_anchors` | ["lab-root-ca"] | Cliente TLS y servidor TLS |
| `tls.server_key_proof` | required | Cliente TLS y servidor TLS |
| `tls.early_data` | disabled | Cliente TLS y servidor TLS |
| `tls.session_key_logging` | disabled | Cliente TLS y servidor TLS |
| `response.detail` | generic | Cliente TLS |
| `audit.fields` | ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "tls_version", "server_name"] | Registro protegido |
| `audit.exclude` | ["credentials", "tokens", "session_contents"] | Registro protegido |

## Integración y responsabilidades

- **Origen:** El cliente valida cadena, revocación, nombre y vigencia con un almacén acotado; el servidor prueba posesión de la clave
- **Destino:** La aplicación mantiene autenticación y autorización propias; no registra claves de sesión
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia; revisar las excepciones de F08 antes de su fecha límite.
- **Fallo de control:** Abortar la conexión; no desactivar la validación.
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V05. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "tls": {
    "preferred_version": "1.3",
    "peer_verification": "required",
    "legacy_exception": "explicit",
    "legacy_exception_max_days": 90,
    "name_check": "expected-name",
    "downgrade_signal": "abort",
    "plaintext_fallback": "forbidden",
    "unrecognized_name": "abort",
    "wildcard": "leftmost-single-label",
    "revocation_check": "hard-fail",
    "trust_anchors": [
      "lab-root-ca"
    ],
    "server_key_proof": "required",
    "early_data": "disabled",
    "session_key_logging": "disabled"
  },
  "response": {
    "detail": "generic"
  },
  "audit": {
    "fields": [
      "timestamp",
      "correlation_id",
      "subject_ref",
      "decision",
      "reason_code",
      "policy_version",
      "tls_version",
      "server_name"
    ],
    "exclude": [
      "credentials",
      "tokens",
      "session_contents"
    ]
  }
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
