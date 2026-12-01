# Gestión de Dependencias | Arquitectura e ingeniería

[Capacidad](README.md) · [Dominio](../README.md) · [Modelo transversal](../../.atlas/feature-01/README.md) · [Fuentes](../../.atlas/feature-01/Fuentes.md) · [Especificación de flujos](.engineering/atlas-flows.json)

> Referencia lógica propuesta, sin evidencia de implementación ni validación empírica. Los límites indicados son roles de confianza, no una topología corporativa.

## Arquitectura y límites de confianza

```mermaid
flowchart LR
 subgraph Z1["Origen / entrada"]
 A["Actor o sistema de origen"]
 end
 subgraph Z2["Zona de decisión"]
 B["SCA valida inventario"]
 end
 subgraph Z3["Recurso / consumidor"]
 C["SBOM, hallazgo contextual, decisión"]
 end
 E[("Evidencia protegida")]
 A -->|"F01: Lockfile, PURL, CVE, dependencia transitiva"| B
 B -->|"F02: resultado autorizado"| C
 B -->|"F03: decisión y correlación"| E
 B -->|"Rechazo / degradación"| R["Origen no autorizado: rechazar según gate"]
```

## Flujos, datos y puntos de validación

| Flujo | Datos que viajan | Validación y destino |
|---|---|---|
| F01 | Lockfile, PURL, CVE, dependencia transitiva | SCA valida inventario. |
| F02 | SBOM, hallazgo contextual, decisión | ingeniero verifica explotabilidad y origen |
| F03 | correlation_id, timestamp, actor_ref, decision, policy_version | Repositorio restringido; integridad, retención contextual; excluir secretos y datos innecesarios. |

Los campos son semánticos, no un contrato de wire. Clasificar cada campo con su dueño; si cruza una frontera técnica, seleccionar protocolo, autenticación, esquema y cifrado según escenario. No enviar credenciales ni datos de negocio completos a telemetría.

```mermaid
sequenceDiagram
 participant O as Origen
 participant V as Validador
 participant D as Destino
 participant E as Evidencia
 O->>V: F01 Lockfile, PURL, CVE, dependencia transitiva
 alt Entrada y autorización válidas
 V->>D: F02 SBOM, hallazgo contextual, decisión
 D-->>V: Resultado de la operación
 else Rechazo o fallo
 V-->>O: Origen no autorizado: rechazar según gate
 end
 V->>E: F03 decisión, correlación, versión
```

## Security baseline y configuración

| Parámetro o decisión | Lugar de configuración |
|---|---|
| Versiones, repositorios, excepciones, riesgo | Componente responsable de validación o control, versionado y revisado por el dueño técnico. |
| Identidad y permiso | Emisor, punto de decisión y destino según el escenario. |
| Datos y evidencia | Origen y destino; minimización y control de acceso en repositorio. |
| Comportamiento ante falla | Origen no autorizado: rechazar según gate. |

No se fijan umbrales corporativos ni configuraciones de fabricante sin evidencia. La ubicación física, protocolo, campos obligatorios y valores concretos deben completarse por patrón.

```mermaid
flowchart LR
 P["Política: Versiones, repositorios, excepciones, riesgo"] --> V["SCA valida inventario"]
 V -->|Control aplicado| D["SBOM, hallazgo contextual, decisión"]
 V -->|Fallo| F["Origen no autorizado: rechazar según gate"]
```

## Amenazas y controles

| Escenario | Punto de mitigación | Referencias candidatas |
|---|---|---|
| Origen no autorizado | SCA valida inventario; ingeniero verifica explotabilidad y origen | CM-8, RA-5, SR-11 |
| Manipulación de la entrada | Validar fuente, integridad y esquema antes de decidir | SI-10 / SI-7 según aplicabilidad |
| Pérdida de trazabilidad | Evidencia protegida, correlación, monitoreo de cobertura | AU-2 / AU-9 según aplicabilidad |

Mapeo orientativo NIST SP 800-53 Rev. 5; requiere revisión por cláusula. Fuentes relacionadas: NIST SSDF 1.1; OWASP ASVS; SLSA 1.2. No equivale a cumplimiento.

## Ingeniería, operación y recuperación

1. Identificar el origen y el destino reales, autoridad, identidad, interfaces y clasificación.
2. Configurar **Versiones, repositorios, excepciones, riesgo**, con versión y alcance. Implementar **SCA valida inventario; ingeniero verifica explotabilidad y origen**.
3. Probar en entorno autorizado; promover por control de cambios.
4. Monitorear F03 y cobertura del control; ante falla: Origen no autorizado: rechazar según gate. Verificar recuperación antes de declarar normalización.

```mermaid
flowchart TD
 A["Control y evidencia F03"] --> B{"Resultado esperado y fuente disponible"}
 B -->|Sí| C["Operación normal"]
 B -->|No| D["Origen no autorizado: rechazar según gate"]
 D --> E["Revisión, corrección y prueba"]
 E --> B
```

## Validación

| Caso | Entrada | Resultado esperado | Estado |
|---|---|---|---|
| V01 | Lockfile, PURL, CVE, dependencia transitiva válidos y autorizados | SBOM, hallazgo contextual, decisión y evidencia correlacionada | Propuesto |
| V02 | Origen no autorizado | Origen no autorizado: rechazar según gate | Propuesto |
| V03 | Dependencia o evidencia indisponible | Degradación controlada; escalamiento; no declarar éxito sin evidencia | Propuesto |

```mermaid
flowchart LR
 T["Caso V01 / V02 / V03"] --> V["SCA valida inventario"]
 V --> O["Resultado observado"]
 O --> C{"Coincide con criterio y evidencia"}
 C -->|Sí| P["Registrar prueba aprobada"]
 C -->|No| F["Hallazgo y retest"]
```

Evidencia exigida para declarar prueba ejecutada: versión, alcance, configuración aplicada, entrada sintética, resultado observado, fecha, ejecutor y referencia de evidencia. Ninguna de estas pruebas se ejecutó.

## Decisiones y preguntas regentes

- ¿Qué componente tiene autoridad para validar lockfile, purl, cve, dependencia transitiva?
- ¿Qué datos mínimos necesita recibir el destino? ¿Qué datos no deberían cruzar el límite?
- ¿Quién define versiones, repositorios, excepciones, riesgo y cómo se revierte un cambio?
- ¿Qué evidencia permitiría comprobar el caso V02?
- Current / Target / GAP / ADR: pendientes de evidencia autorizada; no definidos por esta propuesta.
