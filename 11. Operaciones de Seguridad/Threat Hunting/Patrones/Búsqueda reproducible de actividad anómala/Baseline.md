# Security baseline — Búsqueda reproducible de actividad anómala

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `query_access` | read-only | Analista de hunting, o componente específico responsable según arquitectura. |
| `dataset_scope` | authorized | Analista de hunting, o componente específico responsable según arquitectura. |
| `missing_sources` | inconclusive | Analista de hunting, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Analista verifica cobertura, calidad, ventana y autorización; documenta consulta y supuestos
- **Destino:** Revisor reproduce consulta sobre mismo conjunto; no confunde falta de eventos con seguridad
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Resultado inconcluso, no declarar hipótesis refutada
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "query_access": "read-only",
  "dataset_scope": "authorized",
  "missing_sources": "inconclusive"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
