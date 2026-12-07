# Revisión de nuevo flujo de datos sensibles

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un cambio que agrega un flujo de datos sensibles o cruza un límite de confianza se revisa antes de construirse y deja sus decisiones en el backlog.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Disparo de la revisión, diagrama del flujo, decisión de diseño y traslado de criterios de aceptación al backlog |
| Fuera de alcance | Pruebas de seguridad de la implementación y respuesta a incidentes |

## Aplicabilidad

**Úsalo cuando:** los cambios que mueven datos sensibles a nuevos destinos se descubren al auditar o tras un incidente.

**No lo uses (o adáptalo) cuando:** los cambios son menores, sin datos sensibles ni límites nuevos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo agrega un proveedor externo de análisis para «mejorar la experiencia» y le envía el correo y el documento del cliente. Nadie de seguridad lo revisó: el proveedor no tenía contrato de tratamiento de datos y la transferencia solo se descubrió un año después en una auditoría.

**La idea.** Un cambio que cruza un límite de confianza o agrega datos sensibles dispara una revisión. El equipo presenta un diagrama versionado; el arquitecto valida destinatario, propósito, autenticación y minimización, y las decisiones quedan como una decisión de arquitectura con criterios de aceptación que entran al backlog.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se solicita la revisión del flujo**

El product owner describe el flujo con un DFD y la clasificación de los datos.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PO["Product owner<br/>&nbsp;"]
  A["👤 Product owner<br/>cambio aún no revisado"]
  DFD[/"🧭 Diagrama de flujo de datos"/]
 end
 subgraph SEG["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡️ Arquitecto de seguridad<br/>destino, propósito, minimización"]
 end
 A -->|"F05 · adjuntar DFD"| DFD
 A -->|"F01 · propuesta de cambio con diagrama"| B
 B -->|"F03 · resultado"| A
 style PO fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Product owner → Diagrama de flujo de datos | Entrega de diseño | dfd_ref, límites | 🔒 interno | Se exige el DFD con límites de confianza |
| F01 | Product owner → Arquitecto de seguridad | Diagrama de flujo y propuesta versionados | change_id, asset, boundary, classification | 🔒 interno | El arquitecto valida destinatario, propósito, flujo, autenticación y minimización antes de aprobar. |
| F03 | Arquitecto de seguridad → Product owner | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Seguridad revisa límites y controles**

Se revisan límites de confianza, cifrado, acceso y retención del nuevo flujo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEG["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡️ Arquitecto de seguridad<br/>destino, propósito, minimización"]
  CLA[("🏷️ Clasificación de los datos")]
 end
 B -->|"F06 · confirmar la clasificación"| CLA
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Arquitecto de seguridad → Clasificación de los datos | Consulta de clasificación | data_class | 🔒 interno | La clasificación la define el dueño de los datos |

**3. Se decide y se registra en el backlog**

