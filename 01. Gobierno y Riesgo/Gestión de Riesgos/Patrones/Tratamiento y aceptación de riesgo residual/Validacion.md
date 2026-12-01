# Validación — Tratamiento y aceptación de riesgo residual

[Patrón](README.md) · [Baseline](Baseline.md)

Todos los casos son propuestas, no ejecutados. Usar exclusivamente ambiente, datos y alcance autorizados.

| Caso | Estímulo | Criterio observable |
|---|---|---|
| V01 | F01 de ejemplo con datos, autoridad y contexto válidos | F02 válido; destino verifica risk_id, residual_rating, treatment, acceptance_expiry y F04 queda correlacionado. |
| V02 | Riesgo crítico sin autoridad de aceptación | No cerrar ni marcar aceptado; elevar al nivel competente |
| V03 | Indisponibilidad simulada de dependencia de decisión o evidencia | Se aplica estrategia aprobada de fallo y escalamiento; no declarar éxito sin evidencia. |

```mermaid
flowchart LR
 T["V01 / V02 / V03"] --> P["Evaluación de riesgo"]
 P --> D["Resultado en Registro y tratamiento"]
 P --> E["Evidencia F04"]
 D --> V{"Criterio cumplido"}
 E --> V
 V -->|Sí| R["Registrar resultado observado"]
 V -->|No| F["Hallazgo, corrección y retest"]
```

Evidencia mínima: identidad del ejecutor autorizado, fecha, ambiente, versión de configuración, entrada sintética, resultado esperado y observado, referencia a registro protegido y limitaciones. Una prueba solo cambia a ejecutada cuando se adjunta evidencia real.
