# Operación degradada derivada de BIA

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un proceso crítico tiene un modo de operación degradado definido, derivado del análisis de impacto, y probado en ejercicios.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Tolerancias de la BIA, procedimiento alternativo, activación del modo degradado y registro de tiempo e impacto |
| Fuera de alcance | Recuperación técnica ante desastres |

## Aplicabilidad

**Úsalo cuando:** un proceso depende de sistemas que pueden fallar y la organización debe seguir operando de forma limitada.

**No lo uses (o adáptalo) cuando:** el proceso puede interrumpirse sin consecuencias.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Falla el sistema de cobro y el área de ventas no sabe cuánto puede esperar el negocio ni qué hacer mientras tanto. Improvisan cobros manuales sin registro. Al restaurar el sistema, hay miles de transacciones imposibles de conciliar.

**La idea.** El dueño del proceso documenta, con un análisis de impacto, cuánto tolera una interrupción, de qué depende y cuál es el procedimiento alternativo. Al declarar la interrupción, el coordinador activa el modo degradado con límites y registra el tiempo y el impacto. El procedimiento se ejercita antes de necesitarlo.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se declara la interrupción**

El dueño del proceso indica el impacto y el plazo tolerable.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Dueño de proceso<br/>&nbsp;"]
  A["🧑‍💼 Dueño de proceso<br/>conoce el impacto"]
 end
 subgraph COO["Coordinación de continuidad<br/>&nbsp;"]
  B["🛡️ Coordinador de continuidad"]
 end
 A -->|"F01 · declaración de interrupción"| B
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño de proceso → Coordinador de continuidad | Análisis de impacto y declaración | process_id, dependency, impact, outage_ref | 🔒 interno | El coordinador verifica la tolerancia, la dependencia y el procedimiento alternativo autorizado. |
| F03 | Coordinador de continuidad → Dueño de proceso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se activa el modo degradado**

El coordinador consulta el BIA y activa el procedimiento correspondiente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COO["Coordinación de continuidad<br/>&nbsp;"]
  B["🛡️ Coordinador de continuidad"]
  BIA[("📊 BIA: tolerancia y dependencias")]
  PRO[/"📘 Procedimiento degradado"/]
 end
 B -->|"F05 · consultar tolerancia y dependencias"| BIA
 B -->|"F06 · seleccionar procedimiento"| PRO
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Coordinador de continuidad → BIA: tolerancia y dependencias | Consulta de BIA | proceso, RTO | 🔒 interno | La decisión usa el BIA vigente |
| F06 | Coordinador de continuidad → Procedimiento degradado | Selección | procedimiento | 🔒 interno | Se ensaya antes de necesitarlo |

**3. Se opera y se retorna**

