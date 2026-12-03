# Security baseline — Detección de drift y verificación de cierre

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `scan_scope` | all-authorized-accounts | Evaluador de postura, o componente específico responsable según arquitectura. |
| `missing_data` | unknown | Evaluador de postura, o componente específico responsable según arquitectura. |
| `retest` | required | Evaluador de postura, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Evaluador verifica cuenta, cobertura y baseline aplicable; identifica owner
- **Destino:** Dueño corrige por cambio autorizado; evaluador reconsulta configuración
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No cerrar como verificado hasta recuperar evidencia
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "scan_scope": "all-authorized-accounts",
  "missing_data": "unknown",
  "retest": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
