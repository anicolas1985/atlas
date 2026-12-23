# Security baseline — Cuotas de costo en borde y aplicación

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se alineó con `config.yaml` en la ola 6; la fuente de verdad es `config.yaml`.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `ddos.lab_quota_per_minute` | 60 | Servicio de mitigación y gateway |
| `ddos.lab_retry_after_seconds` | 30 | Servicio de mitigación y gateway |
| `ddos.threshold` | capacity-tested | Servicio de mitigación y gateway |
| `ddos.quota_key` | authenticated-subject-and-route | Servicio de mitigación y gateway |
| `ddos.max_operations_per_request` | 10 | Servicio de mitigación y gateway |
| `ddos.max_page_size` | 100 | Servicio de mitigación y gateway |
| `ddos.max_body_bytes` | 1048576 | Servicio de mitigación y gateway |
| `ddos.max_execution_seconds` | 10 | Servicio de mitigación y gateway |
| `ddos.cost_quota_per_minute` | 500 | Servicio de mitigación y gateway |
| `ddos.max_concurrent_expensive` | 5 | Servicio de mitigación y gateway |
| `ddos.counter_failure` | local-limit | Servicio de mitigación y gateway |
| `ddos.cache_authenticated` | private-only | Servicio de mitigación y gateway |
| `ddos.third_party_spend_cap_units` | 1000 | Servicio de mitigación y gateway |
| `ddos.spend_alert_percent` | 80 | Servicio de mitigación y gateway |
| `response.detail` | reason_code_and_retry_after | Servicio de mitigación y gateway |
| `audit.fields` | ["timestamp", "correlation_id", "subject_ref", "decision", "reason_code", "policy_version", "route_ref"] | Registro protegido |
| `audit.exclude` | ["credentials", "tokens", "session_contents"] | Registro protegido |

## Integración y responsabilidades

- **Origen:** Borde evalúa volumen; gateway aplica cuota por sujeto y ruta; aplicación limita consulta cara
- **Destino:** Aplicación evita ejecutar solicitudes rechazadas; monitorea SLO
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** 429 y preservación del flujo prioritario dentro de objetivo acordado
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir los casos de `Validacion.md` que cubren los parámetros cambiados (V01 a V17). No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "ddos": {
    "lab_quota_per_minute": 60,
    "lab_retry_after_seconds": 30,
    "threshold": "capacity-tested",
    "quota_key": "authenticated-subject-and-route",
    "max_operations_per_request": 10,
    "max_page_size": 100,
    "max_body_bytes": 1048576,
    "max_execution_seconds": 10,
    "cost_quota_per_minute": 500,
    "max_concurrent_expensive": 5,
    "counter_failure": "local-limit",
    "cache_authenticated": "private-only",
    "third_party_spend_cap_units": 1000,
    "spend_alert_percent": 80
  },
  "response": {
    "detail": "reason_code_and_retry_after"
  },
  "audit": {
    "fields": [
      "timestamp",
      "correlation_id",
      "subject_ref",
      "decision",
      "reason_code",
      "policy_version",
      "route_ref"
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
