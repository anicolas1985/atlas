# Security baseline — Cadena de custodia con hash y acceso registrado

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `access` | case-scoped | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `hash_required` | True | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `hash_algorithm` | SHA-256 | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `immutable` | True | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `retention` | legal-and-case | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `legal_hold` | blocks-delete | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `manifest` | complete-utc | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `manifest_signature` | required | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `time_stamp` | required | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `custody_log` | append-only-chained | Registro protegido, o componente específico responsable según arquitectura. |
| `access_log` | every-access-and-transfer | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `admin_access` | separate-from-custody | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `transfer` | receiver-verifies | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `unauthorized_alert` | required | Registro protegido, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El repositorio valida hash, firma, manifiesto, sello de tiempo y acceso por caso; quien administra la plataforma no tiene acceso a la evidencia
- **Destino:** El receptor recalcula el hash y confirma la recepción; el registro de custodia recibe cada acceso y cada transferencia sin secretos y la alerta recibe todo intento no autorizado
- **Operación:** confirmar F01 y F02, correlacionar F04 y atender las alertas de F09; asegurar acceso mínimo, administración separada y protección del registro de custodia.
- **Fallo de control:** Una evidencia con hash distinto, sin firma o sin manifiesto completo no se acepta ni se transfiere; una evidencia en disputa se aísla y se investiga
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V02, V03, V10 y V12. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "access": "case-scoped",
  "hash_required": true,
  "hash_algorithm": "SHA-256",
  "immutable": true,
  "retention": "legal-and-case",
  "legal_hold": "blocks-delete",
  "manifest": "complete-utc",
  "manifest_signature": "required",
  "time_stamp": "required",
  "custody_log": "append-only-chained",
  "access_log": "every-access-and-transfer",
  "admin_access": "separate-from-custody",
  "transfer": "receiver-verifies",
  "unauthorized_alert": "required"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
