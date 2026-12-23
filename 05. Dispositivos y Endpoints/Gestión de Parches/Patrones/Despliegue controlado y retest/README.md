# Despliegue controlado y retest

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los parches se verifican y se autorizan, se despliegan por anillos con un canario que se observa antes de ampliar y dentro de una ventana aprobada, con plan de reversión; la tarea solo se cierra con la versión efectiva verificada y un retest correcto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0, NIST SP 800-40 Rev. 4 contrastada con el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en `sources.json`) y tarjetas OSA SP-038, SP-001 y SP-002 leídas por un agente (ola 5, tanda 1); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Verificación de la firma y de la orden de cambio, aprobación y ventana, anillos de despliegue con canario, reversión, plazos, verificación de la versión efectiva, retest y monitoreo posterior |
| Cobertura de la ola 5 | Además del alcance original: firma e integridad del parche, orden de cambio autorizada, tamaño del canario y tiempo de observación, ventana de mantenimiento, aprobador distinto del solicitante, ruta de emergencia, instalación forzada tras la gracia, reinicio pendiente, retest, monitoreo posterior, campos del evento de decisión y respuesta mínima |
| Fuera de alcance | Evaluación de vulnerabilidades y priorización de riesgos, inventario de activos, aplicabilidad técnica y resolución de dependencias del paquete, mitigaciones y aislamiento de activos que no se pueden parchear (SP 800-40 Rev. 4, escenarios 3 y 4) y la tecnología concreta de distribución de parches |

## Aplicabilidad

**Úsalo cuando:** los parches se aplican a mano y nadie comprueba que quedaron aplicados, o se aplican a todos a la vez con riesgo de caída.

**No lo uses (o adáptalo) cuando:** hay pocos sistemas y un proceso manual con verificación y evidencia.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se aplica un parche crítico a todos los servidores a la vez. Rompe la verificación de salud de un servicio clave y todo cae en cadena. Al mismo tiempo, doscientos hosts nunca recibieron la actualización porque la tarea «se envió» pero no se comprobó que se instaló.

**La idea.** El orquestador comprueba la firma del parche y la orden de cambio, y pide la aprobación de otra persona para los grupos críticos. Lo despliega por anillos: primero un canario pequeño, que se observa un tiempo antes de ampliar, y siempre dentro de la ventana aprobada. Tras instalar, un verificador comprueba la versión efectiva, el reinicio y la salud, y solo un retest correcto cierra la tarea; después el host se vuelve a comprobar. Existe una reversión definida, los plazos dependen del riesgo y una emergencia acelera el calendario sin omitir el canario.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se prioriza con inventario y boletín**

El inventario dice qué hosts están afectados y el boletín cuál es el parche.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INV["Inventario y boletines<br/>&nbsp;"]
  A["👤 Inventario y boletines<br/>fuente de parches"]
  BOL[/"📰 Boletín de vulnerabilidad"/]
 end
 subgraph ORQ["Orquestador de parcheo<br/>&nbsp;"]
  B["🛡 Orquestador de parcheo<br/>firma, orden de cambio, autorización"]
 end
 BOL -->|"F05 · boletín y parche"| A
 A -->|"F01 · actualización y orden de cambio"| B
 B -->|"F03 · resultado"| A
 style INV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Boletín de vulnerabilidad → Inventario y boletines | Aviso de vulnerabilidad | cve, parche, severidad | 🔒 interno | Se verifica la fuente del boletín |
| F01 | Inventario y boletines → Orquestador de parcheo | Registro de actualización firmado por el proveedor | asset_id, package, installed_version, target_version, change_id, firma, digest | 🔒 interno | El orquestador verifica la firma y la integridad del parche y que la orden de cambio exista y esté aprobada. |
| F03 | Orquestador de parcheo → Inventario y boletines | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se despliega por oleadas**

Primero un grupo canario; si no hay fallos se continúa en la ventana aprobada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORQ["Orquestador de parcheo<br/>&nbsp;"]
  B["🛡 Orquestador de parcheo<br/>firma, orden de cambio, autorización"]
  VEN["🕐 Ventana y aprobación"]
 end
 subgraph HOS["Hosts<br/>&nbsp;"]
  CAN["🐤 Grupo canario<br/>primera oleada"]
  C[("⚙ Grupo de hosts<br/>versión efectiva verificada")]
 end
 B -.->|"F06 · solicitar ventana y aprobación 🔒"| VEN
 B -->|"F07 · primera oleada"| CAN
 B -->|"F02 · instalación y verificación"| C
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style HOS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Orquestador de parcheo → Ventana y aprobación | Solicitud de ventana y aprobación | grupo, riesgo, solicitante_ref, aprobador_ref, emergencia | 🔒 identidad | Un grupo crítico requiere la aprobación de una persona distinta del solicitante; una emergencia no omite el canario. |
| F07 | Orquestador de parcheo → Grupo canario | Orden de despliegue al canario | parche, host_group, tamaño_canario, horas_observadas | 🔒 interno | Un fallo en el canario detiene el despliegue; no se amplía antes del tiempo de observación. |
| F02 | Orquestador de parcheo → Grupo de hosts | Gestión de paquetes y verificación | asset_id, observed_version, healthcheck, reboot_required | 🔒 interno | El validador confirma la versión efectiva y la salud; no se cierra solo por haber enviado la tarea ni con un reinicio pendiente. |

**3. Se verifica el cierre**

Un retest comprueba que la vulnerabilidad ya no existe; solo entonces se cierra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORQ["Orquestador de parcheo<br/>&nbsp;"]
  B["🛡 Orquestador de parcheo<br/>firma, orden de cambio, autorización"]
 end
 subgraph HOS["Hosts<br/>&nbsp;"]
  C[("⚙ Grupo de hosts<br/>versión efectiva verificada")]
 end
 subgraph VER["Verificación y registro<br/>&nbsp;"]
  RET{{"🔁 Retest de la vulnerabilidad"}}
  L[("🗄 Registro protegido")]
 end
 C -->|"F08 · reevaluar el host"| RET
 RET -->|"F09 · resultado del retest"| B
 B -.->|"F04 · decisión y correlación"| L
 style ORQ fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style HOS fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style VER fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Grupo de hosts → Retest de la vulnerabilidad | Escaneo de verificación | host, cve | 🔒 interno | El cierre exige que el retest pase; el host cerrado se vuelve a comprobar de forma periódica. |
