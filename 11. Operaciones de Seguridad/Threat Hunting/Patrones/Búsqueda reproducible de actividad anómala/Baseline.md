# Security baseline — Búsqueda reproducible de actividad anómala

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `query_access` | read-only | Analista de hunting, o componente específico responsable según arquitectura. |
| `dataset_scope` | authorized | Analista de hunting, o componente específico responsable según arquitectura. |
| `missing_sources` | inconclusive | Analista de hunting, o componente específico responsable según arquitectura. |
| `query_versioning` | required | Analista de hunting, o componente específico responsable según arquitectura. |
| `window` | explicit | Analista de hunting, o componente específico responsable según arquitectura. |
| `max_window_days` | 7 | Analista de hunting, o componente específico responsable según arquitectura. |
| `query_timeout_seconds` | 60 | Analista de hunting, o componente específico responsable según arquitectura. |
| `reviewer` | independent | Analista de hunting, o componente específico responsable según arquitectura. |
| `detection_proposal` | reproducible-evidence-only | Analista de hunting, o componente específico responsable según arquitectura. |
| `min_days` | 14 | Línea base de actividad normal, o componente específico responsable según arquitectura. |
| `versioned` | True | Línea base de actividad normal, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Analista de hunting, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El analista verifica cobertura, calidad, ventana y autorización, versiona la consulta con una huella y la ejecuta con una cuenta de solo lectura
- **Destino:** El registro de hallazgos guarda el resultado con su cobertura y limitaciones, de solo anexar; otra persona reproduce la consulta antes de proponer una detección
- **Operación:** confirmar F01 y F09, correlacionar F04 y revisar F10; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Una fuente caída o una línea base corta dan un resultado no concluyente, nunca «sin actividad»; una escritura, un conjunto ajeno, una ventana sin límite o un autor que se revisa a sí mismo se rechazan
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V03 y V05. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "query_access": "read-only",
  "dataset_scope": "authorized",
  "missing_sources": "inconclusive",
  "query_versioning": "required",
  "window": "explicit",
  "max_window_days": 7,
  "query_timeout_seconds": 60,
  "reviewer": "independent",
  "detection_proposal": "reproducible-evidence-only",
  "min_days": 14,
  "versioned": true,
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
