# Simulación autorizada y reporte seguro

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los ejercicios de simulación de ataques se hacen con una cohorte aprobada, sin recolectar credenciales, y premian el reporte en lugar de castigar el clic.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Cohorte aprobada, plantillas sin captura de credenciales, canal de reporte, agregación de resultados y retención limitada |
| Fuera de alcance | Capacitación técnica especializada |

## Aplicabilidad

**Úsalo cuando:** se quiere medir y mejorar la reacción de las personas ante engaños sin dañarlas ni vigilarlas individualmente.

**No lo uses (o adáptalo) cuando:** no hay autorización ni un canal para reportar mensajes sospechosos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un ejercicio de correo falso engaña a medio equipo y se publica una lista con los nombres de quienes hicieron clic. Esas personas dejan de reportar por miedo, y el ejercicio siguiente no mide nada: nadie se atreve a informar.

**La idea.** La plataforma envía un mensaje simulado a una cohorte aprobada, sin pedir contraseñas. Quien sospecha lo reporta por un canal etiquetado; el analista agrega los resultados por cohorte, separa las identidades y usa lo aprendido para mejorar la formación, no para sancionar.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se envía el ejercicio a la cohorte aprobada**

La plataforma envía una plantilla que no pide contraseñas, solo a quienes están en la cohorte autorizada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PER["Personas (cohorte aprobada)<br/>&nbsp;"]
  A["👤 Plataforma de formación<br/>envía el ejercicio"]
 end
 subgraph PLA["Plataforma de formación<br/>&nbsp;"]
  B["🛡️ Canal de reporte<br/>destinatarios autorizados"]
  COH[/"✅ Cohorte aprobada"/]
  TPL[/"✉️ Plantilla sin captura de credenciales"/]
 end
 A -->|"F05 · validar destinatarios"| COH
 A -->|"F06 · cargar plantilla"| TPL
 A -->|"F01 · ejercicio y reporte"| B
 style PER fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PLA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Plataforma de formación → Cohorte aprobada | Consulta de cohorte | cohort_id, recipient_ref | 🔒 interno | Se rechaza un destinatario fuera de la cohorte |
| F06 | Plataforma de formación → Plantilla sin captura de credenciales | Lectura de plantilla | template_id, versión | 🔒 interno | La plantilla no contiene formulario de credenciales |
| F01 | Plataforma de formación → Canal de reporte | Correo de ejercicio y reporte interno | exercise_id, recipient_ref, template_id, event | 🔒 interno | La plataforma valida destinatarios autorizados y no pide contraseñas; el canal está etiquetado. |

**2. La persona reporta**

Quien sospecha usa el botón de reporte; el canal está etiquetado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PER["Personas (cohorte aprobada)<br/>&nbsp;"]
  U(["👤 Persona de la cohorte"])
  A["👤 Plataforma de formación<br/>envía el ejercicio"]
 end
 subgraph PLA["Plataforma de formación<br/>&nbsp;"]
  B["🛡️ Canal de reporte<br/>destinatarios autorizados"]
 end
 U -->|"F07 · reportar mensaje"| B
 B -->|"F03 · resultado"| A
 style PER fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PLA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Persona de la cohorte → Canal de reporte | Reporte de mensaje | exercise_id, evento, elapsed_seconds | 🔒 interno | El canal etiqueta el reporte y no expone al usuario |
| F03 | Canal de reporte → Plataforma de formación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se aprende en agregado**

