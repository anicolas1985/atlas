# Security baseline — Tratamiento y aceptación de riesgo residual

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `risk_scale` | approved | Evaluación de riesgo, o componente específico responsable según arquitectura. |
| `acceptance_authority` | delegated | Evaluación de riesgo, o componente específico responsable según arquitectura. |
| `expiry` | mandatory-if-accepted | Evaluación de riesgo, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Evaluador comprueba activo, fuentes, impacto y control existente; no suma escalas ordinales arbitrariamente
- **Destino:** Dueño y autoridad verifican riesgo residual y fecha de expiración
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No cerrar ni marcar aceptado; elevar al nivel competente
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "risk_scale": "approved",
  "acceptance_authority": "delegated",
  "expiry": "mandatory-if-accepted"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
