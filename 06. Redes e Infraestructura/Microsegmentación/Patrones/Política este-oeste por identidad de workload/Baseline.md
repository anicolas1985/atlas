# Security baseline — Política este-oeste por identidad de workload

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se alineó con `config.yaml` en la ola 6; la fuente de verdad es `config.yaml`.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `segmentation.default` | deny | Enforcement distribuido |
| `segmentation.allow` | frontend-to-backend-8443 | Enforcement distribuido |
| `segmentation.rollout` | observe-then-enforce | Enforcement distribuido |
| `segmentation.rollout_stage` | enforce | Enforcement distribuido |
| `segmentation.observation_min_days` | 14 | Enforcement distribuido |
| `segmentation.identity_source` | workload-certificate | Enforcement distribuido |
| `segmentation.cert_validation` | trust-domain-chain | Enforcement distribuido |
| `segmentation.cert_lifetime_minutes` | 60 | Enforcement distribuido |
| `segmentation.renew_at_fraction` | 0.5 | Enforcement distribuido |
| `segmentation.revocation` | immediate | Enforcement distribuido |
| `segmentation.direction` | one-way | Enforcement distribuido |
| `segmentation.environment_match` | required | Enforcement distribuido |
| `segmentation.pdp_unavailable` | deny | Enforcement distribuido |
| `segmentation.change_control` | approved-and-logged | Enforcement distribuido |
| `segmentation.unique_identity` | required | Enforcement distribuido |
| `backend.authorization` | required | Workload backend |
| `response.detail` | generic | Enforcement distribuido |
| `audit.fields` | ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "policy_id", "mode"] | Registro protegido |
| `audit.exclude` | ["credentials", "tokens", "session_contents"] | Registro protegido |

## Integración y responsabilidades

- **Origen:** El punto de aplicación valida el certificado de identidad de la carga y decide por identidad, no por etiqueta ni dirección
- **Destino:** El backend autentica al servicio y autoriza cada operación por su cuenta; el permiso de red no concede acceso a datos
- **Operación:** confirmar F02 y correlacionar F04; revisar los cambios de F07 y el estado de revocación de F08; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Denegar la conexión; no desactivar la política como contingencia.
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01 y V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "segmentation": {
    "default": "deny",
    "allow": "frontend-to-backend-8443",
    "rollout": "observe-then-enforce",
    "rollout_stage": "enforce",
    "observation_min_days": 14,
    "identity_source": "workload-certificate",
    "cert_validation": "trust-domain-chain",
    "cert_lifetime_minutes": 60,
    "renew_at_fraction": 0.5,
    "revocation": "immediate",
    "direction": "one-way",
    "environment_match": "required",
    "pdp_unavailable": "deny",
    "change_control": "approved-and-logged",
    "unique_identity": "required"
  },
  "backend": {
    "authorization": "required"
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
      "policy_id",
      "mode"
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
