# Security baseline — Revisión de diseño mediante ADR

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `adr_state` | proposed-approved-superseded | Registro ADR, o componente específico responsable según arquitectura. |
| `review_trigger` | trust-boundary-change | Revisión de seguridad, o componente específico responsable según arquitectura. |
| `approval` | required | Aprobador con mandato, o componente específico responsable según arquitectura. |
| `review_triggers` | trust-boundary-change, sensitive-data, identity-change, critical-dependency | Revisión de seguridad, o componente específico responsable según arquitectura. |
| `immutable_when_approved` | True | Registro ADR, o componente específico responsable según arquitectura. |
| `required_sections` | context, decision, alternatives, consequences, residual_risk, threats | Revisión de seguridad, o componente específico responsable según arquitectura. |
| `min_alternatives` | 2 | Revisión de seguridad, o componente específico responsable según arquitectura. |
| `reviewer_independence` | required | Revisión de seguridad, o componente específico responsable según arquitectura. |
| `threat_model_link` | required | Revisión de seguridad, o componente específico responsable según arquitectura. |
| `review_date` | required | Aprobador con mandato, o componente específico responsable según arquitectura. |
| `review_max_days` | 365 | Aprobador con mandato, o componente específico responsable según arquitectura. |
| `supersede_link` | bidirectional | Registro ADR, o componente específico responsable según arquitectura. |
| `traceability` | required | Verificación de CI, o componente específico responsable según arquitectura. |
| `on_check_failure` | deny | Verificación de CI, o componente específico responsable según arquitectura. |
| `waiver_requires_expiry` | True | Aprobador con mandato, o componente específico responsable según arquitectura. |
| `waiver_max_days` | 90 | Aprobador con mandato, o componente específico responsable según arquitectura. |
| `waiver_approver_distinct` | True | Aprobador con mandato, o componente específico responsable según arquitectura. |
| `retroactive_max_days` | 15 | Aprobador con mandato, o componente específico responsable según arquitectura. |
| `decider_auth` | required | Aprobador con mandato, o componente específico responsable según arquitectura. |
| `role_source` | registry | Aprobador con mandato, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El equipo propone el cambio con su ADR, su DFD y el modelo de amenazas; la verificación de CI comprueba que el cambio con disparador cite un ADR aprobado y vigente
- **Destino:** Un revisor que no participó en el diseño revisa; un aprobador con mandato, distinto del autor, aprueba; el registro conserva las decisiones reemplazadas y solo admite anexar eventos
- **Operación:** confirmar F02, F10 y F12, conceder excepciones con F08 y F09, fijar el plazo de un cambio urgente con F13 y correlacionar F04; revisar los ADR antes de su fecha de revisión.
- **Fallo de control:** No declarar diseño aprobado; exigir actualización del DFD y del ADR; sin respuesta de la verificación no se integra
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V10. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "adr_state": "proposed-approved-superseded",
  "review_trigger": "trust-boundary-change",
  "approval": "required",
  "review_triggers": "trust-boundary-change, sensitive-data, identity-change, critical-dependency",
  "immutable_when_approved": true,
  "required_sections": "context, decision, alternatives, consequences, residual_risk, threats",
  "min_alternatives": 2,
  "reviewer_independence": "required",
  "threat_model_link": "required",
  "review_date": "required",
  "review_max_days": 365,
  "supersede_link": "bidirectional",
  "traceability": "required",
  "on_check_failure": "deny",
  "waiver_requires_expiry": true,
  "waiver_max_days": 90,
  "waiver_approver_distinct": true,
  "retroactive_max_days": 15,
  "decider_auth": "required",
  "role_source": "registry"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
