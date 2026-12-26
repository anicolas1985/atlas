# Security baseline — Etiquetado y control de transferencia

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `label_authority` | data-owner | Motor de clasificación, o componente específico responsable según arquitectura. |
| `unknown_label` | review | Motor de clasificación, o componente específico responsable según arquitectura. |
| `external_transfer` | policy-based | Punto de salida, o componente específico responsable según arquitectura. |
| `label_values` | approved-taxonomy | Motor de clasificación, o componente específico responsable según arquitectura. |
| `downgrade` | second-person-approved | Motor de clasificación, o componente específico responsable según arquitectura. |
| `destinations` | approved-list | Punto de salida, o componente específico responsable según arquitectura. |
| `exception_authority` | owner-distinct-from-requester | Excepción aprobada, o componente específico responsable según arquitectura. |
| `exception_max_days` | 30 | Excepción aprobada, o componente específico responsable según arquitectura. |
| `policy_change` | approved-and-logged | Administración de la política, o componente específico responsable según arquitectura. |
| `on_catalog_failure` | fail-closed | Punto de salida, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Motor de clasificación, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El dueño asigna una etiqueta de la taxonomía aprobada; una baja la aprueba una segunda persona; un dato sin etiqueta queda en revisión
- **Destino:** El punto de salida decide con la etiqueta, el destino aprobado y la excepción vigente, con dueño y vencimiento; la evidencia lleva dataset, etiqueta y destino
- **Operación:** confirmar F05, F01 y F02, revisar las excepciones antes de su vencimiento (F07), aprobar los cambios de política (F08) y correlacionar F04; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Si el catálogo o el motor no se pueden verificar, no se transfiere; lo no verificable queda retenido hasta revisarlo
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "label_authority": "data-owner",
  "unknown_label": "review",
  "external_transfer": "policy-based",
  "label_values": "approved-taxonomy",
  "downgrade": "second-person-approved",
  "destinations": "approved-list",
  "exception_authority": "owner-distinct-from-requester",
  "exception_max_days": 30,
  "policy_change": "approved-and-logged",
  "on_catalog_failure": "fail-closed",
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
