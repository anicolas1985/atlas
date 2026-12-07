# DLP por clasificación en canal de salida

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El canal de salida decide según la etiqueta del dato y el destino, bloquea lo restringido y deja evidencia sin guardar el contenido completo.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Decisión por etiqueta y destino, bloqueo, excepciones autorizadas y retención mínima de contenido |
| Fuera de alcance | Clasificación de los datos y respuesta a un incidente de fuga |

## Aplicabilidad

**Úsalo cuando:** los datos sensibles pueden salir por cargas, correo o sincronización sin que nadie lo decida.

**No lo uses (o adáptalo) cuando:** no hay datos sensibles ni canales de salida.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un empleado sube un archivo con datos de clientes a un servicio de almacenamiento personal. El control revisa solo el nombre del archivo y no la etiqueta, y lo permite. Cuando se bloquea un envío, el sistema guarda el archivo completo para «investigar» y crea otra copia de datos sensibles.

**La idea.** El punto de control comprueba la etiqueta del dato, el destino, la regla y las excepciones. Los restringidos hacia destinos externos se bloquean salvo excepción autorizada por el dueño. La evidencia guarda una huella y la decisión, no el contenido completo, para no crear otra fuga.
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
  ETI[("🏷️ Etiqueta del dato")]
 end
 subgraph DLP["Punto de control DLP<br/>&nbsp;"]
  B["🛡️ Punto de control DLP<br/>etiqueta, destino, regla"]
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
| F05 | Usuario o proceso → Etiqueta del dato | Metadato | clasificación | 🔒 interno | La etiqueta viaja con el dato |
| F01 | Usuario o proceso → Punto de control DLP | Carga autorizada de laboratorio | object_ref, label, destination, actor | 🔒 interno | El control comprueba etiqueta, destino, regla y excepción, con inspección mínima según el propósito. |

**2. El control inspecciona etiqueta y contenido**

Combina la etiqueta con la inspección de contenido y la política por destino.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DLP["Punto de control DLP<br/>&nbsp;"]
  B["🛡️ Punto de control DLP<br/>etiqueta, destino, regla"]
  INS{{"🔎 Inspección de contenido<br/>y etiqueta"}}
 end
 B -->|"F06 · inspeccionar contenido"| INS
 style DLP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Punto de control DLP → Inspección de contenido | Inspección | patrones, clasificación | 🔒 interno | Un hallazgo sin etiqueta también bloquea |

**3. Permite, bloquea o escala**

