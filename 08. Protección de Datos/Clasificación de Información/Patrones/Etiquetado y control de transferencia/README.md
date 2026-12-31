# Etiquetado y control de transferencia

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Cada conjunto de datos tiene una etiqueta de una taxonomía aprobada, asignada por su dueño, y el punto de salida decide la transferencia según etiqueta, destino aprobado y excepción vigente.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Etiquetado por el dueño, taxonomía aprobada, decisión en el punto de salida y excepciones |
| Alcance ampliado (versión 0.2) | Valores de la taxonomía aprobada, baja de la etiqueta aprobada por una segunda persona, destinos aprobados, vencimiento y autoridad de las excepciones, catálogo no disponible, cambio de política aprobado, respuesta mínima y nueve campos del evento |
| Fuera de alcance | Cifrado y prevención de fuga por contenido (otro patrón) |
| Fuera de alcance ampliado (versión 0.2) | El contenido de la taxonomía en sí (qué es restringido), la inspección del contenido de los datos (patrón «DLP por clasificación en canal de salida», mismo dominio 08), la herencia de la etiqueta en datos derivados, el cifrado y la clasificación de los sistemas |

## Aplicabilidad

**Úsalo cuando:** los datos se mueven a destinos externos sin que nadie sepa cuán sensibles son.

**No lo uses (o adáptalo) cuando:** hay un solo tipo de dato sin distinciones de sensibilidad.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un analista exporta una tabla con datos de clientes para compartirla con un proveedor. La tabla nunca fue clasificada; el sistema la trata como «interna» por omisión y la transferencia se permite. En otro caso, alguien baja la etiqueta de un conjunto de datos para poder enviarlo. Meses después se descubre que incluía datos que exigían autorización.

**La idea.** El dueño del conjunto de datos le asigna una etiqueta de una taxonomía aprobada y su finalidad; bajar una etiqueta exige la aprobación de una segunda persona. Una etiqueta ausente se trata como pendiente de revisión, no como permitida. En el punto de salida, la decisión de transferir se toma con la etiqueta, el destino aprobado y una excepción vigente, con dueño y vencimiento; si el catálogo no responde, no se transfiere.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se etiqueta el dataset**

El dueño asigna la clasificación, de una taxonomía aprobada, y el catálogo la conserva con el dataset; una baja de la etiqueta la aprueba otra persona.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DUE["Dueño del dataset<br/>&nbsp;"]
  A["👤 Dueño de dataset<br/>asigna la etiqueta"]
  CAT[("📚 Catálogo de datos")]
 end
 A -->|"F05 · registrar dataset y etiqueta"| CAT
 style DUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de dataset → Catálogo de datos | Alta en catálogo | dataset_id, clasificación, solicitante, aprobador | 🔒 interno | El dueño del dato define la etiqueta; una etiqueta más baja la aprueba una segunda persona |

**2. Se evalúa cada transferencia**

El motor cruza la etiqueta del dato con el destino y la política.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DUE["Dueño del dataset<br/>&nbsp;"]
  A["👤 Dueño de dataset<br/>asigna la etiqueta"]
 end
 subgraph CLA["Motor de clasificación<br/>&nbsp;"]
  B["🛡 Motor de clasificación<br/>taxonomía, finalidad"]
  POL{{"⚖ Política de transferencia<br/>por etiqueta y destino"}}
 end
 A -->|"F01 · etiqueta del dataset"| B
 B -->|"F06 · cruzar etiqueta, destino y política"| POL
 B -->|"F03 · resultado"| A
 style DUE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CLA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño de dataset → Motor de clasificación | Metadatos de catálogo | dataset_id, owner, classification, purpose | 🔒 interno | El dueño verifica el impacto y la finalidad; el motor comprueba la taxonomía aprobada. |
| F06 | Motor de clasificación → Política de transferencia | Evaluación de política | etiqueta, destino | 🔒 interno | Denegar por defecto |
| F03 | Motor de clasificación → Dueño de dataset | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. El punto de salida aplica la decisión**

