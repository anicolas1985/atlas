# Cadena de custodia con hash y acceso registrado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Cada evidencia se carga con su hash, se accede solo por caso y cada transferencia queda registrada, con el original inmutable.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Carga con manifiesto, acceso por caso, registro de transferencias, inmutabilidad del original y bloqueo legal |
| Fuera de alcance | Análisis forense de la evidencia y gestión del incidente |

## Aplicabilidad

**Úsalo cuando:** se necesita que la evidencia de un incidente sea utilizable ante una auditoría, una investigación o un proceso legal.

**No lo uses (o adáptalo) cuando:** no hay necesidad de custodia formal de evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Después de un incidente, la evidencia queda en una carpeta compartida que muchas personas pueden editar. Meses más tarde, alguien modificó un archivo y nadie sabe quién ni cuándo; el hash original no se había registrado. La evidencia ya no se puede usar.

**La idea.** El recolector carga cada evidencia con un manifiesto (hash, origen, caso, clasificación). El repositorio verifica los datos y limita el acceso al caso. Cada transferencia entre roles se registra y el receptor verifica el hash; el original queda inmutable y respeta los bloqueos legales.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se ingresa con hash**

La evidencia entra con caso, clasificación y hash.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Recolector<br/>&nbsp;"]
  A["🧑‍🔬 Recolector autorizado<br/>origen de la evidencia"]
 end
 subgraph REP["Repositorio de evidencia<br/>&nbsp;"]
  B["🗃️ Repositorio de evidencia<br/>hash, caso, clasificación"]
  HSH[("#️⃣ Hash al ingreso")]
 end
 A -->|"F01 · carga de evidencia 🔒"| B
 B -->|"F05 · calcular y guardar hash"| HSH
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style REP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Recolector autorizado → Repositorio de evidencia | Carga autenticada con manifiesto | evidence_id, case_id, sha256, origin, collected_at | 🔒 confidencial | El repositorio valida hash, identidad, caso, clasificación y metadatos. |
| F05 | Repositorio de evidencia → Hash al ingreso | Cálculo de hash | sha256, hora | 🔒 interno | Sin hash no se acepta |
| F03 | Repositorio de evidencia → Recolector autorizado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se controla el acceso**

Solo acceden roles autorizados al caso; cada acceso queda registrado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REP["Repositorio de evidencia<br/>&nbsp;"]
  B["🗃️ Repositorio de evidencia<br/>hash, caso, clasificación"]
  ACL{{"🔑 Acceso por rol y caso"}}
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L["🗄️ Registro de custodia"]
 end
 B -->|"F06 · autorizar acceso"| ACL
 B -.->|"F04 · decisión y correlación"| L
 style REP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Repositorio de evidencia → Acceso por rol y caso | Evaluación de acceso | rol, caso | 🔒 interno | Acceso por mínimo necesario |
| F04 | Repositorio de evidencia → Registro de custodia | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**3. Se transfiere con verificación**

