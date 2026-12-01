# Security baseline — Eliminación por propósito y retención

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante.

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `legal_hold` | honor | Orquestador de retención, o componente específico responsable según arquitectura. |
| `retention` | approved-by-purpose | Orquestador de retención, o componente específico responsable según arquitectura. |
| `deletion_confirmation` | required | Orquestador de retención, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Responsable verifica identidad cuando aplique, base legal, retención y bloqueos legales
- **Destino:** Sistema confirma alcance y resultado; respaldos según política de expiración y restauración
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** No eliminar indebidamente; registrar excepción y responsable
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01/V02. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "legal_hold": "honor",
  "retention": "approved-by-purpose",
  "deletion_confirmation": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