Permite, bloquea o exige una excepción aprobada; todo se registra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLA["Motor de clasificación<br/>&nbsp;"]
  B["🛡 Motor de clasificación<br/>taxonomía, finalidad"]
 end
 subgraph SAL["Punto de salida<br/>&nbsp;"]
  C[("⚙ Punto de salida<br/>decide la transferencia")]
  APR["✅ Excepción aprobada"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · decisión de transferencia"| C
 C -->|"F07 · excepción para transferir"| APR
 B -.->|"F04 · decisión y correlación"| L
 style CLA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SAL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor de clasificación → Punto de salida | Etiqueta y decisión | dataset_id, label, destination, decision | 🔒 interno | El punto de salida valida destino, etiqueta y excepción vigente. |
| F07 | Punto de salida → Excepción aprobada | Solicitud de excepción | dataset, destino, motivo, aprobador, vencimiento | 🔒 interno | Excepción con vencimiento |
| F04 | Motor de clasificación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, dataset_ref, label, destination_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se administra la política**

Un cambio de la taxonomía o de la política lo aprueba otra persona y deja un evento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Administración de la política<br/>&nbsp;"]
  ADN["👤 Responsable de datos<br/>cambia taxonomía y política"]
 end
 subgraph CLA["Motor de clasificación<br/>&nbsp;"]
  POL{{"⚖ Política de transferencia<br/>por etiqueta y destino"}}
 end
 ADN -->|"F08 · cambiar taxonomía o política"| POL
 style ADM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style CLA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Responsable de datos → Política de transferencia | Consola o API de administración de la política | policy_ref, cambio, aprobador | 🔒 interno | Un cambio de la taxonomía o de la política lo aprueba otra persona y deja un evento |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Dueño de dataset<br/>asigna la etiqueta
 participant n_CAT as 📚 Catálogo de datos
 participant n_ADN as 👤 Responsable de datos<br/>cambia taxonomía y política
 participant n_B as 🛡 Motor de clasificación<br/>taxonomía, finalidad
 participant n_POL as ⚖ Política de transferencia<br/>por etiqueta y destino
 participant n_C as ⚙ Punto de salida<br/>decide la transferencia
 participant n_APR as ✅ Excepción aprobada
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_CAT: 1. Se etiqueta el dataset
 n_A->>n_CAT: F05 · registrar dataset y etiqueta
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. Se evalúa cada transferencia
 n_A->>n_B: F01 · etiqueta del dataset
 n_B->>n_POL: F06 · cruzar etiqueta, destino y política
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El punto de salida aplica la decisión
 n_B->>n_C: F02 · decisión de transferencia
 n_C->>n_APR: F07 · excepción para transferir
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_ADN,n_POL: 4. Se administra la política
 n_ADN->>n_POL: F08 · cambiar taxonomía o política
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una transferencia

El dueño de un conjunto de datos lo registra en el catálogo con una etiqueta de la taxonomía aprobada (F05); una etiqueta fuera de la taxonomía se rechaza, y una baja de la etiqueta la aprueba una segunda persona. El motor recibe la etiqueta, el dueño y la finalidad (F01) y comprueba que quien etiqueta es el dueño. Cuando alguien pide transferir el conjunto, el motor cruza la etiqueta con el destino y la política (F06).

Un conjunto sin etiqueta queda retenido para revisión; si el catálogo no responde, no se transfiere nada. Un conjunto no público solo va a destinos de la lista aprobada, y uno restringido no sale al exterior salvo con una excepción que aprueba su dueño, que no es quien la pide, con un vencimiento máximo (F07). El punto de salida aplica la decisión (F02) y el usuario recibe el identificador, la decisión y un código de motivo (F03). Cada decisión y cada cambio de etiqueta dejan un evento con nueve campos, sin credenciales ni tokens (F04). El responsable de datos cambia la taxonomía o la política con la aprobación de otra persona y deja un evento (F08).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Etiquetar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Autoridad de etiquetado: dueño del dato"]:::ctl
  c1_2["Etiqueta solo de la taxonomía aprobada"]:::ctl
  c1_3["Reclasificación a la baja aprobada"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Desconocido"]
  direction TB
  sp2[" "]:::sep
  c2_1["Etiqueta desconocida a revisión"]:::ctl
  c2_2["Catálogo no disponible: no se transfiere"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Decidir la salida"]
  direction TB
  sp3[" "]:::sep
  c3_1["Transferencia externa por política"]:::ctl
  c3_2["Destinos aprobados"]:::ctl
  c3_3["Excepciones autorizadas por el dueño"]:::ctl
  c3_4["Vencimiento de la excepción"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Campos del evento de decisión"]:::ctl
  c4_3["Respuesta mínima al usuario"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Administrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Cambio de política aprobado y registrado"]:::ctl
  sp5 ~~~ c5_1
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v12" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Una etiqueta asignada por quien no es dueño"]:::amen
  g1_2["Datos sin etiqueta tratados como permitidos"]:::amen
  g1_3["Un dataset restringido sale a un destino no permitido"]:::amen
  g1_4["Excepciones que no vencen"]:::amen
  g1_5["El registro guarda credenciales o tokens"]:::amen
  g1_6["Una etiqueta fuera de la taxonomía"]:::amen
  g1_7["Se baja la etiqueta para que el dato pueda salir"]:::amen
  g1_8["Un destino no aprobado recibe datos"]:::amen
  g1_9["Una excepción se aprueba a sí mismo quien la pide"]:::amen
  g1_10["La respuesta revela por qué se bloqueó"]:::amen
  g1_11["No se puede demostrar qué se decidió o quién etiquetó"]:::amen
  g1_12["La política se relaja sin aprobación"]:::amen
  g1_13["El catálogo cae y todo pasa"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; la hoja de registros de OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-16"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-16(2)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-16(7)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-16(9)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-4(1)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-21"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · SC-7(18)"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · CA-3"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_17["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Etiquetar** — _¿Quién clasifica y con qué valores?_<br>Si falla: etiquetas inconsistentes, inventadas o rebajadas.
- **2 · Desconocido** — _¿Qué pasa sin etiqueta?_<br>Si falla: datos sin clasificar salen.
- **3 · Decidir la salida** — _¿Etiqueta y destino?_<br>Si falla: fuga a destinos externos.
- **4 · Registrar** — _¿Qué se transfirió?_<br>Si falla: sin trazabilidad.
- **5 · Administrar** — _¿Quién cambia la política?_<br>Si falla: política vaciada sin rastro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Etiquetar | Autoridad de etiquetado: dueño del dato | [Validacion.md#v01](Validacion.md#v01) |
|  | Etiqueta solo de la taxonomía aprobada | [Validacion.md#v05](Validacion.md#v05) |
|  | Reclasificación a la baja aprobada | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Desconocido | Etiqueta desconocida a revisión | [Validacion.md#v02](Validacion.md#v02) |
|  | Catálogo no disponible: no se transfiere | [Validacion.md#v13](Validacion.md#v13) |
| 3 · Decidir la salida | Transferencia externa por política | [Validacion.md#v03](Validacion.md#v03) |
|  | Destinos aprobados | [Validacion.md#v07](Validacion.md#v07) |
|  | Excepciones autorizadas por el dueño | [Validacion.md#v09](Validacion.md#v09) |
|  | Vencimiento de la excepción | [Validacion.md#v08](Validacion.md#v08) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de decisión | [Validacion.md#v11](Validacion.md#v11) |
|  | Respuesta mínima al usuario | [Validacion.md#v10](Validacion.md#v10) |
| 5 · Administrar | Cambio de política aprobado y registrado | [Validacion.md#v12](Validacion.md#v12) |

**Riesgos cubiertos:** [Una etiqueta asignada por quien no es dueño](Validacion.md#v01) · [Datos sin etiqueta tratados como permitidos](Validacion.md#v02) · [Un dataset restringido sale a un destino no permitido](Validacion.md#v03) · [Excepciones que no vencen](Validacion.md#v08) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Una etiqueta fuera de la taxonomía](Validacion.md#v05) · [Se baja la etiqueta para que el dato pueda salir](Validacion.md#v06) · [Un destino no aprobado recibe datos](Validacion.md#v07) · [Una excepción se aprueba a sí mismo quien la pide](Validacion.md#v09) · [La respuesta revela por qué se bloqueó](Validacion.md#v10) · [No se puede demostrar qué se decidió o quién etiquetó](Validacion.md#v11) · [La política se relaja sin aprobación](Validacion.md#v12) · [El catálogo cae y todo pasa](Validacion.md#v13)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; la hoja de registros de OWASP con su texto):** [NIST SP 800-53 Rev.5 · RA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-16](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-16(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-16(7)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-16(9)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-21](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(18)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Se baja la etiqueta de un dataset para que pueda salir | Una baja de la etiqueta la aprueba una segunda persona, distinta de quien la pide | Reclasificación a la baja aprobada | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | T · Manipulación | Se asigna una etiqueta que no existe en la taxonomía aprobada | Solo se admiten los valores de la taxonomía aprobada | Etiqueta solo de la taxonomía aprobada | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | R · Repudio | No queda rastro de quién etiquetó o cambió la etiqueta | Evento del cambio de etiqueta con sujeto, dataset y valor | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Una etiqueta asignada por quien no es dueño | Autoridad de etiquetado del dueño | Autoridad de etiquetado: dueño del dato | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | R · Repudio | Datos sin etiqueta tratados como permitidos | Etiqueta desconocida va a revisión | Etiqueta desconocida a revisión | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Un dataset restringido sale a un destino no permitido | Política por etiqueta y destino | Transferencia externa por política | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Excepciones que no vencen | Excepción con dueño y vencimiento | Vencimiento de la excepción | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Un destino que no está aprobado recibe datos como si lo estuviera | Solo los destinos de una lista aprobada reciben datos no públicos | Destinos aprobados | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El catálogo no responde y el punto de salida transfiere sin poder verificar la etiqueta | Si el catálogo no responde no se transfiere | Catálogo no disponible: no se transfiere | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Quien pide una excepción se la aprueba a sí mismo | La aprobación es del dueño del dato, distinto de quien la pide | Excepciones autorizadas por el dueño | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Una excepción se concede por un plazo que supera el máximo o sin plazo | Vencimiento obligatorio y máximo | Vencimiento de la excepción | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al usuario | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con el dataset, la etiqueta y el destino | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | La taxonomía o la política se relaja sin aprobación y el punto de salida deja pasar lo que antes bloqueaba | El cambio lo aprueba una persona distinta de quien lo pide | Cambio de política aprobado y registrado | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | R · Repudio | No queda rastro de quién cambió la política ni quién la aprobó | Evento del cambio con sujeto y política | Cambio de política aprobado y registrado | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Sin esos campos no se puede explicar un bloqueo ni reconstruir quién cambió una etiqueta. | Campos del evento de decisión | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** En F05, la baja de la etiqueta y la etiqueta fuera de la taxonomía son manipulación del metadato que decide, y el cambio sin rastro es repudio. En F01, la etiqueta asignada por quien no es dueño es manipulación y los datos sin etiqueta tratados como permitidos son repudio, según el patrón anterior. En F02, el restringido que sale es divulgación, la excepción que no vence es elevación de privilegios, el destino no aprobado es suplantación y el catálogo caído es denegación, porque el control deja de proteger. Las dos de F07 son elevación de privilegios: el solicitante que se aprueba y la excepción sin plazo. La de F03 es divulgación del detalle de la regla. En F04, la decisión que no se puede demostrar es repudio y las credenciales en el registro son divulgación. En F08, la política relajada es manipulación y el cambio sin rastro es repudio.

**Filas reasignadas y nuevas.** La fila de F02 sobre las excepciones que no vencen citaba «Transferencia externa por política» (V03), que prueba otra cosa: ahora cita «Vencimiento de la excepción» (V08). La de F03 y la de F04 sobre la decisión citaban «Datos excluidos del registro» (V04) para una respuesta con detalle y para la falta de evidencia de la decisión: ahora citan «Respuesta mínima al usuario» (V10) y «Campos del evento de decisión» (V11); V04 conserva las credenciales y los tokens. Se conservan las filas de F01 (V01, V02), F02 (V03) y F04 (V04). Son nuevas las demás filas y el flujo F08, con la zona y el nodo de administración de la política. F06 pasa de no tener análisis ni razón a declararse sin análisis STRIDE, con su razón.

### Flujos sin análisis STRIDE

**F06 (Motor de clasificación → Política de transferencia, «cruzar etiqueta, destino y política»).** El flujo ocurre dentro del motor de clasificación: ambos extremos están en la misma zona, no cruza un límite de confianza y lleva solo la etiqueta y el destino, no el contenido del dataset. Lo que puede fallar al evaluar, que la política decida mal, se prueba en F02 (V02, V03, V07 y V13) y que alguien cambie la política, en F08 (V12). El riesgo residual es que un defecto del propio motor deje pasar una combinación de etiqueta y destino que ninguna fila describe.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de dataset → Catálogo de datos | Alta en catálogo | dataset_id, clasificación, solicitante, aprobador | 🔒 interno | El dueño del dato define la etiqueta; una etiqueta más baja la aprueba una segunda persona |
| F01 | Dueño de dataset → Motor de clasificación | Metadatos de catálogo | dataset_id, owner, classification, purpose | 🔒 interno | El dueño verifica el impacto y la finalidad; el motor comprueba la taxonomía aprobada. |
| F06 | Motor de clasificación → Política de transferencia | Evaluación de política | etiqueta, destino | 🔒 interno | Denegar por defecto |
| F02 | Motor de clasificación → Punto de salida | Etiqueta y decisión | dataset_id, label, destination, decision | 🔒 interno | El punto de salida valida destino, etiqueta y excepción vigente. |
| F07 | Punto de salida → Excepción aprobada | Solicitud de excepción | dataset, destino, motivo, aprobador, vencimiento | 🔒 interno | Excepción con vencimiento |
| F03 | Motor de clasificación → Dueño de dataset | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de clasificación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, dataset_ref, label, destination_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Responsable de datos → Política de transferencia | Consola o API de administración de la política | policy_ref, cambio, aprobador | 🔒 interno | Un cambio de la taxonomía o de la política lo aprueba otra persona y deja un evento |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"dataset_id": "ds-01", "label": "restricted", "destination_ref": "partner-example", "decision": "deny"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Autoridad de etiquetado: dueño del dato | `dueño` | Motor de clasificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-2: categorizar la información que el sistema procesa, almacena y transmite, documentar el resultado y la justificación y verificar que lo revise y apruebe el responsable que corresponda; la guía incluye a los dueños o custodios de la información entre quienes participan. Cobertura parcial: no dice que el dueño asigne la etiqueta de cada conjunto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16: asociar los atributos de seguridad y privacidad con la información, asegurar que las asociaciones se hacen y se conservan con ella y auditar los cambios de los atributos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16(2): dar a las personas autorizadas la capacidad de definir o cambiar el valor de los atributos asociados; la guía dice que conviene limitar la creación y la modificación de atributos a personas autorizadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Etiqueta desconocida a revisión | `revisión` | Motor de clasificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4(1): usar los atributos de seguridad y privacidad de los objetos como base de las decisiones de control de flujo; la guía dice que los mecanismos responden ante flujos que la política no permite de forma explícita. Cobertura parcial: no fija qué hacer con un dato sin atributo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de comunicaciones por defecto y permitirlo por excepción; la guía dice que solo se permiten las conexiones esenciales y aprobadas. Cobertura parcial: trata de tráfico de red y no de un dato sin etiqueta (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16: asegurar que las asociaciones de atributos se hacen y se conservan con la información. Cobertura parcial: no dice cómo tratar la información sin atributo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Transferencia externa por política | `según etiqueta y destino` | Punto de salida | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: hacer cumplir las autorizaciones aprobadas para controlar el flujo de información dentro del sistema y entre sistemas conectados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: conectar con redes o sistemas externos solo a través de interfaces administradas por dispositivos de protección de frontera (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico por defecto y permitirlo por excepción; la guía dice que vale para el tráfico entrante y saliente (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría. Cobertura parcial: dice qué contiene un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los valores de identificación de sesión, los tokens de acceso y las contraseñas de autenticación no se registran directamente (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Etiqueta solo de la taxonomía aprobada | `taxonomía aprobada (público, interno, restringido en el laboratorio)` | Motor de clasificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16: establecer los atributos permitidos y determinar los valores o rangos permitidos de cada atributo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16(7): dar una interpretación coherente de los atributos que se transmiten entre componentes distribuidos; la guía habla de acuerdos y procesos para que los componentes los interpreten igual. Cobertura parcial: no dice que se rechace un valor fuera de la lista (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Reclasificación a la baja aprobada | `aprobada por una segunda persona` | Motor de clasificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16(9): cambiar los atributos asociados con la información solo mediante mecanismos de reclasificación validados; la guía dice que son procesos de confianza autorizados a reclasificar según una excepción definida de la política. Cobertura parcial: no dice quién aprueba (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16(2): dar a las personas autorizadas la capacidad de definir o cambiar el valor de los atributos. Cobertura parcial: no distingue subir de bajar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Destinos aprobados | `lista de destinos aprobados` | Punto de salida | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: conectar con redes o sistemas externos solo a través de interfaces administradas por dispositivos de protección de frontera (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-3: aprobar y gestionar los intercambios de información con otros sistemas mediante acuerdos que documentan las características de la interfaz, los requisitos de seguridad y privacidad y las responsabilidades. Cobertura parcial: no habla de listas de destinos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Vencimiento de la excepción | `30 días (tope de las pruebas: 90)` | Excepción aprobada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): permitir el tráfico por excepción; la guía dice que se permiten solo las conexiones esenciales y aprobadas. Cobertura parcial: no dice que la excepción venza (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Excepciones autorizadas por el dueño | `dueño del dato, distinto de quien pide` | Excepción aprobada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: hacer cumplir las autorizaciones aprobadas para el flujo de información. Cobertura parcial: no dice quién aprueba una excepción (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-21: permitir que los usuarios autorizados determinen si las autorizaciones de un socio coinciden con las restricciones de acceso y uso de la información. Cobertura parcial: trata de compartir información y no de excepciones a un bloqueo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Respuesta mínima al usuario | `solo el código de motivo` | Motor de clasificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable, y mostrarlos solo a quien defina la organización. Cobertura parcial: trata de errores de sistemas y no de bloqueos de una transferencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Campos del evento de decisión | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro establece qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija nueve campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16: auditar los cambios de los atributos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Cambio de política aprobado y registrado | `aprobado por otra persona y registrado` | Administración de la política | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos y aprobarlos o rechazarlos considerando el impacto en seguridad y privacidad, documentar las decisiones y conservar los registros de los cambios. Cobertura parcial: trata de la configuración del sistema; la taxonomía y la política de transferencia son elementos de configuración por decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso físico y lógico asociadas a los cambios del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Catálogo no disponible: no se transfiere | `no se transfiere` | Punto de salida | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(18): impedir que los sistemas entren en estados inseguros ante un fallo operativo de un dispositivo de protección de frontera; la guía dice que un fallo no puede permitir liberaciones no autorizadas de información. Cobertura parcial: trata del dispositivo de frontera, no de un catálogo del que depende (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-26, incluidas las mejoras AC-16(2), AC-16(7), AC-16(9), AC-4(1), SC-7(5) y SC-7(18); la página de csrc.nist.gov no se leyó. De OWASP se leyó la hoja de registros (Logging) en cheatsheetseries.owasp.org (host registrado). No hay una norma leída que fije cómo se etiqueta, qué taxonomía se usa ni cómo se reclasifica: SP 800-53 da los controles, no los valores. Se contrastó con la tarjeta local de OSA SP-013 (sin un patrón de OSA equivalente). Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Autoridad de etiquetado: dueño del dato | **Parcial.** RA-2 pide categorizar la información y que lo apruebe el responsable, y su guía menciona a los dueños o custodios de la información; AC-16(2) pide limitar el cambio de atributos a personas autorizadas. Ninguna dice que el dueño asigne la etiqueta de cada conjunto |
| Etiqueta desconocida a revisión | **Hipótesis.** AC-4(1) y SC-7(5) tratan de lo que la política no permite de forma explícita y de denegar por defecto; AC-16 pide conservar las asociaciones de atributos. Ninguna dice que un dato sin etiqueta quede en revisión; RA-2, que citaba el patrón, no trata de eso y se retiró de este parámetro |
| Transferencia externa por política | SC-7 y SC-7(5) tratan de conectar con sistemas externos por interfaces administradas y denegar por defecto, y AC-4 de hacer cumplir las autorizaciones de flujo. Qué es «externo» y qué etiqueta puede salir lo define el dueño |
| Datos excluidos del registro | **Parcial.** La hoja de registros de OWASP nombra los tokens de acceso, los identificadores de sesión y las contraseñas; AU-3 dice qué debe contener un registro y no qué excluir. Depende de una fuente cuyo uso es una decisión abierta (ADR-009) |
| Etiqueta solo de la taxonomía aprobada | **Parcial.** AC-16 pide establecer los atributos permitidos y sus valores, y AC-16(7) una interpretación coherente entre componentes; ninguna dice que el catálogo rechace un valor fuera de la lista. Qué valores tiene la taxonomía lo define el dueño; los tres del laboratorio son ilustrativos |
| Reclasificación a la baja aprobada | **Parcial.** AC-16(9) pide cambiar los atributos solo mediante mecanismos de reclasificación validados; no dice quién aprueba ni distingue subir de bajar. La segunda persona es la decisión del patrón |
| Destinos aprobados | **Parcial.** SC-7 pide conectar con sistemas externos solo por interfaces administradas y CA-3 pide aprobar los intercambios con acuerdos que documentan la interfaz y las responsabilidades; una lista de destinos aprobados es la forma que le da el patrón |
| Vencimiento de la excepción | **Hipótesis (valor).** SC-7(5) permite por excepción solo lo esencial y aprobado; ninguna fuente leída dice que la excepción venza ni fija un máximo. Los 30 días y el tope de 90 de las pruebas son del laboratorio |
| Excepciones autorizadas por el dueño | **Hipótesis.** AC-4 habla de autorizaciones aprobadas y AC-21 de compartir con socios; ninguna dice que el dueño del dato apruebe una excepción ni que sea otra persona que quien la pide |
| Respuesta mínima al usuario | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no trata de bloqueos de una transferencia |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere, y AC-16 pide auditar los cambios de los atributos; los nueve campos, con el dataset, la etiqueta y el destino, son criterio del patrón |
| Cambio de política aprobado y registrado | **Parcial.** CM-3 pide revisar y aprobar los cambios, documentarlos y conservar los registros, y CM-5 restringir el acceso a los cambios; tratarlas como aplicables a la taxonomía y a la política de transferencia es la lectura del patrón |
| Catálogo no disponible: no se transfiere | **Parcial.** SC-7(18) pide que un fallo de un dispositivo de protección de frontera no lleve a un estado inseguro ni a liberaciones no autorizadas; no habla de un catálogo del que depende el control, y tratarlo como fallo del control es la lectura del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Autoridad de etiquetado: dueño del dato | `dueño` | la etiqueta la asigna o confirma el dueño del dato, no quien lo consume | Etiquetas inconsistentes o convenientes. | Esperar al dueño retrasa; se prevé un reemplazo definido. | V01 |
| Etiqueta desconocida a revisión | `revisión` | un dato sin etiqueta no se transfiere hasta revisarlo | Lo no clasificado sale como si fuera público. | Bloquear lo no etiquetado genera fricción inicial. | V02 |
| Transferencia externa por política | `según etiqueta y destino` | las transferencias externas se deciden por etiqueta, destino y excepción vigente | Datos sensibles salen sin control. | Reglas demasiado estrictas empujan a canales informales. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Etiqueta solo de la taxonomía aprobada | `taxonomía aprobada (público, interno, restringido en el laboratorio)` | el catálogo solo admite los valores de la taxonomía aprobada | Un valor inventado no lo entiende el punto de salida y se trata como lo que no es. | Una taxonomía rígida obliga a pedir un valor nuevo por el cambio aprobado de F08. | V05 |
| Reclasificación a la baja aprobada | `aprobada por una segunda persona` | una baja de la etiqueta la aprueba una segunda persona, distinta de quien la pide; subirla no necesita esa aprobación | Se baja la etiqueta de un dataset para que pueda salir y nadie lo ve. | Una segunda aprobación retrasa una reclasificación legítima. | V06 |
| Destinos aprobados | `lista de destinos aprobados` | solo los destinos de una lista aprobada reciben datos que no son públicos | Un servicio personal o desconocido recibe datos internos. | Una lista corta de destinos frena colaboraciones nuevas hasta que se aprueban. | V07 |
| Vencimiento de la excepción | `30 días (tope de las pruebas: 90)` | una excepción lleva un vencimiento dentro de un máximo; vencida, el bloqueo vuelve | Una excepción sin fecha se vuelve permanente. | Un plazo muy corto obliga a renovar de forma mecánica. | V08 |
| Excepciones autorizadas por el dueño | `dueño del dato, distinto de quien pide` | las excepciones las autoriza el dueño del dato, que no es quien la pide, con alcance y fecha límite | Excepciones informales y permanentes, o aprobadas por quien se beneficia de ellas. | Exigir autorización retrasa casos urgentes. | V09 |
| Respuesta mínima al usuario | `solo el código de motivo` | el usuario recibe el identificador, la decisión y un código de motivo; el detalle de la regla queda solo en el registro | La respuesta revela qué regla o qué etiqueta decide y ayuda a evadir el control. | Un mensaje demasiado genérico impide pedir una excepción justificada; se compensa con un código de motivo documentado. | V10 |
| Campos del evento de decisión | `nueve campos` | cada decisión y cada cambio de etiqueta dejan un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, dataset, etiqueta y destino | Sin esos campos no se puede explicar un bloqueo ni reconstruir quién cambió una etiqueta. | Más campos exigen cuidado para no registrar contenido sensible; se usan referencias. | V11 |
| Cambio de política aprobado y registrado | `aprobado por otra persona y registrado` | un cambio de la taxonomía o de la política lo aprueba una persona distinta de quien lo pide y deja un evento | Una política relajada sin aprobación vacía el control sin que nadie lo vea. | Exigir aprobación retrasa un ajuste urgente tras un falso positivo. | V12 |
| Catálogo no disponible: no se transfiere | `no se transfiere` | si el catálogo no responde, el punto de salida no transfiere nada hasta verificar la etiqueta | Un catálogo caído deja salir datos sin etiqueta verificable. | Detener todas las transferencias ante una caída del catálogo afecta la operación; se acepta ese riesgo. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor de clasificación | [Parámetros del componente](config.yaml) | [Autoridad de etiquetado: dueño del dato](Validacion.md#v01)<br>[Etiqueta desconocida a revisión](Validacion.md#v02)<br>[Etiqueta solo de la taxonomía aprobada](Validacion.md#v05)<br>[Reclasificación a la baja aprobada](Validacion.md#v06)<br>[Respuesta mínima al usuario](Validacion.md#v10) |
| Punto de salida | [Parámetros del componente](config.yaml) | [Transferencia externa por política](Validacion.md#v03)<br>[Destinos aprobados](Validacion.md#v07)<br>[Catálogo no disponible: no se transfiere](Validacion.md#v13) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v11) |
| Excepción aprobada | [Parámetros del componente](config.yaml) | [Vencimiento de la excepción](Validacion.md#v08)<br>[Excepciones autorizadas por el dueño](Validacion.md#v09) |
| Administración de la política | [Parámetros del componente](config.yaml) | [Cambio de política aprobado y registrado](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_etiquetado_simulado.py`](pruebas/test_etiquetado_simulado.py) | Criterio de V01 a V13 contra un motor de clasificación y un punto de salida simulados en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los datasets, las etiquetas, los destinos, los dueños y los días son diccionarios y números en memoria con nombres sintéticos; no hay catálogo, canal, destino ni dato reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Catálogo no disponible: no se transfiere lo no verificable (V13); lo retenido se transfiere cuando el catálogo responde y la etiqueta se verifica.
- Etiqueta discutida: decide el dueño con la taxonomía aprobada; una baja la aprueba una segunda persona (V06).
- Excepción urgente: autorización explícita del dueño y vencimiento (V08, V09).
- Excepción vencida: el bloqueo vuelve y quien la necesita pide otra, con una decisión nueva del dueño.
- Dueño ausente: un suplente con la misma autoridad sobre ese dato; sin suplente, no se etiqueta ni se concede la excepción.
- Destino nuevo: se agrega a la lista con el cambio aprobado de F08, después de un acuerdo de intercambio (V07).
- Valor nuevo en la taxonomía: se agrega con el cambio aprobado de F08 (V05, V12).

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y la hoja de registros de OWASP con su texto. OSA se leyó en una tarjeta local y no tiene un patrón equivalente. OWASP API Security no aplica a este patrón, que no es una API.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro»; sin su aprobación queda apoyado solo en AU-3, que no cubre la exclusión.
- **Aplicabilidad:** SP 800-53 es una publicación de NIST para sistemas federales de Estados Unidos; fuera de ellos es referencia y no requisito.
- **Valores:** los 30 días de vencimiento (tope de las pruebas 90), la taxonomía de tres valores y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún catálogo, canal ni destino reales.
- **Lo que el patrón no ve:** un dato que se copia a otro conjunto y pierde la etiqueta se trata como sin etiqueta y queda en revisión, pero el patrón no hereda la etiqueta de un derivado; y un dato mal etiquetado por su dueño sale con la etiqueta equivocada. La inspección del contenido es el patrón de DLP, no este.
- **Dueño:** el patrón no comprueba que el dueño sea quien dice ser; la identidad real queda en el dominio de identidades.
- **Dependencias:** la prevención de fuga por contenido (patrón «DLP por clasificación en canal de salida», mismo dominio 08, que usa estas etiquetas y no las define), la identidad del dueño, del aprobador y del revisor (dominio 04), los acuerdos de intercambio con terceros (dominio 03) y el catálogo de datos son de otros patrones y dominios, y solo se registran.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-013 se leyó; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Aprobar la taxonomía y las reglas de reclasificación.
2. Asignar dueños de datos y un revisor para las bajas de etiqueta.
3. Conectar el punto de salida con las etiquetas y con la lista de destinos aprobados.
4. Definir el vencimiento máximo de las excepciones y qué pasa si el catálogo no responde.
5. Definir la aprobación de los cambios de la taxonomía y de la política.
6. Guardar los nueve campos del evento, sin credenciales ni tokens.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-2, AC-16 con AC-16(2), AC-16(7) y AC-16(9), AC-4 con AC-4(1), AC-21, SC-7 con SC-7(5) y SC-7(18), CA-3, CM-3, CM-5, AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó. RA-2 se conserva para la autoridad del dueño, pero ya no se cita para la etiqueta desconocida: no la trata.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): se leyó el texto completo el 2026-12-26 (host registrado), la parte de datos que no se registran directamente.
- [OSA SP-013 Data Security Pattern](../../../../osa/patterns/sp-013.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-013/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. No hay un patrón de OSA equivalente. Trae T-DS-005 (clasificación errónea que lleva a una protección inadecuada; RA-02, AC-15, AC-16, AT-02), que este patrón cubre con la autoridad del dueño, la taxonomía y la baja aprobada, y no cubre la formación del personal (AT-02); y T-DS-007 (pérdida de datos en sistemas externos no controlados; AC-20, SC-07, AC-04), que cubre en parte con la lista de destinos aprobados. Esta tarjeta no trae AC-16(9), SC-7(18) ni CM-3.
- Los demás valores (30 días, la taxonomía de tres valores, la etiqueta desconocida en revisión y los nueve campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