Cada transferencia verifica el hash y registra quién entrega y quién recibe.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph REP["Repositorio de evidencia<br/>&nbsp;"]
  B["🗃️ Repositorio de evidencia<br/>hash, caso, clasificación"]
 end
 subgraph REV["Custodio y revisor<br/>&nbsp;"]
  C["🧑‍⚖️ Custodio y revisor"]
 end
 B -->|"F02 · transferencia controlada 🔒"| C
 style REP fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style REV fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Repositorio de evidencia → Custodio y revisor | Transferencia controlada y registro | evidence_id, from_role, to_role, transfer_ref | 🔒 confidencial | El receptor verifica hash, permiso y registro; el original queda inmutable según la política. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 🧑‍🔬 Recolector autorizado<br/>origen de la evidencia
 participant n_B as 🗃️ Repositorio de evidencia<br/>hash, caso, clasificación
 participant n_HSH as #️⃣ Hash al ingreso
 participant n_ACL as 🔑 Acceso por rol y caso
 participant n_C as 🧑‍⚖️ Custodio y revisor
 participant n_L as 🗄️ Registro de custodia
 rect rgb(224,242,254)
 Note over n_A,n_HSH: 1. Se ingresa con hash
 n_A->>n_B: F01 · carga de evidencia 🔒
 n_B->>n_HSH: F05 · calcular y guardar hash
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_L: 2. Se controla el acceso
 n_B->>n_ACL: F06 · autorizar acceso
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(255,244,229)
 Note over n_B,n_C: 3. Se transfiere con verificación
 n_B->>n_C: F02 · transferencia controlada 🔒
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Cargar con hash"]
  direction TB
  sp1[" "]:::sep
  c1_1["Hash obligatorio"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Limitar el acceso"]
  direction TB
  sp2[" "]:::sep
  c2_1["Acceso por caso"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Proteger el original"]
  direction TB
  sp3[" "]:::sep
  c3_1["Original inmutable"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Retener"]
  direction TB
  sp4[" "]:::sep
  c4_1["Retención legal y por caso"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se carga una evidencia sin hash o con un hash erróneo"]:::amen
  g1_2["Acceso a evidencia de otro caso"]:::amen
  g1_3["Una modificación posterior no se detecta"]:::amen
  g1_4["La evidencia se destruye en contra de un bloqueo legal"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-10"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-11"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/12.%20Respuesta%20a%20Incidentes/Gesti%C3%B3n%20de%20Evidencias/Patrones/Cadena%20de%20custodia%20con%20hash%20y%20acceso%20registrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Cargar con hash** — _¿Qué es y de dónde viene?_<br>Si falla: evidencia sin respaldo.
- **2 · Limitar el acceso** — _¿Quién la ve?_<br>Si falla: acceso amplio.
- **3 · Proteger el original** — _¿Puede cambiar?_<br>Si falla: alteración.
- **4 · Retener** — _¿Hasta cuándo?_<br>Si falla: destrucción o acumulación.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cargar con hash | Hash obligatorio | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Limitar el acceso | Acceso por caso | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Proteger el original | Original inmutable | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Retener | Retención legal y por caso | [Validacion.md#v04](Validacion.md#v04) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Se carga una evidencia sin hash o con un hash erróneo](Validacion.md#v02) · [Acceso a evidencia de otro caso](Validacion.md#v01) · [Una modificación posterior no se detecta](Validacion.md#v03) · [La evidencia se destruye en contra de un bloqueo legal](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se carga una evidencia sin hash o con un hash erróneo | Hash obligatorio en el manifiesto | Hash obligatorio | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Acceso a evidencia de otro caso | Acceso por caso | Acceso por caso | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | R · Repudio | Una modificación posterior no se detecta | Original inmutable y verificación del hash | Original inmutable | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | La evidencia se destruye en contra de un bloqueo legal | Respetar bloqueos legales | Retención legal y por caso | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Recolector autorizado → Repositorio de evidencia | Carga autenticada con manifiesto | evidence_id, case_id, sha256, origin, collected_at | 🔒 confidencial | El repositorio valida hash, identidad, caso, clasificación y metadatos. |
| F05 | Repositorio de evidencia → Hash al ingreso | Cálculo de hash | sha256, hora | 🔒 interno | Sin hash no se acepta |
| F06 | Repositorio de evidencia → Acceso por rol y caso | Evaluación de acceso | rol, caso | 🔒 interno | Acceso por mínimo necesario |
| F02 | Repositorio de evidencia → Custodio y revisor | Transferencia controlada y registro | evidence_id, from_role, to_role, transfer_ref | 🔒 confidencial | El receptor verifica hash, permiso y registro; el original queda inmutable según la política. |
| F03 | Repositorio de evidencia → Recolector autorizado | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Repositorio de evidencia → Registro de custodia | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"evidence_id": "EV-01", "case_id": "C-01", "sha256": "<redacted>", "from_role": "recolector", "to_role": "custodio", "transfer_ref": "TR-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Acceso por caso | `por caso` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: Protection of Audit Information | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Hash obligatorio | `SHA-256 (ejemplo)` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: Software, Firmware, and Information Integrity; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-10: Non-repudiation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Original inmutable | `inmutable` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: Protection of Audit Information | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Retención legal y por caso | `según el caso y la ley` | Repositorio de evidencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11: Audit Record Retention; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: Information Management and Retention | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Acceso por caso | `por caso` | el acceso se otorga por caso y rol, con registro de cada lectura | Cualquiera con acceso al repositorio lee todo. | Un acceso estrecho retrasa equipos que colaboran. | V01 |
| Hash obligatorio | `SHA-256 (ejemplo)` | toda evidencia lleva su hash desde la carga y se verifica en cada transferencia | No se puede probar que no cambió. | Hashes de archivos muy grandes consumen tiempo. | V02 |
| Original inmutable | `inmutable` | el original no se puede modificar ni eliminar durante su retención | Se altera la evidencia. | Inmutabilidad dificulta correcciones de metadatos; se manejan con versiones. | V03 |
| Retención legal y por caso | `según el caso y la ley` | la retención sigue el caso y los bloqueos legales; no se elimina nada bajo bloqueo | Se destruye evidencia exigida o se conserva sin límite. | Retener de más aumenta riesgo y costo. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Repositorio de evidencia | [Parámetros del componente](config.yaml) | [Acceso por caso](Validacion.md#v01)<br>[Hash obligatorio](Validacion.md#v02)<br>[Original inmutable](Validacion.md#v03)<br>[Retención legal y por caso](Validacion.md#v04) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Hash no coincide: se aísla la copia y se investiga.
- Solicitud de acceso extraordinario: aprobación y registro.
- Caso cerrado: retención según política.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir el manifiesto.
2. Activar la inmutabilidad.
3. Registrar cada transferencia.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-9: Protection of Audit Information. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-7: Software, Firmware, and Information Integrity. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-10: Non-repudiation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-11: Audit Record Retention. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-12: Information Management and Retention. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
