# Security baseline — DFD y amenazas por límite de confianza

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `method` | STRIDE-or-contextual | Revisión de amenazas, o componente específico responsable según arquitectura. |
| `review_on` | boundary-change | Revisión de amenazas, o componente específico responsable según arquitectura. |
| `coverage` | all-material-flows | Revisión de amenazas, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Revisor comprueba emisor, datos, protocolo, destino y abuso; registra supuestos
- **Destino:** Dueño vincula control con prueba y riesgo residual
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Marcar riesgo sin tratamiento y actualizar prueba
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "method": "STRIDE-or-contextual",
  "review_on": "boundary-change",
  "coverage": "all-material-flows"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
