# Security baseline — Escalamiento de hallazgo de producto

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `escalation_route` | SAE | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `acceptance` | delegated-authority | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `closure` | retest | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `evidence` | redacted | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `ticket_auth` | required | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `severity_set_by` | security-architecture | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `response_days` | 5 | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `acceptance_reason` | required | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `acceptance_max_days` | 90 | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `owner_required` | True | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `remediation_days` | 30 | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `closure_criteria` | before-fix | Arquitectura de seguridad, o componente específico responsable según arquitectura. |
| `retest_independent` | True | Arquitectura de seguridad, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** Champion valida evidencia y alcance con una sesión autenticada y evidencia redactada
- **Destino:** Arquitectura fija la severidad y define el tratamiento; solo la autoridad delegada acepta; el backlog cierra con el retest de otra persona
- **Operación:** confirmar los flujos de la arquitectura y correlacionar el evento de decisión; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detener el cierre o la aceptación, escalar y registrar el intento
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "escalation_route": "SAE",
  "acceptance": "delegated-authority",
  "closure": "retest",
  "evidence": "redacted",
  "ticket_auth": "required",
  "severity_set_by": "security-architecture",
  "response_days": 5,
  "acceptance_reason": "required",
  "acceptance_max_days": 90,
  "owner_required": true,
  "remediation_days": 30,
  "closure_criteria": "before-fix",
  "retest_independent": true
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
