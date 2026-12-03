# Security baseline — Verificación de provenance de build

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `builder_allowlist` | explicit | Registro y verificador de provenance, o componente específico responsable según arquitectura. |
| `provenance_required` | true | Registro y verificador de provenance, o componente específico responsable según arquitectura. |
| `digest_match` | required | Registro y verificador de provenance, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Verificador comprueba firma, identidad de builder, sujeto y procedencia esperada
- **Destino:** Deployer solo usa digest comprobado; no confía en tag mutable
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Rechazar promoción
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "builder_allowlist": "explicit",
  "provenance_required": "true",
  "digest_match": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
