# Escalamiento de hallazgo de producto

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un champion escala un hallazgo a la arquitectura de seguridad y al dueño del riesgo; no puede cerrar ni aceptar riesgos, y el cierre exige una nueva prueba.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Ruta de escalamiento, validación de evidencia, autoridad de aceptación, backlog con responsable y cierre con retest |
| Fuera de alcance | Gestión de riesgos corporativos |

## Aplicabilidad

**Úsalo cuando:** los equipos de producto detectan problemas de seguridad, pero no tienen una ruta clara ni autoridad para tratarlos.

**No lo uses (o adáptalo) cuando:** no hay células de producto ni champions designados.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un champion detecta una falla en el flujo de pago y, por presión de la fecha de entrega, la marca como aceptada en el ticket. Nadie con autoridad lo vio. Tras el lanzamiento, la falla se explota.

**La idea.** El champion valida evidencia y alcance y escala por un ticket autenticado a la arquitectura de seguridad y al dueño del riesgo. Ellos definen el tratamiento y la aceptación recae en la autoridad delegada. El backlog exige responsable y criterio de cierre, y se cierra solo con un nuevo test.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El champion valida y escala**

El champion valida evidencia y alcance y abre un ticket; no puede cerrar ni aceptar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CEL["Célula de producto<br/>&nbsp;"]
  A["👤 Champion de célula<br/>detecta y valida"]
  TKT[/"🎫 Ticket autenticado<br/>hallazgo y evidencia"/]
 end
 subgraph SAE["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡️ Arquitectura de seguridad y dueño de riesgo<br/>tratamiento y aceptación"]
 end
 A -->|"F05 · abrir hallazgo con evidencia"| TKT
 TKT -->|"F01 · escalamiento"| B
 B -->|"F03 · resultado"| A
 style CEL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SAE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Champion de célula → Ticket autenticado | Alta de ticket | finding_id, evidencia, alcance | 🔒 interno | El ticket exige evidencia y producto |
| F01 | Ticket autenticado → Arquitectura de seguridad y dueño de riesgo | Ticket autenticado | finding_id, product_id, change_ref, risk | 🔒 interno | El champion valida evidencia y alcance; la arquitectura define el tratamiento sin delegar la aceptación. |
| F03 | Arquitectura de seguridad y dueño de riesgo → Champion de célula | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se decide el tratamiento**

La arquitectura de seguridad define el tratamiento y la aceptación recae en la autoridad delegada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SAE["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡️ Arquitectura de seguridad y dueño de riesgo<br/>tratamiento y aceptación"]
  AUT{{"✅ Autoridad de aceptación<br/>delegada"}}
 end
 subgraph BAC["Backlog y verificación<br/>&nbsp;"]
  C[("⚙️ Backlog de producto<br/>responsable y cierre")]
 end
 B -->|"F06 · solicitar aceptación"| AUT
 B -->|"F02 · mitigación y decisión"| C
 style SAE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style BAC fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Arquitectura de seguridad y dueño de riesgo → Autoridad de aceptación | Solicitud de decisión | risk, tratamiento | 🔒 interno | Solo la autoridad delegada acepta |
| F02 | Arquitectura de seguridad y dueño de riesgo → Backlog de producto | Ticket de mitigación y decisión | finding_id, owner, action, decision_ref | 🔒 interno | El backlog exige responsable y criterio de cierre. |

**3. Se cierra solo con una nueva prueba**

El backlog exige responsable y criterio de cierre; se cierra con retest.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SAE["Arquitectura de seguridad<br/>&nbsp;"]
  B["🛡️ Arquitectura de seguridad y dueño de riesgo<br/>tratamiento y aceptación"]
 end
 subgraph BAC["Backlog y verificación<br/>&nbsp;"]
  C[("⚙️ Backlog de producto<br/>responsable y cierre")]
  TST{{"🧪 Retest independiente"}}
  L[("🗄️ Registro protegido")]
 end
 C -->|"F07 · solicitar retest"| TST
 B -.->|"F04 · decisión y correlación"| L
 style SAE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style BAC fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Backlog de producto → Retest independiente | Orden de prueba | finding_id, criterio de cierre | 🔒 interno | El retest lo ejecuta quien no corrigió |
