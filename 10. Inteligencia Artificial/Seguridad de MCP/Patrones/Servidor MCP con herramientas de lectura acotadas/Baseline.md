# Security baseline — Servidor MCP con herramientas de lectura acotadas

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `server_allowlist` | explicit | Servidor MCP y broker, o componente específico responsable según arquitectura. |
| `tool_scope` | read-only | Servidor MCP y broker, o componente específico responsable según arquitectura. |
| `resource_scope` | approved-folder | Servidor MCP y broker, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Cliente verifica servidor autorizado; servidor valida esquema, identidad y scope por recurso; no pasar tokens de otros servicios sin control
- **Destino:** Repositorio aplica ACL y devuelve datos no confiables como contenido, no instrucciones
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Denegar antes de acceso y no expandir scope
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "server_allowlist": "explicit",
  "tool_scope": "read-only",
  "resource_scope": "approved-folder"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
