# Ingesta normalizada y detección de pérdida de fuente

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los eventos se reciben por canales autenticados, se normalizan y se detecta cuándo una fuente deja de reportar.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Autenticación de la fuente, validación de esquema y reloj, normalización, detección de fuentes ausentes y retención |
| Fuera de alcance | Reglas de detección y respuesta |

## Aplicabilidad

**Úsalo cuando:** el SIEM recibe eventos de muchas fuentes y no sabe cuándo una deja de reportar, ni si el contenido es confiable.

**No lo uses (o adáptalo) cuando:** hay pocas fuentes y supervisión manual con evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un servidor crítico deja de enviar registros por un cambio de configuración. Durante un mes, el SIEM no muestra eventos de ese servidor y nadie lo interpreta como un problema: no hay alertas porque no hay datos. Cuando ocurre un incidente, no hay registros.

**La idea.** El colector autentica el origen, valida el esquema y el reloj y conserva la referencia al registro original. El SIEM comprueba la cobertura, la latencia y los duplicados, y genera una alerta cuando una fuente esperada no reporta dentro de su intervalo; los campos con credenciales se excluyen.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Los agentes envían eventos**

Cada agente firma o autentica su envío.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph AGE["Agente de logs<br/>&nbsp;"]
  A["👤 Agente de logs<br/>envía eventos"]
 end
 subgraph COL["Colector y normalizador<br/>&nbsp;"]
  B["🛡️ Colector y normalizador<br/>origen, esquema, reloj"]
 end
 A -->|"F01 · evento enviado"| B
 B -->|"F03 · resultado"| A
 style AGE fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style COL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Agente de logs → Colector y normalizador | Syslog TLS o HTTPS según la fuente | event_id, source_id, event_time, action, src_ref | 🔒 interno | El colector autentica el origen, valida esquema y reloj; el normalizador conserva la referencia al evento original. |
| F03 | Colector y normalizador → Agente de logs | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El colector normaliza**

Convierte al esquema común; lo que no cumple se aísla.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COL["Colector y normalizador<br/>&nbsp;"]
  B["🛡️ Colector y normalizador<br/>origen, esquema, reloj"]
  ESQ[/"📐 Esquema común<br/>campos normalizados"/]
 end
 subgraph SIE["Motor SIEM<br/>&nbsp;"]
  C[("⚙️ Motor SIEM<br/>cobertura y latencia")]
 end
 B -->|"F05 · normalizar al esquema"| ESQ
 B -->|"F02 · evento normalizado"| C
 style COL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SIE fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Colector y normalizador → Esquema común | Transformación | campos, tipos, hora | 🔒 interno | Evento inválido va a cuarentena |
| F02 | Colector y normalizador → Motor SIEM | Evento normalizado | event_id, event_type, ingest_time, source_id | 🔒 interno | El SIEM comprueba cobertura, latencia y duplicados, y alerta cuando falta una fuente. |

**3. Se detecta la pérdida de una fuente**

Si una fuente deja de enviar su latido, se alerta; el silencio no se confunde con normalidad.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COL["Colector y normalizador<br/>&nbsp;"]
  B["🛡️ Colector y normalizador<br/>origen, esquema, reloj"]
  LAT{{"💓 Latido por fuente"}}
 end
 subgraph SIE["Motor SIEM<br/>&nbsp;"]
  SIL{{"🔕 Alerta de fuente silenciosa"}}
  L[("🗄️ Registro protegido")]
 end
 B -->|"F06 · registrar latido"| LAT
 LAT -->|"F07 · alerta de fuente silenciosa"| SIL
 B -.->|"F04 · decisión y correlación"| L
 style COL fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style SIE fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Colector y normalizador → Latido por fuente | Seguimiento de fuente | source, último evento | 🔒 interno | Sin latido en el plazo, alerta |
