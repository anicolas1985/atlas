# Security baseline — Decisión delegada y registro de autoridad

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `delegation_registry` | required | Mandato y delegaciones, o componente específico responsable según arquitectura. |
| `approval_role` | mandate-defined | Mandato y delegaciones, o componente específico responsable según arquitectura. |
| `review_date` | required | Registro de decisiones, o componente específico responsable según arquitectura. |
| `scope_and_limit` | required | Mandato y delegaciones, o componente específico responsable según arquitectura. |
| `delegation_max_days` | 365 | Mandato y delegaciones, o componente específico responsable según arquitectura. |
| `verify_at_decision` | required | Mandato y delegaciones, o componente específico responsable según arquitectura. |
| `on_registry_failure` | deny | Mandato y delegaciones, o componente específico responsable según arquitectura. |
| `proposer_decider_separation` | required | Comité con mandato, o componente específico responsable según arquitectura. |
| `revocation_effect` | immediate | Mandato y delegaciones, o componente específico responsable según arquitectura. |
| `revoke_on_transfer_days` | 1 | Mandato y delegaciones, o componente específico responsable según arquitectura. |
| `subdelegation` | prohibited | Titular de la autoridad, o componente específico responsable según arquitectura. |
| `reserved_decisions` | critical-risk-acceptance, mandate-change | Mandato y delegaciones, o componente específico responsable según arquitectura. |
| `quorum_min` | 3 | Comité con mandato, o componente específico responsable según arquitectura. |
| `conflict_abstention` | required | Comité con mandato, o componente específico responsable según arquitectura. |
| `decider_auth` | required | Comité con mandato, o componente específico responsable según arquitectura. |
| `grantor_authority` | holder-only | Titular de la autoridad, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El proponente y la secretaría arman el expediente; el titular de la autoridad otorga y revoca las delegaciones; personal informa las bajas y los traslados
- **Destino:** El decisor con mandato y delegación vigente en el momento de decidir, distinto del proponente, con quórum y sin conflicto, deja una decisión con su aprobador y su autoridad en un registro que solo admite anexar
- **Operación:** confirmar F10 al decidir, otorgar y revocar con F08 y F09, aplicar F11 y correlacionar F04; revisar las delegaciones antes de su vencimiento.
- **Fallo de control:** No decidir ni registrar como aprobada; la decisión sigue pendiente y se eleva al titular; sin respuesta del registro no se decide
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "delegation_registry": "required",
  "approval_role": "mandate-defined",
  "review_date": "required",
  "scope_and_limit": "required",
  "delegation_max_days": 365,
  "verify_at_decision": "required",
  "on_registry_failure": "deny",
  "proposer_decider_separation": "required",
  "revocation_effect": "immediate",
  "revoke_on_transfer_days": 1,
  "subdelegation": "prohibited",
  "reserved_decisions": "critical-risk-acceptance, mandate-change",
  "quorum_min": 3,
  "conflict_abstention": "required",
  "decider_auth": "required",
  "grantor_authority": "holder-only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
