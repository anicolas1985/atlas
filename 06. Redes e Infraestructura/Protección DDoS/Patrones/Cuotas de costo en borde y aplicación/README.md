# Cuotas de costo en borde y aplicación

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Se limita el volumen y el costo de lo que cada sujeto puede pedir, en el borde y en la aplicación, para que el abuso no agote la capacidad ni el presupuesto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0, OWASP API4:2023 contrastado con su página en api-security.owasp.org, RFC 6585, 9110 y 9111 leídos en rfc-editor.org y tarjeta OSA SP-016 leída por un agente (ola 6, tanda 1); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Mitigación en el borde, cuota por sujeto y ruta, límites de costo en la aplicación y pruebas de capacidad |
| Cobertura de la ola 6 | Además del alcance original: clave de la cuota, topes de lote, página, cuerpo y tiempo de ejecución, presupuesto de costo, concurrencia propia de la aplicación, falla del almacén de cuotas, alcance de la caché, tope y alerta de gasto de terceros, respuesta mínima y campos del evento |
| Fuera de alcance | Mitigación volumétrica del proveedor de red (ataques de red y de transporte), la seguridad de la aplicación y la contratación o el precio de los servicios de nube |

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
| F06 | Servicio de mitigación y gateway → Caché | Lectura de caché | clave, TTL | 🔒 interno | La caché no mezcla respuestas de distintos clientes: lo autenticado no se comparte. |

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
 subgraph TER["Servicio de terceros<br/>&nbsp;"]
  SMS["📨 Servicio de terceros<br/>pago por uso"]
 end
 B -->|"F02 · admisión o rechazo"| C
 C -->|"F07 · limitar operación costosa"| COS
 C -.->|"F08 · consumo y gasto acumulado"| L
 C -->|"F09 · llamada de pago por uso"| SMS
 B -.->|"F04 · decisión y correlación"| L
 style BOR fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 style TER fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
 linkStyle 4 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Servicio de mitigación y gateway → Aplicación crítica | HTTPS con admisión o rechazo | request_id, decision, status, retry_after | 🔒 interno | La aplicación no ejecuta lo rechazado y monitorea el cumplimiento de sus objetivos de servicio. |
| F07 | Aplicación crítica → Cuota de costo | Control de costo | operación, unidades | 🔒 interno | La operación cara tiene su propio tope |
| F08 | Aplicación crítica → Registro protegido | Canal de auditoría aprobado | route_ref, unidades_consumidas, gasto_acumulado, tope | 🔒 interno | El registro avisa al responsable al llegar al porcentaje de alerta del tope. |
| F09 | Aplicación crítica → Servicio de terceros | API del proveedor con tope de gasto | operation, unidades, correlation_id | 🔒 interno | La aplicación suma las unidades y rechaza al llegar al tope diario. |
| F04 | Servicio de mitigación y gateway → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, route_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad · 🟫 Terceros. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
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
 participant n_SMS as 📨 Servicio de terceros<br/>pago por uso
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
 Note over n_B,n_SMS: 3. La aplicación protege lo caro
 n_B->>n_C: F02 · admisión o rechazo
 n_C->>n_COS: F07 · limitar operación costosa
 n_C-->>n_L: F08 · consumo y gasto acumulado
 n_C->>n_SMS: F09 · llamada de pago por uso
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una solicitud