| F09 | Retest de la vulnerabilidad → Orquestador de parcheo | Resultado de la reevaluación | host, cve, resultado | 🔒 interno | El orquestador cierra la tarea solo con un resultado «corregida» de la reevaluación. |
| F04 | Orquestador de parcheo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operación, objeto, aprobador_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Inventario y boletines<br/>fuente de parches
 participant n_BOL as 📰 Boletín de vulnerabilidad
 participant n_B as 🛡 Orquestador de parcheo<br/>firma, orden de cambio, autorización
 participant n_VEN as 🕐 Ventana y aprobación
 participant n_CAN as 🐤 Grupo canario<br/>primera oleada
 participant n_C as ⚙ Grupo de hosts<br/>versión efectiva verificada
 participant n_RET as 🔁 Retest de la vulnerabilidad
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se prioriza con inventario y boletín
 n_BOL->>n_A: F05 · boletín y parche
 n_A->>n_B: F01 · actualización y orden de cambio
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. Se despliega por oleadas
 n_B-->>n_VEN: F06 · solicitar ventana y aprobación 🔒
 n_B->>n_CAN: F07 · primera oleada
 n_B->>n_C: F02 · instalación y verificación
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se verifica el cierre
 n_C->>n_RET: F08 · reevaluar el host
 n_RET->>n_B: F09 · resultado del retest
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un parche

