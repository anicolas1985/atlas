# Security baseline — Declaración y coordinación de incidente

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `severity_matrix` | approved | Coordinador de incidentes, o componente específico responsable según arquitectura. |
| `decision_log` | required | Coordinador de incidentes, o componente específico responsable según arquitectura. |
| `notification` | jurisdiction-specific | Equipos técnicos y gobierno, o componente específico responsable según arquitectura. |
| `authority` | single-incident-lead | Coordinador de incidentes, o componente específico responsable según arquitectura. |
| `declaration` | criteria-based | Coordinador de incidentes, o componente específico responsable según arquitectura. |
| `escalation` | authenticated-with-evidence | SOC, o componente específico responsable según arquitectura. |
| `notification_clock` | from-awareness | Coordinador de incidentes, o componente específico responsable según arquitectura. |
| `reclassification` | recorded-approved | Coordinador de incidentes, o componente específico responsable según arquitectura. |
| `third_parties` | minimum-data-with-agreement | Equipos técnicos y gobierno, o componente específico responsable según arquitectura. |
| `notifier` | designated-role-approved | Equipos técnicos y gobierno, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** El SOC escala con evidencia y se identifica; el coordinador confirma alcance, severidad por matriz, criterios de declaración y autoridad
- **Destino:** Los equipos reciben tareas con responsable; los proveedores, solo lo mínimo; la autoridad competente, la notificación aprobada y a tiempo; el registro, las decisiones sin secretos
- **Operación:** confirmar F01, F02 y F08, correlacionar F04; mantener al día la matriz, los criterios, la tabla de plazos por jurisdicción y los acuerdos con proveedores.
- **Fallo de control:** Un escalamiento sin autenticar o sin evidencia, una declaración sin criterio, una orden de quien no tiene el mando, una reclasificación sin motivo, un dato de más a un tercero o una notificación sin el rol designado se rechazan y no se reintentan sin autorización
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V05, V08 y V09. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables.

```json
{
  "severity_matrix": "approved",
  "decision_log": "required",
  "notification": "jurisdiction-specific",
  "authority": "single-incident-lead",
  "declaration": "criteria-based",
  "escalation": "authenticated-with-evidence",
  "notification_clock": "from-awareness",
  "reclassification": "recorded-approved",
  "third_parties": "minimum-data-with-agreement",
  "notifier": "designated-role-approved"
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
