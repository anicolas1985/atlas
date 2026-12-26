# Security baseline — Separación de roles de administración y uso

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `key_admin_role` | separate | KMS y HSM, o componente específico responsable según arquitectura. |
| `key_usage` | least-privilege | KMS y HSM, o componente específico responsable según arquitectura. |
| `rotation` | key-type-risk-based | KMS y HSM, o componente específico responsable según arquitectura. |
| `rotation_days` | 365 | KMS y HSM, o componente específico responsable según arquitectura. |
| `key_export` | deny | KMS y HSM, o componente específico responsable según arquitectura. |
| `admin_auth` | individual-strong | KMS y HSM, o componente específico responsable según arquitectura. |
| `consumer_auth` | required | KMS y HSM, o componente específico responsable según arquitectura. |
| `policy_change_approval` | second-person | KMS y HSM, o componente específico responsable según arquitectura. |
| `role_review_days` | 90 | KMS y HSM, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | KMS y HSM, o componente específico responsable según arquitectura. |
| `admin_write_access` | deny | Registro protegido, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El consumidor pide usar una clave al servicio de claves, que autentica su identidad y evalúa la política por clave, rol y contexto; el administrador pide acciones de administración con una identidad individual
- **Destino:** El módulo de seguridad ejecuta la operación sin exportar la clave; el registro protegido recibe un evento por decisión, con la clase de rol, y el administrador no escribe en él
- **Operación:** confirmar F05, F08 y F01, rotar dentro del plazo (V03), revisar las asignaciones (V09) y correlacionar F04; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Un administrador que pide usar la clave, una clave no asignada, una identidad sin autenticar, un cambio sin segunda persona o una asignación sin revisar se rechazan; una clave vencida exige rotar antes de proteger datos nuevos
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "key_admin_role": "separate",
  "key_usage": "least-privilege",
  "rotation": "key-type-risk-based",
  "rotation_days": 365,
  "key_export": "deny",
  "admin_auth": "individual-strong",
  "consumer_auth": "required",
  "policy_change_approval": "second-person",
  "role_review_days": 90,
  "detail": "reason_code_only",
  "admin_write_access": "deny"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
