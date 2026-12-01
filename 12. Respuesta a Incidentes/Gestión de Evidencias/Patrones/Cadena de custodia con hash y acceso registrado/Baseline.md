# Security baseline — Cadena de custodia con hash y acceso registrado

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `access` | case-scoped | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `retention` | legal-and-case | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `legal_hold` | honor | Repositorio de evidencia, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Repositorio valida hash, identidad, caso, clasificación y metadatos
- **Destino:** Receptor verifica hash, permiso y registro; original inmutable según política
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detectar discrepancia y registrar sin alterar original
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "access": "case-scoped",
  "retention": "legal-and-case",
  "legal_hold": "honor"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
