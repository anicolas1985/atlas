# Laboratorio de hardening con rúbrica

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. La formación práctica ocurre en un laboratorio aislado con datos sintéticos y se evalúa con una rúbrica versionada, reproduciendo el resultado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Red aislada, datos sintéticos, imagen verificada, rúbrica versionada y reproducción del resultado antes de aceptar |
| Fuera de alcance | Formación teórica o de concientización |

## Aplicabilidad

**Úsalo cuando:** se quiere formar y evaluar competencias técnicas de endurecimiento sin poner en riesgo producción ni datos reales.

**No lo uses (o adáptalo) cuando:** no se puede aislar el entorno de práctica.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Para practicar hardening, un instructor usa una copia de un servidor de producción con datos reales. Un aprendiz deja un servicio abierto en la red y la copia queda alcanzable desde producción; además, los datos de clientes quedaron en manos de todos los asistentes.

**La idea.** El instructor prepara un laboratorio aislado con datos sintéticos y una imagen de origen conocido. El aprendiz entrega los cambios; el evaluador reproduce las pruebas en la misma versión y califica con una rúbrica versionada antes de aceptar el resultado.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se prepara el laboratorio sintético**

El instructor publica una imagen de origen conocido, con datos sintéticos, en una red aislada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INS["Instructor<br/>&nbsp;"]
  A["👤 Instructor<br/>prepara el ejercicio"]
  IMG[/"📦 Imagen sintética verificada<br/>digest conocido"/]
 end
 subgraph LAB["Laboratorio aislado (sin red a producción)<br/>&nbsp;"]
  B["🛡️ Laboratorio aislado<br/>sin red a producción, datos sintéticos"]
 end
 A -->|"F05 · publicar imagen sintética"| IMG
 A -->|"F01 · preparación del laboratorio"| B
 style INS fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Instructor → Imagen sintética verificada | Publicación de imagen | image_digest, origen | 🔒 interno | Se verifica el digest y la ausencia de datos reales |
| F01 | Instructor → Laboratorio aislado | Repositorio de ejercicio sintético | lab_id, image_digest, goal | 🔒 interno | El instructor verifica aislamiento, origen de la imagen e inexistencia de datos reales. |

**2. El aprendiz aplica los cambios**

El aprendiz endurece el sistema dentro del laboratorio; no hay conectividad hacia producción.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INS["Instructor<br/>&nbsp;"]
  A["👤 Instructor<br/>prepara el ejercicio"]
 end
 subgraph LAB["Laboratorio aislado (sin red a producción)<br/>&nbsp;"]
  B["🛡️ Laboratorio aislado<br/>sin red a producción, datos sintéticos"]
  APR(["🧑‍🎓 Aprendiz<br/>aplica cambios"])
  SEG{{"🧱 Aislamiento de red"}}
 end
 SEG -->|"F06 · red aislada hacia producción: ninguna"| B
 APR -->|"F07 · cambios de hardening"| B
 B -->|"F03 · resultado"| A
 style INS fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Aislamiento de red → Laboratorio aislado | Regla de red | destino bloqueado, registro | 🔒 interno | Todo intento de salida se bloquea y se registra |
| F07 | Aprendiz → Laboratorio aislado | Entrega de cambios | lab_id, cambios | 🔒 interno | Los cambios se aplican solo en el laboratorio |
| F03 | Laboratorio aislado → Instructor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se evalúa con rúbrica y se reproduce**

El evaluador reproduce las pruebas en la misma versión y califica con una rúbrica versionada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph LAB["Laboratorio aislado (sin red a producción)<br/>&nbsp;"]
  B["🛡️ Laboratorio aislado<br/>sin red a producción, datos sintéticos"]
 end
 subgraph EVA["Evaluación<br/>&nbsp;"]
  C[("⚙️ Evaluador de competencia<br/>reproduce y califica")]
  RUB[/"📐 Rúbrica versionada"/]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · entrega y evaluación"| C
 C -->|"F08 · aplicar rúbrica"| RUB
 B -.->|"F04 · decisión y correlación"| L
 style LAB fill:#f0fdfa,stroke:#0d9488,stroke-width:1.5px,color:#1f2937
 style EVA fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Laboratorio aislado → Evaluador de competencia | Entrega de cambios y resultado | lab_id, test_id, result, evidence_ref | 🔒 interno | El evaluador reproduce la prueba en la misma versión antes de aceptar. |