| F07 | Latido por fuente → Alerta de fuente silenciosa | Alerta | source, tiempo sin datos | 🔒 interno | El silencio se trata como incidente |
| F04 | Colector y normalizador → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Agente de logs<br/>envía eventos
 participant n_B as 🛡️ Colector y normalizador<br/>origen, esquema, reloj
 participant n_ESQ as 📐 Esquema común<br/>campos normalizados
 participant n_LAT as 💓 Latido por fuente
 participant n_C as ⚙️ Motor SIEM<br/>cobertura y latencia
 participant n_SIL as 🔕 Alerta de fuente silenciosa
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Los agentes envían eventos
 n_A->>n_B: F01 · evento enviado
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. El colector normaliza
 n_B->>n_ESQ: F05 · normalizar al esquema
 n_B->>n_C: F02 · evento normalizado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se detecta la pérdida de una fuente
 n_B->>n_LAT: F06 · registrar latido
 n_LAT->>n_SIL: F07 · alerta de fuente silenciosa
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
 subgraph S1["1 · Autenticar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Campos con credenciales excluidos"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Vigilar la fuente"]
  direction TB
  sp2[" "]:::sep
  c2_1["Verificación de latido de fuente"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Conservar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Retención del registro original aprobada"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un origen falso inyecta eventos"]:::amen
  g1_2["Credenciales en los campos del evento"]:::amen
  g1_3["Una fuente deja de reportar sin que se note"]:::amen
  g1_4["Se descarta el evento original y no se puede reconstruir"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AU-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-11"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/SIEM/Patrones/Ingesta%20normalizada%20y%20detecci%C3%B3n%20de%20p%C3%A9rdida%20de%20fuente/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autenticar** — _¿Quién envía?_<br>Si falla: eventos falsos.
- **2 · Vigilar la fuente** — _¿Sigue reportando?_<br>Si falla: puntos ciegos.
- **3 · Conservar** — _¿Se puede reconstruir?_<br>Si falla: sin evidencia.
- **4 · Registrar** — _¿Qué se recibió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autenticar | Campos con credenciales excluidos | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Vigilar la fuente | Verificación de latido de fuente | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Conservar | Retención del registro original aprobada | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un origen falso inyecta eventos](Validacion.md#v01) · [Credenciales en los campos del evento](Validacion.md#v03) · [Una fuente deja de reportar sin que se note](Validacion.md#v01) · [Se descarta el evento original y no se puede reconstruir](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AU-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Un origen falso inyecta eventos | Autenticar la fuente | Verificación de latido de fuente | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | Credenciales en los campos del evento | Excluir campos con credenciales | Campos con credenciales excluidos | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Una fuente deja de reportar sin que se note | Latido por fuente y alerta por ausencia | Verificación de latido de fuente | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | R · Repudio | Se descarta el evento original y no se puede reconstruir | Retención del registro original aprobada | Retención del registro original aprobada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Agente de logs → Colector y normalizador | Syslog TLS o HTTPS según la fuente | event_id, source_id, event_time, action, src_ref | 🔒 interno | El colector autentica el origen, valida esquema y reloj; el normalizador conserva la referencia al evento original. |
| F05 | Colector y normalizador → Esquema común | Transformación | campos, tipos, hora | 🔒 interno | Evento inválido va a cuarentena |
| F06 | Colector y normalizador → Latido por fuente | Seguimiento de fuente | source, último evento | 🔒 interno | Sin latido en el plazo, alerta |
| F02 | Colector y normalizador → Motor SIEM | Evento normalizado | event_id, event_type, ingest_time, source_id | 🔒 interno | El SIEM comprueba cobertura, latencia y duplicados, y alerta cuando falta una fuente. |
| F07 | Latido por fuente → Alerta de fuente silenciosa | Alerta | source, tiempo sin datos | 🔒 interno | El silencio se trata como incidente |
| F03 | Colector y normalizador → Agente de logs | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Colector y normalizador → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"event_id": "EV-01", "source_id": "src-01", "event_time": "2030-01-01T00:00:00Z", "ingest_time": "2030-01-01T00:00:05Z", "event_type": "login"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Verificación de latido de fuente | `según el contexto` | Motor SIEM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-5: Response to Audit Logging Process Failures; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: Audit Record Generation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Retención del registro original aprobada | `aprobada` | Colector y normalizador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11: Audit Record Retention | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Campos con credenciales excluidos | `excluidos` | Colector y normalizador | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: Content of Audit Records | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Verificación de latido de fuente | `según el contexto` | cada fuente tiene un intervalo esperado y se alerta si no reporta | Una fuente caída pasa por normalidad. | Intervalos muy cortos alertan por fallos transitorios. | V01 |
| Retención del registro original aprobada | `aprobada` | el registro original se conserva el tiempo aprobado para investigar y para evidencia | No se puede reconstruir un incidente. | Retener mucho genera costo y riesgo de privacidad. | V02 |
| Campos con credenciales excluidos | `excluidos` | los campos con contraseñas, tokens o claves se excluyen o se enmascaran en la ingesta | El SIEM se convierte en un almacén de credenciales. | Menos detalle para investigar; se compensa con referencias. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Motor SIEM | [Parámetros del componente](config.yaml) | [Verificación de latido de fuente](Validacion.md#v01) |
| Colector y normalizador | [Parámetros del componente](config.yaml) | [Retención del registro original aprobada](Validacion.md#v02)<br>[Campos con credenciales excluidos](Validacion.md#v03) |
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

- Fuente silenciosa: alerta y revisión; no se asume normalidad.
- Retraso de ingesta: se mide la latencia y se alerta por encima del umbral.
- Duplicados: se descartan con identificador y se contabilizan.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar fuentes esperadas.
2. Definir intervalos de latido.
3. Excluir credenciales en la ingesta.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-5: Response to Audit Logging Process Failures. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-12: Audit Record Generation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-11: Audit Record Retention. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3: Content of Audit Records. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
