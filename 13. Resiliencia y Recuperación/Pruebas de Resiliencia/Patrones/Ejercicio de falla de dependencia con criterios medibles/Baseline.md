# Security baseline — Ejercicio de falla de dependencia con criterios medibles

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `test_scope` | authorized | Entorno autorizado y observador, o componente específico responsable según arquitectura. |
| `stop` | required | Coordinador de ejercicio, o componente específico responsable según arquitectura. |
| `stop_threshold_minutes` | 15 | Coordinador de ejercicio, o componente específico responsable según arquitectura. |
| `retest` | required-after-remediation | Backlog de mejoras, o componente específico responsable según arquitectura. |
| `criteria` | defined-before | Entorno autorizado y observador, o componente específico responsable según arquitectura. |
| `objectives` | approved-reference | Coordinador de ejercicio, o componente específico responsable según arquitectura. |
| `observer` | independent | Entorno autorizado y observador, o componente específico responsable según arquitectura. |
| `result` | immutable-after-measure | Registro protegido, o componente específico responsable según arquitectura. |
| `blast_radius` | single-dependency | Entorno autorizado y observador, o componente específico responsable según arquitectura. |
| `exercise_env` | isolated-or-window | Entorno autorizado y observador, o componente específico responsable según arquitectura. |
| `owner_approval` | required-distinct | Coordinador de ejercicio, o componente específico responsable según arquitectura. |
| `finding_tracking` | owner-and-date | Backlog de mejoras, o componente específico responsable según arquitectura. |
| `provider_agreement` | required-for-external | Coordinador de ejercicio, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El coordinador verifica alcance, autorización del dueño y condiciones de parada; el observador registra tiempos y datos
- **Destino:** El evaluador compara contra objetivos aprobados y confirma evidencia; no usa números de ejemplo como SLA
- **Operación:** confirmar F02 y F10 y correlacionar F04; asegurar acceso mínimo y protección de evidencia.
- **Fallo de control:** Detener el ejercicio y registrar la brecha y las acciones; sin criterio, objetivo aprobado, observador o autorización, el ejercicio no empieza ni se declara aprobado
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02, V05 y V13. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "test_scope": "authorized",
  "stop": "required",
  "stop_threshold_minutes": 15,
  "retest": "required-after-remediation",
  "criteria": "defined-before",
  "objectives": "approved-reference",
  "observer": "independent",
  "result": "immutable-after-measure",
  "blast_radius": "single-dependency",
  "exercise_env": "isolated-or-window",
  "owner_approval": "required-distinct",
  "finding_tracking": "owner-and-date",
  "provider_agreement": "required-for-external"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
