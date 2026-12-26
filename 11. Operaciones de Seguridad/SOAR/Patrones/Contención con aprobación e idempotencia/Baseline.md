# Security baseline — Contención con aprobación e idempotencia

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `idempotency_key` | case-action-asset | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `impact_approval` | required | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `timeout` | contextual | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `timeout_seconds` | 30 | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `max_retries` | 3 | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `approver` | distinct-authenticated | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `approval_binding` | action-asset-expiring | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `approval_ttl_minutes` | 15 | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `scope` | allowlist | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `connector_scope` | isolate-release-only | Consola EDR, o componente específico responsable según arquitectura. |
| `credential` | short-lived | Consola EDR, o componente específico responsable según arquitectura. |
| `webhook_auth` | signed | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `rollback` | required | Consola EDR, o componente específico responsable según arquitectura. |
| `containment_ttl_hours` | 24 | Consola EDR, o componente específico responsable según arquitectura. |
| `kill_switch` | available | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `confirm_result` | required | Consola EDR, o componente específico responsable según arquitectura. |
| `idempotency_pending` | register-on-accept | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `idempotency_lifecycle` | release-on-reversal | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `approval_use` | single-use | Orquestador SOAR, o componente específico responsable según arquitectura. |
| `release_auth` | authenticated-role | Consola EDR, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Orquestador SOAR, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El orquestador verifica la firma, el activo, el alcance, la aprobación según el impacto (de otra persona, atada a la acción y vigente) y los duplicados, y actúa con una credencial mínima y efímera
- **Destino:** La consola EDR aplica la acción y confirma el estado; la contención vence a las 24 horas si nadie la renueva y se puede revertir; el registro recibe la decisión, la acción, el activo y el aprobador
- **Operación:** confirmar F01, F08 y F02, correlacionar F04 y probar la reversión (F07); asegurar acceso mínimo, protección de la credencial y un analista que pueda detener la automatización.
- **Fallo de control:** Un webhook sin firma, repetido, sin aprobación válida o sobre un activo fuera de alcance no actúa; un EDR sin respuesta o sin confirmación deja la acción pendiente, nunca contenida
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02, V10, V15 y V16. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "idempotency_key": "case-action-asset",
  "impact_approval": "required",
  "timeout": "contextual",
  "timeout_seconds": 30,
  "max_retries": 3,
  "approver": "distinct-authenticated",
  "approval_binding": "action-asset-expiring",
  "approval_ttl_minutes": 15,
  "scope": "allowlist",
  "connector_scope": "isolate-release-only",
  "credential": "short-lived",
  "webhook_auth": "signed",
  "rollback": "required",
  "containment_ttl_hours": 24,
  "kill_switch": "available",
  "confirm_result": "required",
  "idempotency_pending": "register-on-accept",
  "idempotency_lifecycle": "release-on-reversal",
  "approval_use": "single-use",
  "release_auth": "authenticated-role",
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
