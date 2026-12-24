# Security baseline — Cobertura de telemetría con denominador verificable

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `window` | approved | Agregador de métricas, o componente específico responsable según arquitectura. |
| `stale_threshold` | contextual | Agregador de métricas, o componente específico responsable según arquitectura. |
| `stale_hours.critical` | 24 | None, o componente específico responsable según arquitectura. |
| `stale_hours.standard` | 168 | None, o componente específico responsable según arquitectura. |
| `deduplicate_by` | asset_id | Agregador de métricas, o componente específico responsable según arquitectura. |
| `denominator_source` | inventory | Agregador de métricas, o componente específico responsable según arquitectura. |
| `reconcile` | required | Agregador de métricas, o componente específico responsable según arquitectura. |
| `inventory_max_age_days` | 7 | Inventario autoritativo, o componente específico responsable según arquitectura. |
| `inventory_publisher_auth` | required | Inventario autoritativo, o componente específico responsable según arquitectura. |
| `exclusion_requires` | reason-owner-expiry | Registro de exclusiones, o componente específico responsable según arquitectura. |
| `exclusion_max_days` | 90 | Registro de exclusiones, o componente específico responsable según arquitectura. |
| `exclusion_approver` | independent | Aprobador de exclusiones y de la métrica, o componente específico responsable según arquitectura. |
| `exclusion_cap_pct` | 10 | Aprobador de exclusiones y de la métrica, o componente específico responsable según arquitectura. |
| `publish_gross_and_net` | True | Tablero ejecutivo, o componente específico responsable según arquitectura. |
| `denominator_change` | approved-versioned | Agregador de métricas, o componente específico responsable según arquitectura. |
| `metric_approver` | independent | Aprobador de exclusiones y de la métrica, o componente específico responsable según arquitectura. |
| `source_auth` | required | Agregador de métricas, o componente específico responsable según arquitectura. |
| `future_tolerance_minutes` | 5 | Agregador de métricas, o componente específico responsable según arquitectura. |
| `unknown_display` | required | Tablero ejecutivo, o componente específico responsable según arquitectura. |
| `response.detail` | reason_code_only | Agregador de métricas, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El responsable del inventario publica el denominador y los colectores envían activos y señales de vida desde fuentes autenticadas; el agregador deduplica asset_id, concilia con el inventario y contrasta población y ventana
- **Destino:** El tablero muestra fecha, faltantes, fuente y las dos cifras con y sin exclusiones; no sustituye desconocidos por cero
- **Operación:** confirmar F02 y F12, revisar F08 a F10 (exclusiones) y correlacionar F04; asegurar acceso mínimo y que el registro solo admita anexar.
- **Fallo de control:** Mostrar cobertura incompleta y no extrapolar al universo; con un inventario vencido, marcar el denominador como vencido
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V05. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "window": "approved",
  "stale_threshold": "contextual",
  "stale_hours.critical": 24,
  "stale_hours.standard": 168,
  "deduplicate_by": "asset_id",
  "denominator_source": "inventory",
  "reconcile": "required",
  "inventory_max_age_days": 7,
  "inventory_publisher_auth": "required",
  "exclusion_requires": "reason-owner-expiry",
  "exclusion_max_days": 90,
  "exclusion_approver": "independent",
  "exclusion_cap_pct": 10,
  "publish_gross_and_net": true,
  "denominator_change": "approved-versioned",
  "metric_approver": "independent",
  "source_auth": "required",
  "future_tolerance_minutes": 5,
  "unknown_display": "required",
  "response.detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
