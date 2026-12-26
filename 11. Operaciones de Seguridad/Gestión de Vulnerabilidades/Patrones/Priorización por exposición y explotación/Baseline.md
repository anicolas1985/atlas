# Security baseline — Priorización por exposición y explotación

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `sla` | risk-based | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `sla_days` | {'p1': 7, 'p2': 30, 'p3': 90} | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `kev` | emergency | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `kev_deadline_days` | 7 | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `epss_use` | input | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `epss_threshold` | 0.1 | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `epss_max_age_days` | 2 | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `finding_validation` | required | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `unknown_asset` | treat-as-exposed | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `missing_criticality` | maximum | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `exception` | authorized-expiring | Motor de riesgo contextual, o componente específico responsable según arquitectura. |
| `closure` | retest | Backlog de remediación, o componente específico responsable según arquitectura. |
| `retest_by` | other-than-owner | Backlog de remediación, o componente específico responsable según arquitectura. |
| `ticket` | owner-and-due-date | Backlog de remediación, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Motor de riesgo contextual, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El escáner entrega hallazgos y el motor valida la coincidencia de versión, consulta exposición, criticidad y el dato de explotación con su fecha, y asigna prioridad, dueño y plazo
- **Destino:** El backlog guarda el hallazgo con dueño, plazo y prioridad, y lo cierra solo con un retest de un verificador distinto del dueño; el registro recibe la decisión sin el detalle técnico
- **Operación:** confirmar F01, F05 y F10, correlacionar F04 y revisar las excepciones vencidas (F02); asegurar acceso mínimo a los hallazgos y protección de la evidencia.
- **Fallo de control:** Un activo desconocido, sin criticidad o con un dato de explotación vencido queda con la prioridad más alta o provisional, nunca con la baja; un hallazgo sin retest, sin dueño o sin validar se rechaza
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V05 y V08. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "sla": "risk-based",
  "sla_days": {
    "p1": 7,
    "p2": 30,
    "p3": 90
  },
  "kev": "emergency",
  "kev_deadline_days": 7,
  "epss_use": "input",
  "epss_threshold": 0.1,
  "epss_max_age_days": 2,
  "finding_validation": "required",
  "unknown_asset": "treat-as-exposed",
  "missing_criticality": "maximum",
  "exception": "authorized-expiring",
  "closure": "retest",
  "retest_by": "other-than-owner",
  "ticket": "owner-and-due-date",
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
