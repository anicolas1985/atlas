# Security baseline — Descubrimiento pasivo y asignación de propietario

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `active_scan` | explicit-authorization | Correlador de exposición, o componente específico responsable según arquitectura. |
| `ownership_check` | required | Correlador de exposición, o componente específico responsable según arquitectura. |
| `scope` | approved | Correlador de exposición, o componente específico responsable según arquitectura. |
| `passive_sources` | allowlist | Correlador de exposición, o componente específico responsable según arquitectura. |
| `owner_assignment` | required | Correlador de exposición, o componente específico responsable según arquitectura. |
| `asset_identity` | unique-id | Correlador de exposición, o componente específico responsable según arquitectura. |
| `max_observation_age_days` | 30 | Correlador de exposición, o componente específico responsable según arquitectura. |
| `owner_confirmation` | assigned-owner | Dueño de activo, o componente específico responsable según arquitectura. |
| `closure` | authorized-change | Dueño de activo, o componente específico responsable según arquitectura. |
| `confirmation_deadline_days` | 10 | Plazo de confirmación, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Correlador de exposición, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El analista verifica propiedad, alcance, fuente y fecha de la observación; ninguna prueba activa sale sin la autorización del activo
- **Destino:** El dueño asignado confirma, rechaza o remedia con un cambio autorizado; el registro de solo anexar guarda cada decisión con ocho campos
- **Operación:** confirmar F01, F08 y F10, correlacionar F04 y revisar F07; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Un dominio ajeno, un alcance sin aprobar, una fuente fuera de la lista, una observación vieja o una confirmación de quien no es el dueño se rechazan; un activo sin dueño o un dueño sin respuesta escalan
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V06. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "active_scan": "explicit-authorization",
  "ownership_check": "required",
  "scope": "approved",
  "passive_sources": "allowlist",
  "owner_assignment": "required",
  "asset_identity": "unique-id",
  "max_observation_age_days": 30,
  "owner_confirmation": "assigned-owner",
  "closure": "authorized-change",
  "confirmation_deadline_days": 10,
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
