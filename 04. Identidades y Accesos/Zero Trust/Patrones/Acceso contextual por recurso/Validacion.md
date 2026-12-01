# Validación — Acceso contextual por recurso

[Patrón](README.md) · [Baseline](Baseline.md)

Todos los casos son propuestas, no ejecutados. Usar exclusivamente ambiente, datos y alcance autorizados.

| Caso | Estímulo | Criterio observable |
|---|---|---|
| V01 | F01 de ejemplo con datos, autoridad y contexto válidos | F02 válido; destino verifica decision_id, resource, decision, policy_version y F04 queda correlacionado. |
| V02 | Postura cambia a no conforme o queda vencida | Reevaluar y denegar o restringir según política de riesgo |
| V03 | Indisponibilidad simulada de dependencia de decisión o evidencia | Se aplica estrategia aprobada de fallo y escalamiento; no declarar éxito sin evidencia. |

```mermaid
flowchart LR
 T["V01 / V02 / V03"] --> P["PDP con PEP"]
 P --> D["Resultado en Aplicación privada"]
 P --> E["Evidencia F04"]
 D --> V{"Criterio cumplido"}
 E --> V
 V -->|Sí| R["Registrar resultado observado"]
 V -->|No| F["Hallazgo, corrección y retest"]
```

Evidencia mínima: identidad del ejecutor autorizado, fecha, ambiente, versión de configuración, entrada sintética, resultado esperado y observado, referencia a registro protegido y limitaciones. Una prueba solo cambia a ejecutada cuando se adjunta evidencia real.
