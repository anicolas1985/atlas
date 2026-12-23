# Security baseline — Laboratorio de hardening con rúbrica

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `network` | isolated | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `egress_attempts` | logged | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `dataset` | synthetic | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `image_verification` | digest | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `rubric` | versioned | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `reproduce_before_accept` | True | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `evaluator_independent` | True | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `learner_auth` | required | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `learner_reference` | pseudonym | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `teardown` | required | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `lab_max_hours` | 8 | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `records_access` | least-privilege | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `records_retention_days` | 365 | Laboratorio aislado, o componente específico responsable según arquitectura. |
| `grade_change` | second-review | Laboratorio aislado, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Instructor verifica aislamiento, origen de la imagen e inexistencia de datos reales
- **Destino:** Evaluador reproduce la prueba en misma versión antes de aceptar y registra la calificación con acceso mínimo
- **Operación:** confirmar los flujos de la arquitectura y correlacionar el evento de decisión; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detener el ejercicio, bloquear la ruta y destruir el laboratorio
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01 y V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "network": "isolated",
  "egress_attempts": "logged",
  "dataset": "synthetic",
  "image_verification": "digest",
  "rubric": "versioned",
  "reproduce_before_accept": true,
  "evaluator_independent": true,
  "learner_auth": "required",
  "learner_reference": "pseudonym",
  "teardown": "required",
  "lab_max_hours": 8,
  "records_access": "least-privilege",
  "records_retention_days": 365,
  "grade_change": "second-review"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
