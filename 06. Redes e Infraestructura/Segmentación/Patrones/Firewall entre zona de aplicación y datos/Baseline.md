# Security baseline — Firewall entre zona de aplicación y datos

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se alineó con `config.yaml` en la ola 6; la fuente de verdad es `config.yaml`.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `segmentation.default_action` | deny | Firewall de zona |
| `segmentation.allow` | app-to-db-5432 | Firewall de zona |
| `segmentation.log` | denies-and-contextual-allows | Firewall de zona |
| `segmentation.source_check` | interface-bound | Firewall de zona |
| `segmentation.rule_max_age_days` | 180 | Firewall de zona |
| `segmentation.change_control` | approved-and-logged | Firewall de zona |
| `segmentation.egress_from_data` | deny | Firewall de zona |
| `segmentation.ipv6` | blocked | Firewall de zona |
| `segmentation.failure_mode` | closed | Firewall de zona |
| `segmentation.alert_after_denials` | 10 | Firewall de zona |
| `database.authentication` | required | Base de datos |
| `database.role` | least-privilege | Base de datos |
| `database.transport` | tls-required | Base de datos |
| `response.detail` | generic | Firewall de zona |
| `audit.fields` | ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "rule_id"] | Registro protegido |
| `audit.exclude` | ["credentials", "tokens", "session_contents"] | Registro protegido |

## Integración y responsabilidades

- **Origen:** La aplicación se conecta a la base por una regla explícita; el firewall valida el origen por interfaz
- **Destino:** La base autentica con credenciales propias, limita el rol y exige TLS; no inicia conexiones hacia fuera
- **Operación:** confirmar F02 y F08 y correlacionar F04; revisar las reglas de F07 antes de su plazo; proteger el registro como evidencia.
- **Fallo de control:** Denegar el tráfico entre zonas; no abrir el firewall como contingencia.
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "segmentation": {
    "default_action": "deny",
    "allow": "app-to-db-5432",
    "log": "denies-and-contextual-allows",
    "source_check": "interface-bound",
    "rule_max_age_days": 180,
    "change_control": "approved-and-logged",
    "egress_from_data": "deny",
    "ipv6": "blocked",
    "failure_mode": "closed",
    "alert_after_denials": 10
  },
  "database": {
    "authentication": "required",
    "role": "least-privilege",
    "transport": "tls-required"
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
      "rule_id"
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
