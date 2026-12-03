# Security baseline — Bóveda reversible con permiso de destokenización

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `detokenize_role` | separate | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `token_scope` | purpose-defined | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `mapping_access` | restricted | Servicio de tokenización, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Bóveda verifica identidad, propósito y alcance; cifra asociación bajo clave controlada
- **Destino:** Consumidor solo recibe token; destokenización requiere autorización distinta
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Denegar sin devolver asociación
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "detokenize_role": "separate",
  "token_scope": "purpose-defined",
  "mapping_access": "restricted"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