Un bloqueo informa al usuario y una excepción exige aprobación y vencimiento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Usuario o proceso<br/>&nbsp;"]
  A["👤 Usuario o proceso<br/>intenta enviar"]
 end
 subgraph DLP["Punto de control DLP<br/>&nbsp;"]
  B["🛡️ Punto de control DLP<br/>etiqueta, destino, regla"]
  APR["✅ Excepción con motivo"]
 end
 subgraph DES["Destino externo<br/>&nbsp;"]
  C[("⚙️ Destino externo<br/>solo recibe lo permitido")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · decisión de transferencia"| C
 B -->|"F07 · excepción con motivo"| APR
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style DLP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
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
| F07 | Punto de control DLP → Excepción con motivo | Solicitud de excepción | usuario, destino, motivo | 🔒 interno | La excepción vence |
| F03 | Punto de control DLP → Usuario o proceso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Punto de control DLP → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟫 Terceros. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Usuario o proceso<br/>intenta enviar
 participant n_ETI as 🏷️ Etiqueta del dato
 participant n_B as 🛡️ Punto de control DLP<br/>etiqueta, destino, regla
 participant n_INS as 🔎 Inspección de contenido<br/>y etiqueta
 participant n_APR as ✅ Excepción con motivo
 participant n_C as ⚙️ Destino externo<br/>solo recibe lo permitido
 participant n_L as 🗄️ Registro protegido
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
 Note over n_A,n_L: 3. Permite, bloquea o escala
 n_B->>n_C: F02 · decisión de transferencia
 n_B->>n_APR: F07 · excepción con motivo
 n_B->>n_A: F03 · resultado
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
 subgraph S1["1 · Identificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Restringido hacia el exterior denegado"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Decidir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Excepciones autorizadas por el dueño"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Evidenciar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Retención mínima del contenido"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  g1_4["No se puede explicar un bloqueo"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Prevenci%C3%B3n%20de%20Fuga%20de%20Datos/Patrones/DLP%20por%20clasificaci%C3%B3n%20en%20canal%20de%20salida/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Identificar** — _¿Qué etiqueta y qué destino?_<br>Si falla: decidir a ciegas.
- **2 · Decidir** — _¿Hay excepción válida?_<br>Si falla: excepciones informales.
- **3 · Evidenciar** — _¿Qué se guarda?_<br>Si falla: evidencia que filtra.
- **4 · Registrar** — _¿Quién y cuándo?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Identificar | Restringido hacia el exterior denegado | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Decidir | Excepciones autorizadas por el dueño | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Evidenciar | Retención mínima del contenido | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un dato restringido sale a un destino externo](Validacion.md#v01) · [Excepciones sin autorización](Validacion.md#v02) · [La evidencia guarda el contenido sensible](Validacion.md#v03) · [No se puede explicar un bloqueo](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | Un dato restringido sale a un destino externo | Bloquear restringido hacia destinos externos | Restringido hacia el exterior denegado | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Excepciones sin autorización | Excepción autorizada por el dueño | Excepciones autorizadas por el dueño | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | La evidencia guarda el contenido sensible | Guardar huella y decisión, no el contenido | Retención mínima del contenido | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No se puede explicar un bloqueo | Regla y decisión registradas | Restringido hacia el exterior denegado | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Usuario o proceso → Etiqueta del dato | Metadato | clasificación | 🔒 interno | La etiqueta viaja con el dato |
| F01 | Usuario o proceso → Punto de control DLP | Carga autorizada de laboratorio | object_ref, label, destination, actor | 🔒 interno | El control comprueba etiqueta, destino, regla y excepción, con inspección mínima según el propósito. |
| F06 | Punto de control DLP → Inspección de contenido | Inspección | patrones, clasificación | 🔒 interno | Un hallazgo sin etiqueta también bloquea |
| F02 | Punto de control DLP → Destino externo | Decisión de transferencia | event_id, decision, rule_ref, object_hash | 🔒 interno | El canal aplica el bloqueo y genera evidencia sin el contenido completo. |
| F07 | Punto de control DLP → Excepción con motivo | Solicitud de excepción | usuario, destino, motivo | 🔒 interno | La excepción vence |
| F03 | Punto de control DLP → Usuario o proceso | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Punto de control DLP → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"event_id": "EV-01", "object_hash": "sha256:<redacted>", "label": "restringido", "destination": "externo", "decision": "deny", "rule_ref": "R-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Restringido hacia el exterior denegado | `denegar` | Punto de control DLP | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: Information Flow Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Excepciones autorizadas por el dueño | `dueño y vencimiento` | Punto de control DLP | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Retención mínima del contenido | `huella y decisión` | Punto de control DLP | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: Information Management and Retention | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Restringido hacia el exterior denegado | `denegar` | los datos restringidos no salen a destinos externos salvo excepción autorizada | Datos sensibles salen sin control. | Bloqueos excesivos empujan a canales no vigilados. | V01 |
| Excepciones autorizadas por el dueño | `dueño y vencimiento` | las excepciones las autoriza el dueño del dato, con alcance y fecha límite | Excepciones informales y permanentes. | Exigir autorización retrasa casos urgentes. | V02 |
| Retención mínima del contenido | `huella y decisión` | la evidencia guarda una huella y la decisión, no el contenido completo | El registro del bloqueo se convierte en otra fuga. | Menos contenido dificulta la investigación; se resuelve con referencias. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Punto de control DLP | [Parámetros del componente](config.yaml) | [Restringido hacia el exterior denegado](Validacion.md#v01)<br>[Excepciones autorizadas por el dueño](Validacion.md#v02)<br>[Retención mínima del contenido](Validacion.md#v03) |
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

- Control no disponible: política definida (bloquear lo restringido).
- Falso positivo: revisión con el dueño; ajustar la regla.
- Canal no cubierto: se documenta como brecha.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Cubrir los canales de salida principales.
2. Alinear reglas con las etiquetas.
3. Medir bloqueos y excepciones.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-4: Information Flow Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-12: Information Management and Retention. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
