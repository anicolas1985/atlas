# Mapa de dependencia y concentración

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los servicios y sus proveedores se modelan como un grafo de dependencias, incluidos los subencargados, para ver concentraciones y alternativas.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Inventario contractual, relaciones con subencargados, concentración de proveedores, alternativas con evidencia y revisión ante cambios |
| Fuera de alcance | Evaluación individual de cada proveedor |

## Aplicabilidad

**Úsalo cuando:** varios servicios dependen sin saberlo de la misma plataforma y la organización no ha visto la concentración de riesgo.

**No lo uses (o adáptalo) cuando:** no hay inventario contractual de servicios ni proveedores.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Dos proveedores críticos parecían independientes. Cuando una nube de la que ambos dependían falló, los dos cayeron a la vez y la alternativa prevista nunca se había probado: el mapa no incluía a los subencargados.

**La idea.** El inventario contractual se importa a un motor que verifica identificadores, relaciones y propietario, sin asumir independencia. El grafo de dependencias muestra qué servicios se ven afectados y si hay alternativa con evidencia; el dueño confirma cada dependencia y la recuperabilidad.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se importa el inventario contractual**

Servicios, proveedores y relaciones, con identificador y propietario.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INV["Inventario contractual<br/>&nbsp;"]
  A["👤 Inventario contractual<br/>servicios y proveedores"]
 end
 subgraph MOT["Motor de relaciones<br/>&nbsp;"]
  B["🛡️ Motor de relaciones<br/>identificadores, relaciones"]
 end
 A -->|"F01 · importación de servicios"| B
 B -->|"F03 · resultado"| A
 style INV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario contractual → Motor de relaciones | Importación estructurada de servicios | vendor_id, service_id, depends_on, criticality | 🔒 interno | El motor verifica identificadores, relaciones y propietario; no asume independencia. |
| F03 | Motor de relaciones → Inventario contractual | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se construye el grafo**

El motor une subencargados y plataformas y detecta quién cae junto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de relaciones<br/>&nbsp;"]
  B["🛡️ Motor de relaciones<br/>identificadores, relaciones"]
  SUB[("🔗 Subencargados y plataformas")]
  CON{{"⚠️ Detección de concentración"}}
 end
 B -->|"F05 · resolver subencargados"| SUB
 SUB -->|"F06 · relaciones y plataformas comunes"| CON
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Motor de relaciones → Subencargados y plataformas | Resolución de relaciones | vendor_id, depends_on | 🔒 interno | No se asume independencia entre proveedores |
| F06 | Subencargados y plataformas → Detección de concentración | Cálculo de grafo | dependency_id, affected_services | 🔒 interno | Dos proveedores sobre la misma plataforma se marcan como concentración |

**3. Se evalúa la recuperabilidad**

El dueño confirma cada dependencia y si existe alternativa con evidencia de prueba.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOT["Motor de relaciones<br/>&nbsp;"]
  B["🛡️ Motor de relaciones<br/>identificadores, relaciones"]
 end
 subgraph RIE["Gestión de riesgos<br/>&nbsp;"]
  C[("⚙️ Gestión de riesgos<br/>dependencias y alternativas")]
  ALT[/"🛟 Alternativa con evidencia de prueba"/]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · grafo y riesgo"| C
 C -->|"F07 · exigir alternativa probada"| ALT
 B -.->|"F04 · decisión y correlación"| L
 style MOT fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style RIE fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Motor de relaciones → Gestión de riesgos | Grafo de dependencias y riesgo | dependency_id, affected_services, alternative_status | 🔒 interno | El dueño confirma la dependencia y la recuperabilidad. |
