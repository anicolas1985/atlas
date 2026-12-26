# Security baseline — Bóveda reversible con permiso de destokenización

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `detokenize_role` | separate | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `token_scope` | purpose-defined | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `mapping_access` | restricted | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `token_generation` | random-not-derived | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `token_format` | distinguishable | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `detokenize_purpose` | required | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `detokenize_rate_per_hour` | 20 | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `admin_separation` | required | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `caller_auth` | required | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `vault_key` | separate-from-vault | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `channel` | authenticated-encrypted | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `original_destination` | approved-only | Servicio de tokenización, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Servicio de tokenización, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** La aplicación originadora pide un token al servicio, que la autentica, exige un canal cifrado y asigna un token al azar para ese valor y propósito
- **Destino:** La bóveda guarda el valor cifrado con una clave que vive en otro sistema; el consumidor recibe solo el token y destokenizar exige permiso, finalidad, tope y destino aprobado
- **Operación:** confirmar F01, F06 y F09, asignar permisos con un rol distinto (F08), vigilar el tope de destokenizaciones y correlacionar F04; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Una identidad sin autenticar, un canal en claro, un permiso sin la finalidad, un destino no aprobado o un tope superado se rechazan; el consumidor sigue operando con tokens
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "detokenize_role": "separate",
  "token_scope": "purpose-defined",
  "mapping_access": "restricted",
  "token_generation": "random-not-derived",
  "token_format": "distinguishable",
  "detokenize_purpose": "required",
  "detokenize_rate_per_hour": 20,
  "admin_separation": "required",
  "caller_auth": "required",
  "vault_key": "separate-from-vault",
  "channel": "authenticated-encrypted",
  "original_destination": "approved-only",
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