| F08 | Evaluador de competencia → Rúbrica versionada | Lectura de rúbrica | rubric_version, criterios | 🔒 interno | Se rechaza un resultado sin versión de rúbrica |
| F04 | Laboratorio aislado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🧪 Aislado / recuperación · 🟨 Gobierno y decisión · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Instructor<br/>prepara el ejercicio
 participant n_IMG as 📦 Imagen sintética verificada<br/>digest conocido
 participant n_B as 🛡️ Laboratorio aislado<br/>sin red a producción, datos sintéticos
 actor n_APR as 🧑‍🎓 Aprendiz<br/>aplica cambios
 participant n_SEG as 🧱 Aislamiento de red
 participant n_C as ⚙️ Evaluador de competencia<br/>reproduce y califica
 participant n_RUB as 📐 Rúbrica versionada
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se prepara el laboratorio sintético
 n_A->>n_IMG: F05 · publicar imagen sintética
 n_A->>n_B: F01 · preparación del laboratorio
 end
 rect rgb(236,253,245)
 Note over n_A,n_SEG: 2. El aprendiz aplica los cambios
 n_SEG->>n_B: F06 · red aislada hacia producción: ninguna
 n_APR->>n_B: F07 · cambios de hardening
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se evalúa con rúbrica y se reproduce
 n_B->>n_C: F02 · entrega y evaluación
 n_C->>n_RUB: F08 · aplicar rúbrica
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
 subgraph S1["1 · Aislar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Red aislada del laboratorio"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Sintetizar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Datos sintéticos"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Evaluar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Rúbrica versionada"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El entorno de práctica alcanza producción"]:::amen
  g1_2["Se usan datos reales en el ejercicio"]:::amen
  g1_3["Se acepta un resultado sin reproducirlo"]:::amen
  g1_4["Se cambia la rúbrica para aprobar"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AT-3"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SA-3(2)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-12"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AT-4"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/02.%20Personas%20y%20Concientizaci%C3%B3n/Formaci%C3%B3n%20T%C3%A9cnica/Patrones/Laboratorio%20de%20hardening%20con%20r%C3%BAbrica/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Aislar** — _¿Alcanza producción?_<br>Si falla: daño real.
- **2 · Sintetizar** — _¿Hay datos reales?_<br>Si falla: exposición.
- **3 · Evaluar** — _¿Con qué criterio?_<br>Si falla: evaluación arbitraria.
- **4 · Registrar** — _¿Qué se demostró?_<br>Si falla: sin evidencia.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Aislar | Red aislada del laboratorio | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Sintetizar | Datos sintéticos | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Evaluar | Rúbrica versionada | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El entorno de práctica alcanza producción](Validacion.md#v01) · [Se usan datos reales en el ejercicio](Validacion.md#v02) · [Se acepta un resultado sin reproducirlo](Validacion.md#v03) · [Se cambia la rúbrica para aprobar](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-3(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AT-4](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | El entorno de práctica alcanza producción | Red aislada | Red aislada del laboratorio | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Se usan datos reales en el ejercicio | Datos sintéticos | Datos sintéticos | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | Se acepta un resultado sin reproducirlo | Reproducción obligatoria | Rúbrica versionada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se cambia la rúbrica para aprobar | Rúbrica versionada | Rúbrica versionada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Instructor → Imagen sintética verificada | Publicación de imagen | image_digest, origen | 🔒 interno | Se verifica el digest y la ausencia de datos reales |
| F01 | Instructor → Laboratorio aislado | Repositorio de ejercicio sintético | lab_id, image_digest, goal | 🔒 interno | El instructor verifica aislamiento, origen de la imagen e inexistencia de datos reales. |
| F06 | Aislamiento de red → Laboratorio aislado | Regla de red | destino bloqueado, registro | 🔒 interno | Todo intento de salida se bloquea y se registra |
| F07 | Aprendiz → Laboratorio aislado | Entrega de cambios | lab_id, cambios | 🔒 interno | Los cambios se aplican solo en el laboratorio |
| F02 | Laboratorio aislado → Evaluador de competencia | Entrega de cambios y resultado | lab_id, test_id, result, evidence_ref | 🔒 interno | El evaluador reproduce la prueba en la misma versión antes de aceptar. |
| F08 | Evaluador de competencia → Rúbrica versionada | Lectura de rúbrica | rubric_version, criterios | 🔒 interno | Se rechaza un resultado sin versión de rúbrica |
| F03 | Laboratorio aislado → Instructor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Laboratorio aislado → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"lab_id": "L-01", "image_digest": "sha256:<redacted>", "goal": "hardening", "test_id": "T-01", "result": "pass", "evidence_ref": "EV-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Red aislada del laboratorio | `aislada` | Laboratorio aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-3: Role-based Training | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Datos sintéticos | `sintéticos` | Laboratorio aislado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-3(2): Use of Live or Operational Data; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-12: Information Management and Retention | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Rúbrica versionada | `versionada` | Evaluador de competencia | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-3: Role-based Training; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AT-4: Training Records | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Red aislada del laboratorio | `aislada` | el laboratorio no tiene conectividad hacia producción ni hacia datos reales | Un ejercicio alcanza sistemas reales. | El aislamiento total impide practicar integraciones reales. | V01 |
| Datos sintéticos | `sintéticos` | el laboratorio solo contiene datos generados | Datos reales en manos de todos los asistentes. | Los datos sintéticos pueden ser menos realistas. | V02 |
| Rúbrica versionada | `versionada` | la rúbrica tiene versión y la evaluación se reproduce con ella | Evaluaciones inconsistentes y no comparables. | Cambiar la rúbrica a menudo impide comparar cohortes. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Laboratorio aislado | [Parámetros del componente](config.yaml) | [Red aislada del laboratorio](Validacion.md#v01)<br>[Datos sintéticos](Validacion.md#v02) |
| Evaluador de competencia | [Parámetros del componente](config.yaml) | [Rúbrica versionada](Validacion.md#v03) |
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

- Aprendiz rompe el laboratorio: se reconstruye.
- Imagen desactualizada: se reconstruye desde el origen.
- Evaluación discutida: segunda revisión.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Preparar la imagen del laboratorio.
2. Versionar la rúbrica.
3. Verificar el aislamiento.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AT-3: Role-based Training. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-3(2): Use of Live or Operational Data. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-12: Information Management and Retention. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AT-4: Training Records. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
