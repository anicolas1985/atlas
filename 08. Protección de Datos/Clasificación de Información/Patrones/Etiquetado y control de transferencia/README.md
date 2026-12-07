# Etiquetado y control de transferencia

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Cada conjunto de datos tiene una etiqueta asignada por su dueño y el punto de salida decide la transferencia según etiqueta, destino y excepción vigente.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Etiquetado por el dueño, taxonomía aprobada, decisión en el punto de salida y excepciones |
| Fuera de alcance | Cifrado y prevención de fuga por contenido (otro patrón) |

## Aplicabilidad

**Úsalo cuando:** los datos se mueven a destinos externos sin que nadie sepa cuán sensibles son.

**No lo uses (o adáptalo) cuando:** hay un solo tipo de dato sin distinciones de sensibilidad.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un analista exporta una tabla con datos de clientes para compartirla con un proveedor. La tabla nunca fue clasificada; el sistema la trata como «interna» por omisión y la transferencia se permite. Meses después se descubre que incluía datos que exigían autorización.

**La idea.** El dueño del conjunto de datos le asigna una etiqueta de una taxonomía aprobada y su finalidad. Una etiqueta ausente se trata como pendiente de revisión, no como permitida. En el punto de salida, la decisión de transferir se toma con la etiqueta, el destino y una excepción vigente.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se etiqueta el dataset**

El dueño asigna la clasificación y el catálogo la conserva con el dataset.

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
| F05 | Dueño de dataset → Catálogo de datos | Alta en catálogo | dataset_id, clasificación | 🔒 interno | El dueño del dato define la etiqueta |

**2. Se evalúa cada transferencia**

El motor cruza la etiqueta del dato con el destino y la política.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DUE["Dueño del dataset<br/>&nbsp;"]
  A["👤 Dueño de dataset<br/>asigna la etiqueta"]
 end
 subgraph CLA["Motor de clasificación<br/>&nbsp;"]
  B["🛡️ Motor de clasificación<br/>taxonomía, finalidad"]
  POL{{"⚖️ Política de transferencia<br/>por etiqueta y destino"}}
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
  B["🛡️ Motor de clasificación<br/>taxonomía, finalidad"]
 end
 subgraph SAL["Punto de salida<br/>&nbsp;"]
  C[("⚙️ Punto de salida<br/>decide la transferencia")]
  APR["✅ Excepción aprobada"]
  L[("🗄️ Registro protegido")]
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
| F07 | Punto de salida → Excepción aprobada | Solicitud de excepción | dataset, destino, motivo | 🔒 interno | Excepción con vencimiento |
| F04 | Motor de clasificación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 participant n_B as 🛡️ Motor de clasificación<br/>taxonomía, finalidad
 participant n_POL as ⚖️ Política de transferencia<br/>por etiqueta y destino
 participant n_C as ⚙️ Punto de salida<br/>decide la transferencia
 participant n_APR as ✅ Excepción aprobada
 participant n_L as 🗄️ Registro protegido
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
```
<!-- /atlas:secuencia -->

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
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Desconocido"]
  direction TB
  sp2[" "]:::sep
  c2_1["Etiqueta desconocida a revisión"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Decidir la salida"]
  direction TB
  sp3[" "]:::sep
  c3_1["Transferencia externa por política"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-16"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Clasificaci%C3%B3n%20de%20Informaci%C3%B3n/Patrones/Etiquetado%20y%20control%20de%20transferencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Etiquetar** — _¿Quién clasifica?_<br>Si falla: etiquetas inconsistentes.
- **2 · Desconocido** — _¿Qué pasa sin etiqueta?_<br>Si falla: datos sin clasificar salen.
- **3 · Decidir la salida** — _¿Etiqueta y destino?_<br>Si falla: fuga a destinos externos.
- **4 · Registrar** — _¿Qué se transfirió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Etiquetar | Autoridad de etiquetado: dueño del dato | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Desconocido | Etiqueta desconocida a revisión | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Decidir la salida | Transferencia externa por política | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Una etiqueta asignada por quien no es dueño](Validacion.md#v01) · [Datos sin etiqueta tratados como permitidos](Validacion.md#v02) · [Un dataset restringido sale a un destino no permitido](Validacion.md#v03) · [Excepciones que no vencen](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · RA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-16](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Una etiqueta asignada por quien no es dueño | Autoridad de etiquetado del dueño | Autoridad de etiquetado: dueño del dato | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | R · Repudio | Datos sin etiqueta tratados como permitidos | Etiqueta desconocida va a revisión | Etiqueta desconocida a revisión | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Un dataset restringido sale a un destino no permitido | Política por etiqueta y destino | Transferencia externa por política | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Excepciones que no vencen | Excepción con dueño y vencimiento | Transferencia externa por política | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dueño de dataset → Catálogo de datos | Alta en catálogo | dataset_id, clasificación | 🔒 interno | El dueño del dato define la etiqueta |
| F01 | Dueño de dataset → Motor de clasificación | Metadatos de catálogo | dataset_id, owner, classification, purpose | 🔒 interno | El dueño verifica el impacto y la finalidad; el motor comprueba la taxonomía aprobada. |
| F06 | Motor de clasificación → Política de transferencia | Evaluación de política | etiqueta, destino | 🔒 interno | Denegar por defecto |
| F02 | Motor de clasificación → Punto de salida | Etiqueta y decisión | dataset_id, label, destination, decision | 🔒 interno | El punto de salida valida destino, etiqueta y excepción vigente. |
| F07 | Punto de salida → Excepción aprobada | Solicitud de excepción | dataset, destino, motivo | 🔒 interno | Excepción con vencimiento |
| F03 | Motor de clasificación → Dueño de dataset | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de clasificación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"dataset_id": "DS-01", "label": "restringido", "destination": "externo", "decision": "deny", "exception_ref": null}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Autoridad de etiquetado: dueño del dato | `dueño` | Motor de clasificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-2: Security Categorization; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-16: Security and Privacy Attributes | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Etiqueta desconocida a revisión | `revisión` | Motor de clasificación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-2: Security Categorization | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Transferencia externa por política | `según etiqueta y destino` | Punto de salida | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: Information Flow Enforcement; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Autoridad de etiquetado: dueño del dato | `dueño` | la etiqueta la asigna o confirma el dueño del dato, no quien lo consume | Etiquetas inconsistentes o convenientes. | Esperar al dueño retrasa; se prevé un reemplazo definido. | V01 |
| Etiqueta desconocida a revisión | `revisión` | un dato sin etiqueta no se transfiere hasta revisarlo | Lo no clasificado sale como si fuera público. | Bloquear lo no etiquetado genera fricción inicial. | V02 |
| Transferencia externa por política | `según etiqueta y destino` | las transferencias externas se deciden por etiqueta, destino y excepción vigente | Datos sensibles salen sin control. | Reglas demasiado estrictas empujan a canales informales. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor de clasificación | [Parámetros del componente](config.yaml) | [Autoridad de etiquetado: dueño del dato](Validacion.md#v01)<br>[Etiqueta desconocida a revisión](Validacion.md#v02) |
| Punto de salida | [Parámetros del componente](config.yaml) | [Transferencia externa por política](Validacion.md#v03) |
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

- Catálogo no disponible: no se transfiere lo no verificable.
- Etiqueta discutida: decide el dueño con la taxonomía aprobada.
- Excepción urgente: autorización explícita y vencimiento.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Aprobar la taxonomía.
2. Asignar dueños de datos.
3. Conectar el punto de salida con las etiquetas.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-2: Security Categorization. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-16: Security and Privacy Attributes. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-4: Information Flow Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
