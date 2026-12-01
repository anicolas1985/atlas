# Security baseline — Descubrimiento pasivo y asignación de propietario

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `active_scan` | explicit-authorization | Correlador de exposición, o componente específico responsable según arquitectura. |
| `ownership_check` | required | Correlador de exposición, o componente específico responsable según arquitectura. |
| `scope` | approved | Correlador de exposición, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Analista verifica propiedad y alcance; no ejecuta pruebas activas sobre tercero incierto
- **Destino:** Dueño confirma activo y remediación por proceso autorizado
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Excluir de pruebas activas y registrar incertidumbre
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "active_scan": "explicit-authorization",
  "ownership_check": "required",
  "scope": "approved"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
