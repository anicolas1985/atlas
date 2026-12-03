# Security baseline — Gestión de incidente de proveedor

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `notification_channel` | contractual | Gestor del servicio, o componente específico responsable según arquitectura. |
| `dedup_key` | event_id | Gestor del servicio, o componente específico responsable según arquitectura. |
| `fallback_contact` | required | Gestor del servicio, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Gestor comprueba proveedor, integridad, duplicado y SLA
- **Destino:** SOC correlaciona y dueño valida impacto; plazo depende de contrato
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Activar canal alternativo documentado y registrar demora
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "notification_channel": "contractual",
  "dedup_key": "event_id",
  "fallback_contact": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
