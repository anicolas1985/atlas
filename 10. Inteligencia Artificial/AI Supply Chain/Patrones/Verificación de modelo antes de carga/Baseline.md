# Security baseline — Verificación de modelo antes de carga

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `allowed_sources` | explicit | Verificador y sandbox, o componente específico responsable según arquitectura. |
| `unsafe_deserialization` | deny | Verificador y sandbox, o componente específico responsable según arquitectura. |
| `network` | restricted | Verificador y sandbox, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Verificador comprueba hash, origen, licencia y formato; evalúa riesgos antes de carga
- **Destino:** Runtime carga solo artefacto permitido en entorno acotado; formato seguro no garantiza comportamiento seguro
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No cargar modelo
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "allowed_sources": "explicit",
  "unsafe_deserialization": "deny",
  "network": "restricted"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
