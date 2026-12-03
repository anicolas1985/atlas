# Security baseline — Cobertura de telemetría con denominador verificable

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `window` | approved | Agregador de métricas, o componente específico responsable según arquitectura. |
| `stale_threshold` | contextual | Agregador de métricas, o componente específico responsable según arquitectura. |
| `deduplicate_by` | asset_id | Agregador de métricas, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Agregador deduplica asset_id y contrasta población y ventana
- **Destino:** Tablero muestra fecha, faltantes y fuente; no sustituye desconocidos por cero
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Mostrar cobertura incompleta y no extrapolar al universo
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "window": "approved",
  "stale_threshold": "contextual",
  "deduplicate_by": "asset_id"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
