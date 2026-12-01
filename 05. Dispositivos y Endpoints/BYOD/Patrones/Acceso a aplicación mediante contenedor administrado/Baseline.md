# Security baseline — Acceso a aplicación mediante contenedor administrado

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `device_scope` | app-only | Broker y gestión de app, o componente específico responsable según arquitectura. |
| `personal_data_collection` | minimized | Broker y gestión de app, o componente específico responsable según arquitectura. |
| `selective_wipe` | managed-data-only | Broker y gestión de app, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Broker verifica app autorizada y postura mínima; no recolecta datos personales innecesarios
- **Destino:** Aplicación aplica clasificación y restringe exportación según política
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Retirar datos administrados y acceso, sin borrar datos personales
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "device_scope": "app-only",
  "personal_data_collection": "minimized",
  "selective_wipe": "managed-data-only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
