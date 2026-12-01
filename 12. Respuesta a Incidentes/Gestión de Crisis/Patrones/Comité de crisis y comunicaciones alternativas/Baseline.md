# Security baseline — Comité de crisis y comunicaciones alternativas

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `activation` | approved-criteria | Comité de crisis, o componente específico responsable según arquitectura. |
| `alternate_channel` | required | Comité de crisis, o componente específico responsable según arquitectura. |
| `external_message` | authorized | Comité de crisis, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Comité verifica criterios de activación, roles y autoridad; legal valida mensajes cuando aplica
- **Destino:** Canal confirma destinatarios y recepción; registrar versión del mensaje
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Activar canal alternativo y comprobar recepción
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "activation": "approved-criteria",
  "alternate_channel": "required",
  "external_message": "authorized"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
