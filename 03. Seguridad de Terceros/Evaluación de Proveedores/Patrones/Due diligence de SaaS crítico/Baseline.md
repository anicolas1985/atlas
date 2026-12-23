# Security baseline — Due diligence de SaaS crítico

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `tier` | criticality-based | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `evidence_freshness` | contextual | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `evidence_max_age_days` | 365 | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `evidence_independence` | third-party | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `evidence_scope` | matches-service | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `provider_auth` | required | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `evidence_access` | need-to-know | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `evidence_integrity` | hash-and-version | Repositorio de evidencia, o componente específico responsable según arquitectura. |
| `subprocessors` | complete-list | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `recovery_evidence` | required | Evaluador de terceros, o componente específico responsable según arquitectura. |
| `approval` | delegated | Decisión de contratación, o componente específico responsable según arquitectura. |
| `conditions_before_award` | required | Decisión de contratación, o componente específico responsable según arquitectura. |
| `exception_reason` | required | Aprobador delegado, o componente específico responsable según arquitectura. |
| `exception_max_days` | 90 | Aprobador delegado, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El proveedor aporta evidencia por un canal autenticado; el evaluador verifica alcance, vigencia, independencia de evidencia y responsabilidades
- **Destino:** Compras verifica condiciones antes de adjudicación; solo el rol que corresponde a la criticidad aprueba
- **Operación:** confirmar F02 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Condicionar aprobación o elevar riesgo; no marcar control verificado
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V03. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "tier": "criticality-based",
  "evidence_freshness": "contextual",
  "evidence_max_age_days": 365,
  "evidence_independence": "third-party",
  "evidence_scope": "matches-service",
  "provider_auth": "required",
  "evidence_access": "need-to-know",
  "evidence_integrity": "hash-and-version",
  "subprocessors": "complete-list",
  "recovery_evidence": "required",
  "approval": "delegated",
  "conditions_before_award": "required",
  "exception_reason": "required",
  "exception_max_days": 90
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
