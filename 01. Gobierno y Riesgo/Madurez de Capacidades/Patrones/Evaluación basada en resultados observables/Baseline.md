# Security baseline — Evaluación basada en resultados observables

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `rubric_version` | required | Evaluador independiente, o componente específico responsable según arquitectura. |
| `rubric_change_approval` | committee | Comité de madurez, o componente específico responsable según arquitectura. |
| `sample_scope` | declared | Evaluador independiente, o componente específico responsable según arquitectura. |
| `sample_lock` | after-start | Evaluador independiente, o componente específico responsable según arquitectura. |
| `sample_chosen_by` | evaluator | Evaluador independiente, o componente específico responsable según arquitectura. |
| `missing_evidence` | not-demonstrated | Registro de brechas, o componente específico responsable según arquitectura. |
| `evidence_layers` | required | Evidencias protegidas, o componente específico responsable según arquitectura. |
| `evidence_integrity` | hash-at-upload | Evidencias protegidas, o componente específico responsable según arquitectura. |
| `sensitive_evidence` | by-reference | Evidencias protegidas, o componente específico responsable según arquitectura. |
| `level_cap` | weakest-layer | Evaluador independiente, o componente específico responsable según arquitectura. |
| `assessor_independence` | independent | Evaluador independiente, o componente específico responsable según arquitectura. |
| `claimant_auth` | required | Evaluador independiente, o componente específico responsable según arquitectura. |
| `approver_separation` | required | Revisor y aprobador del nivel, o componente específico responsable según arquitectura. |
| `approver_auth` | required | Revisor y aprobador del nivel, o componente específico responsable según arquitectura. |
| `level_change` | new-evidence-only | Revisor y aprobador del nivel, o componente específico responsable según arquitectura. |
| `level_evidence_refs` | required | Registro de brechas, o componente específico responsable según arquitectura. |
| `gap_requires` | owner-and-due-date | Registro de brechas, o componente específico responsable según arquitectura. |
| `level_validity_days` | 365 | Registro de brechas, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El dueño de la capacidad afirma un nivel con evidencia separada por capa; el evaluador independiente distingue diseño, implantación y resultado operativo con una rúbrica versionada y una muestra que él elige
- **Destino:** Un revisor distinto del evaluador aprueba el nivel con la evidencia y la rúbrica a la vista; las brechas quedan con dueño y plazo
- **Operación:** confirmar F02 y F08, programar F11 y correlacionar F04; asegurar acceso mínimo y protección de la evidencia, y que el registro solo admita anexar.
- **Fallo de control:** No asignar nivel operativo; lo no demostrado queda como brecha y un nivel vencido vuelve a evaluación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "rubric_version": "required",
  "rubric_change_approval": "committee",
  "sample_scope": "declared",
  "sample_lock": "after-start",
  "sample_chosen_by": "evaluator",
  "missing_evidence": "not-demonstrated",
  "evidence_layers": "required",
  "evidence_integrity": "hash-at-upload",
  "sensitive_evidence": "by-reference",
  "level_cap": "weakest-layer",
  "assessor_independence": "independent",
  "claimant_auth": "required",
  "approver_separation": "required",
  "approver_auth": "required",
  "level_change": "new-evidence-only",
  "level_evidence_refs": "required",
  "gap_requires": "owner-and-due-date",
  "level_validity_days": 365
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
