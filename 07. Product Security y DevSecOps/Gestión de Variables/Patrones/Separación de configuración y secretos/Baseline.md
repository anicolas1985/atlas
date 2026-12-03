# Security baseline — Separación de configuración y secretos

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `secrets_in_config` | deny | Pipeline de configuración, o componente específico responsable según arquitectura. |
| `environment_scope` | explicit | Pipeline de configuración, o componente específico responsable según arquitectura. |
| `log_values` | allowlist | Pipeline de configuración, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Pipeline verifica clasificación, esquema y scope; bloquea material secreto en este canal
- **Destino:** Workload valida tipo y presencia; recupera secreto por canal independiente
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detener promoción y registrar referencia sin revelar valor
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "secrets_in_config": "deny",
  "environment_scope": "explicit",
  "log_values": "allowlist"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
