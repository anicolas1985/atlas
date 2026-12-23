# Security baseline — ZTNA hacia aplicación privada

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se alineó con `config.yaml` en la ola 6; la fuente de verdad es `config.yaml`.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `access.resources` | explicit-allowlist | Broker de acceso |
| `access.session_recheck` | risk-based | Broker de acceso |
| `access.scope` | per-application | Broker de acceso |
| `access.admin_access` | separate | Broker de acceso |
| `access.mfa` | required | Broker de acceso |
| `access.max_posture_age_minutes` | 15 | Broker de acceso |
| `access.default_decision` | deny | Broker de acceso |
| `access.max_session_minutes` | 480 | Broker de acceso |
| `access.link_ttl_seconds` | 60 | Broker de acceso |
| `access.link_single_use` | true | Broker de acceso |
| `access.tunnel` | encrypted-mutual-auth | Broker de acceso |
| `access.max_revocation_seconds` | 300 | Broker de acceso |
| `access.failure_mode` | closed | Broker de acceso |
| `response.detail` | reason_code_only | Broker de acceso |
| `audit.fields` | ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "resource_ref"] | Registro protegido |
| `audit.exclude` | ["credentials", "tokens", "session_contents"] | Registro protegido |

## Integración y responsabilidades

- **Origen:** Broker valida autenticación, postura, asignación y ventana
- **Destino:** Aplicación verifica identidad y permiso; no expone red completa
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Denegar sin crear ruta hacia aplicación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir los casos de `Validacion.md` que cubren los parámetros cambiados (V01 a V15). No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "access": {
    "resources": "explicit-allowlist",
    "session_recheck": "risk-based",
    "scope": "per-application",
    "admin_access": "separate",
    "mfa": "required",
    "max_posture_age_minutes": 15,
    "default_decision": "deny",
    "max_session_minutes": 480,
    "link_ttl_seconds": 60,
    "link_single_use": true,
    "tunnel": "encrypted-mutual-auth",
    "max_revocation_seconds": 300,
    "failure_mode": "closed"
  },
  "response": {
    "detail": "reason_code_only"
  },
  "audit": {
    "fields": [
      "timestamp",
      "correlation_id",
      "subject_ref",
      "decision",
      "reason_code",
      "policy_version",
      "resource_ref"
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
