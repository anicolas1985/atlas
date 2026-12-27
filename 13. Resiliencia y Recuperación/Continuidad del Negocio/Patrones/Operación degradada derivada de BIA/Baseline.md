# Security baseline — Operación degradada derivada de BIA

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `rto` | approved-by-BIA | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `dependencies` | identified-in-BIA | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `fallback` | exercised | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `exercise_max_age_months` | 12 | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `bia_review_months` | 12 | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `log` | required | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `declarant` | process-owner | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `authority` | designated-with-successor | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `criterion` | expected-outage-exceeds-rto | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `scope` | minimum-operations | Equipo de operación, o componente específico responsable según arquitectura. |
| `alternative_controls` | required | Equipo de operación, o componente específico responsable según arquitectura. |
| `on_exceed` | escalate | Equipo de operación, o componente específico responsable según arquitectura. |
| `integrity` | approved-version | Coordinador de continuidad, o componente específico responsable según arquitectura. |
| `reconciliation` | required | Equipo de operación, o componente específico responsable según arquitectura. |
| `approval` | process-owner-distinct | Equipo de operación, o componente específico responsable según arquitectura. |
| `approval_single_use` | True | Equipo de operación, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El coordinador verifica que el análisis esté aprobado y vigente, que la dependencia figure en él, que declare el dueño, que la autoridad designada autorice y que el procedimiento sea la versión aprobada y ejercitada
- **Destino:** El equipo opera solo la operación mínima con control alternativo, anota cada transacción y no pasa del MTD sin escalar; el cierre exige conciliación y la aprobación del dueño
- **Operación:** confirmar F08, F02 y F11 y correlacionar F04; asegurar acceso mínimo, protección del registro manual y de la evidencia.
- **Fallo de control:** No activar el modo degradado ni cerrarlo; corregir el análisis, el procedimiento o la autoridad y repetir la prueba; un modo degradado sobre su tope escala a una persona
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "rto": "approved-by-BIA",
  "dependencies": "identified-in-BIA",
  "fallback": "exercised",
  "exercise_max_age_months": 12,
  "bia_review_months": 12,
  "log": "required",
  "declarant": "process-owner",
  "authority": "designated-with-successor",
  "criterion": "expected-outage-exceeds-rto",
  "scope": "minimum-operations",
  "alternative_controls": "required",
  "on_exceed": "escalate",
  "integrity": "approved-version",
  "reconciliation": "required",
  "approval": "process-owner-distinct",
  "approval_single_use": true
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