El equipo opera con funciones reducidas y el retorno a normal se registra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COO["Coordinación de continuidad<br/>&nbsp;"]
  B["🛡️ Coordinador de continuidad"]
 end
 subgraph EQU["Operación<br/>&nbsp;"]
  C["🧑‍🔧 Equipo en modo degradado"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · activación del modo degradado"| C
 B -.->|"F04 · decisión y correlación"| L
 style COO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EQU fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Coordinador de continuidad → Equipo en modo degradado | Activación del modo degradado | process_id, plan_ref, mode, start_at | 🔒 interno | El equipo valida la operación mínima y sus límites; registra el tiempo y el impacto. |
| F04 | Coordinador de continuidad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 🧑‍💼 Dueño de proceso<br/>conoce el impacto
 participant n_B as 🛡️ Coordinador de continuidad
 participant n_BIA as 📊 BIA: tolerancia y dependencias
 participant n_PRO as 📘 Procedimiento degradado
 participant n_C as 🧑‍🔧 Equipo en modo degradado
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se declara la interrupción
 n_A->>n_B: F01 · declaración de interrupción
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_PRO: 2. Se activa el modo degradado
 n_B->>n_BIA: F05 · consultar tolerancia y dependencias
 n_B->>n_PRO: F06 · seleccionar procedimiento
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se opera y se retorna
 n_B->>n_C: F02 · activación del modo degradado
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Medir el impacto"]
  direction TB
  sp1[" "]:::sep
  c1_1["Objetivos aprobados por el análisis de impacto"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Preparar la alternativa"]
  direction TB
  sp2[" "]:::sep
  c2_1["Procedimiento alternativo ejercitado"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Operar degradado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Registro del modo degradado"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se desconoce cuánto tolera el proceso"]:::amen
  g1_2["Una dependencia crítica no está identificada"]:::amen
  g1_3["El procedimiento alternativo nunca se ensayó y no funciona"]:::amen
  g1_4["No se puede conciliar lo hecho en modo degradado"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CP-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · RA-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CP-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CP-10"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Continuidad%20del%20Negocio/Patrones/Operaci%C3%B3n%20degradada%20derivada%20de%20BIA/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Medir el impacto** — _¿Cuánto tolera?_<br>Si falla: objetivos sin base.
- **2 · Preparar la alternativa** — _¿Funciona?_<br>Si falla: plan que nunca se probó.
- **3 · Operar degradado** — _¿Qué se hace?_<br>Si falla: improvisación.
- **4 · Registrar** — _¿Qué se decidió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Medir el impacto | Objetivos aprobados por el análisis de impacto | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Preparar la alternativa | Procedimiento alternativo ejercitado | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Operar degradado | Registro del modo degradado | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se desconoce cuánto tolera el proceso](Validacion.md#v01) · [Una dependencia crítica no está identificada](Validacion.md#v01) · [El procedimiento alternativo nunca se ensayó y no funciona](Validacion.md#v02) · [No se puede conciliar lo hecho en modo degradado](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CP-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-10](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | Se desconoce cuánto tolera el proceso | Objetivos aprobados por BIA | Objetivos aprobados por el análisis de impacto | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Una dependencia crítica no está identificada | Dependencias en el análisis | Objetivos aprobados por el análisis de impacto | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | El procedimiento alternativo nunca se ensayó y no funciona | Procedimiento alternativo ejercitado | Procedimiento alternativo ejercitado | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se puede conciliar lo hecho en modo degradado | Registro de tiempo, impacto y transacciones | Registro del modo degradado | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño de proceso → Coordinador de continuidad | Análisis de impacto y declaración | process_id, dependency, impact, outage_ref | 🔒 interno | El coordinador verifica la tolerancia, la dependencia y el procedimiento alternativo autorizado. |
| F05 | Coordinador de continuidad → BIA: tolerancia y dependencias | Consulta de BIA | proceso, RTO | 🔒 interno | La decisión usa el BIA vigente |
| F06 | Coordinador de continuidad → Procedimiento degradado | Selección | procedimiento | 🔒 interno | Se ensaya antes de necesitarlo |
| F02 | Coordinador de continuidad → Equipo en modo degradado | Activación del modo degradado | process_id, plan_ref, mode, start_at | 🔒 interno | El equipo valida la operación mínima y sus límites; registra el tiempo y el impacto. |
| F03 | Coordinador de continuidad → Dueño de proceso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Coordinador de continuidad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"process_id": "P-01", "dependency": "sistema-cobro", "impact": "alto", "plan_ref": "PL-01", "mode": "degradado", "start_at": "2030-01-01T00:00:00Z"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Objetivos aprobados por el análisis de impacto | `aprobados` | Coordinador de continuidad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: Contingency Plan; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-9: Criticality Analysis | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Procedimiento alternativo ejercitado | `ejercitado` | Equipo de operación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: Contingency Plan Testing | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Registro del modo degradado | `tiempo, impacto y transacciones` | Equipo de operación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: Contingency Plan; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: System Recovery and Reconstitution | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Objetivos aprobados por el análisis de impacto | `aprobados` | RTO y RPO aprobados por el dueño del proceso con base en un análisis de impacto | Objetivos sin fundamento que no se pueden cumplir. | Objetivos muy ajustados exigen inversión alta. | V01 |
| Procedimiento alternativo ejercitado | `ejercitado` | el procedimiento alternativo se prueba en ejercicios periódicos | Un plan que nunca se usó falla al necesitarlo. | Los ejercicios consumen tiempo y capacidad. | V02 |
| Registro del modo degradado | `tiempo, impacto y transacciones` | durante el modo degradado se registra el inicio, el impacto y lo realizado, para conciliar | Imposible conciliar después de la crisis. | Registrar en plena crisis añade carga; se simplifica el formato. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Coordinador de continuidad | [Parámetros del componente](config.yaml) | [Objetivos aprobados por el análisis de impacto](Validacion.md#v01) |
| Equipo de operación | [Parámetros del componente](config.yaml) | [Procedimiento alternativo ejercitado](Validacion.md#v02)<br>[Registro del modo degradado](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Dependencia no recuperable: extender el modo degradado con aprobación.
- Modo degradado supera la tolerancia: escalar.
- Regreso a lo normal: conciliar antes de cerrar.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Realizar o actualizar el análisis de impacto.
2. Documentar el procedimiento alternativo.
3. Ensayarlo.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-2: Contingency Plan. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-9: Criticality Analysis. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-4: Contingency Plan Testing. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-10: System Recovery and Reconstitution. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