La solicitud llega al gateway (F01), que rechaza lo desmesurado antes de contarlo (cuerpo, lote o página mayores que el máximo) y cuenta contra la cuota del sujeto autenticado y la ruta. Consulta el almacén de contadores (F05); si este no responde, aplica un límite local conservador y no deja pasar todo. Descuenta el costo estimado de la ruta del presupuesto por minuto del sujeto. Las respuestas públicas pueden salir de la caché, pero las autenticadas no se comparten entre sujetos (F06). Lo admitido llega a la aplicación (F02), que limita por su cuenta las ejecuciones simultáneas de cada operación cara y corta la que supera el tiempo máximo, aunque el gateway falle (F07). Si la aplicación llama a un servicio de pago por uso (F09), suma las unidades y rechaza al llegar al tope diario; el consumo y el gasto acumulado se registran y avisan a un responsable al 80 % del tope (F08). El rechazo vuelve al origen solo con el código de motivo y el tiempo de reintento (F03) y deja un evento con siete campos (F04). Todos los valores son hipótesis de laboratorio.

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
  c1_2["Tamaño máximo de la solicitud"]:::ctl
  c1_3["Operaciones por solicitud"]:::ctl
  c1_4["Registros por respuesta"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Limitar por sujeto"]
  direction TB
  sp2[" "]:::sep
  c2_1["Clave de la cuota"]:::ctl
  c2_2["Cuota por minuto"]:::ctl
  c2_3["Cuota de costo por sujeto"]:::ctl
  c2_4["Falla del almacén de cuotas"]:::ctl
  c2_5["Alcance de la caché de respuestas autenticadas"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4 ~~~ c2_5
 end
 subgraph S3["3 · Proteger lo caro"]
  direction TB
  sp3[" "]:::sep
  c3_1["Concurrencia máxima por operación cara"]:::ctl
  c3_2["Tiempo máximo de ejecución"]:::ctl
  c3_3["Tope de gasto de terceros"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Rechazar y registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Tiempo de reintento"]:::ctl
  c4_2["Respuesta mínima al origen"]:::ctl
  c4_3["Campos del evento de decisión"]:::ctl
  c4_4["Datos excluidos del registro"]:::ctl
  c4_5["Alerta de consumo y gasto"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4 ~~~ c4_5
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v15" "Abrir en el repositorio" _blank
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
  g1_4["El cliente cambia de identificador para esquivar la cuota"]:::amen
  g1_5["Pocas solicitudes a una ruta cara agotan el presupuesto"]:::amen
  g1_6["Un flujo abusado multiplica la factura de un tercero"]:::amen
  g1_7["El gasto crece sin que nadie lo vea"]:::amen
  g1_8["No se sabe quién generó el abuso"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; OWASP y RFC con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-5(2)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-7(18)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_9["OWASP API4:2023 · consumo de recursos sin restricciones"]:::fund
  g2_10["RFC 6585 (429), RFC 9110 (Retry-After, 413) y RFC 9111 (caché compartida)"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Protecci%C3%B3n%20DDoS/Patrones/Cuotas%20de%20costo%20en%20borde%20y%20aplicaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Filtrar en el borde** — _¿Cuánto tráfico llega y de qué tamaño?_<br>Si falla: saturación volumétrica o solicitudes desmesuradas.
- **2 · Limitar por sujeto** — _¿Cuánto puede pedir y gastar cada sujeto?_<br>Si falla: un sujeto agota la capacidad o el presupuesto.
- **3 · Proteger lo caro** — _¿Qué pasa si el borde falla o la operación es lenta o de pago?_<br>Si falla: la aplicación o la factura se agotan.
- **4 · Rechazar y registrar** — _¿Qué se responde y qué evidencia queda?_<br>Si falla: los reintentos agravan la carga o no hay rastro ni alerta.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Filtrar en el borde | Umbral por prueba de capacidad | [Validacion.md#v03](Validacion.md#v03) |
|  | Tamaño máximo de la solicitud | [Validacion.md#v08](Validacion.md#v08) |
|  | Operaciones por solicitud | [Validacion.md#v06](Validacion.md#v06) |
|  | Registros por respuesta | [Validacion.md#v07](Validacion.md#v07) |
| 2 · Limitar por sujeto | Clave de la cuota | [Validacion.md#v05](Validacion.md#v05) |
|  | Cuota por minuto | [Validacion.md#v01](Validacion.md#v01) |
|  | Cuota de costo por sujeto | [Validacion.md#v10](Validacion.md#v10) |
|  | Falla del almacén de cuotas | [Validacion.md#v12](Validacion.md#v12) |
|  | Alcance de la caché de respuestas autenticadas | [Validacion.md#v13](Validacion.md#v13) |
| 3 · Proteger lo caro | Concurrencia máxima por operación cara | [Validacion.md#v11](Validacion.md#v11) |
|  | Tiempo máximo de ejecución | [Validacion.md#v09](Validacion.md#v09) |
|  | Tope de gasto de terceros | [Validacion.md#v14](Validacion.md#v14) |
| 4 · Rechazar y registrar | Tiempo de reintento | [Validacion.md#v02](Validacion.md#v02) |
|  | Respuesta mínima al origen | [Validacion.md#v16](Validacion.md#v16) |
|  | Campos del evento de decisión | [Validacion.md#v17](Validacion.md#v17) |
|  | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Alerta de consumo y gasto | [Validacion.md#v15](Validacion.md#v15) |

**Riesgos cubiertos:** [Un sujeto agota la capacidad con tráfico autorizado](Validacion.md#v01) · [Una ruta cara se usa sin límite](Validacion.md#v03) · [Los reintentos agravan la saturación](Validacion.md#v02) · [El cliente cambia de identificador para esquivar la cuota](Validacion.md#v05) · [Pocas solicitudes a una ruta cara agotan el presupuesto](Validacion.md#v10) · [Un flujo abusado multiplica la factura de un tercero](Validacion.md#v14) · [El gasto crece sin que nadie lo vea](Validacion.md#v15) · [No se sabe quién generó el abuso](Validacion.md#v17)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; OWASP y RFC con su texto):** [NIST SP 800-53 Rev.5 · SC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-5(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(18)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [OWASP API4:2023 · consumo de recursos sin restricciones](README.md#estándares-y-fundamentos-técnicos) · [RFC 6585 (429), RFC 9110 (Retry-After, 413) y RFC 9111 (caché compartida)](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | D · Denegación de servicio | Un sujeto agota la capacidad con tráfico autorizado | Cuota por sujeto y ruta | Cuota por minuto | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Una ruta cara se usa sin límite | Costo estimado por solicitud acotado | Umbral por prueba de capacidad | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | El cliente cambia de identificador en cada solicitud para repartir su consumo y esquivar la cuota | El contador usa el sujeto autenticado y la ruta, no un identificador que el cliente controla | Clave de la cuota | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Una sola solicitud trae un lote de operaciones y cuenta como una | Tope de operaciones por solicitud | Operaciones por solicitud | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Una solicitud pide una página enorme de registros | Tope de registros por respuesta | Registros por respuesta | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Una solicitud con un cuerpo enorme agota memoria y ancho de banda | Tope del tamaño de la solicitud en el gateway | Tamaño máximo de la solicitud | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F05 | D · Denegación de servicio | El almacén de contadores no responde y el gateway deja pasar todo el tráfico | Límite local conservador mientras el almacén no responde | Falla del almacén de cuotas | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F06 | I · Divulgación de información | La caché sirve a un cliente la respuesta autenticada de otro | Las respuestas autenticadas no se sirven desde la caché compartida | Alcance de la caché de respuestas autenticadas | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Los reintentos agravan la saturación | Informar el tiempo de reintento | Tiempo de reintento | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe quién generó el abuso | Evento por decisión con el sujeto y la ruta | Campos del evento de decisión | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El gateway cae o se esquiva y la aplicación queda sin límites propios | La aplicación limita las ejecuciones simultáneas de cada operación cara | Concurrencia máxima por operación cara | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | Pocas solicitudes a una ruta cara agotan el cómputo o el presupuesto sin tocar la cuota por solicitud | Presupuesto de costo por sujeto y por minuto | Cuota de costo por sujeto | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | Una operación lenta o bloqueada retiene recursos hasta agotar la capacidad | Corte de la operación al llegar al tiempo máximo | Tiempo máximo de ejecución | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F08 | D · Denegación de servicio | El gasto crece sin que nadie lo vea hasta que llega la factura | Alerta al llegar al 80 % del tope de gasto | Alerta de consumo y gasto | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F09 | D · Denegación de servicio | Un flujo abusado multiplica las llamadas a un servicio de terceros de pago por uso y la factura | Tope diario de gasto de terceros | Tope de gasto de terceros | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | El rechazo revela umbrales, costos o presupuesto restante | Respuesta con código de motivo y tiempo de reintento; el detalle solo en el registro | Respuesta mínima al origen | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión con siete campos | Campos del evento de decisión | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Criterio por flujo.** Los nueve flujos llevan análisis STRIDE. F01 cruza el límite de la zona no confiable; F05 y F07 son decisiones que determinan si hay límite o no; F06 puede mezclar datos de distintos clientes; F02 y F03 cruzan del borde a la aplicación y de vuelta al origen; F09 cruza hacia un tercero que cobra por uso; F04 y F08 llevan el registro y la alerta que prueban la decisión.

**Etiquetas STRIDE.** Casi todas las filas son denegación de servicio (D) porque el patrón trata el agotamiento de capacidad y de presupuesto, que es el efecto que acuerdan OWASP API4 y NIST SC-5. La de V05 es suplantación: quien cambia el identificador que controla se hace pasar por muchos clientes. La de V13 es divulgación: una respuesta autenticada llega a otro cliente. La de V17 es repudio: sin evento no se sabe quién abusó.

**Filas reasignadas y nuevas.** La fila de F02 «No se sabe quién generó el abuso» citaba «Cuota por minuto» (V01), que limita pero no deja rastro; ahora la sostiene «Campos del evento de decisión» (V17). La fila de F03 «La respuesta revela por qué falló la validación» citaba «Datos excluidos del registro» (V04), que trata del registro y no de la respuesta; ahora la sostiene «Respuesta mínima al origen» (V16). La fila de F04 «No se puede demostrar qué decisión se tomó y por qué» citaba V04 y ahora la sostiene V17; V04 sigue con la fila de F04 sobre credenciales y tokens. El parámetro «Umbral por prueba de capacidad» (V03) pasó de «revisada» a «hipótesis»: ni SC-5 ni SC-5(2) piden que los umbrales salgan de pruebas de capacidad. Los IDs F01 a F07 y V01 a V04 se conservaron; F08, F09 y V05 a V17 son nuevos.

### Flujos sin análisis STRIDE

Ninguno. F05, F06 y F07 estaban sin análisis en la versión anterior y ahora lo tienen: F05 decide si hay cuota cuando el almacén falla, F06 decide qué se comparte entre clientes y F07 decide el costo permitido de cada operación.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente externo → Servicio de mitigación y gateway | HTTPS y contadores de tráfico | route, subject, request_count, estimated_cost | 🔒 interno | El borde evalúa el volumen; el gateway aplica cuota por sujeto y ruta; la aplicación limita costo por solicitud. |
| F05 | Servicio de mitigación y gateway → Cuotas por cliente y ruta | Consulta de cuota | cliente, ruta, contador | 🔒 interno | Se rechaza al excederla con límite y espera |
| F06 | Servicio de mitigación y gateway → Caché | Lectura de caché | clave, TTL | 🔒 interno | La caché no mezcla respuestas de distintos clientes: lo autenticado no se comparte. |
| F02 | Servicio de mitigación y gateway → Aplicación crítica | HTTPS con admisión o rechazo | request_id, decision, status, retry_after | 🔒 interno | La aplicación no ejecuta lo rechazado y monitorea el cumplimiento de sus objetivos de servicio. |
| F07 | Aplicación crítica → Cuota de costo | Control de costo | operación, unidades | 🔒 interno | La operación cara tiene su propio tope |
| F08 | Aplicación crítica → Registro protegido | Canal de auditoría aprobado | route_ref, unidades_consumidas, gasto_acumulado, tope | 🔒 interno | El registro avisa al responsable al llegar al porcentaje de alerta del tope. |
| F09 | Aplicación crítica → Servicio de terceros | API del proveedor con tope de gasto | operation, unidades, correlation_id | 🔒 interno | La aplicación suma las unidades y rechaza al llegar al tope diario. |
| F03 | Servicio de mitigación y gateway → Cliente externo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Servicio de mitigación y gateway → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, route_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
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
| Cuota por minuto | `60 por sujeto y ruta (laboratorio)` | Servicio de mitigación y gateway | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: la API es vulnerable si falta un límite o está mal fijado; se pide limitar la frecuencia con que un cliente interactúa con la API en un periodo definido, ajustada a las necesidades del negocio y más estricta en algunos puntos de acceso. (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-6: proteger la disponibilidad de los recursos asignándolos por prioridad, cuota u otros controles que defina la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-5: proteger contra los efectos de los eventos de denegación de servicio que defina la organización, o limitarlos, y emplear los controles que defina. Cobertura parcial: no habla de cuotas por sujeto. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585) · el código 429 indica que el usuario envió demasiadas solicitudes en un periodo dado («rate limiting») (sección 4). Cobertura parcial: el RFC no define cómo se identifica al usuario ni cómo se cuentan las solicitudes. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Tiempo de reintento | `30 s (laboratorio)` | Servicio de mitigación y gateway | [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585) · la respuesta 429 PUEDE incluir un encabezado Retry-After con cuánto esperar antes de una nueva solicitud (sección 4). Cobertura parcial: es una opción («MAY»); exigirlo es criterio del patrón. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) · Retry-After indica cuánto debería esperar el agente de usuario antes de una nueva solicitud; su valor es una fecha HTTP o un número de segundos entero no negativo (sección 10.2.3). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Umbral por prueba de capacidad | `medido` | Aplicación crítica | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-5: proteger contra los efectos de los eventos de denegación de servicio que defina la organización, o limitarlos, y emplear los controles que defina. Cobertura parcial: no dice que los umbrales salgan de pruebas de capacidad. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-5(2): administrar la capacidad, el ancho de banda u otra redundancia para limitar los efectos de los ataques de denegación de servicio por inundación de información. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros de auditoría contienen qué evento ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Clave de la cuota | `sujeto autenticado y ruta` | Servicio de mitigación y gateway | [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585) · el RFC no define cómo el servidor identifica al usuario ni cómo cuenta las solicitudes: puede hacerlo por recurso, en todo el servidor o entre un conjunto de servidores, y por credenciales de autenticación o una cookie con estado (sección 4). Cobertura parcial: no dice qué clave usar. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC); [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: limitar cuántas veces o con qué frecuencia un cliente o usuario puede ejecutar una operación. Cobertura parcial: no dice cómo identificar al cliente. (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Operaciones por solicitud | `10 (laboratorio)` | Servicio de mitigación y gateway | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: falta o está mal fijado el límite del número de operaciones que se ejecutan en una sola solicitud del cliente (por ejemplo el procesamiento por lotes de GraphQL); el escenario 2 muestra que un límite de frecuencia por solicitud se esquiva con un lote de operaciones. (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Registros por respuesta | `100 (laboratorio)` | Servicio de mitigación y gateway | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: falta o está mal fijado el límite de registros por página en una sola respuesta; se pide validar en el servidor el parámetro que controla el número de registros devueltos. (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Tamaño máximo de la solicitud | `1 MiB (laboratorio)` | Servicio de mitigación y gateway | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: se pide definir y hacer cumplir un tamaño máximo de datos en todos los parámetros y cargas entrantes (longitud de cadenas, elementos de arreglos y tamaño máximo de carga de archivos). (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json); [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) · el código 413 indica que el servidor se niega a procesar la solicitud porque su contenido es mayor de lo que está dispuesto o puede procesar; el servidor PUEDE terminar la solicitud o cerrar la conexión (sección 15.5.14). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Tiempo máximo de ejecución | `10 s (laboratorio)` | Aplicación crítica | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: falta o está mal fijado el límite de los tiempos de espera de ejecución (execution timeouts). (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Cuota de costo por sujeto | `500 unidades por minuto (laboratorio)` | Aplicación crítica | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-6: proteger la disponibilidad de los recursos asignándolos por prioridad, cuota u otros controles que defina la organización. Cobertura parcial: no habla de costo estimado por operación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: el consumo no solo causa denegación de servicio por agotamiento de recursos, también aumenta los costos operativos (CPU, almacenamiento en la nube); los puntos de acceso pueden requerir políticas más estrictas. Cobertura parcial: no define una unidad de costo. (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Concurrencia máxima por operación cara | `5 (laboratorio)` | Aplicación crítica | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-6: proteger la disponibilidad de los recursos asignándolos por prioridad, cuota u otros controles que defina la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: se pide usar contenedores o código sin servidor que facilite limitar memoria, CPU, reinicios, descriptores de archivo y procesos. Cobertura parcial: no fija una concurrencia máxima. (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Falla del almacén de cuotas | `límite local conservador` | Servicio de mitigación y gateway | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(18): impedir que los sistemas entren en estados inseguros ante una falla operativa de un dispositivo de protección de frontera. Cobertura parcial: habla de dispositivos de frontera, no del almacén de contadores. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Alcance de la caché de respuestas autenticadas | `solo privada` | Caché | [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111) · una caché compartida NO DEBE usar una respuesta a una solicitud con encabezado Authorization para atender solicitudes posteriores, salvo que la respuesta traiga una directiva de Cache-Control que permita almacenarla en una caché compartida (sección 3.5); una respuesta con Vary solo se reutiliza si los encabezados nombrados coinciden (sección 4.1). (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Tope de gasto de terceros | `1000 unidades por día (laboratorio)` | Aplicación crítica | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: se pide configurar límites de gasto para todos los proveedores y las integraciones de la API; el escenario 1 describe un flujo de SMS que genera miles de dólares de gasto en minutos. (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Alerta de consumo y gasto | `80 % del tope` | Registro protegido | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/) · API4:2023 Unrestricted Resource Consumption: cuando no es posible fijar límites de gasto, se pide configurar alertas de facturación; el escenario 3 describe una factura que pasó de 13 a 8 mil dólares sin alertas de consumo ni un máximo de gasto en la nube. Cobertura parcial: el 80 % es un valor del patrón. (contrastada con el texto de la página, leída el 2026-12-23 en api-security.owasp.org, host registrado en sources.json); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicios de ataques. Cobertura parcial: no habla de gasto. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V15 |
| Respuesta mínima al origen | `código de motivo y tiempo de reintento` | Servicio de mitigación y gateway | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para la corrección sin revelar información explotable. Cobertura parcial: no habla de gateways; el contenido del rechazo es decisión de diseño. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585) · las representaciones de la respuesta 429 DEBERÍAN incluir detalles que expliquen la condición (sección 4). Cobertura parcial: el patrón limita esos detalles al motivo y al tiempo de reintento para no revelar umbrales ni costos. (contrastada con el texto del RFC, leído el 2026-12-23 en www.rfc-editor.org; fuente no registrada: sources.json solo registra otros RFC) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Campos del evento de decisión | `siete campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: asegurar que los registros contienen qué ocurrió, cuándo, dónde, el origen, el resultado y la identidad asociada. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: proveer la capacidad de generar registros para los tipos de evento definidos y con el contenido de AU-3. Cobertura parcial: los campos concretos son criterio del patrón. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. OWASP API4:2023 se leyó completa el 2026-12-23 en `api-security.owasp.org` (la dirección `owasp.org/API-Security` redirige a ese host, registrado en `sources.json`). De los RFC se leyeron el 2026-12-23 en `www.rfc-editor.org` (fuente no registrada: `sources.json` registra otros RFC, no estos tres): RFC 6585 (secciones 4 y 7.2), RFC 9110 (secciones 10.2.3 y 15.5.14) y RFC 9111 (secciones 3.5 y 4.1). Donde la fuente dice «should», «must» o «may», la cláusula lo conserva («debería», «debe», «puede»). No se leyeron las guías de Cloudflare ni de AWS; la documentación de AWS está en `docs.aws.amazon.com`, host que no figura en `sources.json` (fuente no registrada). Los parámetros con valor numérico o con un mecanismo propio del patrón llevan la etiqueta «hipótesis».

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Cuota por minuto | API4 pide limitar la frecuencia de interacción de un cliente en un periodo y afinarla según el negocio; SC-6 asigna recursos por prioridad o cuota; RFC 6585 (4) define el 429. SC-5 no habla de cuotas por sujeto. El 60 por minuto es del laboratorio |
| Tiempo de reintento | **Parcial.** RFC 6585 (4) dice que la respuesta 429 PUEDE llevar Retry-After; RFC 9110 (10.2.3) define su valor. Exigirlo es criterio del patrón. Los 30 segundos son del laboratorio |
| Umbral por prueba de capacidad | **Hipótesis.** SC-5 y SC-5(2) piden administrar la capacidad para limitar los efectos de la inundación, no que los umbrales salgan de una prueba de capacidad. Una prueba de capacidad real se hace solo en un entorno propio y autorizado |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Clave de la cuota | **Hipótesis.** RFC 6585 (4) dice que no define cómo se identifica al usuario; API4 pide limitar por cliente o usuario sin decir cómo identificarlo. Usar el sujeto autenticado es criterio del patrón |
| Operaciones por solicitud | API4 lista el número de operaciones por solicitud (por ejemplo el procesamiento por lotes de GraphQL) y su escenario 2 muestra el esquive de una cuota por solicitud. El 10 es del laboratorio |
| Registros por respuesta | API4 pide validar en el servidor el parámetro que controla el número de registros. El 100 es del laboratorio |
| Tamaño máximo de la solicitud | API4 pide un tamaño máximo en parámetros y cargas; RFC 9110 (15.5.14) define el 413. El 1 MiB es del laboratorio |
| Tiempo máximo de ejecución | API4 lista los tiempos de espera de ejecución entre los límites que deben existir. Los 10 segundos son del laboratorio |
| Cuota de costo por sujeto | **Hipótesis.** SC-6 permite asignar por cuota y API4 dice que el consumo también aumenta los costos; ninguna fuente define una unidad de costo por operación. Las 500 unidades y los costos de cada ruta son del laboratorio |
| Concurrencia máxima por operación cara | **Hipótesis.** SC-6 y API4 (limitar procesos y CPU con contenedores o código sin servidor) no fijan una concurrencia por operación. El 5 es del laboratorio |
| Falla del almacén de cuotas | **Hipótesis.** SC-7(18) habla de fallas de dispositivos de frontera, no de un almacén de contadores; que el límite local sea la mitad de la cuota es del patrón |
| Alcance de la caché de respuestas autenticadas | RFC 9111 (3.5) dice que una caché compartida NO DEBE reutilizar una respuesta a una solicitud con Authorization salvo directiva que lo permita, y (4.1) que Vary decide la coincidencia. Cubre solo la caché HTTP compartida; otras cachés no se tratan |
| Tope de gasto de terceros | API4 pide límites de gasto para todos los proveedores e integraciones, y su escenario 1 describe el efecto. Las 1000 unidades son del laboratorio |
| Alerta de consumo y gasto | **Hipótesis (valor).** API4 pide alertas de facturación cuando no se pueden fijar límites de gasto; el 80 % es del patrón. SI-4 monitorea ataques, no gasto |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable; RFC 6585 (4) pide que el 429 DEBERÍA explicar la condición, lo que choca en parte con no revelar umbrales: el patrón elige el motivo y el tiempo de reintento |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los siete campos son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Cuota por minuto | `60 por sujeto y ruta (laboratorio)` | cuota por sujeto y ruta definida desde la capacidad probada, con margen para uso legítimo | Un sujeto consume toda la capacidad. | Cuotas bajas bloquean uso legítimo y generan quejas. | V01 |
| Tiempo de reintento | `30 s (laboratorio)` | el rechazo por cuota indica en segundos cuánto esperar para reintentar | Los clientes reintentan de inmediato y agravan la carga. | Tiempos largos penalizan a usuarios legítimos. | V02 |
| Umbral por prueba de capacidad | `medido` | los umbrales salen de pruebas de capacidad con un informe, no de estimaciones | Umbrales irreales que no protegen o que bloquean uso normal. | Las pruebas de capacidad cuestan y caducan con los cambios; no se ejecutan contra producción ajena ni contra terceros. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Clave de la cuota | `sujeto autenticado y ruta` | el contador usa el sujeto autenticado y la ruta; un identificador que el cliente puede cambiar a voluntad (un encabezado propio) no sirve como clave | Quien cambia el identificador en cada solicitud reparte su consumo y esquiva la cuota. | Una clave por sujeto penaliza a todos los usuarios que comparten una cuenta de servicio; se resuelve con cuentas distintas. | V05 |
| Operaciones por solicitud | `10 (laboratorio)` | una solicitud no ejecuta más de 10 operaciones (valor de laboratorio); el lote cuenta por operación, no por solicitud | Una sola solicitud con miles de operaciones esquiva la cuota por solicitud. | Los clientes legítimos que agrupan operaciones necesitan más solicitudes. | V06 |
| Registros por respuesta | `100 (laboratorio)` | el parámetro de tamaño de página tiene un máximo de 100 (valor de laboratorio) validado en el servidor | Una solicitud pide millones de registros y agota memoria, red y costo de salida. | Más solicitudes para recorrer un conjunto grande; se compensa con paginación por cursor. | V07 |
| Tamaño máximo de la solicitud | `1 MiB (laboratorio)` | el gateway rechaza una solicitud con un cuerpo mayor de 1 MiB (valor de laboratorio) sin pasarla a la aplicación | Cargas enormes agotan memoria, ancho de banda y almacenamiento. | Los usuarios legítimos que suben archivos grandes necesitan una ruta específica con su propio tope. | V08 |
| Tiempo máximo de ejecución | `10 s (laboratorio)` | toda operación se corta al llegar a 10 segundos (valor de laboratorio) y libera sus recursos | Una operación lenta o bloqueada retiene recursos y se acumula hasta agotar la capacidad. | Un valor muy bajo corta operaciones legítimas largas; se resuelven como trabajos asíncronos. | V09 |
| Cuota de costo por sujeto | `500 unidades por minuto (laboratorio)` | cada operación tiene un costo estimado en unidades y cada sujeto tiene un presupuesto por minuto además de la cuota por número de solicitudes | Pocas solicitudes a una ruta cara agotan el cómputo o la factura sin tocar la cuota por solicitud. | Un presupuesto bajo rechaza a usuarios legítimos de rutas caras; las unidades deben salir de mediciones, no de estimaciones. | V10 |
| Concurrencia máxima por operación cara | `5 (laboratorio)` | la aplicación limita las ejecuciones simultáneas de cada operación cara a 5 (valor de laboratorio) aunque el gateway falle o se esquive | Si el gateway cae o se esquiva, unas pocas solicitudes simultáneas agotan la capacidad. | Un tope bajo encola o rechaza a usuarios legítimos en horas pico. | V11 |
| Falla del almacén de cuotas | `límite local conservador` | si el almacén de contadores no responde, el gateway aplica un límite local de la mitad de la cuota por clave y no deja pasar todo | Una caída o saturación del almacén de contadores desactiva todas las cuotas. | Un límite local muy bajo rechaza uso legítimo mientras el almacén está caído. | V12 |
| Alcance de la caché de respuestas autenticadas | `solo privada` | las respuestas a solicitudes autenticadas no se sirven a otro sujeto desde la caché compartida; el contenido público sí se cachea | Un cliente recibe la respuesta de otro, o se llena la caché con contenido que no se reutiliza. | Sin caché para contenido autenticado sube la carga sobre la aplicación; se compensa con caché privada o por sujeto. | V13 |
| Tope de gasto de terceros | `1000 unidades por día (laboratorio)` | las llamadas a un servicio de terceros de pago por uso tienen un tope diario de 1000 unidades (valor de laboratorio); al llegar se rechazan | Un flujo abusado (por ejemplo, envío de SMS) multiplica la factura en minutos. | Un tope bajo detiene un servicio legítimo; se acompaña de alertas y de un procedimiento de aumento aprobado. | V14 |
| Alerta de consumo y gasto | `80 % del tope` | se emite una alerta al llegar al 80 % del tope de gasto (valor de laboratorio) y llega a un responsable | El gasto crece sin que nadie lo vea hasta que llega la factura. | Alertas con un umbral muy bajo generan ruido y se ignoran. | V15 |
| Respuesta mínima al origen | `código de motivo y tiempo de reintento` | el rechazo trae correlation_id, decisión, reason_code y retry_after; no revela el umbral, el costo de las rutas ni el presupuesto restante | Quien insiste aprende los umbrales y los costos y ajusta el ataque justo por debajo. | Menos información al cliente legítimo; se resuelve con documentación de las cuotas publicadas. | V16 |
| Campos del evento de decisión | `siete campos` | cada decisión deja un evento con marca de tiempo, correlation_id, sujeto, decisión, motivo, versión de política y ruta | No se puede saber quién generó el abuso ni qué cuota se aplicó. | Más volumen y más datos de personas en el registro; se mitiga con referencias opacas y retención definida. | V17 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Servicio de mitigación y gateway | [Parámetros del componente](config.yaml) | [Cuota por minuto](Validacion.md#v01)<br>[Tiempo de reintento](Validacion.md#v02)<br>[Clave de la cuota](Validacion.md#v05)<br>[Operaciones por solicitud](Validacion.md#v06)<br>[Registros por respuesta](Validacion.md#v07)<br>[Tamaño máximo de la solicitud](Validacion.md#v08)<br>[Falla del almacén de cuotas](Validacion.md#v12)<br>[Respuesta mínima al origen](Validacion.md#v16) |
| Aplicación crítica | [Parámetros del componente](config.yaml) | [Umbral por prueba de capacidad](Validacion.md#v03)<br>[Tiempo máximo de ejecución](Validacion.md#v09)<br>[Cuota de costo por sujeto](Validacion.md#v10)<br>[Concurrencia máxima por operación cara](Validacion.md#v11)<br>[Tope de gasto de terceros](Validacion.md#v14) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Alerta de consumo y gasto](Validacion.md#v15)<br>[Campos del evento de decisión](Validacion.md#v17) |
| Caché | [Parámetros del componente](config.yaml) | [Alcance de la caché de respuestas autenticadas](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_cuotas_simulado.py`](pruebas/test_cuotas_simulado.py) | Escrito a mano, no generado. Levanta un gateway de cuotas y una aplicación simulados en 127.0.0.1 que leen `config.yaml`: implementa en pocas líneas la clave y la cuota por minuto, el presupuesto de costo, los topes de lote, página y cuerpo, la falla del almacén de contadores, la concurrencia y el tiempo máximo de la aplicación, el alcance de la caché, el tope y la alerta de gasto de un tercero simulado, la respuesta mínima y el evento de cada decisión. Comprueba el criterio de V01 a V17 y que cada variante defectuosa (un valor relajado) lo incumpla. No hay gateway, aplicación, caché ni proveedor reales y no genera tráfico, carga ni gasto: todo es memoria, como máximo 61 llamadas sueltas por caso, y los tamaños y las duraciones son números. | Propuesto, sintético, no ejecutado. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el gateway real, su contador y su registro (V01, V02, V05, V08, V10, V16 y V17), la prueba de capacidad real (V03, solo en un entorno propio y autorizado), el servidor de lotes y la aplicación real (V06, V07, V09 y V11), el almacén de contadores (V12), la caché (V13), el proveedor y su facturación (V14) y el canal de alertas (V15). Ninguna prueba de este patrón, simulada o manual, debe generar carga contra servicios de terceros ni contra producción ajena.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_cuotas_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Ataque volumétrico: pasa al proveedor de mitigación; la aplicación mantiene sus cuotas y su concurrencia propia (V11).
- Cuota que bloquea uso legítimo: ajuste con evidencia, no se retira.
- Gateway caído o esquivado: la aplicación mantiene sus límites propios (V11 y V09).
- Almacén de contadores caído: el gateway aplica un límite local conservador (V12); con ese límite se rechaza más uso legítimo mientras dure la caída.
- Tope de gasto alcanzado: se rechazan las llamadas al tercero y se avisa a un responsable; subir el tope exige un procedimiento aprobado, no un cambio de configuración sin revisión.
- Respuesta 429 bajo ataque: RFC 6585 (7.2) advierte que responder cada solicitud con 429 consume recursos y que puede ser más apropiado cortar la conexión; el patrón no modela esa decisión.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0, OWASP API4:2023 con su página y los RFC 6585, 9110 y 9111 con su texto (ver «Qué respalda cada cita y qué falta»). No se leyeron las guías de Cloudflare ni de AWS (ni `docs.aws.amazon.com`, fuente no registrada) ni NIST SP 800-189.
- **Valores:** los 60 por minuto, los 30 segundos, las 10 operaciones, los 100 registros, el 1 MiB, los 10 segundos, las 500 unidades, la concurrencia de 5, las 1000 unidades de gasto, el 80 % y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables. Los costos por ruta salen de mediciones del dueño, no de este patrón.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo, escucha solo en 127.0.0.1 y no genera tráfico ni carga ni gasto.
- **Ataques de red y de transporte:** el patrón no los mitiga; son del proveedor de mitigación volumétrica (fuera de alcance). SC-5(3) (detección y monitoreo) y SC-10 de OSA SP-016 (desconexión de red) no se modelan.
- **Sujetos que comparten identidad:** una cuota por sujeto trata como uno solo a quien comparte una cuenta, y un atacante que obtiene muchas cuentas válidas multiplica su cuota; el patrón no detecta ese abuso.
- **Dependencia de otros dominios:** la identidad real del sujeto (dominio 04), la correlación y la detección del abuso (dominio 11) y la gestión del gasto en la nube (dominio 09) no se modelan aquí.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus pruebas con otro criterio que `casos.json` y `Baseline.md` no incluye los parámetros nuevos. No se alinearon para no romper sus enlaces e IDs.
- **OSA:** SP-016 se leyó en su tarjeta local; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Probar la capacidad en un entorno propio y autorizado y guardar el informe.
2. Definir la clave de la cuota (sujeto autenticado) y las cuotas por sujeto y ruta, con margen para el uso legítimo.
3. Medir el costo de cada ruta y fijar el presupuesto por sujeto; acotar lote, página, cuerpo y tiempo de ejecución.
4. Limitar la concurrencia de las operaciones caras en la aplicación, con independencia del gateway.
5. Decidir qué pasa si el almacén de contadores falla y qué se cachea.
6. Fijar el tope y la alerta de gasto de cada servicio de terceros de pago por uso, con un responsable.
7. Definir la respuesta al origen y los siete campos del evento, sin credenciales ni tokens.
8. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/): API4:2023 Unrestricted Resource Consumption. Texto leído completo el 2026-12-23 en api-security.owasp.org.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-5, SC-5(2), SC-6, SC-7(18), SI-4, SI-11, AU-3 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585) (429 Too Many Requests, secciones 4 y 7.2), [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) (Retry-After en 10.2.3 y 413 en 15.5.14) y [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111) (cachés HTTP, secciones 3.5 y 4.1): leídos en rfc-editor.org el 2026-12-23; las demás secciones no se leyeron.
- [OSA SP-016 DMZ Module](../../../../osa/patterns/sp-016.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-016/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local; la página original y la API no se leyeron. No hay una tarjeta de OSA sobre cuotas de costo; la amenaza T-DZ-001 (denegación de servicio volumétrica y de aplicación; SC-05, SC-10, SI-04) corresponde en parte con «Cuota por minuto» (V01), «Umbral por prueba de capacidad» (V03) y «Alerta de consumo y gasto» (V15, solo en parte por SI-04). Sin correspondencia con V02, V04, V05 a V14, V16 y V17; SC-10 no se modela.
- Los demás valores (cuota, reintento, topes, presupuesto, concurrencia, gasto y alerta) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo la página de OWASP API4, los RFC 6585, 9110 y 9111 y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
