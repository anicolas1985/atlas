# Requisitos de seguridad en contratación

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los requisitos de seguridad se traducen en cláusulas exigibles, con una matriz cláusula-requisito y verificación de que la versión final las conserva.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Plazos de notificación, derechos de auditoría, plan de salida, exigibilidad legal y verificación de la versión final |
| Fuera de alcance | Operación del proveedor tras la firma |

## Aplicabilidad

**Úsalo cuando:** un contrato firmado debe respaldar legalmente los requisitos de seguridad, sin depender de promesas informales.

**No lo uses (o adáptalo) cuando:** el servicio es de bajo riesgo y se usa un contrato estándar sin negociación.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se negocia un contrato con una cláusula de notificación de incidentes en 24 horas. En la versión final, tras varios intercambios, Legal elimina la cláusula de salida y suaviza la notificación. Al ocurrir un incidente, el proveedor avisa en diez días y no hay forma de migrar.

**La idea.** Seguridad y Legal acuerdan requisitos y los traducen en cláusulas con cambios controlados. Legal valida exigibilidad y seguridad valida cobertura. Una matriz cláusula-requisito acompaña el expediente y Compras comprueba que la versión final las conserve antes de la firma.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se redactan las cláusulas**

Seguridad y Legal parten del catálogo y definen plazos, auditoría y salida.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEG["Seguridad y legal<br/>&nbsp;"]
  A["👤 Seguridad y legal<br/>fijan requisitos"]
  CAT[/"📚 Catálogo de cláusulas"/]
 end
 subgraph REV["Revisión de cláusulas<br/>&nbsp;"]
  B["🛡️ Revisión de cláusulas<br/>exigibilidad y cobertura"]
 end
 A -->|"F05 · tomar cláusulas del catálogo"| CAT
 A -->|"F01 · redacción de cláusulas"| B
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REV fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Seguridad y legal → Catálogo de cláusulas | Lectura de catálogo | requirement_id, cláusula tipo | 🔒 interno | Se parte de cláusulas aprobadas |
| F01 | Seguridad y legal → Revisión de cláusulas | Documento con cambios controlados | contract_id, requirement_id, topic, service_scope | 🔒 interno | Legal valida la exigibilidad; seguridad valida cobertura y evidencia técnica. |

**2. Se revisa exigibilidad y cobertura**

Legal valida que sea exigible; seguridad, que cubra el requisito.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SEG["Seguridad y legal<br/>&nbsp;"]
  A["👤 Seguridad y legal<br/>fijan requisitos"]
 end
 subgraph REV["Revisión de cláusulas<br/>&nbsp;"]
  B["🛡️ Revisión de cláusulas<br/>exigibilidad y cobertura"]
  COB{{"🧾 Cobertura de requisitos"}}
 end
 subgraph EXP["Expediente de contrato<br/>&nbsp;"]
  C[("⚙️ Expediente de contrato<br/>matriz y versión final")]
 end
 B -->|"F06 · contrastar con requisitos"| COB
 B -->|"F02 · matriz y versión final"| C
 B -->|"F03 · resultado"| A
 style SEG fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style REV fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style EXP fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Revisión de cláusulas → Cobertura de requisitos | Matriz de cobertura | requirement_id, clause_ref | 🔒 interno | Un requisito sin cláusula se señala |
| F02 | Revisión de cláusulas → Expediente de contrato | Matriz cláusula-requisito | contract_id, clause_ref, owner, status | 🔒 interno | Compras comprueba la versión final y la aprobación. |
| F03 | Revisión de cláusulas → Seguridad y legal | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se verifica la versión final**

Compras comprueba que la versión firmada conserve cada cláusula de la matriz.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REV["Revisión de cláusulas<br/>&nbsp;"]
  B["🛡️ Revisión de cláusulas<br/>exigibilidad y cobertura"]
 end
 subgraph EXP["Expediente de contrato<br/>&nbsp;"]
  C[("⚙️ Expediente de contrato<br/>matriz y versión final")]
  L[("🗄️ Registro protegido")]
  FIN{{"🔎 Verificación de versión final"}}
 end
 C -->|"F07 · comparar versión final con la matriz"| FIN
 B -.->|"F04 · decisión y correlación"| L
 style REV fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style EXP fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Expediente de contrato → Verificación de versión final | Verificación | contract_id, versión | 🔒 interno | Una cláusula eliminada bloquea la firma |
