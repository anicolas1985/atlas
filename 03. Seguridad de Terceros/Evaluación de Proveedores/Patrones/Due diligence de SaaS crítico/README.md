# Due diligence de SaaS crítico

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. La profundidad de la evaluación de un proveedor depende de su criticidad, con evidencia vigente e independiente y condiciones verificadas antes de adjudicar.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Clasificación por criticidad, evidencia vigente, independencia de la evidencia, aprobación delegada y condiciones antes de la adjudicación |
| Fuera de alcance | Gestión continua del proveedor tras la contratación |

## Aplicabilidad

**Úsalo cuando:** se va a contratar un servicio SaaS que tratará datos o soportará procesos críticos y hay que decidir con base en evidencia.

**No lo uses (o adáptalo) cuando:** el servicio no trata datos ni soporta procesos relevantes.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se contrata un SaaS crítico con un cuestionario autocompletado por el proveedor. Un año después falla durante dos días y nadie sabe si existe un plan de recuperación; el informe de seguridad que presentó tenía tres años de antigüedad.

**La idea.** El solicitante y el proveedor aportan cuestionario y evidencia con acceso restringido. El evaluador verifica alcance, vigencia, independencia y responsabilidad compartida según la criticidad. El informe de condiciones llega a Compras, que comprueba que se cumplan antes de adjudicar.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El proveedor aporta evidencia**

Cuestionario y evidencia con acceso restringido, más el listado de subencargados.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SOL["Solicitante y proveedor<br/>&nbsp;"]
  A["👤 Solicitante y proveedor<br/>aportan evidencia"]
 end
 subgraph EVA["Evaluación de terceros<br/>&nbsp;"]
  B["🛡️ Evaluador de terceros<br/>criticidad, vigencia, independencia"]
 end
 subgraph CON["Contratación<br/>&nbsp;"]
  SUB[/"🔗 Subencargados declarados"/]
 end
 A -->|"F05 · declarar subencargados"| SUB
 A -->|"F01 · evidencia del proveedor"| B
 B -->|"F03 · resultado"| A
 style SOL fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style CON fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Solicitante y proveedor → Subencargados declarados | Declaración | subprocessor_ref, país, servicio | 🔒 interno | Se exige el listado completo |
| F01 | Solicitante y proveedor → Evaluador de terceros | Cuestionario y evidencias con acceso restringido | vendor_id, service_id, data_class, subprocessor_ref | 🔒 interno | El evaluador verifica alcance, vigencia, independencia de la evidencia y responsabilidad compartida. |
| F03 | Evaluador de terceros → Solicitante y proveedor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se evalúa según la criticidad**

El evaluador fija la profundidad, verifica vigencia e independencia de la evidencia y la responsabilidad compartida.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluación de terceros<br/>&nbsp;"]
  B["🛡️ Evaluador de terceros<br/>criticidad, vigencia, independencia"]
  TIE{{"🏷️ Nivel por criticidad"}}
  EVI[/"📎 Evidencia vigente e independiente"/]
 end
 B -->|"F06 · clasificar por criticidad"| TIE
 B -->|"F07 · verificar vigencia de evidencia"| EVI
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Evaluador de terceros → Nivel por criticidad | Clasificación | data_class, impacto en el negocio | 🔒 interno | El nivel fija la profundidad de la evaluación |
| F07 | Evaluador de terceros → Evidencia vigente e independiente | Revisión de evidencia | informe, fecha, emisor | 🔒 interno | Se rechaza evidencia vencida o no independiente |

**3. Se condiciona la adjudicación**

