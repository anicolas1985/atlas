# Gobierno de IA | Arquitectura e ingeniería

[Capacidad](README.md) · [Dominio](../README.md) · [Modelo transversal](../../.atlas/feature-01/README.md) · [Fuentes](../../.atlas/feature-01/Fuentes.md) · [Especificación de flujos](.engineering/atlas-flows.json)

> Referencia lógica propuesta, sin evidencia de implementación ni validación empírica. Los límites indicados son roles de confianza, no una topología corporativa.

## Arquitectura y límites de confianza

```mermaid
flowchart LR
 subgraph Z1["Origen / entrada"]
 A["Actor o sistema de origen"]
 end
 subgraph Z2["Zona de decisión"]
 B["Responsable IA valida impacto, finalidad y revisión humana"]
 end
 subgraph Z3["Recurso / consumidor"]
 C["Evaluación y decisión, monitoreo"]
 end
 E[("Evidencia protegida")]
 A -->|"F01: Caso de uso, modelo, impacto, datos"| B
 B -->|"F02: resultado autorizado"| C
 B -->|"F03: decisión y correlación"| E
 B -->|"Rechazo / degradación"| R["Caso de alto impacto sin revisión: pendiente"]
```

## Flujos, datos y puntos de validación

| Flujo | Datos que viajan | Validación y destino |
|---|---|---|
| F01 | Caso de uso, modelo, impacto, datos | Responsable IA valida impacto, finalidad y revisión humana. |
| F02 | Evaluación y decisión, monitoreo | Consumidor verifica alcance, integridad y permiso antes de usar el resultado. |
| F03 | correlation_id, timestamp, actor_ref, decision, policy_version | Repositorio restringido; integridad, retención contextual; excluir secretos y datos innecesarios. |

Los campos son semánticos, no un contrato de wire. Clasificar cada campo con su dueño; si cruza una frontera técnica, seleccionar protocolo, autenticación, esquema y cifrado según escenario. No enviar credenciales ni datos de negocio completos a telemetría.

```mermaid
sequenceDiagram
 participant O as Origen
 participant V as Validador
 participant D as Destino
 participant E as Evidencia
 O->>V: F01 Caso de uso, modelo, impacto, datos
 alt Entrada y autorización válidas
 V->>D: F02 Evaluación y decisión, monitoreo
 D-->>V: Resultado de la operación
 else Rechazo o fallo
 V-->>O: Caso de alto impacto sin revisión: pendiente
 end
 V->>E: F03 decisión, correlación, versión
```

## Security baseline y configuración

| Parámetro o decisión | Lugar de configuración |
|---|---|
| Clasificación de riesgo, revisión, autoridades | Componente responsable de validación o control, versionado y revisado por el dueño técnico. |
| Identidad y permiso | Emisor, punto de decisión y destino según el escenario. |
| Datos y evidencia | Origen y destino; minimización y control de acceso en repositorio. |
| Comportamiento ante falla | Caso de alto impacto sin revisión: pendiente. |

No se fijan umbrales corporativos ni configuraciones de fabricante sin evidencia. La ubicación física, protocolo, campos obligatorios y valores concretos deben completarse por patrón.

```mermaid
flowchart LR
 P["Política: Clasificación de riesgo, revisión, autoridades"] --> V["Responsable IA valida impacto, finalidad y revisión humana"]
 V -->|Control aplicado| D["Evaluación y decisión, monitoreo"]
 V -->|Fallo| F["Caso de alto impacto sin revisión: pendiente"]
```

## Amenazas y controles

| Escenario | Punto de mitigación | Referencias candidatas |
|---|---|---|
| Caso de alto impacto sin revisión | Responsable IA valida impacto, finalidad y revisión humana | PM-9, RA-3, PT-2 |
| Manipulación de la entrada | Validar fuente, integridad y esquema antes de decidir | SI-10 / SI-7 según aplicabilidad |
| Pérdida de trazabilidad | Evidencia protegida, correlación, monitoreo de cobertura | AU-2 / AU-9 según aplicabilidad |

Mapeo orientativo NIST SP 800-53 Rev. 5; requiere revisión por cláusula. Fuentes relacionadas: NIST AI RMF 1.0; NIST AI 600-1. No equivale a cumplimiento.

## Ingeniería, operación y recuperación

1. Identificar el origen y el destino reales, autoridad, identidad, interfaces y clasificación.
2. Configurar **Clasificación de riesgo, revisión, autoridades**, con versión y alcance. Implementar **Responsable IA valida impacto, finalidad y revisión humana**.
3. Probar en entorno autorizado; promover por control de cambios.
4. Monitorear F03 y cobertura del control; ante falla: Caso de alto impacto sin revisión: pendiente. Verificar recuperación antes de declarar normalización.

```mermaid
flowchart TD
 A["Control y evidencia F03"] --> B{"Resultado esperado y fuente disponible"}
 B -->|Sí| C["Operación normal"]
 B -->|No| D["Caso de alto impacto sin revisión: pendiente"]
 D --> E["Revisión, corrección y prueba"]
 E --> B
```

## Validación

| Caso | Entrada | Resultado esperado | Estado |
|---|---|---|---|
| V01 | Caso de uso, modelo, impacto, datos válidos y autorizados | Evaluación y decisión, monitoreo y evidencia correlacionada | Propuesto |
| V02 | Caso de alto impacto sin revisión | Caso de alto impacto sin revisión: pendiente | Propuesto |
| V03 | Dependencia o evidencia indisponible | Degradación controlada; escalamiento; no declarar éxito sin evidencia | Propuesto |

```mermaid
flowchart LR
 T["Caso V01 / V02 / V03"] --> V["Responsable IA valida impacto, finalidad y revisión humana"]
 V --> O["Resultado observado"]
 O --> C{"Coincide con criterio y evidencia"}
 C -->|Sí| P["Registrar prueba aprobada"]
 C -->|No| F["Hallazgo y retest"]
```

Evidencia exigida para declarar prueba ejecutada: versión, alcance, configuración aplicada, entrada sintética, resultado observado, fecha, ejecutor y referencia de evidencia. Ninguna de estas pruebas se ejecutó.

## Decisiones y preguntas regentes

- ¿Qué componente tiene autoridad para validar caso de uso, modelo, impacto, datos?
- ¿Qué datos mínimos necesita recibir el destino? ¿Qué datos no deberían cruzar el límite?
- ¿Quién define clasificación de riesgo, revisión, autoridades y cómo se revierte un cambio?
- ¿Qué evidencia permitiría comprobar el caso V02?
- Current / Target / GAP / ADR: pendientes de evidencia autorizada; no definidos por esta propuesta.
