# Security baseline — Roles separados y consultas parametrizadas

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `reader_write` | deny | Control de roles SQL, o componente específico responsable según arquitectura. |
| `tls_peer_verification` | required | Servicio de lectura, o componente específico responsable según arquitectura. |
| `parameterized` | True | Servicio de lectura, o componente específico responsable según arquitectura. |
| `writer_ddl` | deny | Control de roles SQL, o componente específico responsable según arquitectura. |
| `reader_scope` | needed-tables-only | Control de roles SQL, o componente específico responsable según arquitectura. |
| `credentials` | per-service-role | Control de roles SQL, o componente específico responsable según arquitectura. |
| `schema_change_approval` | second-person | Control de roles SQL, o componente específico responsable según arquitectura. |
| `dynamic_identifiers` | allowlist | Servicio de lectura, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Servicio de lectura, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El servicio conecta con su rol y su credencial propios, verifica al servidor de base y arma sus consultas con parámetros y con identificadores de una lista permitida
- **Destino:** La base ejecuta con el permiso del rol: lectura sobre las tablas necesarias, escritura sin DDL, y cambios de esquema solo del rol de administración con aprobación; el registro recibe una referencia de la consulta y no sus valores
- **Operación:** confirmar F01, F05 y F07, aprobar los cambios de esquema (F06) y correlacionar F04; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Una escritura con el rol de lectura, un DDL con el rol de escritura, una credencial ajena, un certificado de otro nombre o una migración sin aprobar se rechazan; un texto con comillas se trata como dato
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "reader_write": "deny",
  "tls_peer_verification": "required",
  "parameterized": true,
  "writer_ddl": "deny",
  "reader_scope": "needed-tables-only",
  "credentials": "per-service-role",
  "schema_change_approval": "second-person",
  "dynamic_identifiers": "allowlist",
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
