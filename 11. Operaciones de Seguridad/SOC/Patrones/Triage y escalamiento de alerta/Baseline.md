# Security baseline — Triage y escalamiento de alerta

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `priority_levels` | ['P1', 'P2', 'P3', 'P4'] | Cola de triage, o componente específico responsable según arquitectura. |
| `classify_by` | ['impact', 'confidence'] | Cola de triage, o componente específico responsable según arquitectura. |
| `enrich_before_triage` | True | Cola de triage, o componente específico responsable según arquitectura. |
| `unassigned_alert_allowed` | False | Cola de triage, o componente específico responsable según arquitectura. |
| `alert_validation` | registered-sources-only | Cola de triage, o componente específico responsable según arquitectura. |
| `dedup` | per-rule-asset-window | Cola de triage, o componente específico responsable según arquitectura. |
| `dedup_window_seconds` | 600 | Cola de triage, o componente específico responsable según arquitectura. |
| `priority_downgrade` | justified-and-approved | Cola de triage, o componente específico responsable según arquitectura. |
| `incident_criteria` | defined | Escalamiento, o componente específico responsable según arquitectura. |
| `p1_minutes` | 15 | Cola de triage, o componente específico responsable según arquitectura. |
| `p2_minutes` | 60 | Cola de triage, o componente específico responsable según arquitectura. |
| `p3_minutes` | 480 | Cola de triage, o componente específico responsable según arquitectura. |
| `p4_minutes` | 1440 | Cola de triage, o componente específico responsable según arquitectura. |
| `auto_escalate_on_breach` | True | Escalamiento, o componente específico responsable según arquitectura. |
| `escalation_idempotent` | True | Escalamiento, o componente específico responsable según arquitectura. |
| `oncall_required` | True | Escalamiento, o componente específico responsable según arquitectura. |
| `named_owner_required` | True | Escalamiento, o componente específico responsable según arquitectura. |
| `p1_notify_management` | True | Escalamiento, o componente específico responsable según arquitectura. |
| `p1_notify_minutes` | 30 | Escalamiento, o componente específico responsable según arquitectura. |
| `p1_notify_channel` | agreed | Escalamiento, o componente específico responsable según arquitectura. |
| `approver_independent` | True | Cola de triage, o componente específico responsable según arquitectura. |
| `approval_single_use` | True | Cola de triage, o componente específico responsable según arquitectura. |
| `approval_ttl_seconds` | 3600 | Cola de triage, o componente específico responsable según arquitectura. |
| `reason_required` | True | Registro de casos, o componente específico responsable según arquitectura. |
| `false_positive_feedback_to_detection` | True | Registro de casos, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** La cola valida la alerta como dato no confiable, la enriquece, la clasifica y le asigna dueño y plazo
- **Destino:** El escalamiento nombra a una persona de guardia, avisa una vez por nivel, notifica los P1 y deja cada decisión registrada
- **Operación:** confirmar F01 y F03, vigilar F04 y F07, correlacionar F05; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Una alerta de una fuente no registrada o incompleta se rechaza; una prioridad no se baja sin aprobación válida; un cierre sin motivo se rechaza
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V03 y V04. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "priority_levels": [
    "P1",
    "P2",
    "P3",
    "P4"
  ],
  "classify_by": [
    "impact",
    "confidence"
  ],
  "enrich_before_triage": true,
  "unassigned_alert_allowed": false,
  "alert_validation": "registered-sources-only",
  "dedup": "per-rule-asset-window",
  "dedup_window_seconds": 600,
  "priority_downgrade": "justified-and-approved",
  "incident_criteria": "defined",
  "p1_minutes": 15,
  "p2_minutes": 60,
  "p3_minutes": 480,
  "p4_minutes": 1440,
  "auto_escalate_on_breach": true,
  "escalation_idempotent": true,
  "oncall_required": true,
  "named_owner_required": true,
  "p1_notify_management": true,
  "p1_notify_minutes": 30,
  "p1_notify_channel": "agreed",
  "approver_independent": true,
  "approval_single_use": true,
  "approval_ttl_seconds": 3600,
  "reason_required": true,
  "false_positive_feedback_to_detection": true
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