| F04 | Revisión de cláusulas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟨 Gobierno y decisión · 🟧 Borde · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Seguridad y legal<br/>fijan requisitos
 participant n_CAT as 📚 Catálogo de cláusulas
 participant n_B as 🛡️ Revisión de cláusulas<br/>exigibilidad y cobertura
 participant n_COB as 🧾 Cobertura de requisitos
 participant n_C as ⚙️ Expediente de contrato<br/>matriz y versión final
 participant n_L as 🗄️ Registro protegido
 participant n_FIN as 🔎 Verificación de versión final
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se redactan las cláusulas
 n_A->>n_CAT: F05 · tomar cláusulas del catálogo
 n_A->>n_B: F01 · redacción de cláusulas
 end
 rect rgb(236,253,245)
 Note over n_A,n_C: 2. Se revisa exigibilidad y cobertura
 n_B->>n_COB: F06 · contrastar con requisitos
 n_B->>n_C: F02 · matriz y versión final
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_FIN: 3. Se verifica la versión final
 n_C->>n_FIN: F07 · comparar versión final con la matriz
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
 subgraph S1["1 · Definir requisitos"]
  direction TB
  sp1[" "]:::sep
  c1_1["Plazo de notificación definido en el contrato"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Redactar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Derechos de auditoría revisados"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Negociar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Plan de salida exigido si es crítico"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Verificar"]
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un plazo de notificación ambiguo no es exigible"]:::amen
  g1_2["No hay derecho de auditar al proveedor"]:::amen
  g1_3["El contrato final elimina la cláusula de salida"]:::amen
  g1_4["No hay forma de salir del proveedor"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SR-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IR-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-9"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SR-6"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SA-4"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SR-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Seguridad%20Contractual/Patrones/Requisitos%20de%20seguridad%20en%20contrataci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Definir requisitos** — _¿Qué se exige?_<br>Si falla: requisitos vagos.
- **2 · Redactar** — _¿Es exigible?_<br>Si falla: cláusulas inaplicables.
- **3 · Negociar** — _¿Qué se pierde?_<br>Si falla: cláusulas eliminadas.
- **4 · Verificar** — _¿Se conserva en la versión final?_<br>Si falla: firma sin revisar.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Definir requisitos | Plazo de notificación definido en el contrato | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Redactar | Derechos de auditoría revisados | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Negociar | Plan de salida exigido si es crítico | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Verificar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un plazo de notificación ambiguo no es exigible](Validacion.md#v01) · [No hay derecho de auditar al proveedor](Validacion.md#v02) · [El contrato final elimina la cláusula de salida](Validacion.md#v03) · [No hay forma de salir del proveedor](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SR-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Un plazo de notificación ambiguo no es exigible | Plazo de notificación definido en el contrato | Plazo de notificación definido en el contrato | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | No hay derecho de auditar al proveedor | Derechos de auditoría revisados | Derechos de auditoría revisados | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | T · Manipulación | El contrato final elimina la cláusula de salida | Verificar la versión final contra la matriz | Plan de salida exigido si es crítico | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | No hay forma de salir del proveedor | Plan de salida | Plan de salida exigido si es crítico | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Seguridad y legal → Catálogo de cláusulas | Lectura de catálogo | requirement_id, cláusula tipo | 🔒 interno | Se parte de cláusulas aprobadas |
| F01 | Seguridad y legal → Revisión de cláusulas | Documento con cambios controlados | contract_id, requirement_id, topic, service_scope | 🔒 interno | Legal valida la exigibilidad; seguridad valida cobertura y evidencia técnica. |
| F06 | Revisión de cláusulas → Cobertura de requisitos | Matriz de cobertura | requirement_id, clause_ref | 🔒 interno | Un requisito sin cláusula se señala |
| F02 | Revisión de cláusulas → Expediente de contrato | Matriz cláusula-requisito | contract_id, clause_ref, owner, status | 🔒 interno | Compras comprueba la versión final y la aprobación. |
| F07 | Expediente de contrato → Verificación de versión final | Verificación | contract_id, versión | 🔒 interno | Una cláusula eliminada bloquea la firma |
| F03 | Revisión de cláusulas → Seguridad y legal | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Revisión de cláusulas → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"contract_id": "CT-01", "requirement_id": "REQ-01", "topic": "notificación", "service_scope": "SaaS", "clause_ref": "CL-12", "owner": "<rol>", "status": "final"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Plazo de notificación definido en el contrato | `definido en el contrato` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-8: Notification Agreements; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-6: Incident Reporting | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Derechos de auditoría revisados | `revisados` | Revisión de cláusulas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: External System Services; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-6: Supplier Assessments and Reviews | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Plan de salida exigido si es crítico | `requerido si es crítico` | Expediente de contrato | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-4: Acquisition Process; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-5: Acquisition Strategies, Tools, and Methods | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Plazo de notificación definido en el contrato | `definido en el contrato` | el contrato fija el plazo y el canal de notificación de incidentes | Un proveedor avisa tarde o por un canal impreciso. | Plazos muy cortos pueden ser inalcanzables o encarecer el servicio. | V01 |
| Derechos de auditoría revisados | `revisados` | el contrato incluye el derecho de auditar o de recibir evidencia equivalente | No se puede verificar lo que el proveedor promete. | Cláusulas amplias de auditoría pueden resistir la negociación. | V02 |
| Plan de salida exigido si es crítico | `requerido si es crítico` | los servicios críticos exigen un plan de salida con devolución y eliminación de datos | No se puede dejar al proveedor sin una crisis. | Un plan de salida detallado tiene costo para ambas partes. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Revisión de cláusulas | [Parámetros del componente](config.yaml) | [Plazo de notificación definido en el contrato](Validacion.md#v01)<br>[Derechos de auditoría revisados](Validacion.md#v02) |
| Expediente de contrato | [Parámetros del componente](config.yaml) | [Plan de salida exigido si es crítico](Validacion.md#v03) |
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

- Proveedor se niega a una cláusula: se evalúa la aceptación del riesgo.
- Cláusula ambigua: Legal reformula.
- Renovación: se revisan los requisitos.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir un catálogo de cláusulas.
2. Crear la matriz.
3. Verificar la versión final antes de firmar.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-8: Notification Agreements. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-6: Incident Reporting. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-9: External System Services. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-6: Supplier Assessments and Reviews. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-4: Acquisition Process. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-5: Acquisition Strategies, Tools, and Methods. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
