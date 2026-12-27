# Security baseline — Ejercicio defensivo con reglas de alcance

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `written_authorization_required` | True | Autorización y alcance, o componente específico responsable según arquitectura. |
| `scope_listed_explicitly` | True | Autorización y alcance, o componente específico responsable según arquitectura. |
| `out_of_scope_default` | deny | Autorización y alcance, o componente específico responsable según arquitectura. |
| `authorizer_independent_from_team` | True | Autorización y alcance, o componente específico responsable según arquitectura. |
| `scope_change` | written-approval | Autorización y alcance, o componente específico responsable según arquitectura. |
| `approval_single_use` | True | Autorización y alcance, o componente específico responsable según arquitectura. |
| `approval_ttl_seconds` | 3600 | Autorización y alcance, o componente específico responsable según arquitectura. |
| `time_window_defined` | True | Reglas y comunicación, o componente específico responsable según arquitectura. |
| `max_window_days` | 14 | Reglas y comunicación, o componente específico responsable según arquitectura. |
| `prohibited_actions` | ['denial_of_service', 'social_engineering_without_approval', 'data_exfiltration_beyond_proof'] | Reglas y comunicación, o componente específico responsable según arquitectura. |
| `stop_contact_available` | True | Reglas y comunicación, o componente específico responsable según arquitectura. |
| `emergency_stop_enabled` | True | Reglas y comunicación, o componente específico responsable según arquitectura. |
| `resume_requires_approval` | True | Reglas y comunicación, o componente específico responsable según arquitectura. |
| `defense_notified_before_start` | True | Reglas y comunicación, o componente específico responsable según arquitectura. |
| `critical_finding_notification_hours` | 4 | Reglas y comunicación, o componente específico responsable según arquitectura. |
| `critical_finding_channel` | encrypted | Reglas y comunicación, o componente específico responsable según arquitectura. |
| `stored_encrypted` | True | Evidencia y cierre, o componente específico responsable según arquitectura. |
| `retention_days` | 180 | Evidencia y cierre, o componente específico responsable según arquitectura. |
| `access_restricted` | True | Evidencia y cierre, o componente específico responsable según arquitectura. |
| `cleanup_verified` | True | Evidencia y cierre, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** La autoridad aprueba el alcance, la ventana y las reglas por escrito; el equipo actúa solo dentro de ellos
- **Destino:** La defensa conoce la ventana y los orígenes del equipo; la evidencia queda cifrada, con acceso restringido y retención; el cierre exige limpieza verificada
- **Operación:** confirmar F02 y F07, vigilar F04 y F08, correlacionar F10; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Sin autorización, fuera del alcance, tras la parada o con una aprobación usada o vencida, la acción se rechaza; un ejercicio no se cierra con restos sin limpiar
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V04. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "written_authorization_required": true,
  "scope_listed_explicitly": true,
  "out_of_scope_default": "deny",
  "authorizer_independent_from_team": true,
  "scope_change": "written-approval",
  "approval_single_use": true,
  "approval_ttl_seconds": 3600,
  "time_window_defined": true,
  "max_window_days": 14,
  "prohibited_actions": [
    "denial_of_service",
    "social_engineering_without_approval",
    "data_exfiltration_beyond_proof"
  ],
  "stop_contact_available": true,
  "emergency_stop_enabled": true,
  "resume_requires_approval": true,
  "defense_notified_before_start": true,
  "critical_finding_notification_hours": 4,
  "critical_finding_channel": "encrypted",
  "stored_encrypted": true,
  "retention_days": 180,
  "access_restricted": true,
  "cleanup_verified": true
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