| F07 | Gestión de riesgos → Alternativa con evidencia de prueba | Consulta de alternativa | alternative_status, evidencia | 🔒 interno | Una alternativa sin prueba no cuenta |
| F04 | Motor de relaciones → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Inventario contractual<br/>servicios y proveedores
 participant n_B as 🛡️ Motor de relaciones<br/>identificadores, relaciones
 participant n_SUB as 🔗 Subencargados y plataformas
 participant n_CON as ⚠️ Detección de concentración
 participant n_C as ⚙️ Gestión de riesgos<br/>dependencias y alternativas
 participant n_ALT as 🛟 Alternativa con evidencia de prueba
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se importa el inventario contractual
 n_A->>n_B: F01 · importación de servicios
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_CON: 2. Se construye el grafo
 n_B->>n_SUB: F05 · resolver subencargados
 n_SUB->>n_CON: F06 · relaciones y plataformas comunes
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se evalúa la recuperabilidad
 n_B->>n_C: F02 · grafo y riesgo
 n_C->>n_ALT: F07 · exigir alternativa probada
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
 subgraph S1["1 · Inventariar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Profundidad incluyendo subencargados"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Relacionar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Profundidad incluyendo subencargados"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Detectar concentración"]
  direction TB
  sp3[" "]:::sep
  c3_1["Revisión ante cambios"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Comprobar alternativas"]
  direction TB
  sp4[" "]:::sep
  c4_1["Evidencia de alternativa exigida"]:::ctl
  sp4 ~~~ c4_1
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se asume independencia entre proveedores"]:::amen
  g1_2["Faltan los subencargados del mapa"]:::amen
  g1_3["Dos proveedores dependen de la misma plataforma"]:::amen
  g1_4["La alternativa nunca se probó"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SR-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SR-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SR-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · PM-30"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CP-2"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Riesgo%20de%20Terceros/Patrones/Mapa%20de%20dependencia%20y%20concentraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Inventariar** — _¿Qué servicios y proveedores?_<br>Si falla: mapa incompleto.
- **2 · Relacionar** — _¿De quién depende?_<br>Si falla: independencia asumida.
- **3 · Detectar concentración** — _¿Quién cae junto?_<br>Si falla: fallas en cascada.
- **4 · Comprobar alternativas** — _¿Funcionan?_<br>Si falla: alternativas ilusorias.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Inventariar | Profundidad incluyendo subencargados | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Relacionar | Profundidad incluyendo subencargados | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Detectar concentración | Revisión ante cambios | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Comprobar alternativas | Evidencia de alternativa exigida | [Validacion.md#v03](Validacion.md#v03) |

**Riesgos cubiertos:** [Se asume independencia entre proveedores](Validacion.md#v01) · [Faltan los subencargados del mapa](Validacion.md#v01) · [Dos proveedores dependen de la misma plataforma](Validacion.md#v02) · [La alternativa nunca se probó](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SR-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-30](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-2](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se asume independencia entre proveedores | Modelar relaciones, no asumir independencia | Profundidad incluyendo subencargados | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Faltan los subencargados del mapa | Incluir subencargados | Profundidad incluyendo subencargados | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Dos proveedores dependen de la misma plataforma | Detección de concentración | Revisión ante cambios | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | La alternativa nunca se probó | Evidencia de alternativa exigida | Evidencia de alternativa exigida | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario contractual → Motor de relaciones | Importación estructurada de servicios | vendor_id, service_id, depends_on, criticality | 🔒 interno | El motor verifica identificadores, relaciones y propietario; no asume independencia. |
| F05 | Motor de relaciones → Subencargados y plataformas | Resolución de relaciones | vendor_id, depends_on | 🔒 interno | No se asume independencia entre proveedores |
| F06 | Subencargados y plataformas → Detección de concentración | Cálculo de grafo | dependency_id, affected_services | 🔒 interno | Dos proveedores sobre la misma plataforma se marcan como concentración |
| F02 | Motor de relaciones → Gestión de riesgos | Grafo de dependencias y riesgo | dependency_id, affected_services, alternative_status | 🔒 interno | El dueño confirma la dependencia y la recuperabilidad. |
| F07 | Gestión de riesgos → Alternativa con evidencia de prueba | Consulta de alternativa | alternative_status, evidencia | 🔒 interno | Una alternativa sin prueba no cuenta |
| F03 | Motor de relaciones → Inventario contractual | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Motor de relaciones → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"vendor_id": "V-01", "service_id": "S-01", "depends_on": "V-02", "criticality": "alta", "dependency_id": "D-01", "affected_services": ["S-01", "S-02"], "alternative_status": "probada"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Profundidad incluyendo subencargados | `incluye subencargados` | Motor de relaciones | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-3: Supply Chain Controls and Processes; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-6: Supplier Assessments and Reviews | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Revisión ante cambios | `ante cambios` | Gestión de riesgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-2: Supply Chain Risk Management Plan; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-30: Supply Chain Risk Management Strategy | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Evidencia de alternativa exigida | `requerida` | Gestión de riesgos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: Contingency Plan; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-2: Supply Chain Risk Management Plan | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Profundidad incluyendo subencargados | `incluye subencargados` | el mapa incluye al menos los subencargados de los servicios críticos | Concentraciones invisibles. | Mapear más niveles aumenta el esfuerzo y la incertidumbre. | V01 |
| Revisión ante cambios | `ante cambios` | el mapa se revisa ante cambios de proveedor, contrato o arquitectura | Un mapa obsoleto da falsa tranquilidad. | Revisar de más genera ruido; de menos, ceguera. | V02 |
| Evidencia de alternativa exigida | `requerida` | una alternativa solo cuenta si tiene evidencia de haberse probado | Alternativas teóricas que no funcionan. | Probar alternativas es costoso y no siempre posible. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor de relaciones | [Parámetros del componente](config.yaml) | [Profundidad incluyendo subencargados](Validacion.md#v01) |
| Gestión de riesgos | [Parámetros del componente](config.yaml) | [Revisión ante cambios](Validacion.md#v02)<br>[Evidencia de alternativa exigida](Validacion.md#v03) |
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

- Subencargado que no declara el proveedor: se solicita por contrato.
- Proveedor global con un único punto de falla: se documenta y se asume.
- Cambio de arquitectura: reevaluar el grafo.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Importar el inventario contractual.
2. Pedir los subencargados.
3. Probar las alternativas críticas.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-3: Supply Chain Controls and Processes. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-6: Supplier Assessments and Reviews. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-2: Supply Chain Risk Management Plan. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-30: Supply Chain Risk Management Strategy. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-2: Contingency Plan. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
