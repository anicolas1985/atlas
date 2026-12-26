# Security baseline — Eliminación por propósito y retención

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `legal_hold` | honor | Orquestador de retención, o componente específico responsable según arquitectura. |
| `legal_hold_unknown` | do-not-delete | Orquestador de retención, o componente específico responsable según arquitectura. |
| `retention` | approved-by-purpose | Política de retención, o componente específico responsable según arquitectura. |
| `purpose_max_days` | support 365, marketing 180 | Política de retención, o componente específico responsable según arquitectura. |
| `deletion_confirmation` | required | Sistemas y registro de evidencia, o componente específico responsable según arquitectura. |
| `requester_identity` | verify-if-doubt | Orquestador de retención, o componente específico responsable según arquitectura. |
| `response_days` | 30 | Orquestador de retención, o componente específico responsable según arquitectura. |
| `extension_days_max` | 60 | Orquestador de retención, o componente específico responsable según arquitectura. |
| `deletion_scope` | subject-only | Sistemas y registro de evidencia, o componente específico responsable según arquitectura. |
| `backup_expiry_days` | 90 | Copias y respaldos, o componente específico responsable según arquitectura. |
| `restore_replay` | required | Copias y respaldos, o componente específico responsable según arquitectura. |
| `evidence_content` | pseudonymous-reference | Registro protegido, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Orquestador de retención, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** La persona titular pide la eliminación; el responsable verifica la identidad si hay dudas razonables y el orquestador comprueba el propósito, la retención y los bloqueos legales
- **Destino:** Cada sistema elimina solo los datos del titular y confirma; los respaldos expiran en un plazo documentado y una restauración no devuelve lo eliminado; la evidencia guarda una referencia seudónima
- **Operación:** confirmar F02 y F07, controlar el plazo de respuesta (F08) y correlacionar F04; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** No se elimina lo que está bajo bloqueo ni lo que no se puede consultar; si un sistema no confirma, la solicitud queda pendiente; vencido el plazo, se alerta
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "legal_hold": "honor",
  "legal_hold_unknown": "do-not-delete",
  "retention": "approved-by-purpose",
  "purpose_max_days": {
    "support": 365,
    "marketing": 180
  },
  "deletion_confirmation": "required",
  "requester_identity": "verify-if-doubt",
  "response_days": 30,
  "extension_days_max": 60,
  "deletion_scope": "subject-only",
  "backup_expiry_days": 90,
  "restore_replay": "required",
  "evidence_content": "pseudonymous-reference",
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
