# Cuotas de costo en borde y aplicación

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Se limita el volumen y el costo de lo que cada sujeto puede pedir, en el borde y en la aplicación, para que el abuso no agote la capacidad ni el presupuesto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Mitigación en el borde, cuota por sujeto y ruta, límites de costo en la aplicación y pruebas de capacidad |
| Fuera de alcance | Mitigación volumétrica del proveedor de red y seguridad de la aplicación |

## Aplicabilidad

**Úsalo cuando:** un servicio expuesto puede ser saturado por tráfico legítimo o abusivo, y una ruta cara puede generar costos y caídas.

**No lo uses (o adáptalo) cuando:** el servicio no está expuesto o tiene una capacidad holgada y sin costo variable.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un cliente autorizado programa un proceso que llama cada segundo a una ruta de exportación cara. Sin cuotas, el servicio crítico se degrada y la factura de la nube se multiplica; no hay un ataque, solo un uso sin límite.

**La idea.** El borde filtra el tráfico volumétrico; el gateway aplica una cuota por sujeto y ruta; la aplicación limita lo que cada solicitud puede costar. Los umbrales salen de pruebas de capacidad, y el rechazo informa cuándo reintentar para no empeorar la situación.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. La solicitud llega al borde**

El servicio de mitigación filtra tráfico volumétrico y el gateway identifica al cliente.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EXT["Cliente externo<br/>&nbsp;"]
  A["👤 Cliente externo<br/>tráfico no confiable"]
 end
 subgraph BOR["Borde<br/>&nbsp;"]
  B["🛡️ Servicio de mitigación y gateway<br/>cuotas por sujeto y ruta"]
 end
 A -->|"F01 · solicitudes y contadores"| B
 B -->|"F03 · resultado"| A
 style EXT fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente externo → Servicio de mitigación y gateway | HTTPS y contadores de tráfico | route, subject, request_count, estimated_cost | 🔒 interno | El borde evalúa el volumen; el gateway aplica cuota por sujeto y ruta; la aplicación limita costo por solicitud. |
| F03 | Servicio de mitigación y gateway → Cliente externo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se aplican las cuotas**

Cuotas por cliente y ruta antes de que la solicitud llegue a operaciones costosas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BOR["Borde<br/>&nbsp;"]
  B["🛡️ Servicio de mitigación y gateway<br/>cuotas por sujeto y ruta"]
  CUO{{"📏 Cuotas por cliente y ruta"}}
  CAC[("⚡ Caché")]
 end
 B -->|"F05 · consultar cuota"| CUO
 B -->|"F06 · servir desde caché"| CAC
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Servicio de mitigación y gateway → Cuotas por cliente y ruta | Consulta de cuota | cliente, ruta, contador | 🔒 interno | Se rechaza al excederla con límite y espera |
| F06 | Servicio de mitigación y gateway → Caché | Lectura de caché | clave, TTL | 🔒 interno | La caché no mezcla respuestas de distintos clientes |

**3. La aplicación protege lo caro**

