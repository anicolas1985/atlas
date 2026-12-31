# DLP por clasificación en canal de salida

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El punto de control decide por etiqueta, contenido y destino; bloquea lo restringido hacia el exterior salvo excepción del dueño con vencimiento, no deja salir lo que no puede inspeccionar y guarda una huella y la decisión, no el contenido.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Decisión por etiqueta y destino, bloqueo, excepciones autorizadas y retención mínima de contenido |
| Alcance ampliado (versión 0.2) | Dato sin etiqueta, contenido no inspeccionable, precedencia del hallazgo sobre la etiqueta, destinos aprobados, vencimiento de la excepción, fallo cerrado, cambio de reglas aprobado, respuesta mínima y nueve campos del evento |
| Fuera de alcance | Clasificación de los datos y respuesta a un incidente de fuga |
| Fuera de alcance ampliado (versión 0.2) | Los detectores, los canales (correo, web, nube, dispositivos) y los agentes de punto final reales, la clasificación y el etiquetado de los datos, el cifrado en tránsito del canal y la respuesta a un incidente de fuga |

## Aplicabilidad

**Úsalo cuando:** los datos sensibles pueden salir por cargas, correo o sincronización sin que nadie lo decida.

**No lo uses (o adáptalo) cuando:** no hay datos sensibles ni canales de salida.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un empleado sube un archivo con datos de clientes a un servicio de almacenamiento personal. El control revisa solo el nombre del archivo y no la etiqueta, y lo permite. Cuando se bloquea un envío, el sistema guarda el archivo completo para «investigar» y crea otra copia de datos sensibles.

**La idea.** El punto de control comprueba la etiqueta del dato, el destino, la regla y las excepciones, y el contenido prevalece sobre una etiqueta más baja. Los restringidos hacia destinos externos se bloquean salvo excepción autorizada por el dueño y con vencimiento; lo que no se puede inspeccionar o no tiene etiqueta no sale. La evidencia guarda una huella y la decisión, no el contenido completo, para no crear otra fuga.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Un usuario o proceso envía datos hacia afuera**

El tráfico sale por un canal inspeccionado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Usuario o proceso<br/>&nbsp;"]
  A["👤 Usuario o proceso<br/>intenta enviar"]
  ETI[("🏷 Etiqueta del dato")]
 end
 subgraph DLP["Punto de control DLP<br/>&nbsp;"]
  B["🛡 Punto de control DLP<br/>etiqueta, destino, regla"]
 end
 A -->|"F05 · leer etiqueta del dato"| ETI
 A -->|"F01 · intento de envío"| B
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style DLP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Usuario o proceso → Etiqueta del dato | Metadato | clasificación | 🔒 interno | La etiqueta viaja con el dato; un dato sin etiqueta se trata como restringido |
| F01 | Usuario o proceso → Punto de control DLP | Carga autorizada de laboratorio | object_ref, label, destination, actor | 🔒 interno | El control comprueba etiqueta, destino, regla y excepción, con inspección mínima según el propósito. |

**2. El control inspecciona etiqueta y contenido**

Combina la etiqueta con la inspección de contenido y la política por destino.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DLP["Punto de control DLP<br/>&nbsp;"]
  B["🛡 Punto de control DLP<br/>etiqueta, destino, regla"]
  INS{{"🔎 Inspección de contenido<br/>y etiqueta"}}
 end
 B -->|"F06 · inspeccionar contenido"| INS
 style DLP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Punto de control DLP → Inspección de contenido | Inspección | patrones, clasificación | 🔒 interno | Un hallazgo sin etiqueta también bloquea; el hallazgo prevalece sobre una etiqueta más baja |

**3. Permite, bloquea o escala**

