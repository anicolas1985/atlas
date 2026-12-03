# Security baseline — Evaluación y autorización de caso de uso

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `risk_review` | on-model-or-purpose-change | Evaluador de riesgo y privacidad, o componente específico responsable según arquitectura. |
| `owner` | required | Evaluador de riesgo y privacidad, o componente específico responsable según arquitectura. |
| `high_impact` | human-review | Evaluador de riesgo y privacidad, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Evaluador verifica datos, finalidad, impacto, proveedor, supervisión y alcance
- **Destino:** Dueño verifica condiciones antes de activar; reevalúa cambio material de modelo
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Suspender aprobación para alcance nuevo y evaluar
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "risk_review": "on-model-or-purpose-change",
  "owner": "required",
  "high_impact": "human-review"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
