# Security baseline — Simulación autorizada y reporte seguro

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `scope` | approved-cohort | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `credential_collection` | disabled | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `retention` | purpose-defined | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `retention_days` | 90 | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `cohort_min_size` | 10 | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `results` | aggregate-only | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `punitive_use` | disabled | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `template_legal_review` | required | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `real_brands` | forbidden | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `program_notice` | required | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `exercise_marker` | required | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `real_report_forwarding` | required | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `stop_on_real_incident` | True | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `approval` | independent | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |
| `results_access` | analyst-only | Plataforma de formación y Canal de reporte, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** la plataforma envía el ejercicio solo si está aprobado por una persona distinta de quien lo pidió, con el aviso del programa publicado, una plantilla revisada por Legal y sin captura de credenciales, y a un destinatario de la cohorte aprobada; el mensaje lleva la marca del ejercicio.
- **Destino:** el canal valida la marca y reenvía a respuesta a incidentes lo que no sea un ejercicio registrado; el analista del programa consulta resultados agregados por cohorte, sin identidades y por encima del mínimo.
- **Operación:** confirmar los flujos F01 a F13 y correlacionar el evento de decisión (F04); asegurar acceso mínimo, retención limitada y protección de evidencia.
- **Fallo de control:** ante un incidente real, respuesta a incidentes detiene el ejercicio; no se usan los resultados para sancionar y los datos individuales se eliminan al cumplirse su finalidad o su máximo.
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V06. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables, con Recursos Humanos y Legal.

```json
{
  "scope": "approved-cohort",
  "credential_collection": "disabled",
  "retention": "purpose-defined",
  "retention_days": 90,
  "cohort_min_size": 10,
  "results": "aggregate-only",
  "punitive_use": "disabled",
  "template_legal_review": "required",
  "real_brands": "forbidden",
  "program_notice": "required",
  "exercise_marker": "required",
  "real_report_forwarding": "required",
  "stop_on_real_incident": true,
  "approval": "independent",
  "results_access": "analyst-only"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