Un bloqueo informa al usuario y una excepción exige aprobación y vencimiento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Usuario o proceso<br/>&nbsp;"]
  A["👤 Usuario o proceso<br/>intenta enviar"]
 end
 subgraph DLP["Punto de control DLP<br/>&nbsp;"]
  B["🛡 Punto de control DLP<br/>etiqueta, destino, regla"]
  APR["✅ Excepción con motivo"]
 end
 subgraph REG["Registro<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 subgraph DES["Destino externo<br/>&nbsp;"]
  C[("⚙ Destino externo<br/>solo recibe lo permitido")]
 end
 B -->|"F02 · decisión de transferencia"| C
 B -->|"F07 · excepción con motivo"| APR
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style DLP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 style DES fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Punto de control DLP → Destino externo | Decisión de transferencia | event_id, decision, rule_ref, object_hash | 🔒 interno | El canal aplica el bloqueo y genera evidencia sin el contenido completo. |
| F07 | Punto de control DLP → Excepción con motivo | Solicitud de excepción | usuario, destino, motivo, aprobador, vencimiento | 🔒 interno | La excepción la autoriza el dueño del dato, que no es quien la pide, y vence |
| F03 | Punto de control DLP → Usuario o proceso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Punto de control DLP → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, rule_ref, object_hash, destination_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se administran las reglas**

Un cambio de regla o de destinos lo aprueba otra persona y deja un evento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DLP["Punto de control DLP<br/>&nbsp;"]
  B["🛡 Punto de control DLP<br/>etiqueta, destino, regla"]
 end
 subgraph ADM["Administración de reglas<br/>&nbsp;"]
  ADN["👤 Administrador de DLP<br/>cambia reglas y destinos"]
 end
 ADN -->|"F08 · cambiar reglas o destinos"| B
 style DLP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style ADM fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Administrador de DLP → Punto de control DLP | Consola o API de administración de DLP | rule_ref, cambio, aprobador, destino | 🔒 interno | Un cambio de regla o de lista de destinos lo aprueba otra persona y deja un evento |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión · ⬜ Observabilidad · 🟫 Terceros. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Usuario o proceso<br/>intenta enviar
 participant n_ETI as 🏷 Etiqueta del dato
 participant n_B as 🛡 Punto de control DLP<br/>etiqueta, destino, regla
 participant n_INS as 🔎 Inspección de contenido<br/>y etiqueta
 participant n_APR as ✅ Excepción con motivo
 participant n_ADN as 👤 Administrador de DLP<br/>cambia reglas y destinos
 participant n_L as 🗄 Registro protegido
 participant n_C as ⚙ Destino externo<br/>solo recibe lo permitido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Un usuario o proceso envía datos hacia afuera
 n_A->>n_ETI: F05 · leer etiqueta del dato
 n_A->>n_B: F01 · intento de envío
 end
 rect rgb(236,253,245)
 Note over n_B,n_INS: 2. El control inspecciona etiqueta y contenido
 n_B->>n_INS: F06 · inspeccionar contenido
 end
 rect rgb(255,244,229)
 Note over n_A,n_C: 3. Permite, bloquea o escala
 n_B->>n_C: F02 · decisión de transferencia
 n_B->>n_APR: F07 · excepción con motivo
 n_B->>n_A: F03 · resultado
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_B,n_ADN: 4. Se administran las reglas
 n_ADN->>n_B: F08 · cambiar reglas o destinos
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un envío

Un usuario o proceso intenta enviar un dato al exterior; su etiqueta viaja con él, y un dato sin etiqueta se trata como restringido (F05). El punto de control recibe el intento (F01) y pide la inspección del contenido (F06): si el contenido muestra datos restringidos, prevalece sobre una etiqueta más baja, y lo que no se puede inspeccionar, como un archivo cifrado, no sale hacia el exterior. Comprueba el destino contra la lista aprobada y la regla de lo restringido hacia el exterior, que solo cede ante una excepción (F07): la autoriza el dueño del dato, que no es quien la pide, con un vencimiento máximo.

La decisión se aplica en el canal y el destino solo recibe lo permitido (F02). El usuario recibe el identificador, la decisión y un código de motivo (F03). Cada decisión deja un evento con nueve campos, con la huella del objeto y sin el contenido, ni credenciales ni tokens (F04). Un administrador cambia reglas y destinos con la aprobación de otra persona y deja un evento (F08). Si el punto de control falla, lo restringido no sale.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Clasificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Dato sin etiqueta tratado como restringido"]:::ctl
  c1_2["Hallazgo de contenido prevalece sobre la etiqueta"]:::ctl
  c1_3["Contenido no inspeccionable bloqueado"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Decidir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Restringido hacia el exterior denegado"]:::ctl
  c2_2["Destinos aprobados"]:::ctl
  c2_3["Fallo cerrado para lo restringido"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Excepciones"]
  direction TB
  sp3[" "]:::sep
  c3_1["Excepciones autorizadas por el dueño"]:::ctl
  c3_2["Vencimiento de la excepción"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Retención mínima del contenido"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  c4_3["Campos del evento de decisión"]:::ctl
  c4_4["Respuesta mínima al usuario"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Administrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Cambio de reglas aprobado y registrado"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v12" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un dato restringido sale a un destino externo"]:::amen
  g1_2["Excepciones sin autorización"]:::amen
  g1_3["La evidencia guarda el contenido sensible"]:::amen
  g1_4["Quien envía quita o baja la etiqueta"]:::amen
  g1_5["El dato se cifra para que la inspección no lo vea"]:::amen
  g1_6["Una etiqueta más baja que el contenido real deja pasar el dato"]:::amen
  g1_7["Un destino no aprobado recibe datos"]:::amen
  g1_8["Una excepción sin vencimiento queda permanente"]:::amen
  g1_9["La respuesta revela por qué se bloqueó"]:::amen
  g1_10["No se puede demostrar qué decisión se tomó"]:::amen
  g1_11["Una regla se relaja sin aprobación"]:::amen
  g1_12["El control falla y todo pasa"]:::amen
  g1_13["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-122 y la hoja de registros de OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-7(5)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-7(10)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-7(18)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-4(1)"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-4(4)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AC-16"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AC-21"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · CA-3"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-3(3)"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_16["NIST SP 800-53 Rev.5 · SI-4(10)"]:::fund
  g2_17["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_18["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17 ~~~ g2_18
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_18 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Clasificar** — _¿Hay etiqueta y coincide con el contenido?_<br>Si falla: datos restringidos con etiqueta baja.
- **2 · Decidir** — _¿Qué destino y qué regla?_<br>Si falla: restringido sale al exterior.
- **3 · Excepciones** — _¿Quién autoriza y hasta cuándo?_<br>Si falla: permisos informales y permanentes.
- **4 · Registrar** — _¿Qué queda de la decisión?_<br>Si falla: otra fuga en el registro.
- **5 · Administrar** — _¿Quién cambia las reglas?_<br>Si falla: reglas vaciadas sin rastro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Clasificar | Dato sin etiqueta tratado como restringido | [Validacion.md#v05](Validacion.md#v05) |
|  | Hallazgo de contenido prevalece sobre la etiqueta | [Validacion.md#v07](Validacion.md#v07) |
|  | Contenido no inspeccionable bloqueado | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Decidir | Restringido hacia el exterior denegado | [Validacion.md#v01](Validacion.md#v01) |
|  | Destinos aprobados | [Validacion.md#v08](Validacion.md#v08) |
|  | Fallo cerrado para lo restringido | [Validacion.md#v13](Validacion.md#v13) |
| 3 · Excepciones | Excepciones autorizadas por el dueño | [Validacion.md#v02](Validacion.md#v02) |
|  | Vencimiento de la excepción | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Registrar | Retención mínima del contenido | [Validacion.md#v03](Validacion.md#v03) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de decisión | [Validacion.md#v11](Validacion.md#v11) |
|  | Respuesta mínima al usuario | [Validacion.md#v10](Validacion.md#v10) |
| 5 · Administrar | Cambio de reglas aprobado y registrado | [Validacion.md#v12](Validacion.md#v12) |

**Riesgos cubiertos:** [Un dato restringido sale a un destino externo](Validacion.md#v01) · [Excepciones sin autorización](Validacion.md#v02) · [La evidencia guarda el contenido sensible](Validacion.md#v03) · [Quien envía quita o baja la etiqueta](Validacion.md#v05) · [El dato se cifra para que la inspección no lo vea](Validacion.md#v06) · [Una etiqueta más baja que el contenido real deja pasar el dato](Validacion.md#v07) · [Un destino no aprobado recibe datos](Validacion.md#v08) · [Una excepción sin vencimiento queda permanente](Validacion.md#v09) · [La respuesta revela por qué se bloqueó](Validacion.md#v10) · [No se puede demostrar qué decisión se tomó](Validacion.md#v11) · [Una regla se relaja sin aprobación](Validacion.md#v12) · [El control falla y todo pasa](Validacion.md#v13) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-122 y la hoja de registros de OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(10)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(18)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4(4)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-16](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-21](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4(10)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | T · Manipulación | Quien envía quita o baja la etiqueta del dato para evadir el control | Un dato sin etiqueta se trata como restringido hasta que se clasifique | Dato sin etiqueta tratado como restringido | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | Un dato restringido sale a un destino externo | Bloquear restringido hacia destinos externos | Restringido hacia el exterior denegado | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Excepciones sin autorización | Excepción autorizada por el dueño | Excepciones autorizadas por el dueño | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | El dato se cifra o se comprime para que la inspección no lo vea | Lo que no se puede inspeccionar hacia el exterior se bloquea | Contenido no inspeccionable bloqueado | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | El punto de control falla y los envíos pasan sin revisión | Fallo cerrado para lo restringido | Fallo cerrado para lo restringido | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Una etiqueta más baja que el contenido real deja pasar el dato | El hallazgo de contenido prevalece sobre la etiqueta | Hallazgo de contenido prevalece sobre la etiqueta | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | La evidencia guarda el contenido sensible | Guardar huella y decisión, no el contenido | Retención mínima del contenido | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se puede explicar un bloqueo | Regla y decisión registradas | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F02 | S · Suplantación | Un destino que no está aprobado recibe datos como si lo estuviera | Solo los destinos de una lista aprobada reciben datos no públicos | Destinos aprobados | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Quien pide una excepción se la aprueba a sí mismo | La aprobación es del dueño del dato, distinto de quien la pide | Excepciones autorizadas por el dueño | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | Una excepción sin vencimiento queda como permiso permanente | Vencimiento obligatorio y máximo | Vencimiento de la excepción | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué se bloqueó | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al usuario | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con la regla, la huella y el destino | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Una regla se relaja o se desactiva sin aprobación | El cambio lo aprueba una persona distinta de quien lo pide | Cambio de reglas aprobado y registrado | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | R · Repudio | No queda rastro de quién cambió la regla ni quién la aprobó | Evento del cambio con sujeto y regla | Cambio de reglas aprobado y registrado | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F08 | R · Repudio | Sin esos campos no se puede explicar un bloqueo ni reconstruir un envío. | Campos del evento de decisión | Campos del evento de decisión | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** La fila de F05 es manipulación: se altera el metadato que decide. En F01, el restringido hacia el exterior es divulgación, las excepciones sin autorización son elevación de privilegios, el cifrado para evadir la inspección es manipulación y la caída del control es denegación, porque el control deja de proteger. La de F06 es manipulación de la etiqueta frente al contenido. En F02, la huella con contenido es divulgación, el bloqueo que no se registra es repudio y el destino no aprobado es suplantación. Las dos de F07 son elevación de privilegios: el solicitante que se aprueba y la excepción que no vence. La de F03 es divulgación del detalle de la regla. En F04, la decisión que no se puede demostrar es repudio y las credenciales en el registro son divulgación. En F08, la regla relajada es manipulación y el cambio sin rastro es repudio.

**Filas reasignadas y nuevas.** La fila de F03 y la de F04 sobre la decisión citaban «Datos excluidos del registro» (V04) para una respuesta con detalle y para la falta de evidencia de la decisión: ahora citan «Respuesta mínima al usuario» (V10) y «Campos del evento de decisión» (V11), igual que la fila de F02 sobre el bloqueo sin registro, que citaba «Restringido hacia el exterior denegado» (V01); V04 conserva las credenciales y los tokens. El registro (L) pasó de la zona «Destino externo» a una zona de registro propia, porque es un almacén de la organización; no cambia ningún ID. Se conservan las filas de F01 (V01, V02), F02 (V03, V01) y F04 (V04). Son nuevas las demás filas y el flujo F08 con la zona y el nodo de administración de reglas.

### Flujos sin análisis STRIDE

Ninguno: todos los flujos cruzan un límite de confianza o tocan identidad, secretos, claves o datos sensibles, y tienen filas STRIDE (ADR-003 y ADR-010).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Usuario o proceso → Etiqueta del dato | Metadato | clasificación | 🔒 interno | La etiqueta viaja con el dato; un dato sin etiqueta se trata como restringido |
| F01 | Usuario o proceso → Punto de control DLP | Carga autorizada de laboratorio | object_ref, label, destination, actor | 🔒 interno | El control comprueba etiqueta, destino, regla y excepción, con inspección mínima según el propósito. |
| F06 | Punto de control DLP → Inspección de contenido | Inspección | patrones, clasificación | 🔒 interno | Un hallazgo sin etiqueta también bloquea; el hallazgo prevalece sobre una etiqueta más baja |
| F02 | Punto de control DLP → Destino externo | Decisión de transferencia | event_id, decision, rule_ref, object_hash | 🔒 interno | El canal aplica el bloqueo y genera evidencia sin el contenido completo. |
| F07 | Punto de control DLP → Excepción con motivo | Solicitud de excepción | usuario, destino, motivo, aprobador, vencimiento | 🔒 interno | La excepción la autoriza el dueño del dato, que no es quien la pide, y vence |
| F03 | Punto de control DLP → Usuario o proceso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Punto de control DLP → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, rule_ref, object_hash, destination_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F08 | Administrador de DLP → Punto de control DLP | Consola o API de administración de DLP | rule_ref, cambio, aprobador, destino | 🔒 interno | Un cambio de regla o de lista de destinos lo aprueba otra persona y deja un evento |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"event_id": "E-01", "decision": "deny", "rule_ref": "R-restricted-external", "object_hash": "sha256-example", "destination_ref": "partner-example"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Restringido hacia el exterior denegado | `denegar` | Punto de control DLP | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): denegar el tráfico de comunicaciones por defecto y permitirlo por excepción; la guía dice que vale para el tráfico entrante y saliente y que solo se permiten las conexiones esenciales y aprobadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: hacer cumplir las autorizaciones aprobadas para controlar el flujo de información dentro del sistema y entre sistemas conectados. Cobertura parcial: no fija qué destinos son externos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(10): impedir la exfiltración de información, intencional o no, y hacer pruebas de exfiltración; la guía incluye herramientas de prevención de pérdida y fuga de datos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Excepciones autorizadas por el dueño | `dueño del dato, distinto de quien pide` | Excepción con motivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: hacer cumplir las autorizaciones aprobadas para el flujo de información. Cobertura parcial: no dice quién aprueba una excepción (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-21: permitir que los usuarios autorizados determinen si las autorizaciones de un socio coinciden con las restricciones de acceso y uso de la información. Cobertura parcial: trata de compartir información y no de excepciones a un bloqueo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Retención mínima del contenido | `huella y decisión` | Punto de control DLP | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3(3): limitar la información de identificación personal de los registros de auditoría a los elementos que identifica la evaluación de riesgos de privacidad (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: gestionar y retener la información conforme a las leyes, políticas y requisitos operativos. Cobertura parcial: no trata de la evidencia de un bloqueo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-122](https://csrc.nist.gov/pubs/sp/800/122/final) · apartado 4.2.1: minimizar el uso, la recolección y la retención de información de identificación personal a lo estrictamente necesario para el propósito. Cobertura parcial: trata de las existencias de información y no de la evidencia de un control (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: ese host no figura en sources.json); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los datos de una clasificación más alta que la que el sistema de registro puede almacenar no se registran directamente: se eliminan, enmascaran, resumen o cifran (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría. Cobertura parcial: dice qué contiene un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los valores de identificación de sesión, los tokens de acceso y las contraseñas de autenticación no se registran directamente (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Dato sin etiqueta tratado como restringido | `restringido hasta clasificar` | Punto de control DLP | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16: asociar atributos de seguridad y privacidad a la información y asegurar que las asociaciones se hacen y se conservan con ella. Cobertura parcial: no dice cómo tratar un dato sin atributo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4(1): usar los atributos de seguridad y privacidad de los objetos como base de las decisiones de control de flujo; la guía dice que los mecanismos responden ante flujos que la política no permite de forma explícita. Cobertura parcial: no fija el valor por defecto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Contenido no inspeccionable bloqueado | `bloquear hacia el exterior` | Inspección de contenido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4(4): impedir que la información cifrada eluda los mecanismos de control de flujo; las opciones de la organización incluyen descifrarla, bloquear el flujo de la información cifrada o terminar las sesiones que intentan pasarla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4(10): disponer que las comunicaciones cifradas sean visibles para los mecanismos de monitoreo que defina la organización; la guía pide equilibrar el cifrado con la visibilidad. Cobertura parcial: no dice bloquear (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Hallazgo de contenido prevalece sobre la etiqueta | `el hallazgo prevalece` | Inspección de contenido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: la guía incluye mecanismos de filtrado de mensajes por su contenido en los dispositivos de protección de frontera. Cobertura parcial: no dice qué prevalece si la etiqueta y el contenido no coinciden (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(10): la guía incluye las herramientas de prevención de pérdida y fuga de datos entre las técnicas contra la exfiltración (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Destinos aprobados | `lista de destinos aprobados` | Punto de control DLP | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: conectar con redes o sistemas externos solo a través de interfaces administradas por dispositivos de protección de frontera (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-3: aprobar y gestionar los intercambios de información con otros sistemas mediante acuerdos que documentan las características de la interfaz, los requisitos de seguridad y privacidad y las responsabilidades. Cobertura parcial: no habla de listas de destinos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Vencimiento de la excepción | `30 días (tope de las pruebas: 90)` | Excepción con motivo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(5): permitir el tráfico por excepción; la guía dice que se permiten solo las conexiones esenciales y aprobadas. Cobertura parcial: no dice que la excepción venza (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Respuesta mínima al usuario | `solo el código de motivo` | Punto de control DLP | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable, y mostrarlos solo a quien defina la organización. Cobertura parcial: trata de errores de sistemas y no de bloqueos de un control DLP (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Campos del evento de decisión | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro establece qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija nueve campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Cambio de reglas aprobado y registrado | `aprobado por otra persona y registrado` | Administración de reglas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar los cambios propuestos y aprobarlos o rechazarlos considerando el impacto en seguridad y privacidad, documentar las decisiones y conservar los registros de los cambios. Cobertura parcial: trata de la configuración del sistema; las reglas de DLP son un elemento de configuración por decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso físico y lógico asociadas a los cambios del sistema (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
| Fallo cerrado para lo restringido | `fallo cerrado` | Punto de control DLP | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(18): impedir que los sistemas entren en estados inseguros ante un fallo operativo de un dispositivo de protección de frontera; la guía dice que un fallo no puede permitir liberaciones no autorizadas de información. Cobertura parcial: no dice qué tráfico se bloquea durante el fallo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-122 se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`), y la cláusula lo dice. De OWASP se leyó la hoja de registros (Logging) en cheatsheetseries.owasp.org (host registrado). No hay una norma que fije cómo decide un DLP: SP 800-53 lo menciona como técnica dentro de SC-7(10) y ninguna lectura define las etiquetas, el tratamiento de lo cifrado ni las excepciones. Se contrastó con las tarjetas locales de OSA SP-013 y SP-019 (no hay un patrón de OSA equivalente). Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Restringido hacia el exterior denegado | SC-7(5) pide denegar por defecto y permitir por excepción, también hacia afuera; AC-4 pide hacer cumplir autorizaciones aprobadas de flujo y SC-7(10) pide impedir la exfiltración, con herramientas de DLP en la guía. Qué es «restringido» y qué es «externo» lo define el dueño |
| Excepciones autorizadas por el dueño | **Hipótesis.** AC-4 habla de autorizaciones aprobadas y AC-21 de compartir con socios; ninguna dice que el dueño del dato apruebe una excepción ni que sea otra persona que quien la pide. CA-5 (plan de acciones y hitos), que citaba el patrón, se retiró: trata de corregir debilidades, no de excepciones de flujo |
| Retención mínima del contenido | **Parcial.** AU-3(3) limita la información personal de los registros, SP 800-122 pide minimizar la retención de información personal y OWASP dice no registrar de forma directa los datos de una clasificación más alta que la que admite el registro; ninguna fija «huella y decisión». SI-12 se leyó y solo trata de gestionar y retener la información según los requisitos |
| Datos excluidos del registro | **Parcial.** La hoja de registros de OWASP nombra los tokens de acceso, los identificadores de sesión y las contraseñas; AU-3 dice qué debe contener un registro y no qué excluir |
| Dato sin etiqueta tratado como restringido | **Hipótesis.** AC-16 pide asociar atributos a la información y conservarlos, y AC-4(1) usar esos atributos para decidir el flujo; ninguna dice qué hacer con un dato sin atributo. Tratarlo como restringido es una decisión del patrón con su costo en falsos bloqueos |
| Contenido no inspeccionable bloqueado | **Parcial.** AC-4(4) pide impedir que la información cifrada eluda el control de flujo y ofrece como opciones descifrar, bloquear o terminar la sesión; SI-4(10) pide equilibrar el cifrado con la visibilidad. Elegir bloquear es la decisión del patrón |
| Hallazgo de contenido prevalece sobre la etiqueta | **Hipótesis.** AC-4 y SC-7(10) mencionan el filtrado por contenido y las herramientas de DLP; ninguna dice que el contenido prevalezca sobre una etiqueta. Es diseño del patrón |
| Destinos aprobados | **Parcial.** SC-7 pide conectar con sistemas externos solo por interfaces administradas y CA-3 pide aprobar los intercambios con acuerdos que documentan la interfaz y las responsabilidades; una lista de destinos aprobados es la forma que le da el patrón |
| Vencimiento de la excepción | **Hipótesis (valor).** SC-7(5) permite por excepción solo lo esencial y aprobado; ninguna fuente leída dice que la excepción venza ni fija un máximo. Los 30 días y el tope de 90 de las pruebas son del laboratorio |
| Respuesta mínima al usuario | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no trata de bloqueos de un control DLP |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos, con la regla, la huella del objeto y el destino, son criterio del patrón |
| Cambio de reglas aprobado y registrado | **Parcial.** CM-3 pide revisar y aprobar los cambios considerando seguridad y privacidad, documentarlos y conservar los registros, y CM-5 restringir el acceso a los cambios; tratarlas como aplicables a las reglas de DLP es la lectura del patrón |
| Fallo cerrado para lo restringido | **Parcial.** SC-7(18) pide que un fallo de un dispositivo de protección de frontera no lleve a un estado inseguro ni a liberaciones no autorizadas; no dice qué tráfico se bloquea durante el fallo, y limitarlo a lo restringido es la decisión del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Restringido hacia el exterior denegado | `denegar` | los datos restringidos no salen a destinos externos salvo excepción autorizada | Datos sensibles salen sin control. | Bloqueos excesivos empujan a canales no vigilados. | V01 |
| Excepciones autorizadas por el dueño | `dueño del dato, distinto de quien pide` | las excepciones las autoriza el dueño del dato, que no es quien la pide, con alcance y fecha límite | Excepciones informales y permanentes, o aprobadas por quien se beneficia de ellas. | Exigir autorización retrasa casos urgentes. | V02 |
| Retención mínima del contenido | `huella y decisión` | la evidencia guarda una huella y la decisión, no el contenido completo | El registro del bloqueo se convierte en otra fuga. | Menos contenido dificulta la investigación; se resuelve con referencias. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Dato sin etiqueta tratado como restringido | `restringido hasta clasificar` | lo que llega sin etiqueta se trata como restringido hasta que se clasifique | Quien quita la etiqueta evade el control. | Muchos datos legítimos sin etiqueta se bloquean y empujan a clasificar de prisa. | V05 |
| Contenido no inspeccionable bloqueado | `bloquear hacia el exterior` | el contenido que el control no puede inspeccionar no sale hacia el exterior | Cifrar o comprimir el archivo pasa la inspección sin que nadie lo vea. | Bloquear lo cifrado frena envíos legítimos como archivos protegidos con contraseña. | V06 |
| Hallazgo de contenido prevalece sobre la etiqueta | `el hallazgo prevalece` | si la inspección encuentra datos restringidos, el dato se trata como restringido aunque la etiqueta diga otra cosa | Una etiqueta equivocada o manipulada deja pasar datos restringidos. | Los falsos positivos de la inspección bloquean datos que sí eran públicos; se revisan con el dueño. | V07 |
| Destinos aprobados | `lista de destinos aprobados` | solo los destinos de una lista aprobada reciben datos que no son públicos | Un servicio personal o desconocido recibe datos internos. | Una lista corta de destinos frena colaboraciones nuevas hasta que se aprueban. | V08 |
| Vencimiento de la excepción | `30 días (tope de las pruebas: 90)` | una excepción lleva un vencimiento dentro de un máximo; vencida, el bloqueo vuelve | Una excepción sin fecha se vuelve permanente. | Un plazo muy corto obliga a renovar de forma mecánica. | V09 |
| Respuesta mínima al usuario | `solo el código de motivo` | el usuario recibe el identificador, la decisión y un código de motivo; el detalle de la regla queda solo en el registro | La respuesta revela qué patrón o regla detecta el control y ayuda a evadirlo. | Un mensaje demasiado genérico impide pedir una excepción justificada; se compensa con un código de motivo documentado. | V10 |
| Campos del evento de decisión | `nueve campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, regla, huella del objeto y destino | Sin esos campos no se puede explicar un bloqueo ni reconstruir un envío. | Más campos exigen más cuidado para no registrar contenido sensible; la huella reemplaza al contenido. | V11 |
| Cambio de reglas aprobado y registrado | `aprobado por otra persona y registrado` | un cambio de regla o de destinos lo aprueba una persona distinta de quien lo pide y deja un evento | Una regla relajada sin aprobación vacía el control sin que nadie lo vea. | Exigir aprobación retrasa un ajuste urgente tras un falso positivo. | V12 |
| Fallo cerrado para lo restringido | `fallo cerrado` | si el punto de control falla, lo restringido y lo sin etiqueta no salen; lo público sigue | Un fallo del control deja salir todo sin revisión. | Bloquear todo ante un fallo detiene la operación; se limita a lo restringido y se acepta ese riesgo para el resto. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Punto de control DLP | [Parámetros del componente](config.yaml) | [Restringido hacia el exterior denegado](Validacion.md#v01)<br>[Retención mínima del contenido](Validacion.md#v03)<br>[Dato sin etiqueta tratado como restringido](Validacion.md#v05)<br>[Destinos aprobados](Validacion.md#v08)<br>[Respuesta mínima al usuario](Validacion.md#v10)<br>[Fallo cerrado para lo restringido](Validacion.md#v13) |
| Excepción con motivo | [Parámetros del componente](config.yaml) | [Excepciones autorizadas por el dueño](Validacion.md#v02)<br>[Vencimiento de la excepción](Validacion.md#v09) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de decisión](Validacion.md#v11) |
| Inspección de contenido | [Parámetros del componente](config.yaml) | [Contenido no inspeccionable bloqueado](Validacion.md#v06)<br>[Hallazgo de contenido prevalece sobre la etiqueta](Validacion.md#v07) |
| Administración de reglas | [Parámetros del componente](config.yaml) | [Cambio de reglas aprobado y registrado](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_dlp_simulado.py`](pruebas/test_dlp_simulado.py) | Criterio de V01 a V13 contra un punto de control DLP simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Los objetos, las etiquetas, los destinos, los dueños y los días son diccionarios y números en memoria con nombres sintéticos y un marcador de contenido inventado; no hay canal, detector, destino ni dato reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Control no disponible: fallo cerrado para lo restringido y lo sin etiqueta (V13); lo público sigue y el resto se acepta como riesgo declarado.
- Falso positivo: revisión con el dueño; ajustar la regla con el cambio aprobado de F08 (V12), no con una excepción permanente.
- Canal no cubierto: se documenta como brecha; el patrón solo decide sobre los canales que pasan por el punto de control.
- Excepción vencida: el bloqueo vuelve y quien la necesita pide otra, con una decisión nueva del dueño.
- Dueño ausente: un suplente con la misma autoridad sobre ese dato; sin suplente, la excepción no se concede.
- Destino nuevo: se agrega a la lista con el cambio aprobado de F08, después de un acuerdo de intercambio.
- Archivo que no se puede inspeccionar: se bloquea hacia el exterior; si el negocio lo necesita, se pide una excepción o se entrega por otro canal aprobado.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-122 con su texto (leído en un host que no figura en `sources.json`); la hoja de registros de OWASP con su texto. OSA se leyó en tarjetas locales y no tiene un patrón equivalente. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** SP 800-53 y SP 800-122 son publicaciones de NIST para sistemas federales de Estados Unidos; fuera de ellos son referencia y no requisito.
- **Valores:** los 30 días de vencimiento (tope de las pruebas 90) y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún canal ni destino reales.
- **Lo que un DLP no ve:** un dato que sale por un canal que no pasa por el punto de control, una persona que lo fotografía o lo transcribe, o un contenido que ningún detector reconoce. El patrón decide bien lo que ve; no demuestra que lo vea todo.
- **Falsos positivos y negativos:** tratar lo sin etiqueta como restringido y bloquear lo cifrado reducen la fuga y aumentan los bloqueos legítimos. La calidad de los detectores y de la clasificación queda fuera de las pruebas y es manual.
- **Excepciones:** el dueño del dato aprueba, y el patrón no comprueba que el dueño sea quien dice ser; la identidad real queda en el dominio de identidades.
- **Dependencias:** la clasificación y el etiquetado de datos (capacidad «Clasificación de Información»), la identidad del dueño y del aprobador (dominio 04), los acuerdos de intercambio con terceros (dominio 03) y la respuesta a un incidente de fuga son de otros patrones y dominios, y solo se registran.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **OSA:** SP-013 y SP-019 se leyeron; ver «Estándares y fundamentos técnicos».
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro»; sin su aprobación queda apoyado solo en AU-3, que no cubre la exclusión.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Acordar con el dueño de cada conjunto qué es restringido y qué destinos son externos.
2. Etiquetar y tratar como restringido lo que llega sin etiqueta.
3. Inspeccionar el contenido, con el hallazgo por encima de la etiqueta, y bloquear hacia el exterior lo que no se puede inspeccionar.
4. Aprobar la lista de destinos y fijar el vencimiento máximo de las excepciones.
5. Definir el comportamiento ante la caída del control y la aprobación de los cambios de reglas.
6. Guardar huella y decisión, con los nueve campos, sin credenciales, tokens ni contenido.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7 con SC-7(5), SC-7(10) y SC-7(18); AC-4 con AC-4(1) y AC-4(4); AC-16, AC-21, CA-3, CM-3, CM-5, AU-3 con AU-3(3), AU-12, SI-4(10), SI-11 y SI-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó. CA-5, que citaba el patrón para las excepciones, se retiró: trata del plan de acciones y hitos para corregir debilidades.
- [NIST SP 800-122](https://csrc.nist.gov/pubs/sp/800/122/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`), el apartado 4.2.1 sobre minimizar el uso, la recolección y la retención de información personal, y la mención de herramientas de DLP para identificarla.
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): se leyó el texto completo el 2026-12-26 (host registrado), la parte de datos que no se registran directamente.
- [OSA SP-013 Data Security Pattern](../../../../osa/patterns/sp-013.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-013/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)) y [OSA SP-019 Secure Ad-Hoc File Exchange Pattern](../../../../osa/patterns/sp-019.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-019/), misma licencia): se leyeron las tarjetas locales. No hay un patrón de OSA equivalente. SP-013 trae T-DS-001 (exfiltración de datos por un atacante externo; AC-03, AC-04, SC-07, SC-13), T-DS-002 (robo interno o exposición por negligencia; AC-05, AC-06, AC-04, AT-02) y T-DS-007 (pérdida de datos en sistemas externos no controlados; AC-20, SC-07, AC-04), que este patrón cubre en parte con AC-4 y SC-7. SP-019 trae T-FX-003 (elusión del intercambio seguro mediante canales de TI en la sombra; AT-02, AT-03, AC-20), que este patrón no cubre: solo decide sobre los canales que pasan por el punto de control. Estas tarjetas no traen SC-7(10), AC-4(4), CM-3 ni SC-7(18).
- Los demás valores (30 días, nueve campos del evento y la regla de lo sin etiqueta) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