Las operaciones de alto costo tienen su propia cuota y el borde sirve desde caché cuando puede.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BOR["Borde<br/>&nbsp;"]
  B["🛡️ Servicio de mitigación y gateway<br/>cuotas por sujeto y ruta"]
 end
 subgraph APP["Aplicación crítica<br/>&nbsp;"]
  C[("⚙️ Aplicación crítica<br/>límites de costo")]
  COS{{"💲 Cuota de costo<br/>por operación cara"}}
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · admisión o rechazo"| C
 C -->|"F07 · limitar operación costosa"| COS
 B -.->|"F04 · decisión y correlación"| L
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Servicio de mitigación y gateway → Aplicación crítica | HTTPS con admisión o rechazo | request_id, decision, status, retry_after | 🔒 interno | La aplicación no ejecuta lo rechazado y monitorea el cumplimiento de sus objetivos de servicio. |
| F07 | Aplicación crítica → Cuota de costo | Control de costo | operación, unidades | 🔒 interno | La operación cara tiene su propio tope |
| F04 | Servicio de mitigación y gateway → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente externo<br/>tráfico no confiable
 participant n_B as 🛡️ Servicio de mitigación y gateway<br/>cuotas por sujeto y ruta
 participant n_CUO as 📏 Cuotas por cliente y ruta
 participant n_CAC as ⚡ Caché
 participant n_C as ⚙️ Aplicación crítica<br/>límites de costo
 participant n_COS as 💲 Cuota de costo<br/>por operación cara
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. La solicitud llega al borde
 n_A->>n_B: F01 · solicitudes y contadores
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_CAC: 2. Se aplican las cuotas
 n_B->>n_CUO: F05 · consultar cuota
 n_B->>n_CAC: F06 · servir desde caché
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. La aplicación protege lo caro
 n_B->>n_C: F02 · admisión o rechazo
 n_C->>n_COS: F07 · limitar operación costosa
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
 subgraph S1["1 · Filtrar en el borde"]
  direction TB
  sp1[" "]:::sep
  c1_1["Umbral por prueba de capacidad"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Limitar por sujeto"]
  direction TB
  sp2[" "]:::sep
  c2_1["Cuota por minuto"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Rechazar con información"]
  direction TB
  sp3[" "]:::sep
  c3_1["Tiempo de reintento"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un sujeto agota la capacidad con tráfico autorizado"]:::amen
  g1_2["Una ruta cara se usa sin límite"]:::amen
  g1_3["Los reintentos agravan la saturación"]:::amen
  g1_4["No se sabe quién generó el abuso"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["OWASP API Security Top 10 2023 · API4"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Filtrar en el borde** — _¿Cuánto tráfico llega?_<br>Si falla: saturación volumétrica.
- **2 · Limitar por sujeto** — _¿Cuánto puede pedir cada uno?_<br>Si falla: un sujeto agota todo.
- **3 · Rechazar con información** — _¿Cuándo reintentar?_<br>Si falla: reintentos que agravan.
- **4 · Registrar** — _¿Quién abusó?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Filtrar en el borde | Umbral por prueba de capacidad | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Limitar por sujeto | Cuota por minuto | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Rechazar con información | Tiempo de reintento | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un sujeto agota la capacidad con tráfico autorizado](Validacion.md#v01) · [Una ruta cara se usa sin límite](Validacion.md#v03) · [Los reintentos agravan la saturación](Validacion.md#v02) · [No se sabe quién generó el abuso](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [OWASP API Security Top 10 2023 · API4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | Un sujeto agota la capacidad con tráfico autorizado | Cuota por sujeto y ruta | Cuota por minuto | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Una ruta cara se usa sin límite | Costo estimado por solicitud acotado | Umbral por prueba de capacidad | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Los reintentos agravan la saturación | Informar el tiempo de reintento | Tiempo de reintento | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe quién generó el abuso | Registro por sujeto y ruta | Cuota por minuto | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente externo → Servicio de mitigación y gateway | HTTPS y contadores de tráfico | route, subject, request_count, estimated_cost | 🔒 interno | El borde evalúa el volumen; el gateway aplica cuota por sujeto y ruta; la aplicación limita costo por solicitud. |
| F05 | Servicio de mitigación y gateway → Cuotas por cliente y ruta | Consulta de cuota | cliente, ruta, contador | 🔒 interno | Se rechaza al excederla con límite y espera |
| F06 | Servicio de mitigación y gateway → Caché | Lectura de caché | clave, TTL | 🔒 interno | La caché no mezcla respuestas de distintos clientes |
| F02 | Servicio de mitigación y gateway → Aplicación crítica | HTTPS con admisión o rechazo | request_id, decision, status, retry_after | 🔒 interno | La aplicación no ejecuta lo rechazado y monitorea el cumplimiento de sus objetivos de servicio. |
| F07 | Aplicación crítica → Cuota de costo | Control de costo | operación, unidades | 🔒 interno | La operación cara tiene su propio tope |
| F03 | Servicio de mitigación y gateway → Cliente externo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Servicio de mitigación y gateway → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"route": "/exportar", "subject": "<rol-redacted>", "request_count": 61, "decision": "reject", "retry_after": 30}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Cuota por minuto | `60 por sujeto y ruta (laboratorio)` | Servicio de mitigación y gateway | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-5: Denial-of-service Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Tiempo de reintento | `30 s (laboratorio)` | Servicio de mitigación y gateway | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Umbral por prueba de capacidad | `medido` | Aplicación crítica | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-5: Denial-of-service Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Cuota por minuto | `60 por sujeto y ruta (laboratorio)` | cuota por sujeto y ruta definida desde la capacidad probada, con margen para uso legítimo | Un sujeto consume toda la capacidad. | Cuotas bajas bloquean uso legítimo y generan quejas. | V01 |
| Tiempo de reintento | `30 s (laboratorio)` | el rechazo indica cuánto esperar para reintentar | Los clientes reintentan de inmediato y agravan la carga. | Tiempos largos penalizan a usuarios legítimos. | V02 |
| Umbral por prueba de capacidad | `medido` | los umbrales salen de pruebas de capacidad, no de estimaciones | Umbrales irreales que no protegen o que bloquean uso normal. | Las pruebas de capacidad cuestan y caducan con los cambios. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Servicio de mitigación y gateway | [Parámetros del componente](config.yaml) | [Cuota por minuto](Validacion.md#v01)<br>[Tiempo de reintento](Validacion.md#v02) |
| Aplicación crítica | [Parámetros del componente](config.yaml) | [Umbral por prueba de capacidad](Validacion.md#v03) |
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

- Ataque volumétrico: pasa al proveedor de mitigación; la aplicación mantiene sus cuotas.
- Cuota que bloquea uso legítimo: ajuste con evidencia, no se retira.
- Gateway caído: la aplicación mantiene sus límites propios.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API4:2023 se citó para el consumo sin restricciones.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Probar la capacidad.
2. Definir cuotas por sujeto y ruta.
3. Medir los rechazos.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/): API4:2023 Unrestricted Resource Consumption. Contrastado con su texto.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-5: Denial-of-service Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
