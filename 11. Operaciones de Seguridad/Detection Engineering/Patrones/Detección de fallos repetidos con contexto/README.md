# Detección de fallos repetidos con contexto

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Una regla detecta fallos de autenticación repetidos agrupándolos por cuenta y ventana, con umbrales probados y con pruebas positivas y negativas.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Normalización del evento, regla versionada, umbral y ventana, exclusiones justificadas y pruebas |
| Fuera de alcance | Respuesta a la alerta (triage) y reglas sin relación con autenticación |

## Aplicabilidad

**Úsalo cuando:** se necesita detectar ataques de fuerza bruta o abuso de credenciales sin saturar al SOC de falsos positivos.

**No lo uses (o adáptalo) cuando:** no hay eventos de autenticación centralizados.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una regla alerta por cada fallo de inicio de sesión: el SOC recibe miles de alertas diarias y deja de mirarlas. Otra regla, con un umbral muy alto, nunca dispara y un ataque de adivinación de contraseñas pasa durante semanas.

**La idea.** La regla agrupa eventos normalizados por cuenta y ventana, usa un umbral derivado de una línea base y se versiona. Cada alerta indica regla, versión, conteo y ventana; las exclusiones están justificadas, y la regla tiene casos de prueba positivos (dispara con 5) y negativos (no dispara con 4).
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Llegan eventos de autenticación**

Intentos fallidos y exitosos con usuario, origen y resultado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph AUT["Fuente de autenticación<br/>&nbsp;"]
  A["👤 Fuente de autenticación<br/>eventos normalizados"]
  IDP["🔑 Proveedor de identidad"]
 end
 subgraph SIE["Regla de correlación SIEM<br/>&nbsp;"]
  B["🛡️ Regla de correlación SIEM<br/>umbral, ventana, agrupación"]
 end
 IDP -.->|"F05 · eventos de autenticación"| A
 A -->|"F01 · evento de autenticación"| B
 B -->|"F03 · resultado"| A
 style AUT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style SIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor de identidad → Fuente de autenticación | Eventos | usuario, origen, resultado | 🔒 interno | El evento incluye la hora normalizada |
| F01 | Fuente de autenticación → Regla de correlación SIEM | Evento normalizado | event_type, account_ref, source_ref, event_time | 🔒 interno | La regla verifica campo y fuente; agrupa por cuenta y ventana sin asumir compromiso. |
| F03 | Regla de correlación SIEM → Fuente de autenticación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. La regla correlaciona con contexto**

Agrupa por usuario y origen, aplica el umbral y enriquece con contexto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SIE["Regla de correlación SIEM<br/>&nbsp;"]
  B["🛡️ Regla de correlación SIEM<br/>umbral, ventana, agrupación"]
  CTX[("🧩 Contexto del usuario<br/>geografía · dispositivo · rol")]
  UMB[/"📏 Umbrales por criticidad"/]
 end
 B -->|"F06 · enriquecer con contexto"| CTX
 B -->|"F07 · aplicar umbral por criticidad"| UMB
 style SIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Regla de correlación SIEM → Contexto del usuario | Enriquecimiento | usuario, dispositivo, rol | 🔒 interno | Sin contexto, la prioridad sube |
| F07 | Regla de correlación SIEM → Umbrales por criticidad | Lectura de parámetros | umbral, ventana | 🔒 interno | El umbral depende de la criticidad |

**3. El SOC recibe un caso con contexto**

