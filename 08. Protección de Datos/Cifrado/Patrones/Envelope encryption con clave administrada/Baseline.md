# Security baseline — Envelope encryption con clave administrada

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `algorithm` | AES-GCM-example | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `nonce` | unique-per-key | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `max_invocations_per_key` | 4294967296 | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `key_scope` | per-purpose | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `data_key` | per-object | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `data_key_storage` | memory-only | Biblioteca AEAD, o componente específico responsable según arquitectura. |
| `wrapped_key_context` | required | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `key_material_logging` | deny | Almacenamiento, o componente específico responsable según arquitectura. |
| `master_key_export` | deny | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `caller_auth` | required | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `rotation_days` | 365 | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |
| `admin_use_separation` | required | Administración de claves, o componente específico responsable según arquitectura. |
| `destroy_wait_days` | 7 | Administración de claves, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | KMS y biblioteca AEAD, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** La aplicación pide una clave de datos por objeto al servicio de claves, que valida identidad y propósito, y cifra con cifrado autenticado y un nonce único
- **Destino:** El almacenamiento guarda el objeto cifrado y su clave de datos envuelta con el contexto; al leer, el servicio desenvuelve la clave solo para quien está autorizado y con el mismo contexto
- **Operación:** confirmar F02 y F08, rotar la clave maestra dentro del plazo (F09) y correlacionar F04; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Descifrado falla autenticación y no se devuelve el dato; una identidad, un propósito o un contexto que no coinciden se rechazan; una clave maestra vencida exige rotar antes de cifrar con ella
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "algorithm": "AES-GCM-example",
  "nonce": "unique-per-key",
  "max_invocations_per_key": 4294967296,
  "key_scope": "per-purpose",
  "data_key": "per-object",
  "data_key_storage": "memory-only",
  "wrapped_key_context": "required",
  "key_material_logging": "deny",
  "master_key_export": "deny",
  "caller_auth": "required",
  "rotation_days": 365,
  "admin_use_separation": "required",
  "destroy_wait_days": 7,
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
