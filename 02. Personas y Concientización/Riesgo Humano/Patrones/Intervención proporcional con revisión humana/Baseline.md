# Security baseline — Intervención proporcional con revisión humana

[Patrón](README.md) · [Validación](Validacion.md) · [Contrato](contrato.json)

Estado: propuesta contextual, no aplicada. Valores marcados lab o example son hipótesis de laboratorio; otros son criterios a resolver. No es sintaxis de configuración de fabricante. Se deriva de `config.yaml` (fuente de los valores).

| Parámetro | Valor o criterio propuesto | Ubicación |
|---|---|---|
| `automated_sanctions` | disabled | Analista autorizado, o componente específico responsable según arquitectura. |
| `access` | need-to-know | Analista autorizado, o componente específico responsable según arquitectura. |
| `retention` | purpose-defined | Analista autorizado, o componente específico responsable según arquitectura. |
| `retention_days` | 180 | Analista autorizado, o componente específico responsable según arquitectura. |
| `purpose_required` | True | Analista autorizado, o componente específico responsable según arquitectura. |
| `notice` | required | Analista autorizado, o componente específico responsable según arquitectura. |
| `human_review` | required | Analista autorizado, o componente específico responsable según arquitectura. |
| `min_evidence` | 2 | Analista autorizado, o componente específico responsable según arquitectura. |
| `reviewer_independent` | True | Analista autorizado, o componente específico responsable según arquitectura. |
| `allowed_actions` | none, conversation, training | Analista autorizado, o componente específico responsable según arquitectura. |
| `appeal` | available | Analista autorizado, o componente específico responsable según arquitectura. |
| `appeal_window_days` | 10 | Analista autorizado, o componente específico responsable según arquitectura. |
| `emergency_measure` | technical-only | Analista autorizado, o componente específico responsable según arquitectura. |
| `emergency_max_hours` | 24 | Analista autorizado, o componente específico responsable según arquitectura. |

## Integración y responsabilidades

- **Origen:** el canal envía la señal con aviso previo, finalidad, contexto y una referencia seudónima; el analista verifica finalidad y contexto y evita inferencias no sustentadas.
- **Destino:** un revisor distinto del analista verifica autoridad y proporcionalidad y elige una respuesta de una lista cerrada; la persona señalada puede impugnar.
- **Operación:** confirmar los flujos F01 a F09 y correlacionar el evento de decisión (F04); asegurar acceso mínimo, retención limitada y protección de evidencia.
- **Fallo de control:** no sancionar automáticamente; archivar la señal ambigua o pedir más contexto; ante un riesgo inminente, solo una medida técnica y breve con revisión humana posterior.
- **Rollback:** conservar versión anterior, evaluar impacto, aplicar reversión autorizada y repetir V01, V02 y V06. No restaurar una configuración conocida como insegura sin tratamiento explícito.
- **Autoridad:** dueño técnico propone parámetros; responsable competente aprueba según riesgo y requisitos formalmente aplicables, con Recursos Humanos y Legal.

```json
{
  "automated_sanctions": "disabled",
  "access": "need-to-know",
  "retention": "purpose-defined",
  "retention_days": 180,
  "purpose_required": true,
  "notice": "required",
  "human_review": "required",
  "min_evidence": 2,
  "reviewer_independent": true,
  "allowed_actions": [
    "none",
    "conversation",
    "training"
  ],
  "appeal": "available",
  "appeal_window_days": 10,
  "emergency_measure": "technical-only",
  "emergency_max_hours": 24
}
```

Los parámetros son un modelo semántico, no un archivo directamente desplegable. Las configuraciones ejecutables por tecnología requieren versión, entorno, permisos y prueba independiente.
