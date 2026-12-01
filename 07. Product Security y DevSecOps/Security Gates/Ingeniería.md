# Security Gates | Arquitectura e ingeniería

[Capacidad](README.md) · [Dominio](../README.md) · [Modelo transversal](../../.atlas/feature-01/README.md) · [Fuentes](../../.atlas/feature-01/Fuentes.md) · [Especificación de flujos](.engineering/atlas-flows.json)

> Referencia lógica propuesta, sin evidencia de implementación ni validación empírica. Los límites indicados son roles de confianza, no una topología corporativa.

## Arquitectura y límites de confianza

```mermaid
flowchart LR
 subgraph Z1["Origen / entrada"]
 A["Actor o sistema de origen"]
 end
 subgraph Z2["Zona de decisión"]
 B["Motor valida integridad y regla"]
 end
 subgraph Z3["Recurso / consumidor"]
 C["Allow/deny, excepción vigente, evidencia"]
 end
 E[("Evidencia protegida")]
 A -->|"F01: Resultados SAST/SCA/test, versión, riesgo"| B
 B -->|"F02: resultado autorizado"| C
 B -->|"F03: decisión y correlación"| E
 B -->|"Rechazo / degradación"| R["Prueba requerida ausente: aplicar política de indisponibilidad"]
```

## Flujos, datos y puntos de validación

| Flujo | Datos que viajan | Validación y destino |
|---|---|---|
| F01 | Resultados SAST/SCA/test, versión, riesgo | Motor valida integridad y regla. |
| F02 | Allow/deny, excepción vigente, evidencia | autoridad revisa excepción |
| F03 | correlation_id, timestamp, actor_ref, decision, policy_version | Repositorio restringido; integridad, retención contextual; excluir secretos y datos innecesarios. |

Los campos son semánticos, no un contrato de wire. Clasificar cada campo con su dueño; si cruza una frontera técnica, seleccionar protocolo, autenticación, esquema y cifrado según escenario. No enviar credenciales ni datos de negocio completos a telemetría.

```mermaid
sequenceDiagram
 participant O as Origen
 participant V as Validador
 participant D as Destino
 participant E as Evidencia
 O->>V: F01 Resultados SAST/SCA/test, versión, riesgo
 alt Entrada y autorización válidas
 V->>D: F02 Allow/deny, excepción vigente, evidencia
 D-->>V: Resultado de la operación
 else Rechazo o fallo
 V-->>O: Prueba requerida ausente: aplicar política de indisponibilidad
 end
 V->>E: F03 decisión, correlación, versión
```

## Security baseline y configuración

| Parámetro o decisión | Lugar de configuración |
|---|---|
| Política versionada, criterio bloqueante, fail strategy | Componente responsable de validación o control, versionado y revisado por el dueño técnico. |
| Identidad y permiso | Emisor, punto de decisión y destino según el escenario. |
| Datos y evidencia | Origen y destino; minimización y control de acceso en repositorio. |
| Comportamiento ante falla | Prueba requerida ausente: aplicar política de indisponibilidad. |

No se fijan umbrales corporativos ni configuraciones de fabricante sin evidencia. La ubicación física, protocolo, campos obligatorios y valores concretos deben completarse por patrón.

```mermaid
flowchart LR
 P["Política: Política versionada, criterio bloqueante, fail strategy"] --> V["Motor valida integridad y regla"]
 V -->|Control aplicado| D["Allow/deny, excepción vigente, evidencia"]
 V -->|Fallo| F["Prueba requerida ausente: aplicar política de indisponibilidad"]
```

## Amenazas y controles

| Escenario | Punto de mitigación | Referencias candidatas |
|---|---|---|
| Prueba requerida ausente | Motor valida integridad y regla; autoridad revisa excepción | SA-11, CA-2, CM-3 |
| Manipulación de la entrada | Validar fuente, integridad y esquema antes de decidir | SI-10 / SI-7 según aplicabilidad |
| Pérdida de trazabilidad | Evidencia protegida, correlación, monitoreo de cobertura | AU-2 / AU-9 según aplicabilidad |

Mapeo orientativo NIST SP 800-53 Rev. 5; requiere revisión por cláusula. Fuentes relacionadas: NIST SSDF 1.1; OWASP ASVS; SLSA 1.2. No equivale a cumplimiento.

## Ingeniería, operación y recuperación

1. Identificar el origen y el destino reales, autoridad, identidad, interfaces y clasificación.
2. Configurar **Política versionada, criterio bloqueante, fail strategy**, con versión y alcance. Implementar **Motor valida integridad y regla; autoridad revisa excepción**.
3. Probar en entorno autorizado; promover por control de cambios.
4. Monitorear F03 y cobertura del control; ante falla: Prueba requerida ausente: aplicar política de indisponibilidad. Verificar recuperación antes de declarar normalización.

```mermaid
flowchart TD
 A["Control y evidencia F03"] --> B{"Resultado esperado y fuente disponible"}
 B -->|Sí| C["Operación normal"]
 B -->|No| D["Prueba requerida ausente: aplicar política de indisponibilidad"]
 D --> E["Revisión, corrección y prueba"]
 E --> B
```

## Validación

| Caso | Entrada | Resultado esperado | Estado |
|---|---|---|---|
| V01 | Resultados SAST/SCA/test, versión, riesgo válidos y autorizados | Allow/deny, excepción vigente, evidencia y evidencia correlacionada | Propuesto |
| V02 | Prueba requerida ausente | Prueba requerida ausente: aplicar política de indisponibilidad | Propuesto |
| V03 | Dependencia o evidencia indisponible | Degradación controlada; escalamiento; no declarar éxito sin evidencia | Propuesto |

```mermaid
flowchart LR
 T["Caso V01 / V02 / V03"] --> V["Motor valida integridad y regla"]
 V --> O["Resultado observado"]
 O --> C{"Coincide con criterio y evidencia"}
 C -->|Sí| P["Registrar prueba aprobada"]
 C -->|No| F["Hallazgo y retest"]
```

Evidencia exigida para declarar prueba ejecutada: versión, alcance, configuración aplicada, entrada sintética, resultado observado, fecha, ejecutor y referencia de evidencia. Ninguna de estas pruebas se ejecutó.

## Decisiones y preguntas regentes

- ¿Qué componente tiene autoridad para validar resultados sast/sca/test, versión, riesgo?
- ¿Qué datos mínimos necesita recibir el destino? ¿Qué datos no deberían cruzar el límite?
- ¿Quién define política versionada, criterio bloqueante, fail strategy y cómo se revierte un cambio?
- ¿Qué evidencia permitiría comprobar el caso V02?
- Current / Target / GAP / ADR: pendientes de evidencia autorizada; no definidos por esta propuesta.
