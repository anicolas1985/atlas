# Security baseline — Mapa de dependencia y concentración

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `dependency_depth` | include-subprocessors | Motor de relaciones, o componente específico responsable según arquitectura. |
| `review` | on-change | Gestión de riesgos, o componente específico responsable según arquitectura. |
| `map_max_age_days` | 90 | Gestión de riesgos, o componente específico responsable según arquitectura. |
| `alternative_evidence` | required | Gestión de riesgos, o componente específico responsable según arquitectura. |
| `alternative_test_max_days` | 365 | Gestión de riesgos, o componente específico responsable según arquitectura. |
| `alternative_independent` | required | Gestión de riesgos, o componente específico responsable según arquitectura. |
| `canonical_platform_id` | required | Motor de relaciones, o componente específico responsable según arquitectura. |
| `concentration_max_critical_services` | 1 | Motor de relaciones, o componente específico responsable según arquitectura. |
| `concentration_acceptance_max_days` | 180 | Gestión de riesgos, o componente específico responsable según arquitectura. |
| `owner_per_dependency` | required | Motor de relaciones, o componente específico responsable según arquitectura. |
| `relation_source` | record-origin | Motor de relaciones, o componente específico responsable según arquitectura. |
| `map_access` | need-to-know | Motor de relaciones, o componente específico responsable según arquitectura. |
| `inventory_edit` | service-owner | Inventario contractual, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El inventario contractual y la declaración de subencargados del proveedor, un tercero fuera del límite de confianza; el motor verifica identificadores, relaciones, subencargados, propietario y origen de cada relación y no asume independencia
- **Destino:** Gestión de riesgos: el dueño confirma la dependencia y la recuperabilidad; una concentración se acepta solo con motivo, responsable y vencimiento
- **Operación:** confirmar F02 y F11 y correlacionar F04; revisar el mapa ante cambios y dentro de su antigüedad máxima; asegurar acceso mínimo al mapa y al inventario.
- **Fallo de control:** Mostrar la concentración común y no contarla como redundancia independiente; una alternativa sin prueba vigente o sobre la misma plataforma no cuenta; no declarar verificada una relación solo declarada
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V05 y V06. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "dependency_depth": "include-subprocessors",
  "review": "on-change",
  "map_max_age_days": 90,
  "alternative_evidence": "required",
  "alternative_test_max_days": 365,
  "alternative_independent": "required",
  "canonical_platform_id": "required",
  "concentration_max_critical_services": 1,
  "concentration_acceptance_max_days": 180,
  "owner_per_dependency": "required",
  "relation_source": "record-origin",
  "map_access": "need-to-know",
  "inventory_edit": "service-owner"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
