# Security baseline — Declaración y coordinación de incidente

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `severity_matrix` | approved | Coordinador de incidentes, o componente específico responsable según arquitectura. |
| `decision_log` | required | Coordinador de incidentes, o componente específico responsable según arquitectura. |
| `notification` | jurisdiction-specific | Coordinador de incidentes, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Coordinador confirma alcance, severidad y autoridad de acciones; preserva evidencia
- **Destino:** Equipo acepta tarea y confirma resultado; notificaciones legales por rol competente
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Activar canal alternativo y registrar escalamiento
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "severity_matrix": "approved",
  "decision_log": "required",
  "notification": "jurisdiction-specific"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
