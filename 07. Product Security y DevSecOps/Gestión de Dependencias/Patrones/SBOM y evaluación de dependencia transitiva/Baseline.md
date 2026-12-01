# Security baseline — SBOM y evaluación de dependencia transitiva

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `lockfile` | required | Generador SBOM y SCA, o componente específico responsable según arquitectura. |
| `source_allowlist` | explicit | Generador SBOM y SCA, o componente específico responsable según arquitectura. |
| `sbom_scope` | declared | Generador SBOM y SCA, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Generador relaciona versión resuelta y árbol transitivo; SCA correlaciona advisory y contexto
- **Destino:** Gate evalúa política contextual y excepción; desconocido no equivale a no explotable
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Marcar inventario incompleto; no declarar cobertura completa
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "lockfile": "required",
  "source_allowlist": "explicit",
  "sbom_scope": "declared"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
