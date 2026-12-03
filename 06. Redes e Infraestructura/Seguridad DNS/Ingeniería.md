# Seguridad DNS | Arquitectura e ingeniería

[Capacidad](README.md) · [Dominio](../README.md) · [Modelo transversal](../../.atlas/feature-01/README.md) · [Fuentes](../../.atlas/feature-01/Fuentes.md) · [Especificación de flujos](.engineering/atlas-flows.json)

> Referencia lógica propuesta, sin evidencia de implementación ni validación empírica. Los límites indicados son roles de confianza, no una topología corporativa.

## Arquitectura y límites de confianza

```mermaid
flowchart LR
 subgraph Z1["Origen / entrada"]
 A["Actor o sistema de origen"]
 end
 subgraph Z2["Zona de decisión"]
 B["Resolver valida política y DNSSEC cuando corresponda"]
 end
 subgraph Z3["Recurso / consumidor"]
 C["Respuesta DNS, evento de política"]
 end
 E[("Evidencia protegida")]
 A -->|"F01: Nombre, tipo de consulta, origen"| B
 B -->|"F02: resultado autorizado"| C
 B -->|"F03: decisión y correlación"| E
 B -->|"Rechazo / degradación"| R["Respuesta inválida o dominio bloqueado: no resolver según política"]
```

## Flujos, datos y puntos de validación

| Flujo | Datos que viajan | Validación y destino |
|---|---|---|
| F01 | Nombre, tipo de consulta, origen | Resolver valida política y DNSSEC cuando corresponda. |
| F02 | Respuesta DNS, evento de política | Consumidor verifica alcance, integridad y permiso antes de usar el resultado. |
| F03 | correlation_id, timestamp, actor_ref, decision, policy_version | Repositorio restringido; integridad, retención contextual; excluir secretos y datos innecesarios. |

Los campos son semánticos, no un contrato de wire. Clasificar cada campo con su dueño; si cruza una frontera técnica, seleccionar protocolo, autenticación, esquema y cifrado según escenario. No enviar credenciales ni datos de negocio completos a telemetría.

```mermaid
sequenceDiagram
 participant O as Origen
 participant V as Validador
 participant D as Destino
 participant E as Evidencia
 O->>V: F01 Nombre, tipo de consulta, origen
 alt Entrada y autorización válidas
 V->>D: F02 Respuesta DNS, evento de política
 D-->>V: Resultado de la operación
 else Rechazo o fallo
 V-->>O: Respuesta inválida o dominio bloqueado: no resolver según política
 end
 V->>E: F03 decisión, correlación, versión
```

## Security baseline y configuración

| Parámetro o decisión | Lugar de configuración |
|---|---|
| Resolvers permitidos, política, logging, TTL | Componente responsable de validación o control, versionado y revisado por el dueño técnico. |
| Identidad y permiso | Emisor, punto de decisión y destino según el escenario. |
| Datos y evidencia | Origen y destino; minimización y control de acceso en repositorio. |
| Comportamiento ante falla | Respuesta inválida o dominio bloqueado: no resolver según política. |

No se fijan umbrales corporativos ni configuraciones de fabricante sin evidencia. La ubicación física, protocolo, campos obligatorios y valores concretos deben completarse por patrón.

```mermaid
flowchart LR
 P["Política: Resolvers permitidos, política, logging, TTL"] --> V["Resolver valida política y DNSSEC cuando corresponda"]
 V -->|Control aplicado| D["Respuesta DNS, evento de política"]
 V -->|Fallo| F["Respuesta inválida o dominio bloqueado: no resolver según política"]
```

## Amenazas y controles

| Escenario | Punto de mitigación | Referencias candidatas |
|---|---|---|
| Respuesta inválida o dominio bloqueado | Resolver valida política y DNSSEC cuando corresponda | SC-20, SC-21, SC-22 |
| Manipulación de la entrada | Validar fuente, integridad y esquema antes de decidir | SI-10 / SI-7 según aplicabilidad |
| Pérdida de trazabilidad | Evidencia protegida, correlación, monitoreo de cobertura | AU-2 / AU-9 según aplicabilidad |

Mapeo orientativo NIST SP 800-53 Rev. 5; requiere revisión por cláusula. Fuentes relacionadas: NIST SP 800-207; IETF RFC según interfaz. No equivale a cumplimiento.

## Ingeniería, operación y recuperación

1. Identificar el origen y el destino reales, autoridad, identidad, interfaces y clasificación.
2. Configurar **Resolvers permitidos, política, logging, TTL**, con versión y alcance. Implementar **Resolver valida política y DNSSEC cuando corresponda**.
3. Probar en entorno autorizado; promover por control de cambios.
4. Monitorear F03 y cobertura del control; ante falla: Respuesta inválida o dominio bloqueado: no resolver según política. Verificar recuperación antes de declarar normalización.

```mermaid
flowchart TD
 A["Control y evidencia F03"] --> B{"Resultado esperado y fuente disponible"}
 B -->|Sí| C["Operación normal"]
 B -->|No| D["Respuesta inválida o dominio bloqueado: no resolver según política"]
 D --> E["Revisión, corrección y prueba"]
 E --> B
```

## Validación

| Caso | Entrada | Resultado esperado | Estado |
|---|---|---|---|
| V01 | Nombre, tipo de consulta, origen válidos y autorizados | Respuesta DNS, evento de política y evidencia correlacionada | Propuesto |
| V02 | Respuesta inválida o dominio bloqueado | Respuesta inválida o dominio bloqueado: no resolver según política | Propuesto |
| V03 | Dependencia o evidencia indisponible | Degradación controlada; escalamiento; no declarar éxito sin evidencia | Propuesto |

```mermaid
flowchart LR
 T["Caso V01 / V02 / V03"] --> V["Resolver valida política y DNSSEC cuando corresponda"]
 V --> O["Resultado observado"]
 O --> C{"Coincide con criterio y evidencia"}
 C -->|Sí| P["Registrar prueba aprobada"]
 C -->|No| F["Hallazgo y retest"]
```

Evidencia exigida para declarar prueba ejecutada: versión, alcance, configuración aplicada, entrada sintética, resultado observado, fecha, ejecutor y referencia de evidencia. Ninguna de estas pruebas se ejecutó.

## Decisiones y preguntas regentes

- ¿Qué componente tiene autoridad para validar nombre, tipo de consulta, origen?
- ¿Qué datos mínimos necesita recibir el destino? ¿Qué datos no deberían cruzar el límite?
- ¿Quién define resolvers permitidos, política, logging, ttl y cómo se revierte un cambio?
- ¿Qué evidencia permitiría comprobar el caso V02?
- Current / Target / GAP / ADR: pendientes de evidencia autorizada; no definidos por esta propuesta.