Los resultados se agrupan por cohorte, sin exponer identidades, y se usan para mejorar la formación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PLA["Plataforma de formación<br/>&nbsp;"]
  B["🛡️ Canal de reporte<br/>destinatarios autorizados"]
 end
 subgraph APR["Aprendizaje agregado<br/>&nbsp;"]
  C[("⚙️ Gestor de aprendizaje<br/>resultados agregados")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · aprendizaje agregado"| C
 B -.->|"F04 · decisión y correlación"| L
 style PLA fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APR fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Canal de reporte → Gestor de aprendizaje | Registro agregado de aprendizaje | exercise_id, reported, elapsed_seconds, cohort | 🔒 interno | El analista separa las identidades de los agregados y restringe el acceso. |
| F04 | Canal de reporte → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_U as 👤 Persona de la cohorte
 participant n_A as 👤 Plataforma de formación<br/>envía el ejercicio
 participant n_B as 🛡️ Canal de reporte<br/>destinatarios autorizados
 participant n_COH as ✅ Cohorte aprobada
 participant n_TPL as ✉️ Plantilla sin captura de credenciales
 participant n_C as ⚙️ Gestor de aprendizaje<br/>resultados agregados
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_TPL: 1. Se envía el ejercicio a la cohorte aprobada
 n_A->>n_COH: F05 · validar destinatarios
 n_A->>n_TPL: F06 · cargar plantilla
 n_A->>n_B: F01 · ejercicio y reporte
 end
 rect rgb(236,253,245)
 Note over n_U,n_B: 2. La persona reporta
 n_U->>n_B: F07 · reportar mensaje
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se aprende en agregado
 n_B->>n_C: F02 · aprendizaje agregado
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
 subgraph S1["1 · Autorizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Cohorte aprobada"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Simular sin daño"]
  direction TB
  sp2[" "]:::sep
  c2_1["Captura de credenciales deshabilitada"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Reportar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Retención definida por finalidad"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Aprender"]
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El ejercicio captura credenciales reales"]:::amen
  g1_2["Se envía a personas fuera de la cohorte"]:::amen
  g1_3["Se publican nombres de quienes fallaron"]:::amen
  g1_4["Se usan datos para sancionar"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AT-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AT-2(1)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AT-2(3)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AT-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Concientizaci%C3%B3n/Patrones/Simulaci%C3%B3n%20autorizada%20y%20reporte%20seguro/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar** — _¿A quién se simula?_<br>Si falla: ejercicios sin permiso.
- **2 · Simular sin daño** — _¿Se piden credenciales?_<br>Si falla: captura real.
- **3 · Reportar** — _¿Se reconoce a quien reporta?_<br>Si falla: miedo a informar.
- **4 · Aprender** — _¿Qué se mejora?_<br>Si falla: uso punitivo.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar | Cohorte aprobada | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Simular sin daño | Captura de credenciales deshabilitada | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Reportar | Retención definida por finalidad | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Aprender | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El ejercicio captura credenciales reales](Validacion.md#v02) · [Se envía a personas fuera de la cohorte](Validacion.md#v01) · [Se publican nombres de quienes fallaron](Validacion.md#v03) · [Se usan datos para sancionar](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AT-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-2(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-2(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | El ejercicio captura credenciales reales | Captura de credenciales deshabilitada | Captura de credenciales deshabilitada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Se envía a personas fuera de la cohorte | Cohorte aprobada | Cohorte aprobada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Se publican nombres de quienes fallaron | Resultados agregados, sin identidades | Retención definida por finalidad | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | R · Repudio | Se usan datos para sancionar | Uso solo para formación | Retención definida por finalidad | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Plataforma de formación → Cohorte aprobada | Consulta de cohorte | cohort_id, recipient_ref | 🔒 interno | Se rechaza un destinatario fuera de la cohorte |
| F06 | Plataforma de formación → Plantilla sin captura de credenciales | Lectura de plantilla | template_id, versión | 🔒 interno | La plantilla no contiene formulario de credenciales |
| F01 | Plataforma de formación → Canal de reporte | Correo de ejercicio y reporte interno | exercise_id, recipient_ref, template_id, event | 🔒 interno | La plataforma valida destinatarios autorizados y no pide contraseñas; el canal está etiquetado. |
| F07 | Persona de la cohorte → Canal de reporte | Reporte de mensaje | exercise_id, evento, elapsed_seconds | 🔒 interno | El canal etiqueta el reporte y no expone al usuario |
| F02 | Canal de reporte → Gestor de aprendizaje | Registro agregado de aprendizaje | exercise_id, reported, elapsed_seconds, cohort | 🔒 interno | El analista separa las identidades de los agregados y restringe el acceso. |
| F03 | Canal de reporte → Plataforma de formación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Canal de reporte → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"exercise_id": "EX-01", "recipient_ref": "<hash>", "template_id": "T-01", "event": "reported", "elapsed_seconds": 120, "cohort": "c-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Cohorte aprobada | `aprobada` | Plataforma de formación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-2: Literacy Training and Awareness; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-2(1): Practical Exercises | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Captura de credenciales deshabilitada | `deshabilitada` | Plataforma de formación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-2(3): Social Engineering and Mining | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Retención definida por finalidad | `según finalidad` | Gestor de aprendizaje | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-4: Training Records; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: Information Management and Retention | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Cohorte aprobada | `aprobada` | cada ejercicio se dirige solo a una cohorte autorizada previamente | Se simula contra quien no corresponde. | Cohortes muy pequeñas permiten identificar a las personas. | V01 |
| Captura de credenciales deshabilitada | `deshabilitada` | las plantillas no solicitan ni almacenan contraseñas reales | Credenciales reales quedan expuestas. | Un ejercicio sin captura mide menos fielmente el engaño completo. | V02 |
| Retención definida por finalidad | `según finalidad` | los datos del ejercicio se conservan solo lo necesario y de forma agregada | Se acumulan datos que permiten perfilar personas. | Retener poco impide ver la evolución en el tiempo. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Plataforma de formación | [Parámetros del componente](config.yaml) | [Cohorte aprobada](Validacion.md#v01)<br>[Captura de credenciales deshabilitada](Validacion.md#v02) |
| Gestor de aprendizaje | [Parámetros del componente](config.yaml) | [Retención definida por finalidad](Validacion.md#v03) |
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

- Persona confundida por un mensaje real: soporte la guía.
- Cohorte pequeña: agrupar para preservar el anonimato.
- Evento real durante el ejercicio: se detiene la simulación.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Aprobar las cohortes.
2. Preparar plantillas sin captura.
3. Definir el canal de reporte.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AT-2: Literacy Training and Awareness. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AT-2(1): Practical Exercises. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AT-2(3): Social Engineering and Mining. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AT-4: Training Records. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-12: Information Management and Retention. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
