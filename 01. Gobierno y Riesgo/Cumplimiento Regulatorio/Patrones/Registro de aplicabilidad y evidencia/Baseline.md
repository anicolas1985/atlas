# Security baseline — Registro de aplicabilidad y evidencia

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `source_version_recorded` | True | Registro de requisitos, o componente específico responsable según arquitectura. |
| `scope_required` | True | Registro de requisitos, o componente específico responsable según arquitectura. |
| `decision_date_required` | True | Registro de requisitos, o componente específico responsable según arquitectura. |
| `decided_by_competent_owner` | True | Responsable competente, o componente específico responsable según arquitectura. |
| `justification_required` | True | Responsable competente, o componente específico responsable según arquitectura. |
| `role_source` | registry | Responsable competente, o componente específico responsable según arquitectura. |
| `decider_auth` | required | Responsable competente, o componente específico responsable según arquitectura. |
| `not_applicable_requires_approval` | True | Aprobador independiente, o componente específico responsable según arquitectura. |
| `not_applicable_max_days` | 365 | Aprobador independiente, o componente específico responsable según arquitectura. |
| `approver_distinct` | True | Aprobador independiente, o componente específico responsable según arquitectura. |
| `attester_approver_distinct` | True | Aprobador independiente, o componente específico responsable según arquitectura. |
| `controls_assigned_when_applies` | True | Controles y dueños, o componente específico responsable según arquitectura. |
| `owner_required` | True | Controles y dueños, o componente específico responsable según arquitectura. |
| `catalog_required` | True | Controles y dueños, o componente específico responsable según arquitectura. |
| `evidence_per_control` | True | Controles y dueños, o componente específico responsable según arquitectura. |
| `reference_not_copy` | True | Evidencia referenciada, o componente específico responsable según arquitectura. |
| `evidence_dated` | True | Evidencia referenciada, o componente específico responsable según arquitectura. |
| `evidence_source_required` | True | Evidencia referenciada, o componente específico responsable según arquitectura. |
| `evidence_hash_required` | True | Evidencia referenciada, o componente específico responsable según arquitectura. |
| `hash_algorithm` | sha256 | Evidencia referenciada, o componente específico responsable según arquitectura. |
| `validity_days` | 365 | Evidencia referenciada, o componente específico responsable según arquitectura. |
| `retention_days` | 1825 | Evidencia referenciada, o componente específico responsable según arquitectura. |
| `review_date_required` | True | Responsable competente, o componente específico responsable según arquitectura. |
| `periodic_days` | 180 | Responsable competente, o componente específico responsable según arquitectura. |
| `on_source_change` | True | Responsable competente, o componente específico responsable según arquitectura. |
| `on_source_change_days` | 30 | Responsable competente, o componente específico responsable según arquitectura. |
| `overdue_escalation` | True | Responsable competente, o componente específico responsable según arquitectura. |
| `compliance_claim_allowed` | False | Registro de decisiones, o componente específico responsable según arquitectura. |
| `export_content` | references_and_hashes | Registro de decisiones, o componente específico responsable según arquitectura. |
| `export_scope_limited` | True | Registro de decisiones, o componente específico responsable según arquitectura. |
| `export_access_days` | 30 | Registro de decisiones, o componente específico responsable según arquitectura. |
| `auditor_auth` | required | Registro de decisiones, o componente específico responsable según arquitectura. |
| `finding_action_plan_required` | True | Registro de decisiones, o componente específico responsable según arquitectura. |
| `finding_max_days` | 90 | Registro de decisiones, o componente específico responsable según arquitectura. |
| `finding_close_requires_evidence` | True | Registro de decisiones, o componente específico responsable según arquitectura. |
| `audit_append_only` | True | Registro de decisiones, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** La fuente se registra con su versión y su alcance; el responsable competente decide con justificación; el dueño del control carga la evidencia por referencia con fecha, fuente y hash
- **Destino:** Un aprobador distinto de quien decide o atesta aprueba el «no aplica» y acepta la evidencia; el registro conserva las decisiones y solo admite anexar eventos; el auditor recibe solo referencias, estados y hash de su alcance
- **Operación:** confirmar F02, F08 y F13, atender las revisiones vencidas y las pendientes por un cambio de la norma (F10), conceder el acceso del auditor con vencimiento (F11), registrar los hallazgos con dueño y fecha (F12) y correlacionar F09; ningún estado del registro afirma cumplimiento.
- **Fallo de control:** No declarar cumplimiento; una entrada sin evidencia vigente, con el mapeo incompleto o con la revisión vencida figura como tal; sin aprobación el «no aplica» queda pendiente
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V09. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables. El patrón no emite opinión jurídica.

```json
{
  "source_version_recorded": true,
  "scope_required": true,
  "decision_date_required": true,
  "decided_by_competent_owner": true,
  "justification_required": true,
  "role_source": "registry",
  "decider_auth": "required",
  "not_applicable_requires_approval": true,
  "not_applicable_max_days": 365,
  "approver_distinct": true,
  "attester_approver_distinct": true,
  "controls_assigned_when_applies": true,
  "owner_required": true,
  "catalog_required": true,
  "evidence_per_control": true,
  "reference_not_copy": true,
  "evidence_dated": true,
  "evidence_source_required": true,
  "evidence_hash_required": true,
  "hash_algorithm": "sha256",
  "validity_days": 365,
  "retention_days": 1825,
  "review_date_required": true,
  "periodic_days": 180,
  "on_source_change": true,
  "on_source_change_days": 30,
  "overdue_escalation": true,
  "compliance_claim_allowed": false,
  "export_content": "references_and_hashes",
  "export_scope_limited": true,
  "export_access_days": 30,
  "auditor_auth": "required",
  "finding_action_plan_required": true,
  "finding_max_days": 90,
  "finding_close_requires_evidence": true,
  "audit_append_only": true
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
