# Security baseline — Detección de fallos repetidos con contexto

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `lab_threshold` | 5 | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `lab_window_seconds` | 300 | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `privileged_threshold` | 3 | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `spray_threshold` | 5 | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `group_by` | ['account', 'source'] | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `tests` | required | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `versioning` | required | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `exclusions` | justified-with-expiry | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `timestamps` | utc-normalized | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `missing_context` | raise-priority | Triage SOC, o componente específico responsable según arquitectura. |
| `dedup` | per-account-window | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `max_silence_seconds` | 900 | Regla de correlación SIEM, o componente específico responsable según arquitectura. |
| `detail` | reason_code_only | Regla de correlación SIEM, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** La regla verifica campo, fuente y hora en UTC; agrupa por cuenta y por origen dentro de la ventana sin asumir compromiso
- **Destino:** El SOC correlaciona señales, exclusiones justificadas y prueba positiva y negativa; una alerta abierta por cuenta y ventana
- **Operación:** confirmar F01 y F08, correlacionar F04 y vigilar F09; asegurar acceso mínimo y protección de la evidencia.
- **Fallo de control:** Solo el caso que cumple la regla dispara la alerta; la ausencia de la fuente alerta y no invalida en silencio la conclusión; una regla sin versión ni pruebas o una exclusión sin justificar se rechazan
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V05. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "lab_threshold": 5,
  "lab_window_seconds": 300,
  "privileged_threshold": 3,
  "spray_threshold": 5,
  "group_by": [
    "account",
    "source"
  ],
  "tests": "required",
  "versioning": "required",
  "exclusions": "justified-with-expiry",
  "timestamps": "utc-normalized",
  "missing_context": "raise-priority",
  "dedup": "per-account-window",
  "max_silence_seconds": 900,
  "detail": "reason_code_only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
