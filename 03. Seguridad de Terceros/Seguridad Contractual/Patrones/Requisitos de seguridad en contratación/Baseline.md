# Security baseline — Requisitos de seguridad en contratación

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `notification_deadline` | contract-defined | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `audit_rights` | reviewed | Revisión de cláusulas, o componente específico responsable según arquitectura. |
| `exit_plan` | required-if-critical | Revisión de cláusulas, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Legal valida exigibilidad; seguridad valida cobertura y evidencia técnica
- **Destino:** Compras comprueba versión final y aprobación
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detectar discrepancia y elevar antes de aprobación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "notification_deadline": "contract-defined",
  "audit_rights": "reviewed",
  "exit_plan": "required-if-critical"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