La alerta llega con evidencia y prioridad; no se le pide reconstruirla.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SIE["Regla de correlación SIEM<br/>&nbsp;"]
  B["🛡️ Regla de correlación SIEM<br/>umbral, ventana, agrupación"]
 end
 subgraph SOC["Triage SOC<br/>&nbsp;"]
  C[("⚙️ Triage SOC<br/>alerta con contexto")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · alerta versionada"| C
 B -.->|"F04 · decisión y correlación"| L
 style SIE fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SOC fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Regla de correlación SIEM → Triage SOC | Alerta versionada | rule_id, rule_version, count, window_seconds, severity | 🔒 interno | El triage correlaciona señales, exclusiones justificadas y la prueba positiva y negativa. |
| F04 | Regla de correlación SIEM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟨 Gobierno y decisión. Flechas: línea punteada naranja = telemetría · línea continua = flujo de la petición; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Fuente de autenticación<br/>eventos normalizados
 participant n_IDP as 🔑 Proveedor de identidad
 participant n_B as 🛡️ Regla de correlación SIEM<br/>umbral, ventana, agrupación
 participant n_CTX as 🧩 Contexto del usuario<br/>geografía · dispositivo · rol
 participant n_UMB as 📏 Umbrales por criticidad
 participant n_C as ⚙️ Triage SOC<br/>alerta con contexto
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Llegan eventos de autenticación
 n_IDP-->>n_A: F05 · eventos de autenticación
 n_A->>n_B: F01 · evento de autenticación
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_UMB: 2. La regla correlaciona con contexto
 n_B->>n_CTX: F06 · enriquecer con contexto
 n_B->>n_UMB: F07 · aplicar umbral por criticidad
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El SOC recibe un caso con contexto
 n_B->>n_C: F02 · alerta versionada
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
 subgraph S1["1 · Normalizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Pruebas positivas y negativas obligatorias"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Calibrar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Umbral y ventana desde línea base"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Versionar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Regla versionada"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Fuente que deja de enviar eventos y la regla se calla"]:::amen
  g1_2["Eventos mal normalizados que evaden la regla"]:::amen
  g1_3["No se sabe qué versión de la regla alertó"]:::amen
  g1_4["Exceso de falsos positivos satura al SOC"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Detection%20Engineering/Patrones/Detecci%C3%B3n%20de%20fallos%20repetidos%20con%20contexto/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Normalizar** — _¿El evento es confiable?_<br>Si falla: reglas que se evaden.
- **2 · Calibrar** — _¿Qué umbral?_<br>Si falla: saturación o ceguera.
- **3 · Versionar** — _¿Qué regla alertó?_<br>Si falla: cambios sin trazabilidad.
- **4 · Registrar** — _¿Qué se alertó?_<br>Si falla: sin evidencia.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Normalizar | Pruebas positivas y negativas obligatorias | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Calibrar | Umbral y ventana desde línea base | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Versionar | Regla versionada | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Fuente que deja de enviar eventos y la regla se calla](Validacion.md#v01) · [Eventos mal normalizados que evaden la regla](Validacion.md#v02) · [No se sabe qué versión de la regla alertó](Validacion.md#v03) · [Exceso de falsos positivos satura al SOC](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | Fuente que deja de enviar eventos y la regla se calla | Verificar la fuente y alertar su ausencia | Umbral y ventana desde línea base | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Eventos mal normalizados que evaden la regla | Verificar campos requeridos | Pruebas positivas y negativas obligatorias | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe qué versión de la regla alertó | Versión de la regla en la alerta | Regla versionada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Exceso de falsos positivos satura al SOC | Ajuste por línea base | Umbral y ventana desde línea base | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Proveedor de identidad → Fuente de autenticación | Eventos | usuario, origen, resultado | 🔒 interno | El evento incluye la hora normalizada |
| F01 | Fuente de autenticación → Regla de correlación SIEM | Evento normalizado | event_type, account_ref, source_ref, event_time | 🔒 interno | La regla verifica campo y fuente; agrupa por cuenta y ventana sin asumir compromiso. |
| F06 | Regla de correlación SIEM → Contexto del usuario | Enriquecimiento | usuario, dispositivo, rol | 🔒 interno | Sin contexto, la prioridad sube |
| F07 | Regla de correlación SIEM → Umbrales por criticidad | Lectura de parámetros | umbral, ventana | 🔒 interno | El umbral depende de la criticidad |
| F02 | Regla de correlación SIEM → Triage SOC | Alerta versionada | rule_id, rule_version, count, window_seconds, severity | 🔒 interno | El triage correlaciona señales, exclusiones justificadas y la prueba positiva y negativa. |
| F03 | Regla de correlación SIEM → Fuente de autenticación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Regla de correlación SIEM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"rule_id": "R-01", "rule_version": "1", "count": 5, "window_seconds": 300, "severity": "media"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Umbral y ventana desde línea base | `5 en 300 s (laboratorio)` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: System Monitoring; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-6: Audit Record Review, Analysis, and Reporting | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Pruebas positivas y negativas obligatorias | `obligatorias` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: System Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Regla versionada | `versionada` | Regla de correlación SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: Configuration Change Control | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Umbral y ventana desde línea base | `5 en 300 s (laboratorio)` | umbral y ventana derivados de la actividad normal medida, no estimados | Un umbral alto nunca dispara; uno bajo satura. | Ajustes constantes consumen tiempo; se revisan de forma periódica. | V01 |
| Pruebas positivas y negativas obligatorias | `obligatorias` | toda regla tiene casos que la disparan y casos que no | Una regla que nunca dispara o dispara siempre. | Mantener pruebas requiere esfuerzo. | V02 |
| Regla versionada | `versionada` | cada cambio de la regla genera una versión con motivo | No se puede explicar un cambio de comportamiento. | Versionar añade proceso. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Regla de correlación SIEM | [Parámetros del componente](config.yaml) | [Umbral y ventana desde línea base](Validacion.md#v01)<br>[Pruebas positivas y negativas obligatorias](Validacion.md#v02)<br>[Regla versionada](Validacion.md#v03) |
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

- Fuente silenciosa: alertar su ausencia, no tratarla como normalidad.
- Regla ruidosa: ajustar con la línea base y probar antes.
- Evasión conocida: nueva regla complementaria.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Medir la línea base.
2. Escribir las pruebas.
3. Versionar las reglas.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-4: System Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-6: Audit Record Review, Analysis, and Reporting. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-3: Configuration Change Control. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