Las condiciones se verifican antes de adjudicar; todo queda registrado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EVA["Evaluación de terceros<br/>&nbsp;"]
  B["🛡️ Evaluador de terceros<br/>criticidad, vigencia, independencia"]
 end
 subgraph CON["Contratación<br/>&nbsp;"]
  C[("⚙️ Decisión de contratación<br/>condiciones antes de adjudicar")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · condiciones y adjudicación"| C
 B -.->|"F04 · decisión y correlación"| L
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style CON fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Evaluador de terceros → Decisión de contratación | Informe de condiciones | vendor_id, risk_id, condition, status | 🔒 interno | Compras verifica las condiciones antes de adjudicar. |
| F04 | Evaluador de terceros → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟨 Gobierno y decisión · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Solicitante y proveedor<br/>aportan evidencia
 participant n_B as 🛡️ Evaluador de terceros<br/>criticidad, vigencia, independencia
 participant n_TIE as 🏷️ Nivel por criticidad
 participant n_EVI as 📎 Evidencia vigente e independiente
 participant n_C as ⚙️ Decisión de contratación<br/>condiciones antes de adjudicar
 participant n_L as 🗄️ Registro protegido
 participant n_SUB as 🔗 Subencargados declarados
 rect rgb(224,242,254)
 Note over n_A,n_SUB: 1. El proveedor aporta evidencia
 n_A->>n_SUB: F05 · declarar subencargados
 n_A->>n_B: F01 · evidencia del proveedor
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_EVI: 2. Se evalúa según la criticidad
 n_B->>n_TIE: F06 · clasificar por criticidad
 n_B->>n_EVI: F07 · verificar vigencia de evidencia
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se condiciona la adjudicación
 n_B->>n_C: F02 · condiciones y adjudicación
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
 subgraph S1["1 · Clasificar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Nivel por criticidad"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Pedir evidencia"]
  direction TB
  sp2[" "]:::sep
  c2_1["Vigencia de la evidencia"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Condicionar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Aprobación delegada"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Adjudicar"]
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["La evidencia es antigua o no independiente"]:::amen
  g1_2["Se evalúa a todos con la misma profundidad"]:::amen
  g1_3["Se adjudica sin cumplir las condiciones"]:::amen
  g1_4["No hay evidencia de recuperación del servicio crítico"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SR-6"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · RA-3(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-9"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SA-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SR-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/03.%20Seguridad%20de%20Terceros/Evaluaci%C3%B3n%20de%20Proveedores/Patrones/Due%20diligence%20de%20SaaS%20cr%C3%ADtico/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Clasificar** — _¿Qué tan crítico es?_<br>Si falla: evaluaciones inadecuadas.
- **2 · Pedir evidencia** — _¿Vigente e independiente?_<br>Si falla: evidencia vencida.
- **3 · Condicionar** — _¿Qué falta?_<br>Si falla: riesgos ignorados.
- **4 · Adjudicar** — _¿Se cumplió?_<br>Si falla: contratar sin condiciones.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Clasificar | Nivel por criticidad | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Pedir evidencia | Vigencia de la evidencia | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Condicionar | Aprobación delegada | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Adjudicar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [La evidencia es antigua o no independiente](Validacion.md#v02) · [Se evalúa a todos con la misma profundidad](Validacion.md#v01) · [Se adjudica sin cumplir las condiciones](Validacion.md#v03) · [No hay evidencia de recuperación del servicio crítico](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SR-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SR-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | La evidencia es antigua o no independiente | Vigencia de la evidencia contextual | Vigencia de la evidencia | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Se evalúa a todos con la misma profundidad | Clasificación por criticidad | Nivel por criticidad | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se adjudica sin cumplir las condiciones | Condiciones verificadas antes de adjudicar | Aprobación delegada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | No hay evidencia de recuperación del servicio crítico | Evidencia de recuperación exigida | Vigencia de la evidencia | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Solicitante y proveedor → Subencargados declarados | Declaración | subprocessor_ref, país, servicio | 🔒 interno | Se exige el listado completo |
| F01 | Solicitante y proveedor → Evaluador de terceros | Cuestionario y evidencias con acceso restringido | vendor_id, service_id, data_class, subprocessor_ref | 🔒 interno | El evaluador verifica alcance, vigencia, independencia de la evidencia y responsabilidad compartida. |
| F06 | Evaluador de terceros → Nivel por criticidad | Clasificación | data_class, impacto en el negocio | 🔒 interno | El nivel fija la profundidad de la evaluación |
| F07 | Evaluador de terceros → Evidencia vigente e independiente | Revisión de evidencia | informe, fecha, emisor | 🔒 interno | Se rechaza evidencia vencida o no independiente |
| F02 | Evaluador de terceros → Decisión de contratación | Informe de condiciones | vendor_id, risk_id, condition, status | 🔒 interno | Compras verifica las condiciones antes de adjudicar. |
| F03 | Evaluador de terceros → Solicitante y proveedor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Evaluador de terceros → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"vendor_id": "V-01", "service_id": "S-01", "data_class": "confidencial", "subprocessor_ref": "SP-01", "risk_id": "R-01", "condition": "plan de recuperación", "status": "pendiente"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Nivel por criticidad | `por criticidad` | Evaluador de terceros | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-6: Supplier Assessments and Reviews; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3(1): Supply Chain Risk Assessment | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Vigencia de la evidencia | `según criticidad` | Evaluador de terceros | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-6: Supplier Assessments and Reviews; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-9: External System Services | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Aprobación delegada | `por criticidad` | Decisión de contratación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-4: Acquisition Process; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SR-5: Acquisition Strategies, Tools, and Methods | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Nivel por criticidad | `por criticidad` | la profundidad de la evaluación depende de la criticidad del servicio y de los datos | Evaluar de más o de menos. | Una clasificación inexacta distorsiona el esfuerzo. | V01 |
| Vigencia de la evidencia | `según criticidad` | la evidencia debe estar vigente y proceder de una fuente independiente cuando el servicio es crítico | Decisiones basadas en información vencida. | Exigir evidencia muy reciente puede ser impracticable para algunos proveedores. | V02 |
| Aprobación delegada | `por criticidad` | la aprobación sigue la criticidad y las condiciones se verifican antes de adjudicar | Se contrata sin autoridad o sin condiciones cumplidas. | Una aprobación muy alta retrasa contratos de bajo riesgo. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluador de terceros | [Parámetros del componente](config.yaml) | [Nivel por criticidad](Validacion.md#v01)<br>[Vigencia de la evidencia](Validacion.md#v02) |
| Decisión de contratación | [Parámetros del componente](config.yaml) | [Aprobación delegada](Validacion.md#v03) |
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

- Proveedor que se niega a compartir evidencia: se escala el riesgo.
- Subencargado desconocido: se pide el listado.
- Urgencia comercial: aprobación extraordinaria con plazo.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Clasificar los servicios por criticidad.
2. Definir la vigencia de la evidencia.
3. Integrar con Compras.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-6: Supplier Assessments and Reviews. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-3(1): Supply Chain Risk Assessment. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-9: External System Services. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-4: Acquisition Process. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SR-5: Acquisition Strategies, Tools, and Methods. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