| F04 | Arquitectura de seguridad y dueño de riesgo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Champion de célula<br/>detecta y valida
 participant n_TKT as 🎫 Ticket autenticado<br/>hallazgo y evidencia
 participant n_B as 🛡️ Arquitectura de seguridad y dueño de riesgo<br/>tratamiento y aceptación
 participant n_AUT as ✅ Autoridad de aceptación<br/>delegada
 participant n_C as ⚙️ Backlog de producto<br/>responsable y cierre
 participant n_TST as 🧪 Retest independiente
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El champion valida y escala
 n_A->>n_TKT: F05 · abrir hallazgo con evidencia
 n_TKT->>n_B: F01 · escalamiento
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. Se decide el tratamiento
 n_B->>n_AUT: F06 · solicitar aceptación
 n_B->>n_C: F02 · mitigación y decisión
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se cierra solo con una nueva prueba
 n_C->>n_TST: F07 · solicitar retest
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
 subgraph S1["1 · Validar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Ruta de escalamiento"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Escalar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Ruta de escalamiento"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Decidir"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aceptación por autoridad delegada"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Cerrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Cierre con nueva prueba"]:::ctl
  sp4 ~~~ c4_1
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v03" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El champion intenta cerrar un riesgo sin autoridad"]:::amen
  g1_2["Un hallazgo queda sin registro"]:::amen
  g1_3["La aceptación se hace en el equipo de producto"]:::amen
  g1_4["Se cierra sin verificar"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · PM-15"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · RA-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · PM-9"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Security%20Champions/Patrones/Escalamiento%20de%20hallazgo%20de%20producto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Validar** — _¿Hay evidencia?_<br>Si falla: falsos hallazgos.
- **2 · Escalar** — _¿A quién?_<br>Si falla: hallazgos ignorados.
- **3 · Decidir** — _¿Quién acepta?_<br>Si falla: aceptaciones sin autoridad.
- **4 · Cerrar** — _¿Se probó?_<br>Si falla: cierres falsos.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Validar | Ruta de escalamiento | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Escalar | Ruta de escalamiento | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Decidir | Aceptación por autoridad delegada | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Cerrar | Cierre con nueva prueba | [Validacion.md#v03](Validacion.md#v03) |

**Riesgos cubiertos:** [El champion intenta cerrar un riesgo sin autoridad](Validacion.md#v01) · [Un hallazgo queda sin registro](Validacion.md#v01) · [La aceptación se hace en el equipo de producto](Validacion.md#v02) · [Se cierra sin verificar](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · PM-15](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | El champion intenta cerrar un riesgo sin autoridad | Ruta de escalamiento obligatoria | Ruta de escalamiento | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | R · Repudio | Un hallazgo queda sin registro | Ticket obligatorio | Ruta de escalamiento | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | La aceptación se hace en el equipo de producto | Aceptación por autoridad delegada | Aceptación por autoridad delegada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Se cierra sin verificar | Cierre con retest | Cierre con nueva prueba | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Champion de célula → Ticket autenticado | Alta de ticket | finding_id, evidencia, alcance | 🔒 interno | El ticket exige evidencia y producto |
| F01 | Ticket autenticado → Arquitectura de seguridad y dueño de riesgo | Ticket autenticado | finding_id, product_id, change_ref, risk | 🔒 interno | El champion valida evidencia y alcance; la arquitectura define el tratamiento sin delegar la aceptación. |
| F06 | Arquitectura de seguridad y dueño de riesgo → Autoridad de aceptación | Solicitud de decisión | risk, tratamiento | 🔒 interno | Solo la autoridad delegada acepta |
| F02 | Arquitectura de seguridad y dueño de riesgo → Backlog de producto | Ticket de mitigación y decisión | finding_id, owner, action, decision_ref | 🔒 interno | El backlog exige responsable y criterio de cierre. |
| F07 | Backlog de producto → Retest independiente | Orden de prueba | finding_id, criterio de cierre | 🔒 interno | El retest lo ejecuta quien no corrigió |
| F03 | Arquitectura de seguridad y dueño de riesgo → Champion de célula | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Arquitectura de seguridad y dueño de riesgo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"finding_id": "F-01", "product_id": "P-01", "change_ref": "CH-01", "risk": "alto", "owner": "<rol>", "action": "corregir", "decision_ref": "DEC-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Ruta de escalamiento | `arquitectura de seguridad` | Champion de célula | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-15: Security and Privacy Groups and Associations; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: Developer Testing and Evaluation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Aceptación por autoridad delegada | `delegada` | Arquitectura de seguridad y dueño de riesgo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-7: Risk Response; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-9: Risk Management Strategy | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Cierre con nueva prueba | `retest obligatorio` | Backlog de producto | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: Developer Testing and Evaluation; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Ruta de escalamiento | `arquitectura de seguridad` | los hallazgos se escalan por una ruta definida y registrada | Hallazgos tratados de manera informal o ignorados. | Una ruta muy pesada desalienta a los champions. | V01 |
| Aceptación por autoridad delegada | `delegada` | solo la autoridad delegada acepta riesgos; el champion nunca | Riesgos aceptados por presión de plazo. | Exigir autoridad en todo ralentiza entregas de bajo riesgo. | V02 |
| Cierre con nueva prueba | `retest obligatorio` | un hallazgo se cierra solo tras repetir la prueba que lo detectó | Hallazgos cerrados sin corregirse. | Retestear cada cierre requiere capacidad. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Champion de célula | [Parámetros del componente](config.yaml) | [Ruta de escalamiento](Validacion.md#v01) |
| Arquitectura de seguridad y dueño de riesgo | [Parámetros del componente](config.yaml) | [Aceptación por autoridad delegada](Validacion.md#v02) |
| Backlog de producto | [Parámetros del componente](config.yaml) | [Cierre con nueva prueba](Validacion.md#v03) |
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

- Presión de plazo: se escala, no se acepta.
- Hallazgo sin dueño: se asigna al responsable del producto.
- Champion rota: se transfiere el contexto.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Designar champions.
2. Definir la ruta de escalamiento.
3. Integrar el retest al backlog.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-15: Security and Privacy Groups and Associations. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-11: Developer Testing and Evaluation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-7: Risk Response. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-9: Risk Management Strategy. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
