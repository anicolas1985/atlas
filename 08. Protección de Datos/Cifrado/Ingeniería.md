# Cifrado | Arquitectura e ingeniería

[Capacidad](README.md) · [Dominio](../README.md) · [Modelo transversal](../../.atlas/feature-01/README.md) · [Fuentes](../../.atlas/feature-01/Fuentes.md) · [Especificación de flujos](.engineering/atlas-flows.json)

> Referencia lógica propuesta, sin evidencia de implementación ni validación empírica. Los límites indicados son roles de confianza, no una topología corporativa.

## Arquitectura y límites de confianza

```mermaid
flowchart LR
 subgraph Z1["Origen / entrada"]
 A["Actor o sistema de origen"]
 end
 subgraph Z2["Zona de decisión"]
 B["Biblioteca valida algoritmo y autenticidad"]
 end
 subgraph Z3["Recurso / consumidor"]
 C["Ciphertext o canal, metadatos criptográficos"]
 end
 E[("Evidencia protegida")]
 A -->|"F01: Dato, contexto, clave referenciada, algoritmo"| B
 B -->|"F02: resultado autorizado"| C
 B -->|"F03: decisión y correlación"| E
 B -->|"Rechazo / degradación"| R["Tag o certificado inválido: rechazar"]
```

## Flujos, datos y puntos de validación

| Flujo | Datos que viajan | Validación y destino |
|---|---|---|
| F01 | Dato, contexto, clave referenciada, algoritmo | Biblioteca valida algoritmo y autenticidad. |
| F02 | Ciphertext o canal, metadatos criptográficos | KMS valida permiso |
| F03 | correlation_id, timestamp, actor_ref, decision, policy_version | Repositorio restringido; integridad, retención contextual; excluir secretos y datos innecesarios. |

Los campos son semánticos, no un contrato de wire. Clasificar cada campo con su dueño; si cruza una frontera técnica, seleccionar protocolo, autenticación, esquema y cifrado según escenario. No enviar credenciales ni datos de negocio completos a telemetría.

```mermaid
sequenceDiagram
 participant O as Origen
 participant V as Validador
 participant D as Destino
 participant E as Evidencia
 O->>V: F01 Dato, contexto, clave referenciada, algoritmo
 alt Entrada y autorización válidas
 V->>D: F02 Ciphertext o canal, metadatos criptográficos
 D-->>V: Resultado de la operación
 else Rechazo o fallo
 V-->>O: Tag o certificado inválido: rechazar
 end
 V->>E: F03 decisión, correlación, versión
```

## Security baseline y configuración

| Parámetro o decisión | Lugar de configuración |
|---|---|
| Suite permitida, nonce único según algoritmo, gestión de claves | Componente responsable de validación o control, versionado y revisado por el dueño técnico. |
| Identidad y permiso | Emisor, punto de decisión y destino según el escenario. |
| Datos y evidencia | Origen y destino; minimización y control de acceso en repositorio. |
| Comportamiento ante falla | Tag o certificado inválido: rechazar. |

No se fijan umbrales corporativos ni configuraciones de fabricante sin evidencia. La ubicación física, protocolo, campos obligatorios y valores concretos deben completarse por patrón.

```mermaid
flowchart LR
 P["Política: Suite permitida, nonce único según algoritmo, gestión de claves"] --> V["Biblioteca valida algoritmo y autenticidad"]
 V -->|Control aplicado| D["Ciphertext o canal, metadatos criptográficos"]
 V -->|Fallo| F["Tag o certificado inválido: rechazar"]
```

## Amenazas y controles

| Escenario | Punto de mitigación | Referencias candidatas |
|---|---|---|
| Tag o certificado inválido | Biblioteca valida algoritmo y autenticidad; KMS valida permiso | SC-12, SC-13, SC-28 |
| Manipulación de la entrada | Validar fuente, integridad y esquema antes de decidir | SI-10 / SI-7 según aplicabilidad |
| Pérdida de trazabilidad | Evidencia protegida, correlación, monitoreo de cobertura | AU-2 / AU-9 según aplicabilidad |

Mapeo orientativo NIST SP 800-53 Rev. 5; requiere revisión por cláusula. Fuentes relacionadas: NIST CSF 2.0; CIS Controls 8.1. No equivale a cumplimiento.

## Ingeniería, operación y recuperación

1. Identificar el origen y el destino reales, autoridad, identidad, interfaces y clasificación.
2. Configurar **Suite permitida, nonce único según algoritmo, gestión de claves**, con versión y alcance. Implementar **Biblioteca valida algoritmo y autenticidad; KMS valida permiso**.
3. Probar en entorno autorizado; promover por control de cambios.
4. Monitorear F03 y cobertura del control; ante falla: Tag o certificado inválido: rechazar. Verificar recuperación antes de declarar normalización.

```mermaid
flowchart TD
 A["Control y evidencia F03"] --> B{"Resultado esperado y fuente disponible"}
 B -->|Sí| C["Operación normal"]
 B -->|No| D["Tag o certificado inválido: rechazar"]
 D --> E["Revisión, corrección y prueba"]
 E --> B
```

## Validación

| Caso | Entrada | Resultado esperado | Estado |
|---|---|---|---|
| V01 | Dato, contexto, clave referenciada, algoritmo válidos y autorizados | Ciphertext o canal, metadatos criptográficos y evidencia correlacionada | Propuesto |
| V02 | Tag o certificado inválido | Tag o certificado inválido: rechazar | Propuesto |
| V03 | Dependencia o evidencia indisponible | Degradación controlada; escalamiento; no declarar éxito sin evidencia | Propuesto |

```mermaid
flowchart LR
 T["Caso V01 / V02 / V03"] --> V["Biblioteca valida algoritmo y autenticidad"]
 V --> O["Resultado observado"]
 O --> C{"Coincide con criterio y evidencia"}
 C -->|Sí| P["Registrar prueba aprobada"]
 C -->|No| F["Hallazgo y retest"]
```

Evidencia exigida para declarar prueba ejecutada: versión, alcance, configuración aplicada, entrada sintética, resultado observado, fecha, ejecutor y referencia de evidencia. Ninguna de estas pruebas se ejecutó.

## Decisiones y preguntas regentes

- ¿Qué componente tiene autoridad para validar dato, contexto, clave referenciada, algoritmo?
- ¿Qué datos mínimos necesita recibir el destino? ¿Qué datos no deberían cruzar el límite?
- ¿Quién define suite permitida, nonce único según algoritmo, gestión de claves y cómo se revierte un cambio?
- ¿Qué evidencia permitiría comprobar el caso V02?
- Current / Target / GAP / ADR: pendientes de evidencia autorizada; no definidos por esta propuesta.
