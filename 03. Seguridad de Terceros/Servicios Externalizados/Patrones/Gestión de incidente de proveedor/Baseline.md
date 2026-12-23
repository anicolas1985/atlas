# Security baseline — Gestión de incidente de proveedor

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `notification_channel` | contractual | Gestor del servicio, o componente específico responsable según arquitectura. |
| `signature` | required | Gestor del servicio, o componente específico responsable según arquitectura. |
| `signature_max_age_seconds` | 300 | Gestor del servicio, o componente específico responsable según arquitectura. |
| `dedup_key` | vendor_id+event_id | Gestor del servicio, o componente específico responsable según arquitectura. |
| `severity_on_repeat` | keep-highest | Gestor del servicio, o componente específico responsable según arquitectura. |
| `vendor_notice_max_hours` | 24 | Gestor del servicio, o componente específico responsable según arquitectura. |
| `escalation_max_minutes` | 60 | SOC y dueño de negocio, o componente específico responsable según arquitectura. |
| `fallback_contact` | required | Registro de contactos, o componente específico responsable según arquitectura. |
| `fallback_verification` | callback-registered | Registro de contactos, o componente específico responsable según arquitectura. |
| `fallback_review_days` | 90 | Registro de contactos, o componente específico responsable según arquitectura. |
| `fallback_edit` | service-owner | Registro de contactos, o componente específico responsable según arquitectura. |
| `notice_access` | need-to-know | SOC y dueño de negocio, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El proveedor, un tercero fuera del límite de confianza, avisa con una firma vigente por el canal del contrato o por un contacto alternativo registrado y confirmado; el gestor comprueba canal, firma, duplicado y plazo contractual
- **Destino:** El SOC acusa y correlaciona y el dueño de negocio valida el impacto; si nadie acusa en el plazo, el ticket sube al dueño de negocio
- **Operación:** confirmar F02 y F08 y correlacionar F04; asegurar acceso mínimo al detalle del aviso y revisar los contactos alternativos dentro del plazo.
- **Fallo de control:** Activar el contacto alternativo registrado, tratar como no verificado lo que llegue por otro canal y registrar la demora; no declarar verificado un aviso sin firma válida
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V05. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "notification_channel": "contractual",
  "signature": "required",
  "signature_max_age_seconds": 300,
  "dedup_key": "vendor_id+event_id",
  "severity_on_repeat": "keep-highest",
  "vendor_notice_max_hours": 24,
  "escalation_max_minutes": 60,
  "fallback_contact": "required",
  "fallback_verification": "callback-registered",
  "fallback_review_days": 90,
  "fallback_edit": "service-owner",
  "notice_access": "need-to-know"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
