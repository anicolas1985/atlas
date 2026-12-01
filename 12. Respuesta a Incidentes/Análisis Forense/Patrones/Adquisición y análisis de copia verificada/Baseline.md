# Security baseline — Adquisición y análisis de copia verificada

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `original` | read-only | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `analysis` | isolated | Custodio de evidencia, o componente específico responsable según arquitectura. |
| `hash` | SHA-256-example | Custodio de evidencia, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Custodio verifica autorización, método, hash y cadena de custodia; protege original
- **Destino:** Analista verifica copia y registra método; revisor reproduce hallazgo
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No afirmar integridad; preservar y documentar discrepancia
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "original": "read-only",
  "analysis": "isolated",
  "hash": "SHA-256-example"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
