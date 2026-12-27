# Security baseline — Restauración ordenada por dependencias

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `mode` | controlled | Orquestador DR, o componente específico responsable según arquitectura. |
| `graph_versioned` | True | Orquestador DR, o componente específico responsable según arquitectura. |
| `tiers` | ['identity', 'network', 'data', 'application'] | Orquestador DR, o componente específico responsable según arquitectura. |
| `cycles_allowed` | False | Orquestador DR, o componente específico responsable según arquitectura. |
| `verify_integrity_before_restore` | True | Orquestador DR, o componente específico responsable según arquitectura. |
| `fallback_to_previous_verified` | True | Orquestador DR, o componente específico responsable según arquitectura. |
| `keys_location` | outside-restore-cycle | Inventario y copias, o componente específico responsable según arquitectura. |
| `isolated` | True | Entorno alterno aislado, o componente específico responsable según arquitectura. |
| `production_credentials_allowed` | False | Entorno alterno aislado, o componente específico responsable según arquitectura. |
| `scope` | alternate-env-only | Credencial de recuperación, o componente específico responsable según arquitectura. |
| `ttl_minutes` | 60 | Credencial de recuperación, o componente específico responsable según arquitectura. |
| `requires_health_check` | True | Orquestador DR, o componente específico responsable según arquitectura. |
| `requires_identity_dependency_ok` | True | Orquestador DR, o componente específico responsable según arquitectura. |
| `measure_rto_rpo` | True | Orquestador DR, o componente específico responsable según arquitectura. |
| `source` | BIA-approved | Orquestador DR, o componente específico responsable según arquitectura. |
| `rto_minutes` | 120 | Orquestador DR, o componente específico responsable según arquitectura. |
| `rpo_minutes` | 60 | Orquestador DR, o componente específico responsable según arquitectura. |
| `layer_limit_minutes` | 45 | Orquestador DR, o componente específico responsable según arquitectura. |
| `on_exceed` | escalate | Orquestador DR, o componente específico responsable según arquitectura. |
| `approval_required` | True | Orquestador DR, o componente específico responsable según arquitectura. |
| `approver` | distinct-authenticated | Orquestador DR, o componente específico responsable según arquitectura. |
| `divergence_check` | True | Orquestador DR, o componente específico responsable según arquitectura. |
| `offsite_copy` | True | Orquestador DR, o componente específico responsable según arquitectura. |
| `full_restore_per_year_min` | 1 | Orquestador DR, o componente específico responsable según arquitectura. |
| `partial_restore_per_quarter_min` | 1 | Orquestador DR, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El orquestador verifica la huella de integridad, el grafo, la clave de la copia y la capacidad, y restaura con una credencial acotada al entorno alterno
- **Destino:** El dueño verifica la funcionalidad, la integridad y el tiempo real; el orquestador mide RTO y RPO y el regreso a producción lo aprueba otra persona
- **Operación:** confirmar F02 y F10 y correlacionar F04; asegurar acceso mínimo, protección de la credencial de recuperación y de la evidencia.
- **Fallo de control:** No declarar servicio recuperado; corregir la dependencia, la copia o la clave y repetir la prueba; una capa sobre su tope escala a una persona
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02, V03 y V07. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "mode": "controlled",
  "graph_versioned": true,
  "tiers": [
    "identity",
    "network",
    "data",
    "application"
  ],
  "cycles_allowed": false,
  "verify_integrity_before_restore": true,
  "fallback_to_previous_verified": true,
  "keys_location": "outside-restore-cycle",
  "isolated": true,
  "production_credentials_allowed": false,
  "scope": "alternate-env-only",
  "ttl_minutes": 60,
  "requires_health_check": true,
  "requires_identity_dependency_ok": true,
  "measure_rto_rpo": true,
  "source": "BIA-approved",
  "rto_minutes": 120,
  "rpo_minutes": 60,
  "layer_limit_minutes": 45,
  "on_exceed": "escalate",
  "approval_required": true,
  "approver": "distinct-authenticated",
  "divergence_check": true,
  "offsite_copy": true,
  "full_restore_per_year_min": 1,
  "partial_restore_per_quarter_min": 1
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
