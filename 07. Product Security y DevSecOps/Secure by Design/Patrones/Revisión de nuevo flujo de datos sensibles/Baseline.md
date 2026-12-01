# Security baseline — Revisión de nuevo flujo de datos sensibles

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `review_trigger` | new-trust-boundary | Arquitecto de seguridad, o componente específico responsable según arquitectura. |
| `design_evidence` | DFD-and-ADR | Arquitecto de seguridad, o componente específico responsable según arquitectura. |
| `exception` | authorized | Arquitecto de seguridad, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Arquitecto valida destinatario, propósito, flujo, autenticación y minimización antes de construir
- **Destino:** Dueño comprueba que criterios se incorporan al backlog
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No declarar diseño revisado; completar evaluación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "review_trigger": "new-trust-boundary",
  "design_evidence": "DFD-and-ADR",
  "exception": "authorized"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
