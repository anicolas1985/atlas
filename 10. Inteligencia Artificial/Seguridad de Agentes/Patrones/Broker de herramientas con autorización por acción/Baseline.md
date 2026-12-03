# Security baseline — Broker de herramientas con autorización por acción

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `tool_allowlist` | read_ticket | Broker de permisos y aprobación, o componente específico responsable según arquitectura. |
| `max_steps` | lab-10 | Broker de permisos y aprobación, o componente específico responsable según arquitectura. |
| `write_requires` | explicit-approval | Broker de permisos y aprobación, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Broker valida usuario delegado, herramienta, scope, argumentos y presupuesto; no confía en decisión del modelo
- **Destino:** API aplica autorización propia; broker registra resultado y requiere aprobación para efectos significativos
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Denegar antes de invocar API
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "tool_allowlist": "read_ticket",
  "max_steps": "lab-10",
  "write_requires": "explicit-approval"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
