# Security baseline — DLP por clasificación en canal de salida

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `restricted_external` | deny-in-lab | Punto de control DLP, o componente específico responsable según arquitectura. |
| `exceptions` | owner-authorized | Punto de control DLP, o componente específico responsable según arquitectura. |
| `content_retention` | minimized | Punto de control DLP, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** DLP comprueba etiqueta, destino, regla y excepción; inspección mínima según propósito
- **Destino:** Canal aplica bloqueo y genera evidencia sin contenido completo
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Impedir transferencia y registrar evento sin datos sensibles
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "restricted_external": "deny-in-lab",
  "exceptions": "owner-authorized",
  "content_retention": "minimized"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
