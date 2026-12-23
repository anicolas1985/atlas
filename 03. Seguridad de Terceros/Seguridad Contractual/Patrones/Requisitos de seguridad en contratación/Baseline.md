# Security baseline — Requisitos de seguridad en contratación

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `notification_deadline` | contract-defined | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `notification_max_hours` | 24 | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `audit_rights` | reviewed | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `exit_plan` | required-if-critical | Expediente de contrato, o componente específico responsable según arquitectura. |
| `subcontracting` | authorization-or-notice | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `data_location` | specified-with-change-notice | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `data_security` | required | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `data_return` | required | Expediente de contrato, o componente específico responsable según arquitectura. |
| `incident_assistance` | required | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `termination_rights` | required | Expediente de contrato, o componente específico responsable según arquitectura. |
| `personnel_notice` | required-if-access | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `final_version_check` | required | Expediente de contrato, o componente específico responsable según arquitectura. |
| `signoff` | legal-security-owner-if-critical | Expediente de contrato, o componente específico responsable según arquitectura. |
| `catalog_deviation` | approved-with-reason | Catálogo de cláusulas, o componente específico responsable según arquitectura. |
| `contract_access` | need-to-know | Expediente de contrato, o componente específico responsable según arquitectura. |
| `catalog_edit` | legal-owner | Catálogo de cláusulas, o componente específico responsable según arquitectura. |
| `review` | on-renewal-or-scope-change | Expediente de contrato, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Seguridad y legal fijan los requisitos a partir de un catálogo de cláusulas; la contrapropuesta del proveedor, un tercero fuera del límite de confianza, entra como una propuesta que se compara con el catálogo
- **Destino:** Compras comprueba la versión final y la aprobación; la firma exige legal y seguridad, y el dueño del servicio si es crítico
- **Operación:** confirmar F02 y F07 y correlacionar F04; revisar los requisitos en cada renovación o cambio de alcance; asegurar acceso mínimo al expediente y al catálogo.
- **Fallo de control:** Señalar el requisito sin cláusula y rechazar el contrato; bloquear la firma si la versión final pierde una cláusula de la matriz; no aceptar una desviación del catálogo sin motivo ni aprobación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V13 y V15. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "notification_deadline": "contract-defined",
  "notification_max_hours": 24,
  "audit_rights": "reviewed",
  "exit_plan": "required-if-critical",
  "subcontracting": "authorization-or-notice",
  "data_location": "specified-with-change-notice",
  "data_security": "required",
  "data_return": "required",
  "incident_assistance": "required",
  "termination_rights": "required",
  "personnel_notice": "required-if-access",
  "final_version_check": "required",
  "signoff": "legal-security-owner-if-critical",
  "catalog_deviation": "approved-with-reason",
  "contract_access": "need-to-know",
  "catalog_edit": "legal-owner",
  "review": "on-renewal-or-scope-change"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