El inventario recibe el boletín de una vulnerabilidad y el parche asociado (F05). Con una orden de cambio, el registro de la actualización llega al orquestador, que comprueba la firma, el digest y el firmante, y que la orden exista y corresponda a ese parche (F01). Para un grupo crítico, el orquestador pide la aprobación de otra persona y, si se declara emergencia, exige además el canario y la aprobación (F06). El despliegue empieza por un canario pequeño (F07); solo se amplía si el canario está en verde, si pasó el tiempo de observación y si la hora cae dentro de la ventana aprobada. La instalación deja guardada la versión anterior, y el verificador lee la versión efectiva, la salud y el reinicio pendiente (F02). Un host que no responde o que espera un reinicio queda pendiente. La reevaluación de la vulnerabilidad (F08) llega al orquestador (F09), que solo cierra con un resultado «corregida». Después del cierre, el host se vuelve a comprobar cada 24 horas como máximo (F08). El rechazo vuelve al origen solo con el identificador de correlación, la decisión y un código de motivo (F03); el registro guarda el detalle con nueve campos y sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Verificar el parche"]
  direction TB
  sp1[" "]:::sep
  c1_1["Firma e integridad del parche verificadas"]:::ctl
  c1_2["Orden de cambio autorizada"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Aprobar y programar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Aprobador distinto del solicitante"]:::ctl
  c2_2["Ruta de emergencia con canario y aprobación"]:::ctl
  c2_3["Ventana de mantenimiento aprobada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Desplegar con red de seguridad"]
  direction TB
  sp3[" "]:::sep
  c3_1["Despliegue por anillos"]:::ctl
  c3_2["Tamaño del anillo canario"]:::ctl
  c3_3["Observación mínima antes de avanzar"]:::ctl
  c3_4["Reversión definida"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Comprobar el resultado"]
  direction TB
  sp4[" "]:::sep
  c4_1["Verificación de la versión efectiva"]:::ctl
  c4_2["Reinicio pendiente cuenta como no aplicado"]:::ctl
  c4_3["Retest antes del cierre"]:::ctl
  c4_4["Monitoreo posterior al cierre"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Cumplir plazos"]
  direction TB
  sp5[" "]:::sep
  c5_1["Plazo según riesgo"]:::ctl
  c5_2["Instalación forzada tras el período de gracia"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2
 end
 subgraph S6["6 · Dejar evidencia"]
  direction TB
  sp6[" "]:::sep
  c6_1["Campos del evento de decisión"]:::ctl
  c6_2["Datos excluidos del registro"]:::ctl
  c6_3["Respuesta mínima al origen"]:::ctl
  sp6 ~~~ c6_1 ~~~ c6_2 ~~~ c6_3
 end
 S1 --> S2 --> S3 --> S4 --> S5 --> S6
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S6 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v16" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c6_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v17" "Abrir en el repositorio" _blank
 click c6_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c6_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v18" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un parche falso o alterado se instala"]:::amen
  g1_2["Una orden de cambio forjada o ajena dispara un despliegue"]:::amen
  g1_3["Quien solicita un grupo crítico se aprueba a sí mismo"]:::amen
  g1_4["Se declara una emergencia para saltarse el canario"]:::amen
  g1_5["Un parche defectuoso llega a todos los hosts a la vez"]:::amen
  g1_6["El canario mal dimensionado propaga el fallo o no detecta nada"]:::amen
  g1_7["Se amplía antes de que aparezcan los fallos diferidos"]:::amen
  g1_8["Un parche rompe un servicio crítico y no se puede deshacer"]:::amen
  g1_9["El parche reinicia servicios fuera de la ventana aprobada"]:::amen
  g1_10["Se informa aplicado un parche que no se instaló"]:::amen
  g1_11["Un host con reinicio pendiente se da por protegido"]:::amen
  g1_12["Se cierra sin comprobar que la vulnerabilidad desapareció"]:::amen
  g1_13["Un parche se desinstala después del cierre y nadie lo ve"]:::amen
  g1_14["Una vulnerabilidad sin parchear sigue explotable"]:::amen
  g1_15["Un host rezagado conserva una vulnerabilidad explotable"]:::amen
  g1_16["No se puede demostrar qué se desplegó ni quién lo aprobó"]:::amen
  g1_17["El registro guarda credenciales o tokens"]:::amen
  g1_18["La respuesta revela por qué falló la validación"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17 ~~~ g1_18
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-40 Rev. 4 con el texto del PDF)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SI-2(2)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-2(3)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-7"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · SI-7(15)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · CM-3"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CM-3(2)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CM-5"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · CM-14"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · RA-5"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · CA-7"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v16" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v17" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_18 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/Validacion.md#v18" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Gesti%C3%B3n%20de%20Parches/Patrones/Despliegue%20controlado%20y%20retest/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar el parche** — _¿Es auténtico y está autorizado?_<br>Si falla: parches falsos u órdenes forjadas.
- **2 · Aprobar y programar** — _¿Quién lo aprueba y cuándo se instala?_<br>Si falla: autoaprobación, emergencias abusadas o reinicios en horario productivo.
- **3 · Desplegar con red de seguridad** — _¿Hay canario, observación y reversión?_<br>Si falla: caídas masivas.
- **4 · Comprobar el resultado** — _¿Quedó instalado y surtió efecto?_<br>Si falla: falsa sensación de seguridad.
- **5 · Cumplir plazos** — _¿A tiempo?_<br>Si falla: ventana de exposición.
- **6 · Dejar evidencia** — _¿Se puede reconstruir qué pasó sin exponer secretos?_<br>Si falla: sin trazabilidad o con secretos en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar el parche | Firma e integridad del parche verificadas | [Validacion.md#v06](Validacion.md#v06) |
|  | Orden de cambio autorizada | [Validacion.md#v07](Validacion.md#v07) |
| 2 · Aprobar y programar | Aprobador distinto del solicitante | [Validacion.md#v11](Validacion.md#v11) |
|  | Ruta de emergencia con canario y aprobación | [Validacion.md#v12](Validacion.md#v12) |
|  | Ventana de mantenimiento aprobada | [Validacion.md#v10](Validacion.md#v10) |
| 3 · Desplegar con red de seguridad | Despliegue por anillos | [Validacion.md#v01](Validacion.md#v01) |
|  | Tamaño del anillo canario | [Validacion.md#v08](Validacion.md#v08) |
|  | Observación mínima antes de avanzar | [Validacion.md#v09](Validacion.md#v09) |
|  | Reversión definida | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Comprobar el resultado | Verificación de la versión efectiva | [Validacion.md#v04](Validacion.md#v04) |
|  | Reinicio pendiente cuenta como no aplicado | [Validacion.md#v14](Validacion.md#v14) |
|  | Retest antes del cierre | [Validacion.md#v15](Validacion.md#v15) |
|  | Monitoreo posterior al cierre | [Validacion.md#v16](Validacion.md#v16) |
| 5 · Cumplir plazos | Plazo según riesgo | [Validacion.md#v03](Validacion.md#v03) |
|  | Instalación forzada tras el período de gracia | [Validacion.md#v13](Validacion.md#v13) |
| 6 · Dejar evidencia | Campos del evento de decisión | [Validacion.md#v17](Validacion.md#v17) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |
|  | Respuesta mínima al origen | [Validacion.md#v18](Validacion.md#v18) |

**Riesgos cubiertos:** [Un parche falso o alterado se instala](Validacion.md#v06) · [Una orden de cambio forjada o ajena dispara un despliegue](Validacion.md#v07) · [Quien solicita un grupo crítico se aprueba a sí mismo](Validacion.md#v11) · [Se declara una emergencia para saltarse el canario](Validacion.md#v12) · [Un parche defectuoso llega a todos los hosts a la vez](Validacion.md#v01) · [El canario mal dimensionado propaga el fallo o no detecta nada](Validacion.md#v08) · [Se amplía antes de que aparezcan los fallos diferidos](Validacion.md#v09) · [Un parche rompe un servicio crítico y no se puede deshacer](Validacion.md#v02) · [El parche reinicia servicios fuera de la ventana aprobada](Validacion.md#v10) · [Se informa aplicado un parche que no se instaló](Validacion.md#v04) · [Un host con reinicio pendiente se da por protegido](Validacion.md#v14) · [Se cierra sin comprobar que la vulnerabilidad desapareció](Validacion.md#v15) · [Un parche se desinstala después del cierre y nadie lo ve](Validacion.md#v16) · [Una vulnerabilidad sin parchear sigue explotable](Validacion.md#v03) · [Un host rezagado conserva una vulnerabilidad explotable](Validacion.md#v13) · [No se puede demostrar qué se desplegó ni quién lo aprobó](Validacion.md#v17) · [El registro guarda credenciales o tokens](Validacion.md#v05) · [La respuesta revela por qué falló la validación](Validacion.md#v18)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-40 Rev. 4 con el texto del PDF):** [NIST SP 800-53 Rev.5 · SI-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-2(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-2(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-7(15)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-3(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-14](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Un parche falso o alterado se instala | Verificar firma, digest y firmante antes de probar o instalar | Firma e integridad del parche verificadas | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Una orden de cambio forjada o ajena dispara un despliegue | Aceptar solo órdenes aprobadas y vigentes del parche indicado | Orden de cambio autorizada | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Quien solicita el despliegue de un grupo crítico se aprueba a sí mismo | Aprobador distinto del solicitante, con su propia identidad | Aprobador distinto del solicitante | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Se declara una emergencia para saltarse el canario y la aprobación | La ruta de emergencia exige canario y aprobación; solo acelera el calendario | Ruta de emergencia con canario y aprobación | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | Un parche defectuoso llega a todos los hosts a la vez | Desplegar primero a un grupo de prueba y ampliar solo con salud en verde | Despliegue por anillos | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | El canario es demasiado grande y propaga el fallo, o no tiene hosts y no detecta nada | Limitar el canario a un porcentaje pequeño, con al menos un host | Tamaño del anillo canario | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | El despliegue se amplía antes de que aparezcan los fallos diferidos | Exigir el tiempo mínimo de observación antes de avanzar | Observación mínima antes de avanzar | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Un parche rompe el servicio en producción y no se puede deshacer | Conservar la versión anterior y poder revertir | Reversión definida | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Se informa como aplicado un parche que el host no instaló | Verificar la versión efectiva; un host que no responde queda pendiente | Verificación de la versión efectiva | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un host con reinicio pendiente sigue ejecutando el código vulnerable y se da por protegido | Contar el reinicio pendiente como no aplicado | Reinicio pendiente cuenta como no aplicado | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El parche se instala y reinicia servicios fuera de la ventana aprobada | Instalar y reiniciar solo dentro de la ventana del grupo | Ventana de mantenimiento aprobada | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Una vulnerabilidad sin parchear a tiempo sigue explotable y permite elevar privilegios | Plazo según severidad con escalación al vencer | Plazo según riesgo | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Un host rezagado conserva una vulnerabilidad explotable que permite elevar privilegios | Forzar la instalación al terminar el período de gracia | Instalación forzada tras el período de gracia | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F08 | T · Manipulación | Un parche se desinstala o se restaura una versión anterior después del cierre y nadie lo ve | Reevaluar periódicamente los hosts cerrados y reabrir si la versión retrocede | Monitoreo posterior al cierre | [V16](Validacion.md#v16) | escrito en parte, no ejecutado |
| F09 | R · Repudio | Se cierra la tarea sin comprobar que la vulnerabilidad desapareció | Cerrar solo con el retest en verde | Retest antes del cierre | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V18](Validacion.md#v18) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué se desplegó, quién lo aprobó y por qué | Evento correlacionado por decisión con nueve campos | Campos del evento de decisión | [V17](Validacion.md#v17) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Clasificación de F06.** F06 lleva la identidad del solicitante y del aprobador y la decisión de aprobar un despliegue, igual que los flujos de aprobación de los patrones de la ola 4 (dominio 09). Se clasifica «identidad» y confidencial.

**Clasificación de F04.** F04 también lleva `actor_ref` y `aprobador_ref`, pero son referencias opacas dentro de un evento de auditoría que ya se protege como registro (V05, V17); se mantiene «interno». «Identidad» queda para los flujos donde la identidad es el dato que se decide (F06). Si el dueño prefiere clasificar por la presencia de referencias a personas, F04 pasaría a «identidad».

**Etiquetas STRIDE.** Las filas de V03, V13 y V14 se describen como elevación de privilegios porque lo que preocupa es una vulnerabilidad que sigue explotable, no el agotamiento de un servicio. La de V04 es manipulación: el informe de versión no refleja el estado real del host. V15, V16 y V17 siguen como repudio y manipulación según su mecanismo (se cierra o se da por hecho sin prueba verificable).

**Filas reasignadas y nuevas.** La fila «Un parche rompe un servicio crítico» estaba en F01 con «Reversión definida» (V02); ahora está en F02, que es donde se instala y se revierte, y F07 lleva la de los anillos (V01). La fila «Se declara aplicado un parche que no se instaló» citaba «Plazo según riesgo» (V03); ahora la sostiene «Verificación de la versión efectiva» (V04). La fila de F01 «Un parche falso o alterado se instala» citaba «Despliegue por anillos» (V01), que no verifica firmas; ahora la sostiene «Firma e integridad del parche verificadas» (V06). La fila de F04 «No se puede demostrar qué decisión se tomó y por qué» citaba «Datos excluidos del registro» (V05); ahora la sostiene «Campos del evento de decisión» (V17), y la de F03 citaba V05 y ahora la sostiene «Respuesta mínima al origen» (V18). F06, F07, F08 y F09 no tenían análisis o lo tenían sin parámetro propio; F09 es un flujo nuevo (resultado del retest hacia el orquestador) y la zona «Verificación y registro» agrupa el retest y el registro, antes dentro de «Hosts». El nodo «Grupo canario» pasó de la zona del orquestador a la de los hosts, porque son hosts. Los IDs de flujos F01 a F08, de nodos, de vistas y de V01 a V05 se conservaron.

### Flujos sin análisis STRIDE

- **F05 (boletín y parche, del boletín al inventario).** Razón: el boletín es un aviso externo sin identidades ni secretos, y no instala nada; solo ordena la prioridad. Cruza de una fuente externa al inventario, que está en una zona no confiable, de modo que el argumento no es la zona sino que la acción se decide más adelante, en F01 (firma y orden de cambio) y en F06 (aprobación). Riesgo residual: un boletín falso o alterado desvía la prioridad (se parchea lo que no importa o se ignora lo que sí). Lo que importa de un boletín falso se analiza donde se actúa: la firma del parche en F01 y la aprobación en F06. La autenticidad del propio boletín no se modela ni se prueba aquí; la publicación SP 800-40 Rev. 4 da como ejemplo suscribirse a fuentes de vulnerabilidades (sección 2.2, «might subscribe») y no pide verificar el boletín.

Los demás flujos (F01, F02, F03, F04, F06, F07, F08 y F09) llevan al menos una fila, con parámetro y caso.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Boletín de vulnerabilidad → Inventario y boletines | Aviso de vulnerabilidad | cve, parche, severidad | 🔒 interno | Se verifica la fuente del boletín |
| F01 | Inventario y boletines → Orquestador de parcheo | Registro de actualización firmado por el proveedor | asset_id, package, installed_version, target_version, change_id, firma, digest | 🔒 interno | El orquestador verifica la firma y la integridad del parche y que la orden de cambio exista y esté aprobada. |
| F06 | Orquestador de parcheo → Ventana y aprobación | Solicitud de ventana y aprobación | grupo, riesgo, solicitante_ref, aprobador_ref, emergencia | 🔒 identidad | Un grupo crítico requiere la aprobación de una persona distinta del solicitante; una emergencia no omite el canario. |
| F07 | Orquestador de parcheo → Grupo canario | Orden de despliegue al canario | parche, host_group, tamaño_canario, horas_observadas | 🔒 interno | Un fallo en el canario detiene el despliegue; no se amplía antes del tiempo de observación. |
| F02 | Orquestador de parcheo → Grupo de hosts | Gestión de paquetes y verificación | asset_id, observed_version, healthcheck, reboot_required | 🔒 interno | El validador confirma la versión efectiva y la salud; no se cierra solo por haber enviado la tarea ni con un reinicio pendiente. |
| F08 | Grupo de hosts → Retest de la vulnerabilidad | Escaneo de verificación | host, cve | 🔒 interno | El cierre exige que el retest pase; el host cerrado se vuelve a comprobar de forma periódica. |
| F09 | Retest de la vulnerabilidad → Orquestador de parcheo | Resultado de la reevaluación | host, cve, resultado | 🔒 interno | El orquestador cierra la tarea solo con un resultado «corregida» de la reevaluación. |
| F03 | Orquestador de parcheo → Inventario y boletines | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Orquestador de parcheo → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operación, objeto, aprobador_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"asset_id": "A-01", "package": "paquete-lab", "installed_version": "1.0", "target_version": "1.1", "change_id": "CH-01", "firma": "valida", "healthcheck": "pass", "reboot_required": false}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Despliegue por anillos | `prueba primero` | Orquestador de parcheo | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · Las organizaciones deberían considerar despliegues por fases en los que un subconjunto pequeño de activos recibe el parche primero y actúa como canario; si los canarios indican impacto mínimo, el despliegue puede ampliarse, y los problemas importantes se resuelven antes de ampliar o se planifica otra respuesta, como una mitigación temporal (sección 3.5.1). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: probar las actualizaciones de software y firmware relacionadas con la corrección de fallos, por su eficacia y efectos secundarios, antes de instalarlas. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3(2): probar, validar y documentar los cambios del sistema antes de finalizar su implementación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Reversión definida | `definida` | Orquestador de parcheo | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · Instalar un parche puede causar problemas operativos que obliguen a desinstalarlo, volver a la versión anterior del software o restaurar el software o el activo desde respaldos (sección 2.3.2). Cobertura parcial: no impone una reversión probada antes de desplegar; es criterio del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar y aprobar o rechazar los cambios controlados, documentar las decisiones y monitorear y revisar las actividades asociadas. Cobertura parcial: no menciona la reversión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Plazo según riesgo | `por severidad` | Orquestador de parcheo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: instalar las actualizaciones de seguridad dentro de un plazo definido por la organización desde su publicación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2(3): medir el tiempo entre la identificación del fallo y su corrección y establecer referencias para las acciones correctivas. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · El catálogo de vulnerabilidades explotadas conocidas (KEV) de CISA lista las que conviene mitigar con prioridad, y la directiva BOD 22-01 exige a las agencias federales remediar las nuevas en dos semanas; otras organizaciones pueden usar el catálogo de forma voluntaria (sección 3.5; la directiva no se leyó, solo lo que dice la publicación). Cobertura parcial: el plazo de 14 días del laboratorio es una adaptación; la publicación no fija plazos para empresas (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Verificación de la versión efectiva | `obligatoria` | Grupo de hosts | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · Verificar el despliegue significa confirmar que el parche está instalado y ha surtido efecto, y suele requerir medios automatizados para hacerlo a escala (secciones 2.2 y 2.3.3). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2(2): determinar si los componentes del sistema tienen instaladas las actualizaciones de seguridad aplicables, con mecanismos automatizados y la frecuencia que defina la organización. Cobertura parcial: no dice qué hacer cuando un host no responde (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de las personas, sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Firma e integridad del parche verificadas | `obligatoria` | Orquestador de parcheo | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · La autenticidad y la integridad de un parche deberían confirmarse, preferiblemente por medios automatizados, antes de probarlo o instalarlo, porque pudo venir de una fuente falsa o alterarse en tránsito o después de adquirirlo (secciones 2.3.1 y 2.3.2). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7(15): implementar mecanismos criptográficos para autenticar componentes de software o firmware antes de su instalación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-14: impedir la instalación de los componentes que defina la organización sin verificar que están firmados digitalmente con un certificado reconocido y aprobado por ella. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Orden de cambio autorizada | `requerida` | Orquestador de parcheo | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · Muchas organizaciones programan los despliegues de parches como parte de la gestión de cambios, y contar con políticas y procesos sólidos de gestión de cambios es parte fundamental de la gestión de vulnerabilidades de software (secciones 2.2 y 2.3.1). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar y aprobar o rechazar los cambios controlados, con consideración explícita de su impacto en seguridad y privacidad. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-5: definir, documentar, aprobar y hacer cumplir las restricciones de acceso físico y lógico asociadas a los cambios del sistema. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Tamaño del anillo canario | `5 % de los hosts del grupo (mínimo 1 host)` | Orquestador de parcheo | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · El primer subconjunto que recibe el parche funciona como canario para identificar problemas y estimar el impacto operativo; en despliegues grandes puede haber varias rondas, por ejemplo una pequeña con personal técnico y una mayor con adoptantes tempranos representativos de la comunidad de usuarios (sección 3.5.1). Cobertura parcial: la publicación no da un porcentaje ni un mínimo de hosts; el 5 % y el mínimo de 1 host son hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Observación mínima antes de avanzar | `24 horas` | Orquestador de parcheo | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · Para despliegues rutinarios grandes, la publicación ejemplifica una primera ronda pequeña con personal técnico que dura unos días y una segunda mayor con adoptantes tempranos que dura unas semanas, durante las cuales se reportan los problemas (sección 3.5.1). Cobertura parcial: es un ejemplo, no un mínimo; las 24 horas del laboratorio son hipótesis (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Ventana de mantenimiento aprobada | `02:00 a 04:00, solo dentro de la ventana` | Ventana y aprobación | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · Cada activo tiene características de misión o negocio que restringen las respuestas al riesgo, por ejemplo que solo puede reiniciarse durante una interrupción mensual, y cada grupo de mantenimiento define sus restricciones de interrupción (secciones 3.2 y 3.4). Cobertura parcial: la ventana horaria concreta es hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar y aprobar o rechazar los cambios controlados con consideración explícita de su impacto. Cobertura parcial: no habla de ventanas horarias (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Aprobador distinto del solicitante | `obligatorio en grupos críticos` | Ventana y aprobación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: identificar y documentar las funciones que requieren separación de deberes y definir las autorizaciones de acceso que la respalden. Cobertura parcial: no dice que quien solicita un cambio no pueda aprobarlo; es la forma habitual de aplicarlo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-3: revisar y aprobar o rechazar los cambios controlados y documentar las decisiones. Cobertura parcial: no habla de quién aprueba (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Ruta de emergencia con canario y aprobación | `canario de 30 minutos y aprobación` | Ventana y aprobación | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · En un parche de emergencia las organizaciones deberían considerar el mismo enfoque que en el rutinario con un calendario muy acelerado; incluso entonces puede convenir desplegar primero a pocos activos canarios para confirmar que el parche no está corrupto ni rompe el software, un período que puede durar de minutos a horas (sección 3.5.2). Cobertura parcial: la aprobación obligatoria y los 30 minutos son criterio e hipótesis del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: instalar las actualizaciones dentro del plazo definido y probar sus efectos secundarios antes de instalarlas. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Instalación forzada tras el período de gracia | `30 días y luego instalación forzada` | Orquestador de parcheo | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · Las organizaciones deberían ofrecer flexibilidad sobre cuándo se instalan los parches rutinarios y forzar la instalación al terminar un período de gracia; forzar puede ser directo, como disparar la ejecución del parche, o indirecto, como impedir el acceso a la red de los activos sin parchear (sección 3.5.1). Cobertura parcial: los 30 días son hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: instalar las actualizaciones de seguridad dentro de un plazo definido por la organización desde su publicación. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Reinicio pendiente cuenta como no aplicado | `no aplicado hasta reiniciar` | Grupo de hosts | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · Para que un parche surta efecto a veces hay que reiniciar el software parcheado o el sistema operativo, redesplegar las aplicaciones o cambiar la configuración, y verificar el despliegue es confirmar que está instalado y ha surtido efecto (secciones 2.2 y 2.3.2). (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2(2): determinar si los componentes tienen instaladas las actualizaciones aplicables. Cobertura parcial: no menciona el reinicio (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
| Retest antes del cierre | `obligatorio` | Retest de la vulnerabilidad | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · Verificar la respuesta al riesgo consiste en asegurar que la implementación se completó con éxito y, tratándose de parches, que el parche está instalado y ha surtido efecto (sección 2.2). Cobertura parcial: la publicación no nombra un retest; reevaluar la vulnerabilidad es la forma que el patrón elige de comprobar que surtió efecto (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-5: monitorear y escanear las vulnerabilidades del sistema y remediar las legítimas en los plazos definidos por la organización. Cobertura parcial: no dice que un escaneo posterior sea condición de cierre (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
| Monitoreo posterior al cierre | `cada 24 horas` | Retest de la vulnerabilidad | [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final) · El despliegue de un parche puede monitorearse con automatización para confirmar que sigue instalado: que un usuario o un atacante no lo desinstaló, que no se restauró una versión sin parche desde un respaldo y que el dispositivo no volvió a un estado de fábrica vulnerable (sección 2.3.4). Cobertura parcial: la publicación no fija la frecuencia; las 24 horas son hipótesis de laboratorio (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-7: desarrollar e implementar una estrategia de monitoreo continuo con métricas, frecuencias de monitoreo y de evaluación definidas por la organización. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-7: emplear herramientas de verificación de integridad para detectar cambios no autorizados en el software, el firmware y la información. Cobertura parcial: habla de integridad en general, no de versiones de parche (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V16 |
| Campos del evento de decisión | `9 campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben establecer qué ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de las personas, sujetos u objetos asociados. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría de los tipos de eventos definidos, con el contenido definido en AU-3. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V17 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | Orquestador de parcheo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error que den la información necesaria para corregir sin revelar información explotable, y revelarlos solo a quien se defina. Cobertura parcial: no habla de orquestadores de parcheo; el canal de respuesta mínimo es decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V18 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. NIST SP 800-40 Rev. 4 (abril de 2022): la página de csrc.nist.gov solo trae el resumen y la ficha; el texto de las secciones 1 a 3.6 y del apéndice A de mapeos (de las 28 páginas) se leyó en el PDF que esa página enlaza, alojado en nvlpubs.nist.gov. Ese host no figura en `sources.json` (registra el prefijo `https://csrc.nist.gov/`), así que cada cláusula de esa publicación dice dónde se leyó y los enlaces apuntan a csrc.nist.gov. Donde la fuente dice «should» o «must», la cláusula lo conserva («debería», «debe»). Los parámetros con valor numérico llevan la etiqueta «hipótesis» aunque la cláusula respalde la parte cualitativa.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Despliegue por anillos | SP 800-40 Rev. 4 (3.5.1) recomienda considerar despliegues por fases con canarios; SI-2 y CM-3(2) piden probar antes de instalar. La publicación dice «debería considerar», no impone la fase |
| Reversión definida | **Parcial.** SP 800-40 Rev. 4 (2.3.2) menciona desinstalar, volver a la versión anterior o restaurar como forma de resolver problemas; CM-3 no habla de reversión. Probar la reversión antes de desplegar es criterio del patrón |
| Plazo según riesgo | **Hipótesis (valor).** SI-2 y SI-2(3) dejan el plazo a la organización; SP 800-40 Rev. 4 (3.5) cita la directiva BOD 22-01 (dos semanas, solo agencias federales; la directiva no se leyó). Los 14 días son adaptación de laboratorio |
| Verificación de la versión efectiva | SP 800-40 Rev. 4 (2.2 y 2.3.3) y SI-2(2). Que un host que no responde quede pendiente es criterio |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Firma e integridad del parche verificadas | SP 800-40 Rev. 4 (2.3.1 y 2.3.2) dice que la autenticidad y la integridad deberían confirmarse; SI-7(15) y CM-14 piden autenticar y firmar. Qué firmantes se aprueban y cómo se revocan queda fuera |
| Orden de cambio autorizada | SP 800-40 Rev. 4 (2.2 y 2.3.1), CM-3 y CM-5. Que cada despliegue lleve una orden de ese parche es criterio del patrón |
| Tamaño del anillo canario | **Hipótesis.** La publicación habla de un subconjunto pequeño y de rondas con grupos representativos, sin porcentaje ni mínimo; el 5 % y el mínimo de 1 host son del laboratorio |
| Observación mínima antes de avanzar | **Hipótesis.** La publicación da un ejemplo (unos días y luego unas semanas), no un mínimo; las 24 horas son del laboratorio |
| Ventana de mantenimiento aprobada | **Parcial.** SP 800-40 Rev. 4 (3.2 y 3.4) trata las restricciones de interrupción por activo y por grupo; CM-3 no habla de horarios. La ventana de 02:00 a 04:00 es del laboratorio |
| Aprobador distinto del solicitante | **Parcial.** AC-5 pide documentar funciones con separación de deberes; CM-3 pide aprobar el cambio. Ninguno dice que quien pide no pueda aprobar |
| Ruta de emergencia con canario y aprobación | **Hipótesis.** SP 800-40 Rev. 4 (3.5.2) dice que en emergencia puede convenir un canario de minutos a horas; exigir además aprobación, y los 30 minutos, son criterio e hipótesis del patrón |
| Instalación forzada tras el período de gracia | SP 800-40 Rev. 4 (3.5.1) recomienda ofrecer flexibilidad y forzar al terminar un período de gracia, directo o indirecto. Los 30 días son del laboratorio |
| Reinicio pendiente cuenta como no aplicado | SP 800-40 Rev. 4 (2.2 y 2.3.2); SI-2(2) solo en parte (no menciona el reinicio) |
| Retest antes del cierre | **Parcial.** La publicación pide confirmar que el parche surtió efecto, pero no nombra un retest; RA-5 pide escanear y remediar, no cerrar solo con un escaneo. La condición de cierre es del patrón |
| Monitoreo posterior al cierre | **Hipótesis (valor).** SP 800-40 Rev. 4 (2.3.4) describe el monitoreo posterior y sus tres casos (desinstalación, restauración desde respaldo, estado de fábrica); CA-7 deja la frecuencia a la organización. Las 24 horas son del laboratorio |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los nueve campos y qué decisiones auditar son criterio del patrón |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de orquestadores de parcheo; el canal de respuesta es decisión de diseño |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Despliegue por anillos | `prueba primero` | el parche llega primero a un grupo de prueba y solo se amplía si ese grupo no muestra fallos; la ampliación no se hace por sí sola | Un parche defectuoso llega a todos los hosts a la vez y el fallo se propaga. | Los anillos alargan el plazo de los parches críticos; en emergencia se acortan, pero no se omiten (ver «Ruta de emergencia con canario y aprobación»). | V01 |
| Reversión definida | `definida` | cada despliegue conserva la versión anterior y el orquestador puede volver a ella; la reversión se prueba en el anillo de prueba | Un parche que rompe un servicio no se puede deshacer rápido y la caída se prolonga. | Conservar la versión anterior y probar la reversión añade trabajo y almacenamiento. | V02 |
| Plazo según riesgo | `por severidad` | los parches críticos o explotados se instalan en 14 días como máximo (valor de laboratorio) y, vencido el plazo, el caso se escala; el resto sigue plazos más largos por severidad y exposición | Vulnerabilidades críticas permanecen abiertas sin que nadie lo vea. | Plazos agresivos sin capacidad se incumplen y se ignoran. | V03 |
| Verificación de la versión efectiva | `obligatoria` | el cierre exige leer la versión instalada en el host y compararla con la objetivo; un host que no responde queda pendiente, no cerrado | Se declara aplicado un parche que no se instaló y 200 hosts quedan expuestos sin que se sepa. | Verificar requiere acceso y agentes en los hosts; los hosts fuera de línea se acumulan como pendientes. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesiones | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Firma e integridad del parche verificadas | `obligatoria` | el orquestador solo acepta un parche con firma válida de un firmante aprobado y con digest igual al publicado; el resto se rechaza antes de probarlo | Un parche falso o alterado se instala con los privilegios del agente de parcheo. | Rotar o revocar certificados de firmantes puede bloquear parches legítimos; hace falta un procedimiento de excepción aprobado. | V06 |
| Orden de cambio autorizada | `requerida` | cada despliegue lleva una orden de cambio aprobada y vigente; una orden inexistente, vencida o de otro parche se rechaza | Una orden forjada o ajena dispara un despliegue que nadie aprobó. | Exigir orden para cada parche frena los parches de emergencia si no existe un trámite acelerado (ver «Ruta de emergencia con canario y aprobación»). | V07 |
| Tamaño del anillo canario | `5 % de los hosts del grupo (mínimo 1 host)` | el anillo canario no supera el 10 % del grupo ni baja de 1 host (el laboratorio usa 5 %) y es representativo del resto | Un canario grande propaga el fallo a muchos hosts antes de detectarlo; uno de cero hosts no detecta nada. | Un canario demasiado pequeño o poco representativo no revela los fallos de los hosts distintos. | V08 |
| Observación mínima antes de avanzar | `24 horas` | el despliegue no avanza al anillo siguiente hasta cumplir el tiempo de observación y con la salud del anillo en verde (24 horas en el laboratorio; la ruta de emergencia usa otro valor) | Se amplía antes de que aparezcan los fallos diferidos, como un servicio que cae al reiniciar. | Observar mucho tiempo retrasa los parches críticos; el plazo según riesgo lo acota. | V09 |
| Ventana de mantenimiento aprobada | `02:00 a 04:00, solo dentro de la ventana` | la instalación y el reinicio de un grupo solo ocurren dentro de la ventana aprobada para ese grupo; fuera de ella la orden queda pendiente | Un parche reinicia servicios en horario productivo y causa una caída que se evitaba con la ventana. | Ventanas muy estrechas acumulan parches pendientes; hay que revisar su tamaño según el plazo según riesgo. | V10 |
| Aprobador distinto del solicitante | `obligatorio en grupos críticos` | en un grupo crítico, la aprobación la da una persona distinta de quien solicita el despliegue, con su propia identidad | Una sola persona pide y aprueba, y un error o una cuenta comprometida despliega en producción. | Exigir otra persona retrasa el despliegue si no hay aprobadores disponibles; se resuelve con más aprobadores, no relajando la regla. | V11 |
| Ruta de emergencia con canario y aprobación | `canario de 30 minutos y aprobación` | una emergencia acorta la observación del canario a minutos, pero no omite el canario, la aprobación ni la ventana de mantenimiento; sin ellos, el despliegue no avanza | Se declara emergencia para saltarse el canario y la aprobación de un parche cualquiera. | Un trámite de emergencia lento deja expuestos los hosts mientras se espera; la aprobación debe poder darse en minutos. Como la emergencia respeta la ventana, una emergencia declarada fuera de ella espera a la siguiente; si la exposición no admite esa espera, el dueño debe aprobar otra ventana para el grupo. | V12 |
| Instalación forzada tras el período de gracia | `30 días y luego instalación forzada` | un parche rutinario puede esperar el período de gracia (30 días en el laboratorio); al terminarlo, el orquestador fuerza la instalación en el host rezagado | Hosts rezagados nunca reciben el parche rutinario y acumulan vulnerabilidades. | Forzar sin aviso reinicia equipos en uso; el período de gracia y la ventana lo acotan. | V13 |
| Reinicio pendiente cuenta como no aplicado | `no aplicado hasta reiniciar` | un host con la versión nueva instalada pero con reinicio pendiente no se cierra; queda pendiente hasta que reinicie y reporte la versión efectiva | Se cierra un host que sigue ejecutando el código vulnerable en memoria. | Reiniciar fuera de ventana interrumpe servicios; por eso el reinicio entra en la ventana de mantenimiento. | V14 |
| Retest antes del cierre | `obligatorio` | la tarea solo se cierra cuando la reevaluación de la vulnerabilidad en el host da resultado «corregida»; si falla o no hay resultado, sigue abierta | Se cierra por versión instalada aunque la vulnerabilidad persista por una configuración o un reinicio pendiente. | El escaneo adicional consume tiempo y ancho de banda; se acota al CVE y al host parcheado. | V15 |
| Monitoreo posterior al cierre | `cada 24 horas` | un host cerrado se vuelve a comprobar cada 24 horas como máximo (valor de laboratorio); si la versión efectiva retrocede, la tarea se reabre | Una reversión indebida o una restauración desde respaldo deja el host vulnerable y el cierre sigue siendo falso. | Comprobar con demasiada frecuencia sobrecarga los hosts y el inventario. | V16 |
| Campos del evento de decisión | `9 campos` | cada decisión deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, objeto y aprobador | Sin sujeto, operación u objeto no se reconstruye quién desplegó qué y con qué aprobación. | Más campos aumentan el volumen del registro y el riesgo de guardar datos de más. | V17 |
| Respuesta mínima al origen | `correlation_id, decisión y reason_code` | el rechazo vuelve al origen solo con el identificador de correlación, la decisión y un código de motivo; el detalle queda en el registro | La respuesta revela qué firmante, qué regla o qué grupo falló y ayuda a quien prueba el sistema. | Menos detalle en la respuesta obliga a consultar el registro para diagnosticar. | V18 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador de parcheo | [Parámetros del componente](config.yaml) | [Despliegue por anillos](Validacion.md#v01)<br>[Reversión definida](Validacion.md#v02)<br>[Plazo según riesgo](Validacion.md#v03)<br>[Firma e integridad del parche verificadas](Validacion.md#v06)<br>[Orden de cambio autorizada](Validacion.md#v07)<br>[Tamaño del anillo canario](Validacion.md#v08)<br>[Observación mínima antes de avanzar](Validacion.md#v09)<br>[Instalación forzada tras el período de gracia](Validacion.md#v13)<br>[Respuesta mínima al origen](Validacion.md#v18) |
| Grupo de hosts | [Parámetros del componente](config.yaml) | [Verificación de la versión efectiva](Validacion.md#v04)<br>[Reinicio pendiente cuenta como no aplicado](Validacion.md#v14) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v17) |
| Ventana y aprobación | [Parámetros del componente](config.yaml) | [Ventana de mantenimiento aprobada](Validacion.md#v10)<br>[Aprobador distinto del solicitante](Validacion.md#v11)<br>[Ruta de emergencia con canario y aprobación](Validacion.md#v12) |
| Retest de la vulnerabilidad | [Parámetros del componente](config.yaml) | [Retest antes del cierre](Validacion.md#v15)<br>[Monitoreo posterior al cierre](Validacion.md#v16) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_despliegue_simulado.py`](pruebas/test_despliegue_simulado.py) | Escrito a mano, no generado. Levanta un orquestador de parcheo simulado en 127.0.0.1 que lee `config.yaml`: implementa en pocas líneas la verificación de firma y de la orden de cambio, la aprobación con aprobador distinto, el canario con su tamaño, su salud y su tiempo de observación, la ventana horaria, la ruta de emergencia, la reversión, el plazo y la instalación forzada, la verificación de la versión efectiva con reinicio pendiente, el cierre con retest, el monitoreo posterior con un reloj simulado, el evento de decisión y la respuesta mínima. Los hosts, parches, firmas, órdenes de cambio y personas son inventados y viven en memoria. Comprueba por HTTP el criterio de V01 a V18; cada prueba exige que las variantes defectuosas (todo a la vez, sin reversión, sin escalar, cierre por envío, exclusiones del registro quitadas, firma sin verificar, sin orden, canario grande o vacío, sin observación, sin ventana, autoaprobación, emergencia que se salta el canario, sin forzado, reinicio contado como aplicado, cierre sin retest, monitoreo apagado o espaciado, campos de menos y respuesta con detalle) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no un orquestador ni un producto de parcheo. Ninguna prueba instala, revierte ni reinicia nada en un dispositivo real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): el healthcheck y el registro reales del orquestador (V01 y V02), el sistema de tickets (V03), la lectura real de la versión y el reinicio real del host (V04 y V14), el registro real (V05, V17 y V18), la verificación criptográfica real y el directorio (V06 y V11), el sistema de gestión de cambios real (V07), la representatividad del canario (V08), los relojes y calendarios reales (V09, V10, V13 y V16), el procedimiento real de emergencia (V12) y la reevaluación real con un escáner (V15). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_despliegue_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Host fuera de línea: pendiente con seguimiento; no se da por cerrado.
- Parche que falla: reversión y análisis antes de reintentar; el canario en rojo detiene la ampliación.
- Parche de emergencia: anillo acelerado con aprobación; el canario no se omite y su observación dura minutos (30 en el laboratorio) en lugar de horas. La ventana tampoco se omite: una emergencia declarada a las 13:00 queda pendiente hasta la ventana de 02:00 a 04:00, y en ese tiempo los hosts siguen expuestos.
- Firmante revocado o certificado vencido: los parches legítimos se rechazan; hace falta una excepción aprobada y registrada, que este patrón no modela.
- Ventana perdida: la orden queda pendiente hasta la siguiente ventana; si el plazo según riesgo vence antes, se escala. Con una emergencia, la espera puede ser de horas con la vulnerabilidad explotable; es la contrapartida de no reiniciar servicios en horario productivo.
- Host que retrocede de versión: la tarea se reabre en el siguiente chequeo.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y NIST SP 800-40 Rev. 4 con el PDF que enlaza su página de csrc.nist.gov, alojado en nvlpubs.nist.gov (host no registrado en `sources.json`; ver «Qué respalda cada cita y qué falta»). La referencia CIS Controls v8.1 que cita `contrato.json` no se usó para ninguna cláusula: la página pública solo describe la versión y los safeguards están en un PDF que exige formulario. NIST SP 1800-31, los productos de parcheo (WSUS, Intune, Ansible y otros) y la directiva BOD 22-01 no se leyeron; OWASP API Security no aplica a este patrón, que no es una API.
- **Emergencia y ventana:** el patrón no permite instalar fuera de la ventana ni en emergencia. SP 800-40 Rev. 4 (3.5.2) habla de un calendario muy acelerado pero no de saltarse las restricciones de interrupción del grupo (3.2 y 3.4); si el dueño acepta reiniciar en horario productivo ante una explotación activa, es una decisión explícita que debe abrir otra ventana, no una omisión del control. No se modela un procedimiento de ventana extraordinaria.
- **Valores:** el 5 % del canario, las 24 horas de observación, la ventana de 02:00 a 04:00, los 30 minutos de emergencia, los 14 y 30 días de plazo y de gracia, las 24 horas de monitoreo y todos los valores de `config.yaml` son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún dispositivo.
- **Boletín sin verificar:** F05 se declara sin análisis STRIDE; un boletín falso solo desvía la prioridad (ver «Flujos sin análisis STRIDE»).
- **Aplicabilidad y dependencias:** el orquestador original decía comprobar aplicabilidad y dependencias del paquete. Este patrón solo comprueba firma, orden de cambio y versión efectiva; que el parche aplique a ese host y que sus dependencias estén resueltas depende del gestor de paquetes y queda fuera. SP 800-40 Rev. 4 (3.3) advierte que omitir parches rutinarios dificulta el de emergencia por las dependencias.
- **Activos que no se pueden parchear y mitigaciones de emergencia:** SP 800-40 Rev. 4 (3.5.3 y 3.5.4) los trata como escenarios con aislamiento y mitigaciones temporales; no se modelan.
- **Métricas:** SP 800-40 Rev. 4 (3.6) advierte que contar el porcentaje de parches aplicados no es accionable; el patrón registra la decisión y el plazo, pero no define métricas por importancia del activo.
- **Dependencia de otros dominios:** la identidad real de los aprobadores y su revisión (dominio 04), el aislamiento de activos no parcheables (dominio 06), la restauración desde respaldo cuando una reversión falla (dominio 13) y la priorización de vulnerabilidades (capacidades de operaciones de seguridad, dominio 11) no se modelan aquí.
- **`Baseline.md` y `contrato.json`:** son el material original; `contrato.json` numera sus pruebas (V01 a V03) con otro criterio que `casos.json`. No se alinearon para no romper sus enlaces e IDs.
- **OSA:** SP-038 (Vulnerability Management and Patching), SP-001 (Client Module) y SP-002 (Server Module) se leyeron; ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Agrupar los hosts por anillo y por ventana, con un canario representativo.
2. Exigir la firma del parche y la orden de cambio, y la aprobación de otra persona en los grupos críticos.
3. Definir el período de observación del canario, la reversión y los plazos por severidad, con el forzado al terminar la gracia.
4. Verificar siempre la versión efectiva y el reinicio, cerrar solo con el retest y volver a comprobar los hosts cerrados.
5. Definir la respuesta al origen y los nueve campos del evento, sin credenciales ni tokens.
6. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-2, SI-2(2), SI-2(3), SI-7, SI-7(15), CM-3, CM-3(2), CM-5, CM-14, AC-5, RA-5, CA-7, AU-3, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final): Guide to Enterprise Patch Management Planning: Preventive Maintenance for Technology (abril de 2022). La página de csrc.nist.gov se leyó (resumen); el texto se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (secciones 1 a 3.6 y apéndice A de mapeos; las secciones 3.7 y las referencias no se leyeron completas). Las referencias que la publicación cita (SP 800-207, SP 1800-31, la directiva BOD 22-01) no se leyeron.
- [OSA SP-038 Vulnerability Management and Patching](../../../../osa/patterns/sp-038.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-038/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), [OSA SP-001 Client Module](../../../../osa/patterns/sp-001.md) y [OSA SP-002 Server Module](../../../../osa/patterns/sp-002.md): tarjetas con amenazas y sus controles NIST, sin cláusulas. Correspondencia: SP-038 T-VM-010 (parche que causa una caída por pruebas insuficientes; CM-04, CM-03, SI-02, CM-02) con «Despliegue por anillos» (V01), «Tamaño del anillo canario» (V08), «Observación mínima antes de avanzar» (V09) y «Reversión definida» (V02); SP-038 T-VM-001 y T-VM-003 (explotación de vulnerabilidades sin parche; RA-05, SI-02, CA-07) con «Plazo según riesgo» (V03), «Instalación forzada tras el período de gracia» (V13) y «Monitoreo posterior al cierre» (V16), solo en parte; SP-001 T-CM-009 y SP-002 T-SM-009 (compromiso de la cadena de suministro y manipulación de software; SI-07) con «Firma e integridad del parche verificadas» (V06), solo en parte. Sin correspondencia con V05, V07, V10, V11, V12, V14, V15, V17 y V18. Las tarjetas dicen que no hay una tarjeta específica de despliegue por anillos ni de retest.
- Los demás valores (porcentaje del canario, tiempo de observación, ventana, minutos de emergencia, días de plazo y de gracia, frecuencia de monitoreo) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las páginas de csrc.nist.gov de SP 800-40 Rev. 4 (resumen) y el catálogo OSCAL local. Current/Target/GAP corporativos no establecidos.
