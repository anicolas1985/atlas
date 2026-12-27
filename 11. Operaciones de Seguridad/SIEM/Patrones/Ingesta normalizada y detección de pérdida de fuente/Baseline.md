# Security baseline — Ingesta normalizada y detección de pérdida de fuente

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `source_heartbeat` | contextual | Colector y normalizador, o componente específico responsable según arquitectura. |
| `raw_retention` | approved | Colector y normalizador, o componente específico responsable según arquitectura. |
| `token_fields` | excluded | Colector y normalizador, o componente específico responsable según arquitectura. |
| `max_silence_seconds` | 900 | Motor SIEM, o componente específico responsable según arquitectura. |
| `raw_retention_days` | 90 | Colector y normalizador, o componente específico responsable según arquitectura. |
| `authenticated_sources_only` | True | Colector y normalizador, o componente específico responsable según arquitectura. |
| `timestamps` | utc-normalized | Colector y normalizador, o componente específico responsable según arquitectura. |
| `max_clock_skew_seconds` | 300 | Colector y normalizador, o componente específico responsable según arquitectura. |
| `invalid_events` | quarantine | Colector y normalizador, o componente específico responsable según arquitectura. |
| `dedup` | by-source-and-event-id | Colector y normalizador, o componente específico responsable según arquitectura. |
| `max_ingest_latency_seconds` | 60 | Motor SIEM, o componente específico responsable según arquitectura. |
| `inventory_changes` | approved | Gestión del inventario de fuentes, o componente específico responsable según arquitectura. |
| `approver_independent` | True | Gestión del inventario de fuentes, o componente específico responsable según arquitectura. |
| `approval_single_use` | True | Gestión del inventario de fuentes, o componente específico responsable según arquitectura. |
| `approval_ttl_seconds` | 3600 | Gestión del inventario de fuentes, o componente específico responsable según arquitectura. |
| `raw_access` | restricted | Colector y normalizador, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Colector y normalizador, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El colector autentica el origen, valida esquema y reloj, aísla lo inválido y conserva la referencia al original protegida
- **Destino:** El SIEM comprueba cobertura, latencia y duplicados y genera una alerta por fuente ausente; el original se lee solo con el rol de análisis
- **Operación:** confirmar F02 y F10, correlacionar F04, vigilar F06 y F08; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Detectar la pérdida dentro del objetivo definido; no inferir ausencia de amenazas; un evento inválido, sin autenticar o con hora sin zona no entra al SIEM y una baja de fuente sin aprobación válida se rechaza
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V11. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "source_heartbeat": "contextual",
  "raw_retention": "approved",
  "token_fields": "excluded",
  "max_silence_seconds": 900,
  "raw_retention_days": 90,
  "authenticated_sources_only": true,
  "timestamps": "utc-normalized",
  "max_clock_skew_seconds": 300,
  "invalid_events": "quarantine",
  "dedup": "by-source-and-event-id",
  "max_ingest_latency_seconds": 60,
  "inventory_changes": "approved",
  "approver_independent": true,
  "approval_single_use": true,
  "approval_ttl_seconds": 3600,
  "raw_access": "restricted",
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
