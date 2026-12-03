# Security baseline — Promoción de release por evidencia

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `required_checks` | contextual | Pipeline y motor de política, o componente específico responsable según arquitectura. |
| `promotion_by` | digest | Pipeline y motor de política, o componente específico responsable según arquitectura. |
| `exception_expiry` | required | Pipeline y motor de política, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Pipeline verifica identidad, digest, resultados requeridos y excepciones vigentes
- **Destino:** Deployer verifica que digest promovido coincide con evaluado
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No promover; mismatch de digest
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "required_checks": "contextual",
  "promotion_by": "digest",
  "exception_expiry": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
