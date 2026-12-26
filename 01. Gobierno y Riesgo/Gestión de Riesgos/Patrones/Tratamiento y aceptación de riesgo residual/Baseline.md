# Security baseline — Tratamiento y aceptación de riesgo residual

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `scale` | approved | Evaluación de riesgo, o componente específico responsable según arquitectura. |
| `scale_per_assessment` | single | Evaluación de riesgo, o componente específico responsable según arquitectura. |
| `owner` | required | Evaluación de riesgo, o componente específico responsable según arquitectura. |
| `severity_source` | asset-criticality | Evaluación de riesgo, o componente específico responsable según arquitectura. |
| `acceptance_authority` | delegated | Autoridad de aceptación, o componente específico responsable según arquitectura. |
| `approver_auth` | required | Autoridad de aceptación, o componente específico responsable según arquitectura. |
| `separation_of_duties` | required | Autoridad de aceptación, o componente específico responsable según arquitectura. |
| `acceptance_justification` | required | Registro y tratamiento, o componente específico responsable según arquitectura. |
| `expiry` | mandatory-if-accepted | Registro y tratamiento, o componente específico responsable según arquitectura. |
| `max_acceptance_days` | 180 | Registro y tratamiento, o componente específico responsable según arquitectura. |
| `on_expiry` | reopen | Registro y tratamiento, o componente específico responsable según arquitectura. |
| `expiry_notice_days` | 30 | Alerta de expiración, o componente específico responsable según arquitectura. |
| `reassess_on_change` | required | Registro y tratamiento, o componente específico responsable según arquitectura. |
| `delegation` | registered-and-current | Autoridad de aceptación, o componente específico responsable según arquitectura. |
| `delegation_issuer` | risk-executive | Registro de delegaciones, o componente específico responsable según arquitectura. |
| `delegation_max_days` | 365 | Registro de delegaciones, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El dueño del servicio describe el escenario sobre un activo del inventario; el evaluador lo mide con una escala aprobada y la severidad sale del inventario
- **Destino:** La autoridad con delegación vigente para esa severidad, distinta de quien pidió la aceptación, la acepta con justificación y fecha de expiración
- **Operación:** confirmar F07 y F02, programar F08 y correlacionar F04; asegurar que el registro solo admita anexar y revisar las delegaciones antes de su vencimiento.
- **Fallo de control:** No aceptar ni marcar aceptado; el riesgo sigue por tratar y se eleva al nivel competente; una aceptación vencida vuelve a evaluación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "scale": "approved",
  "scale_per_assessment": "single",
  "owner": "required",
  "severity_source": "asset-criticality",
  "acceptance_authority": "delegated",
  "approver_auth": "required",
  "separation_of_duties": "required",
  "acceptance_justification": "required",
  "expiry": "mandatory-if-accepted",
  "max_acceptance_days": 180,
  "on_expiry": "reopen",
  "expiry_notice_days": 30,
  "reassess_on_change": "required",
  "delegation": "registered-and-current",
  "delegation_issuer": "risk-executive",
  "delegation_max_days": 365
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