Los controles exigidos pasan al backlog; la aceptación de riesgo la hace la autoridad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEG["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡️ Arquitecto de seguridad<br/>destino, propósito, minimización"]
  AUT{{"✅ Autoridad de aceptación"}}
 end
 subgraph BAC["Backlog y decisión<br/>&nbsp;"]
  C[("⚙️ Backlog y decisión<br/>criterios de aceptación")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F07 · riesgo residual a aceptar"| AUT
 B -->|"F02 · decisión y criterios"| C
 B -.->|"F04 · decisión y correlación"| L
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style BAC fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Arquitecto de seguridad → Autoridad de aceptación | Solicitud de decisión | riesgo, tratamiento | 🔒 interno | Solo la autoridad acepta |
| F02 | Arquitecto de seguridad → Backlog y decisión | Decisión de arquitectura y criterios de aceptación | adr_id, control_ref, test_ref, owner | 🔒 interno | El dueño comprueba que los criterios entran al backlog con pruebas asociadas. |
| F04 | Arquitecto de seguridad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Product owner<br/>cambio aún no revisado
 participant n_DFD as 🧭 Diagrama de flujo de datos
 participant n_B as 🛡️ Arquitecto de seguridad<br/>destino, propósito, minimización
 participant n_CLA as 🏷️ Clasificación de los datos
 participant n_AUT as ✅ Autoridad de aceptación
 participant n_C as ⚙️ Backlog y decisión<br/>criterios de aceptación
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se solicita la revisión del flujo
 n_A->>n_DFD: F05 · adjuntar DFD
 n_A->>n_B: F01 · propuesta de cambio con diagrama
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_CLA: 2. Seguridad revisa límites y controles
 n_B->>n_CLA: F06 · confirmar la clasificación
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se decide y se registra en el backlog
 n_B->>n_AUT: F07 · riesgo residual a aceptar
 n_B->>n_C: F02 · decisión y criterios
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
 subgraph S1["1 · Detectar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Disparador de revisión"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Documentar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Evidencia de diseño"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Excepciones"]
  direction TB
  sp3[" "]:::sep
  c3_1["Excepciones autorizadas"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Datos sensibles enviados a un tercero sin base"]:::amen
  g1_2["Cambios aprobados sin dejar rastro de la decisión"]:::amen
  g1_3["La decisión no se implementa"]:::amen
  g1_4["Excepción sin autorización que salta la revisión"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SA-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SA-17"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20by%20Design/Patrones/Revisi%C3%B3n%20de%20nuevo%20flujo%20de%20datos%20sensibles/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Detectar** — _¿El cambio cruza un límite o mueve datos sensibles?_<br>Si falla: cambios sin revisar.
- **2 · Documentar** — _¿Hay diagrama y decisión?_<br>Si falla: decisiones sin rastro.
- **3 · Excepciones** — _¿Quién acepta el riesgo?_<br>Si falla: excepciones informales.
- **4 · Registrar** — _¿Queda trazabilidad?_<br>Si falla: no se puede auditar.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Detectar | Disparador de revisión | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Documentar | Evidencia de diseño | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Excepciones | Excepciones autorizadas | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Datos sensibles enviados a un tercero sin base](Validacion.md#v01) · [Cambios aprobados sin dejar rastro de la decisión](Validacion.md#v02) · [La decisión no se implementa](Validacion.md#v02) · [Excepción sin autorización que salta la revisión](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | Datos sensibles enviados a un tercero sin base | Revisión obligatoria ante un límite nuevo | Disparador de revisión | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | R · Repudio | Cambios aprobados sin dejar rastro de la decisión | Decisión y diagrama versionados | Evidencia de diseño | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | La decisión no se implementa | Criterios con responsable y prueba | Evidencia de diseño | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Excepción sin autorización que salta la revisión | Excepciones autorizadas y registradas | Excepciones autorizadas | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Product owner → Diagrama de flujo de datos | Entrega de diseño | dfd_ref, límites | 🔒 interno | Se exige el DFD con límites de confianza |
| F01 | Product owner → Arquitecto de seguridad | Diagrama de flujo y propuesta versionados | change_id, asset, boundary, classification | 🔒 interno | El arquitecto valida destinatario, propósito, flujo, autenticación y minimización antes de aprobar. |
| F06 | Arquitecto de seguridad → Clasificación de los datos | Consulta de clasificación | data_class | 🔒 interno | La clasificación la define el dueño de los datos |
| F07 | Arquitecto de seguridad → Autoridad de aceptación | Solicitud de decisión | riesgo, tratamiento | 🔒 interno | Solo la autoridad acepta |
| F02 | Arquitecto de seguridad → Backlog y decisión | Decisión de arquitectura y criterios de aceptación | adr_id, control_ref, test_ref, owner | 🔒 interno | El dueño comprueba que los criterios entran al backlog con pruebas asociadas. |
| F03 | Arquitecto de seguridad → Product owner | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Arquitecto de seguridad → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"change_id": "CH-01", "asset": "datos-cliente", "boundary": "nuevo-tercero", "classification": "confidencial", "adr_id": "ADR-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Disparador de revisión | `nuevo límite de confianza o dato sensible` | Arquitecto de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-8: Security and Privacy Engineering Principles | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Evidencia de diseño | `diagrama y decisión versionados` | Arquitecto de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-17: Developer Security and Privacy Architecture and Design | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Excepciones autorizadas | `con responsable y vencimiento` | Arquitecto de seguridad | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Disparador de revisión | `nuevo límite de confianza o dato sensible` | la revisión se dispara por cada nuevo límite de confianza, destinatario externo o clase de dato sensible | Cambios riesgosos que nadie revisa. | Revisar todo cambio satura al equipo de arquitectura y retrasa las entregas. | V01 |
| Evidencia de diseño | `diagrama y decisión versionados` | cada revisión deja un diagrama de flujo y una decisión de arquitectura versionados | Las decisiones solo viven en la memoria de las personas. | Documentar demasiado enlentece; se limita a lo necesario para decidir y auditar. | V02 |
| Excepciones autorizadas | `con responsable y vencimiento` | toda excepción la autoriza quien acepta el riesgo, con motivo y fecha límite | Excepciones informales y permanentes. | Exigir autorización formal retrasa cambios urgentes; se prevé una vía rápida con revisión posterior. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Arquitecto de seguridad | [Parámetros del componente](config.yaml) | [Disparador de revisión](Validacion.md#v01)<br>[Evidencia de diseño](Validacion.md#v02)<br>[Excepciones autorizadas](Validacion.md#v03) |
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

- Revisión pendiente al llegar la fecha de entrega: el cambio no sale con datos sensibles sin decisión; se ofrece una alternativa sin ese dato.
- Cambio ya desplegado sin revisión: revisión retroactiva y decisión de mantener, ajustar o retirar.
- Desacuerdo entre producto y seguridad: escalar a quien acepta el riesgo.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir los disparadores de revisión.
2. Usar una plantilla de diagrama y decisión.
3. Medir cambios sin revisar descubiertos después.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-8: Security and Privacy Engineering Principles. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-17: Developer Security and Privacy Architecture and Design. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
