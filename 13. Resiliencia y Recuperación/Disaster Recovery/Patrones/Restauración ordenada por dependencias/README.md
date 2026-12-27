# Restauración ordenada por dependencias

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un servicio se restaura en un entorno aislado siguiendo un orden explícito de dependencias, y solo se declara recuperado cuando funciona de punta a punta, incluida su identidad.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Plan de recuperación versionado, orden de restauración por dependencias, verificación de copias, claves de las copias fuera del ciclo de restauración, restauración en entorno aislado con una credencial acotada, tope de tiempo por capa, criterio de «servicio recuperado», medición de RTO y RPO, copia del plan fuera del sitio y regreso controlado a producción con aprobación de otra persona |
| Fuera de alcance | Diseño de la estrategia de copias y réplicas, continuidad del negocio no tecnológica y respuesta a un incidente de seguridad que originó el desastre |
| Fuera de alcance ampliado (versión 0.2) | El orquestador, las copias y el entorno alterno reales; la emisión y el almacén de la credencial de recuperación y de las claves de las copias (dominio 04); el aislamiento de red como tal (dominio 06); la segregación y la inmutabilidad de las copias (patrón Copia segregada y prueba de restauración); el análisis de impacto que fija el RTO y el RPO (capacidad Continuidad del Negocio); los proveedores externos de los que depende la recuperación (dominio 03) |

## Aplicabilidad

**Úsalo cuando:** un servicio depende de varios componentes (identidad, red, datos, aplicación) y la recuperación se ejecuta bajo presión, con riesgo de restaurar en el orden equivocado.

**No lo uses (o adáptalo) cuando:** el servicio es de una sola pieza sin dependencias, o ya existe una plataforma de recuperación que impone y prueba el orden con evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se pierde el centro de datos principal. El equipo restaura primero la base de datos porque es lo más urgente. La base queda «sana», pero la aplicación no arranca: el servicio de identidad todavía no existe en el sitio alterno y nadie puede iniciar sesión. Se declara el servicio recuperado a las dos horas; los usuarios siguen sin acceso seis horas más. El objetivo de recuperación se incumplió sin que ningún indicador lo mostrara.

**La idea.** El plan de recuperación declara un grafo de dependencias versionado, con una copia fuera del sitio. El orquestador restaura por capas (identidad y red primero, datos después, aplicación al final), verifica cada copia antes de usarla, restaura en un entorno aislado con una credencial propia y escala si una capa excede su tope. «Recuperado» significa que el servicio completo pasó su verificación funcional, medida contra el RTO y el RPO aprobados; el regreso a producción lo aprueba otra persona y no es automático.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se carga el plan versionado**

El plan define el orden de las capas y verifica copias antes de restaurar; su copia vive fuera del sitio.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INV["Origen de copias<br/>&nbsp;"]
  I[("🗄 Inventario y copias<br/>verificar antes de confiar")]
 end
 subgraph DR["Control de recuperación<br/>&nbsp;"]
  O["🎛 Orquestador DR<br/>orden, integridad, salud"]
  PLA[/"🗺 Plan por dependencias"/]
 end
 I -->|"F01 · plan versionado y copias 🔒"| O
 O -->|"F05 · leer orden de dependencias"| PLA
 style INV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style DR fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario y copias → Orquestador DR | Plan de recuperación versionado | service_id, backup_ref, huella de integridad, dependencia, target_env | 🔒 interno; copias según su clasificación | El orquestador verifica la huella de integridad, que el grafo no tenga ciclos, que la clave de la copia no dependa de una capa por restaurar y que haya capacidad antes de actuar. |
| F05 | Orquestador DR → Plan por dependencias | Lectura de plan | capas, orden | 🔒 interno | El orden se respeta |

**2. Se restaura capa por capa**

Identidad, red, datos y aplicación, en ese orden, con una credencial acotada; no se avanza sin salud ni fuera del tope de tiempo.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DR["Control de recuperación<br/>&nbsp;"]
  O["🎛 Orquestador DR<br/>orden, integridad, salud"]
  SAL{{"💓 Verificación de salud por capa"}}
 end
 subgraph CRD["Credenciales de recuperación<br/>&nbsp;"]
  CRE[("🔑 Credencial de recuperación<br/>solo entorno alterno, efímera")]
 end
 subgraph ALT["Entorno alterno aislado<br/>&nbsp;"]
  E["🏗 Entorno alterno<br/>identidad, red, datos, aplicación"]
 end
 CRE -.->|"F10 · credencial de restauración 🔒"| O
 O -->|"F02 · restaurar capa y verificar salud 🔒"| E
 E -->|"F06 · comprobar salud de la capa"| SAL
 E -->|"F03 · resultado de la capa"| O
 style DR fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style CRD fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ALT fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F10 | Credencial de recuperación → Orquestador DR | Credencial efímera de recuperación | credential_ref, scope, expires_in | 🔒 confidencial | La credencial solo vale en el entorno alterno, vence pronto y no se guarda en el registro ni en el plan. |
| F02 | Orquestador DR → Entorno alterno | Operaciones de restauración y healthcheck | service_id, tier, restore_ref, data_cutoff, credential_ref | 🔒 interno | El entorno alterno valida su capa; el orquestador no avanza a la siguiente si falla o si excede su tope. |
| F06 | Entorno alterno → Verificación de salud por capa | Verificación de salud | capa, resultado | 🔒 interno | No se avanza sin salud verde |
| F03 | Entorno alterno → Orquestador DR | Estado de la restauración | service_id, tier, health, elapsed_minutes | 🔒 interno | El orquestador solo toma como recuperada una capa con verificación funcional, no por «proceso terminado». |

**3. Se cierra con evidencia**

Cada capa deja tiempos y resultado; el regreso a producción lo aprueba otra persona y lo aprendido vuelve al plan.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DR["Control de recuperación<br/>&nbsp;"]
  O["🎛 Orquestador DR<br/>orden, integridad, salud"]
 end
 subgraph AUT["Aprobación del regreso<br/>&nbsp;"]
  APR["✅ Aprobación humana del regreso"]
 end
 subgraph PRD["Producción<br/>&nbsp;"]
  P[("🏭 Producción<br/>destino del regreso")]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 O -->|"F07 · pedir aprobación del regreso"| APR
 APR -->|"F08 · aprobación del regreso 🔒"| O
 O -->|"F09 · regreso a producción 🔒"| P
 O -.->|"F04 · decisión y tiempos"| L
 style DR fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style AUT fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style PRD fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Orquestador DR → Aprobación humana del regreso | Solicitud de aprobación del regreso | service_id, divergencia, solicitante | 🔒 interno | Solo aprueba un humano autorizado |
| F08 | Aprobación humana del regreso → Orquestador DR | Respuesta de aprobación autenticada | approval_ref, approver_ref, service_id | 🔒 confidencial | El orquestador comprueba que el aprobador esté autenticado y no sea quien opera la recuperación. |
| F09 | Orquestador DR → Producción | Operación de regreso | service_id, approval_ref, versión de datos | 🔒 confidencial | El regreso exige aprobación y verifica que los datos no divergieron; hay un plan de reversión. |
| F04 | Orquestador DR → Registro protegido | Canal de auditoría aprobado | service_id, tier, decisión, tiempo transcurrido, integridad, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización; sin evidencia no se declara la recuperación. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · 🟧 Borde · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_I as 🗄 Inventario y copias<br/>verificar antes de confiar
 participant n_O as 🎛 Orquestador DR<br/>orden, integridad, salud
 participant n_PLA as 🗺 Plan por dependencias
 participant n_SAL as 💓 Verificación de salud por capa
 participant n_CRE as 🔑 Credencial de recuperación<br/>solo entorno alterno, efímera
 participant n_E as 🏗 Entorno alterno<br/>identidad, red, datos, aplicación
 participant n_APR as ✅ Aprobación humana del regreso
 participant n_P as 🏭 Producción<br/>destino del regreso
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_I,n_PLA: 1. Se carga el plan versionado
 n_I->>n_O: F01 · plan versionado y copias 🔒
 n_O->>n_PLA: F05 · leer orden de dependencias
 end
 rect rgb(236,253,245)
 Note over n_O,n_E: 2. Se restaura capa por capa
 n_CRE-->>n_O: F10 · credencial de restauración 🔒
 n_O->>n_E: F02 · restaurar capa y verificar salud 🔒
 n_E->>n_SAL: F06 · comprobar salud de la capa
 n_E->>n_O: F03 · resultado de la capa
 end
 rect rgb(255,244,229)
 Note over n_O,n_L: 3. Se cierra con evidencia
 n_O->>n_APR: F07 · pedir aprobación del regreso
 n_APR->>n_O: F08 · aprobación del regreso 🔒
 n_O->>n_P: F09 · regreso a producción 🔒
 n_O-->>n_L: F04 · decisión y tiempos
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una restauración

Se pierde el sitio principal. El responsable lee el plan desde su copia fuera del sitio (F01): el grafo versionado declara que la identidad y la red van primero, después los datos y al final la aplicación (F05). El orquestador verifica la huella de integridad de cada copia y, si falla, usa la anterior verificada; también comprueba que la clave que descifra la copia de identidad no viva en la propia capa de identidad (F01). Pide una credencial de recuperación que solo vale en el entorno alterno y vence pronto (F10) y restaura una capa por vez en el entorno aislado (F02). Si una capa pasa de su tope de tiempo, escala a una persona y no avanza solo (F02). Cada capa devuelve su salud (F06) y su estado (F03): se toma como recuperada solo con verificación funcional e identidad operativa. El orquestador mide los minutos por capa y los compara con el RTO y el RPO aprobados, y deja el evento sin credenciales ni contenido de copias (F04). Para volver a producción pide la aprobación de otra persona autenticada (F07 y F08), comprueba que los datos no divergieron y solo entonces ejecuta el regreso (F09).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Declarar el orden"]
  direction TB
  sp1[" "]:::sep
  c1_1["Orden de dependencias"]:::ctl
  c1_2["Copia del plan fuera del sitio afectado"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Verificar la copia"]
  direction TB
  sp2[" "]:::sep
  c2_1["Verificación de copia previa a restaurar"]:::ctl
  c2_2["Claves de las copias fuera del ciclo de restauración"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Restaurar aislado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Entorno aislado"]:::ctl
  c3_2["Credencial de recuperación acotada y efímera"]:::ctl
  c3_3["Tope de tiempo por capa y escalamiento"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Declarar recuperado"]
  direction TB
  sp4[" "]:::sep
  c4_1["Criterio de servicio recuperado"]:::ctl
  c4_2["Objetivos RTO y RPO"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Registrar y volver"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  c5_2["Regreso a producción controlado"]:::ctl
  c5_3["Aprobador del regreso distinto de quien ejecuta"]:::ctl
  c5_4["Frecuencia de ejercicios"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3 ~~~ c5_4
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v08" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Copia alterada o corrupta que se restaura como válida"]:::amen
  g1_2["Plan modificado sin control (orden o destino distintos)"]:::amen
  g1_3["La copia de la capa de identidad no se puede descifrar porque su clave está en esa misma capa"]:::amen
  g1_4["El plan estaba solo en el sitio que se perdió"]:::amen
  g1_5["La credencial de recuperación tiene alcance sobre producción o no vence"]:::amen
  g1_6["La credencial queda en el registro"]:::amen
  g1_7["El entorno alterno usa credenciales de producción o toca producción"]:::amen
  g1_8["Restauración fuera de orden: la aplicación sube sin su identidad"]:::amen
  g1_9["Una capa se queda colgada y nadie decide qué hacer"]:::amen
  g1_10["Declarar recuperado un servicio cuya identidad no funciona"]:::amen
  g1_11["El estado filtra datos de la copia"]:::amen
  g1_12["El regreso lo aprueba quien no está autenticado o quien opera la recuperación"]:::amen
  g1_13["El regreso pisa datos escritos durante la contingencia o se hace sin aprobación"]:::amen
  g1_14["No se puede demostrar RTO ni RPO por falta de mediciones"]:::amen
  g1_15["El registro guarda contenido de copias o credenciales"]:::amen
  g1_16["El plan nunca se ejercita y el registro no muestra ejercicios"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-34 Rev.1, SP 800-184, SP 800-209 y CSF 2.0 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CP-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CP-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CP-9"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · CP-9(1)"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CP-10"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Declarar el orden** — _¿Qué depende de qué, y en qué orden se restaura?_<br>Si falla: se restaura en el orden equivocado.
- **2 · Verificar la copia** — _¿La copia es íntegra y es la esperada?_<br>Si falla: se restaura un dato corrupto o alterado.
- **3 · Restaurar aislado** — _¿El entorno alterno está separado de producción?_<br>Si falla: la restauración contamina producción.
- **4 · Declarar recuperado** — _¿El servicio funciona de punta a punta, identidad incluida?_<br>Si falla: se declara éxito sin servicio real.
- **5 · Registrar y volver** — _¿Hay evidencia y el regreso es controlado?_<br>Si falla: no se puede demostrar ni revertir.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Declarar el orden | Orden de dependencias | [Validacion.md#v01](Validacion.md#v01) |
|  | Copia del plan fuera del sitio afectado | [Validacion.md#v13](Validacion.md#v13) |
| 2 · Verificar la copia | Verificación de copia previa a restaurar | [Validacion.md#v02](Validacion.md#v02) |
|  | Claves de las copias fuera del ciclo de restauración | [Validacion.md#v11](Validacion.md#v11) |
| 3 · Restaurar aislado | Entorno aislado | [Validacion.md#v04](Validacion.md#v04) |
|  | Credencial de recuperación acotada y efímera | [Validacion.md#v09](Validacion.md#v09) |
|  | Tope de tiempo por capa y escalamiento | [Validacion.md#v12](Validacion.md#v12) |
| 4 · Declarar recuperado | Criterio de servicio recuperado | [Validacion.md#v03](Validacion.md#v03) |
|  | Objetivos RTO y RPO | [Validacion.md#v05](Validacion.md#v05) |
| 5 · Registrar y volver | Datos excluidos del registro | [Validacion.md#v06](Validacion.md#v06) |
|  | Regreso a producción controlado | [Validacion.md#v07](Validacion.md#v07) |
|  | Aprobador del regreso distinto de quien ejecuta | [Validacion.md#v10](Validacion.md#v10) |
|  | Frecuencia de ejercicios | [Validacion.md#v08](Validacion.md#v08) |

**Riesgos cubiertos:** [Copia alterada o corrupta que se restaura como válida](Validacion.md#v02) · [Plan modificado sin control (orden o destino distintos)](Validacion.md#v01) · [La copia de la capa de identidad no se puede descifrar porque su clave está en esa misma capa](Validacion.md#v11) · [El plan estaba solo en el sitio que se perdió](Validacion.md#v13) · [La credencial de recuperación tiene alcance sobre producción o no vence](Validacion.md#v09) · [La credencial queda en el registro](Validacion.md#v06) · [El entorno alterno usa credenciales de producción o toca producción](Validacion.md#v04) · [Restauración fuera de orden: la aplicación sube sin su identidad](Validacion.md#v01) · [Una capa se queda colgada y nadie decide qué hacer](Validacion.md#v12) · [Declarar recuperado un servicio cuya identidad no funciona](Validacion.md#v03) · [El estado filtra datos de la copia](Validacion.md#v06) · [El regreso lo aprueba quien no está autenticado o quien opera la recuperación](Validacion.md#v10) · [El regreso pisa datos escritos durante la contingencia o se hace sin aprobación](Validacion.md#v07) · [No se puede demostrar RTO ni RPO por falta de mediciones](Validacion.md#v05) · [El registro guarda contenido de copias o credenciales](Validacion.md#v06) · [El plan nunca se ejercita y el registro no muestra ejercicios](Validacion.md#v08)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-34 Rev.1, SP 800-184, SP 800-209 y CSF 2.0 con su texto):** [NIST SP 800-53 Rev.5 · CP-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Copia alterada o corrupta que se restaura como válida | Verificar la integridad de la copia antes de restaurar | Verificación de copia previa a restaurar | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Plan modificado sin control (orden o destino distintos) | Grafo versionado y sin ciclos | Orden de dependencias | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | La copia de la capa de identidad no se puede descifrar porque su clave está en esa misma capa | Claves de las copias fuera del ciclo de restauración | Claves de las copias fuera del ciclo de restauración | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | El plan estaba solo en el sitio que se perdió | Copia del plan fuera del sitio y fuera de línea | Copia del plan fuera del sitio afectado | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | La credencial de recuperación tiene alcance sobre producción o no vence | Alcance solo del entorno alterno y vida corta | Credencial de recuperación acotada y efímera | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F10 | I · Divulgación de información | La credencial queda en el registro | Excluir credenciales del registro | Datos excluidos del registro | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | El entorno alterno usa credenciales de producción o toca producción | Entorno aislado sin credenciales de producción | Entorno aislado | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Restauración fuera de orden: la aplicación sube sin su identidad | Orden explícito por capas | Orden de dependencias | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Una capa se queda colgada y nadie decide qué hacer | Tope de tiempo por capa y escalamiento a una persona | Tope de tiempo por capa y escalamiento | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F03 | R · Repudio | Declarar recuperado un servicio cuya identidad no funciona | Criterio de recuperado exige salud funcional e identidad operativa | Criterio de servicio recuperado | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | El estado filtra datos de la copia | Solo estado y tiempos, sin contenido | Datos excluidos del registro | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F08 | S · Suplantación | El regreso lo aprueba quien no está autenticado o quien opera la recuperación | Aprobador autenticado y distinto de quien ejecuta | Aprobador del regreso distinto de quien ejecuta | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | El regreso pisa datos escritos durante la contingencia o se hace sin aprobación | Aprobación y verificación de divergencia antes del regreso | Regreso a producción controlado | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar RTO ni RPO por falta de mediciones | Tiempos medidos y registrados por capa | Objetivos RTO y RPO | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda contenido de copias o credenciales | Excluir contenidos, credenciales y datos personales | Datos excluidos del registro | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F04 | R · Repudio | El plan nunca se ejercita y el registro no muestra ejercicios | Registro de ejercicios completo y parcial | Frecuencia de ejercicios | [V08](Validacion.md#v08) | guía manual, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** La copia alterada y el plan modificado (F01) son manipulación; la copia de identidad que no se puede descifrar y el plan que estaba en el sitio perdido (F01), la restauración fuera de orden y la capa colgada (F02) son denegación de servicio. El entorno alterno con credenciales de producción (F02) y la credencial de recuperación con alcance de más (F10) son elevación de privilegios. No poder demostrar RTO ni RPO y no mostrar ejercicios (F04) son repudio; declarar recuperado un servicio sin identidad (F03) y no ejercitar nunca el plan (F04) son además riesgos de proceso (un falso éxito y una ausencia de ejercicio), que se conservan con la etiqueta R porque dejan sin evidencia confiable de la recuperación, y cada uno tiene mitigación, parámetro y caso; el estado o el registro con contenido de copias o credenciales (F03, F04, F10) son divulgación. El regreso aprobado por quien no está autenticado o por quien opera la recuperación (F08) es suplantación; el regreso que pisa datos (F09) es manipulación.

**Qué es nuevo y qué se conservó.** Se conservaron las ocho filas STRIDE y los flujos F01 a F06. Son nuevos los flujos F07 a F10, las zonas «Credenciales de recuperación», «Aprobación del regreso» y «Producción» y las filas de claves de la copia, plan fuera del sitio, capa colgada, credencial, aprobación del regreso y ejercicios. La fila de F04 sobre ejercicios apunta a «Frecuencia de ejercicios» (V08), que antes no tenía una amenaza que la sostuviera.

### Flujos sin análisis STRIDE

Tres, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F05 (leer orden de dependencias):** lectura del grafo dentro del control de recuperación; no cruza el límite de confianza ni lleva secretos. La alteración del plan está en F01 (V01). Riesgo residual: leer una versión vieja del grafo, que acotan V01 y los ejercicios (V08).
- **F06 (comprobar salud de la capa):** lectura de un resultado; no lleva secretos ni cambia estado. La amenaza de declarar sano un servicio sin identidad está en F03 (V03). Riesgo residual: una prueba de salud superficial, que acota el criterio de recuperado.
- **F07 (pedir aprobación del regreso):** solicitud de lectura al aprobador; no cambia estado ni lleva secretos. Las amenazas de la aprobación están en la respuesta, F08. Riesgo residual: una solicitud con datos de más, que acota el registro sin datos sensibles (V06).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario y copias → Orquestador DR | Plan de recuperación versionado | service_id, backup_ref, huella de integridad, dependencia, target_env | 🔒 interno; copias según su clasificación | El orquestador verifica la huella de integridad, que el grafo no tenga ciclos, que la clave de la copia no dependa de una capa por restaurar y que haya capacidad antes de actuar. |
| F05 | Orquestador DR → Plan por dependencias | Lectura de plan | capas, orden | 🔒 interno | El orden se respeta |
| F10 | Credencial de recuperación → Orquestador DR | Credencial efímera de recuperación | credential_ref, scope, expires_in | 🔒 confidencial | La credencial solo vale en el entorno alterno, vence pronto y no se guarda en el registro ni en el plan. |
| F02 | Orquestador DR → Entorno alterno | Operaciones de restauración y healthcheck | service_id, tier, restore_ref, data_cutoff, credential_ref | 🔒 interno | El entorno alterno valida su capa; el orquestador no avanza a la siguiente si falla o si excede su tope. |
| F06 | Entorno alterno → Verificación de salud por capa | Verificación de salud | capa, resultado | 🔒 interno | No se avanza sin salud verde |
| F03 | Entorno alterno → Orquestador DR | Estado de la restauración | service_id, tier, health, elapsed_minutes | 🔒 interno | El orquestador solo toma como recuperada una capa con verificación funcional, no por «proceso terminado». |
| F07 | Orquestador DR → Aprobación humana del regreso | Solicitud de aprobación del regreso | service_id, divergencia, solicitante | 🔒 interno | Solo aprueba un humano autorizado |
| F08 | Aprobación humana del regreso → Orquestador DR | Respuesta de aprobación autenticada | approval_ref, approver_ref, service_id | 🔒 confidencial | El orquestador comprueba que el aprobador esté autenticado y no sea quien opera la recuperación. |
| F09 | Orquestador DR → Producción | Operación de regreso | service_id, approval_ref, versión de datos | 🔒 confidencial | El regreso exige aprobación y verifica que los datos no divergieron; hay un plan de reversión. |
| F04 | Orquestador DR → Registro protegido | Canal de auditoría aprobado | service_id, tier, decisión, tiempo transcurrido, integridad, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización; sin evidencia no se declara la recuperación. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"service_id": "S-01", "tier": "identity", "restore_ref": "R-01", "backup_ref": "B-01", "integrity": "verified", "target_env": "isolated-dr", "data_cutoff": "2030-01-01T00:00:00Z", "health": "pass", "elapsed_minutes": 20}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Orden de dependencias | `explícito, por capas, versionado` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan de contingencia identifica las funciones esenciales, da objetivos de recuperación, prioridades de restauración y métricas, cubre la restauración plena sin deterioro de los controles, se protege de la divulgación y la modificación y se actualiza con las lecciones de las pruebas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §4.3.1: los procedimientos de recuperación deberían reflejar (el texto dice «should», una recomendación) las prioridades del análisis de impacto, escribirse en pasos secuenciales y, para recuperar un servidor de aplicaciones, tratar primero la restauración y verificación del sistema operativo antes de recuperar la aplicación y sus datos (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §2.2: con frecuencia hay que recuperar un servidor de identidad o de autenticación antes que los archivos, la mensajería y los datos de los servidores; también existen dependencias poco evidentes, y todas se consideran al fijar los objetivos y la secuencia (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de copia previa a restaurar | `obligatoria` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(1): probar la información de las copias para verificar la fiabilidad del medio y la integridad de la información; la guía sugiere descifrar y llevar una muestra de archivos al sitio primario para compararla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RC.RP-03: verificar la integridad de las copias y de otros activos de restauración antes de usarlos para restaurar (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Entorno aislado | `aislado, sin credenciales de producción` | Entorno alternativo | [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · IS-SS-R7(a): las copias de recuperación ante un ciberataque se restauran (se empujan) a un entorno aislado de preparación, no directamente sobre los equipos o aplicaciones de destino; una opción menos segura es darles acceso de solo lectura durante la restauración y quitarlo al terminar (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §2.3: entre la infraestructura de la recuperación están una red de recuperación y un sistema de preparación que valida la integridad de los datos de las copias y restaura el sistema para instaurar confianza en la infraestructura (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Criterio de servicio recuperado | `salud funcional e identidad operativa` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: recuperar y reconstituir el sistema a un estado conocido dentro de un plazo definido tras una interrupción, compromiso o falla; la guía dice que la reconstitución incluye desactivar las capacidades provisionales usadas durante la recuperación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §4.4: la validación de la recuperación incluye procesamiento concurrente, prueba de los datos recuperados y prueba de funcionalidad, y al terminar se declara en un registro que la reconstitución terminó y que el sistema opera con normalidad (contrastada con el texto del documento, leído el 2026-12-27); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RC.RP-05: verificar la integridad de los activos restaurados, restaurar sistemas y servicios y confirmar el estado operativo normal; RC.RP-06: declarar el fin de la recuperación según criterios (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Objetivos RTO y RPO | `aprobados por BIA` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan de contingencia identifica las funciones esenciales, da objetivos de recuperación, prioridades de restauración y métricas, cubre la restauración plena sin deterioro de los controles, se protege de la divulgación y la modificación y se actualiza con las lecciones de las pruebas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.2.1: el RTO es el tiempo máximo que un recurso puede estar no disponible antes de un impacto inaceptable en otros recursos, en los procesos y en el MTD, y el RPO es el punto en el tiempo al que se pueden recuperar los datos; el RTO debe ser normalmente menor que el MTD y se determina con el análisis de impacto (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Regreso a producción controlado | `aprobado y con verificación de divergencia` | Entorno alternativo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: recuperar y reconstituir el sistema a un estado conocido dentro de un plazo definido tras una interrupción, compromiso o falla; la guía dice que la reconstitución incluye desactivar las capacidades provisionales usadas durante la recuperación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §4.4: el procesamiento concurrente corre el sistema en dos sitios hasta tener seguridad de que el sistema recuperado opera de forma correcta y segura, y la desactivación del plan incluye el regreso a las operaciones normales (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Frecuencia de ejercicios | `1 completo al año y 1 parcial por trimestre` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: probar el plan de contingencia con una frecuencia y unas pruebas definidas por la organización, revisar los resultados e iniciar acciones correctivas; la guía menciona listas de verificación, ejercicios de mesa, simulaciones (paralelas o de interrupción total) y ejercicios integrales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §3.5: los ejercicios y pruebas se hacen periódicamente, tras cambios de la organización o del sistema o cuando haga falta, y sus resultados se documentan en un informe posterior con las lecciones aprendidas para actualizar el plan (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · RA-SS-R5: hacer una restauración de prueba periódica para comprobar que termina con éxito y dentro del plazo requerido (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Datos excluidos del registro | `credenciales, contenido de copias y datos personales` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados, y alertar si se detectan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · RS.AN-06 (R1 y N2): proteger la confidencialidad y la integridad de los registros de la respuesta y dejar el acceso solo a personal autorizado, porque pueden contener información sensible (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Credencial de recuperación acotada y efímera | `solo el entorno alterno, de corta vida` | Entorno alternativo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: gestionar los autenticadores: verificar la identidad de quien los recibe, proteger su contenido contra la divulgación y la modificación, cambiarlos o renovarlos y revocarlos cuando corresponda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §2.2: un adversario puede usar cualquier dependencia de seguridad para persistir, como una cuenta de servicio con privilegios administrativos o una cuenta administrativa olvidada o no documentada (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Aprobador del regreso distinto de quien ejecuta | `otra persona autenticada` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir funciones entre personas o roles distintos para reducir el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Claves de las copias fuera del ciclo de restauración | `fuera de las capas que se restauran` | Orquestador DR | [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §5.1.2: hace falta un proceso sólido de gestión de claves para que los datos cifrados estén disponibles cuando se necesiten, y las claves se guardan separadas de los datos cifrados de la copia primaria, pero accesibles (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · RA-SS-R2: proteger los componentes dependientes, como el directorio, los nombres y los sistemas externos de gestión de claves, para permitir la recuperación completa (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V11 |
| Tope de tiempo por capa y escalamiento | `45 minutos y escalar` | Orquestador DR | [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) · §4.3.1: los procedimientos incluyen pasos de escalamiento y de coordinación con otros equipos cuando una acción no se completa en el plazo esperado, cuando se completa un paso clave, cuando hay que adquirir elementos u otras situaciones del sistema (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan de contingencia identifica las funciones esenciales, da objetivos de recuperación, prioridades de restauración y métricas, cubre la restauración plena sin deterioro de los controles, se protege de la divulgación y la modificación y se actualiza con las lecciones de las pruebas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Copia del plan fuera del sitio afectado | `copia fuera del sitio y legible sin la red principal` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: el plan de contingencia identifica las funciones esenciales, da objetivos de recuperación, prioridades de restauración y métricas, cubre la restauración plena sin deterioro de los controles, se protege de la divulgación y la modificación y se actualiza con las lecciones de las pruebas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · RA-SS-R10: el plan de recuperación ante desastres, con sus recursos, el mapeo a producción, los flujos y los procedimientos de prueba, se escribe y también se respalda (contrastada con el texto del documento, leído el 2026-12-27); [NIST IR 8374 (retirado)](https://csrc.nist.gov/pubs/ir/8374/final) · PR.IP-9: incluir los eventos de ransomware en los planes de respuesta y recuperación y guardar una copia del plan de respuesta fuera de línea por si el incidente elimina el acceso a las copias digitales de la red afectada (contrastada con el texto del documento retirado el 11 de junio de 2026 y reemplazado por IR 8374r1, leído el 2026-12-27; el pasaje equivalente de r1 no se encontró) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para CP-2, CP-4, CP-9, CP-9(1), CP-10, AC-5, AC-6, IA-2, IA-5, AU-3 y AU-9. Se extrajo el texto de los PDF de NIST SP 800-34 Rev. 1 (2010), SP 800-184 (2016), SP 800-209 (2020), NIST CSF 2.0 (CSWP 29, 2024), SP 800-61 Rev. 3 (2025) y NIST IR 8374 (2022, retirado el 2026-06-11 y reemplazado por IR 8374r1) y se leyeron los pasajes citados. No se leyeron el Reglamento DORA (EUR-Lex devolvió una respuesta vacía), ISO 22301 (de pago) ni NIST SP 800-84. Las citas dicen qué texto se leyó y qué no cubre. Convención de lectura: cuando una cita dice «pide», «conviene» o «debería», la fuente usa «should» (recomendación) y no «must» o «shall» (requisito); en los pasajes de SP 800-209 (IS-SS, RA-SS y DP-SS) la fuente enuncia recomendaciones, de modo que un verbo en indicativo («se restauran», «se gestionan», «se guarda») no las convierte en requisito.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Orden de dependencias | CP-2 pide prioridades de restauración; SP 800-34 §4.3.1 pide secuencias en pasos y el sistema operativo antes que la aplicación y sus datos; SP 800-184 §2.2 dice que con frecuencia se recupera la identidad antes que los archivos y los datos. **Parcial:** ninguna pide un grafo versionado ni la ausencia de ciclos; es la forma del patrón |
| Verificación de copia previa a restaurar | CP-9(1) pide probar la integridad de las copias y RC.RP-03 de CSF 2.0 verificarla antes de restaurar. **Parcial:** ninguna dice qué hacer si falla; caer a la anterior verificada es del patrón |
| Entorno aislado | SP 800-209 IS-SS-R7(a) pide restaurar a un entorno aislado de preparación y SP 800-184 §2.3 describe un sistema de preparación que valida la integridad de los datos. **Hipótesis:** ninguna trata de las credenciales de producción; que el entorno no las tenga es del patrón |
| Criterio de servicio recuperado | CP-10 pide un estado conocido; SP 800-34 §4.4 pide pruebas de datos y de funcionalidad antes de declarar; CSF 2.0 RC.RP-05 y RC.RP-06 piden confirmar el estado operativo y declarar el fin según criterios. **Parcial:** ninguna dice que la identidad sea parte del criterio |
| Objetivos RTO y RPO | CP-2 pide objetivos y métricas; SP 800-34 §3.2.1 define RTO, RPO y MTD y dice que el RTO sale del análisis de impacto. **Hipótesis (valor):** los 120 y 60 minutos son del laboratorio |
| Regreso a producción controlado | CP-10 incluye desactivar lo provisional; SP 800-34 §4.4 describe el procesamiento concurrente hasta tener seguridad de que el sistema recuperado opera bien. **Hipótesis:** ninguna pide aprobación ni verificación de divergencia de datos |
| Frecuencia de ejercicios | CP-4 deja la frecuencia a la organización, SP 800-34 §3.5 pide ejercicios periódicos y tras cambios, y SP 800-209 RA-SS-R5 una restauración de prueba periódica. **Hipótesis (valor):** un ejercicio completo al año y uno parcial por trimestre son del laboratorio |
| Datos excluidos del registro | AU-3 dice qué contiene un registro, AU-9 pide protegerlo y RS.AN-06 de SP 800-61 Rev. 3 pide proteger los registros de respuesta. **Parcial:** ninguna enumera las exclusiones |
| Credencial de recuperación acotada y efímera | AC-6 pide mínimo privilegio, IA-5 gestionar autenticadores y SP 800-184 §2.2 advierte de las cuentas administrativas olvidadas como dependencia de seguridad. **Hipótesis:** ninguna fija una vida corta ni que la credencial solo valga en el entorno alterno; quién la emite es del dominio 04 |
| Aprobador del regreso distinto de quien ejecuta | AC-5 pide dividir funciones e IA-2 identificar de forma única a los usuarios. **Hipótesis:** ninguna trata de aprobar un regreso a producción |
| Claves de las copias fuera del ciclo de restauración | SP 800-34 §5.1.2 pide guardar las claves separadas de los datos cifrados pero accesibles, y SP 800-209 RA-SS-R2 pide proteger los componentes dependientes, como los sistemas externos de gestión de claves. **Parcial:** ninguna nombra el círculo con la capa de identidad; OSA SP-034 lo trae como amenaza (ver «Estándares») |
| Tope de tiempo por capa y escalamiento | SP 800-34 §4.3.1 pide pasos de escalamiento cuando una acción no se completa en el plazo esperado; CP-2 pide métricas. **Hipótesis (valor):** los 45 minutos son del laboratorio |
| Copia del plan fuera del sitio afectado | CP-2 pide proteger el plan; SP 800-209 RA-SS-R10 pide respaldar el plan de recuperación; IR 8374 (retirado) PR.IP-9 pide una copia fuera de línea. **Parcial:** el pasaje de IR 8374r1 equivalente a PR.IP-9 no se encontró |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Orden de dependencias | `explícito, por capas, versionado` | grafo explícito y versionado, sin ciclos; identidad y red antes que datos, datos antes que aplicación | Un orden implícito restaura la base sin identidad y el servicio no funciona. | Un grafo demasiado fino impide restaurar parcialmente cuando solo una pieza falló. Las fuentes piden respetar prioridades y dependencias; el versionado del grafo y la ausencia de ciclos son del patrón. | V01 |
| Verificación de copia previa a restaurar | `obligatoria` | verificar la huella de integridad de cada copia antes de usarla y caer a la anterior verificada si falla | Se restaura una copia corrupta o manipulada y se propaga el daño. | Verificar copias grandes alarga el RTO; se compensa verificando de forma periódica antes del desastre. Ninguna fuente dice qué hacer si la copia falla: caer a la anterior verificada es del patrón. | V02 |
| Entorno aislado | `aislado, sin credenciales de producción` | restaurar en una red aislada, con identidades propias y sin credenciales de producción | Un entorno de recuperación con acceso a producción puede sobrescribirla o filtrar datos. | Un aislamiento total complica pruebas de integración y retrasa la apertura al tráfico real. Las fuentes piden restaurar en un entorno aislado; que no tenga credenciales de producción es del patrón. | V04 |
| Criterio de servicio recuperado | `salud funcional e identidad operativa` | recuperado solo si pasa la verificación funcional de punta a punta, identidad incluida | Se declara éxito con la base arriba y sin acceso de usuarios. | Un criterio demasiado exigente retrasa el aviso de recuperación y la reapertura parcial del servicio. Las fuentes piden validar y declarar según criterios; exigir la identidad operativa como parte del criterio es del patrón. | V03 |
| Objetivos RTO y RPO | `aprobados por BIA` | valores aprobados por el dueño del servicio según un análisis de impacto, medidos en cada ejercicio | Objetivos sin base: se prometen tiempos que la arquitectura no puede cumplir. | Objetivos muy agresivos exigen replicación continua y capacidad en espera, con costo alto. Los 120 y 60 minutos del laboratorio no vienen de ninguna fuente. | V05 |
| Regreso a producción controlado | `aprobado y con verificación de divergencia` | el regreso requiere aprobación, comprobar que los datos no divergieron y un plan de reversión | Un regreso automático puede pisar datos escritos durante la contingencia. | Un regreso demasiado lento prolonga la operación en un entorno de menor capacidad. Las fuentes piden desactivar lo provisional y validar antes de volver; la aprobación y la verificación de divergencia son del patrón. | V07 |
| Frecuencia de ejercicios | `1 completo al año y 1 parcial por trimestre` | al menos un ejercicio de restauración completo al año y uno parcial por trimestre; hipótesis a ajustar por criticidad | Un plan sin ejercicio se pudre: el grafo deja de reflejar la realidad. | Ejercicios muy frecuentes consumen capacidad y producen fatiga en el equipo. CP-4 deja la frecuencia a la organización; un año y un trimestre son del laboratorio. | V08 |
| Datos excluidos del registro | `credenciales, contenido de copias y datos personales` | el registro lleva identificadores, decisión y tiempos; nunca contenido de copias ni credenciales | El registro se convierte en otra copia de datos sensibles. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones. | V06 |
| Credencial de recuperación acotada y efímera | `solo el entorno alterno, de corta vida` | la credencial que usa el orquestador para restaurar solo vale en el entorno alterno, vence pronto y no se guarda en el registro | Una credencial con alcance sobre producción permite que una restauración o un atacante modifique producción. | Una vida corta exige un emisor disponible durante el desastre; si cae, la restauración se detiene. Quién emite y guarda esa credencial es del dominio 04; el valor de 60 minutos es del laboratorio. | V09 |
| Aprobador del regreso distinto de quien ejecuta | `otra persona autenticada` | quien aprueba el regreso a producción es una persona autenticada y distinta de quien opera la recuperación | El mismo operador decide y ejecuta el regreso y nadie contrasta la divergencia de datos. | En una guardia de una persona no hay otro aprobador; se compensa con un aprobador de respaldo. Ninguna fuente trata de aprobar un regreso. | V10 |
| Claves de las copias fuera del ciclo de restauración | `fuera de las capas que se restauran` | las claves que descifran las copias no dependen de una capa que todavía no se restauró, en particular la de identidad | La copia de la capa de identidad no se puede descifrar porque su clave vive en esa misma capa: la recuperación queda en círculo. | Guardar las claves fuera exige otro almacén protegido y su propia recuperación. Que no dependan de una capa por restaurar es la forma del patrón. | V11 |
| Tope de tiempo por capa y escalamiento | `45 minutos y escalar` | cada capa tiene un tope de tiempo derivado del RTO; si se excede, el orquestador escala a una persona y no avanza solo | Una capa colgada consume el RTO y nadie decide cambiar de copia o de estrategia. | Un tope muy corto escala por demoras normales de copias grandes. El valor de 45 minutos es del laboratorio; SP 800-34 pide escalar sin fijar tiempos. | V12 |
| Copia del plan fuera del sitio afectado | `copia fuera del sitio y legible sin la red principal` | el plan y el grafo tienen una copia fuera del sitio y fuera de línea que se puede leer sin la red ni el orquestador principales | El sitio que se perdió guardaba el plan: nadie sabe el orden de restauración. | Cada copia fuera del sitio debe mantenerse al día; una copia vieja induce un orden equivocado. Se compensa con revisarla en cada ejercicio. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador DR | [Parámetros del componente](config.yaml) | [Orden de dependencias](Validacion.md#v01)<br>[Verificación de copia previa a restaurar](Validacion.md#v02)<br>[Criterio de servicio recuperado](Validacion.md#v03)<br>[Objetivos RTO y RPO](Validacion.md#v05)<br>[Frecuencia de ejercicios](Validacion.md#v08)<br>[Aprobador del regreso distinto de quien ejecuta](Validacion.md#v10)<br>[Claves de las copias fuera del ciclo de restauración](Validacion.md#v11)<br>[Tope de tiempo por capa y escalamiento](Validacion.md#v12)<br>[Copia del plan fuera del sitio afectado](Validacion.md#v13) |
| Entorno alternativo | [Parámetros del componente](config.yaml) | [Entorno aislado](Validacion.md#v04)<br>[Regreso a producción controlado](Validacion.md#v07)<br>[Credencial de recuperación acotada y efímera](Validacion.md#v09) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v06) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_restauracion_simulada.py`](pruebas/test_restauracion_simulada.py) | Criterio de V01 a V07 y de V09 a V13 contra un orquestador de recuperación simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con un grafo de cuatro capas, copias, claves y credenciales sintéticos y efímeros generados al ejecutar, y contra variantes defectuosas de `config.yaml`. V08 queda manual. No hay copias, entorno alterno, producción ni credenciales reales: ninguna prueba restaura, borra ni toca un sistema real. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Copia con integridad no verificable: no se restaura; se usa la copia anterior verificada y se registra la pérdida de datos adicional (RPO). Sin copia anterior verificada, la capa no se restaura.
- Falla una capa intermedia: se detiene la secuencia; no se avanza a las capas que dependen de ella.
- Capa que excede su tope de tiempo: escala a una persona, que decide cambiar de copia, de estrategia o esperar.
- Orquestador no disponible: ejecutar el plan manual versionado, desde la copia fuera del sitio, con el mismo orden y registro; el modo manual se ensaya.
- Registro protegido no disponible: continuar con registro local firmado y reconciliar después; sin evidencia no se declara recuperación.
- Credencial de recuperación comprometida: se revoca y se emite otra; el entorno alterno no tiene alcance sobre producción.
- Regreso a producción: solo con aprobación de otra persona, comprobación de que los datos no divergieron y plan de reversión.

## Riesgo residual y límites

- **Completitud del grafo:** una dependencia no declarada (por ejemplo un servicio de nombres) rompe el orden; se descubre solo ejercitando. SP 800-184 §2.2 menciona dependencias poco evidentes, incluso manuales.
- **Valores:** RTO, RPO, el tope de 45 minutos, la vida de 60 minutos de la credencial y la frecuencia de ejercicios son hipótesis de laboratorio; los fija el dueño del servicio con base en un análisis de impacto (BIA).
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-34 Rev. 1, SP 800-184, SP 800-209, CSF 2.0 y SP 800-61 Rev. 3 con su PDF. OWASP no aplica: el patrón no es una API ni una aplicación. No se leyó el Reglamento DORA (EUR-Lex devolvió una respuesta vacía); ISO 22301 es de pago y no se contrastó; SP 800-84 no se leyó.
- **Alcance:** no cubre el incidente que causó el desastre; si fue un ataque, la restauración puede reintroducir al atacante. SP 800-209 IR-SS-R3 pide validar la higiene de lo recuperado; este patrón no lo modela.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un orquestador real las cumpla. Quedan manuales el grafo real y sus dependencias no declaradas (V01), el medio y la herramienta de copias (V02), la prueba funcional real (V03), la red y las rutas (V04), el cronómetro y los objetivos reales (V05), el registro real (V06), la comparación real de datos y la reversión (V07), el registro de ejercicios (V08), el emisor y el almacén de la credencial (V09), la autenticación y el aprobador de respaldo (V10), el almacén de claves (V11), quién recibe el escalamiento (V12) y que la copia del plan exista y se lea sin la red principal (V13).
- **No modelado:** la higiene de lo restaurado (malware en las copias), el tope de reintentos por capa y la comunicación con las partes interesadas durante la recuperación (CSF 2.0 RC.CO-03) quedan fuera.
- **Límite del simulador:** la aprobación del regreso se ata al servicio y se consume con el regreso, pero no vence con el tiempo; el vencimiento real de la aprobación queda manual (V07).
- **Dependencia con el dominio 04:** la credencial de recuperación, las claves de las copias y la identidad del aprobador dependen de los patrones de identidades y de gestión de secretos. Solo se registra.
- **Dependencia con el dominio 06:** el aislamiento de red del entorno alterno lo ejecuta la red. Solo se registra.
- **Dependencia con el dominio 03:** los proveedores de nube o de alojamiento de los que depende el sitio alterno son de Seguridad de Terceros. Solo se registra.
- **Dependencia con Backup y Restauración y Continuidad del Negocio (dominio 13):** la segregación de las copias y el análisis de impacto que fija el RTO y el RPO son de esas capacidades. Solo se registra.
- **Citas:** no tuvieron revisión independiente. IR 8374 está retirado; se cita solo su pasaje sobre el plan fuera de línea.
- **Cambio declarado, rutas renombradas:** las rutas de política `environment.isolated` y `environment.production_credentials_allowed` pasaron a `recovery_env.isolated` y `recovery_env.production_credentials_allowed`, para no repetir la clave `environment` que ya fija `environment: synthetic_lab` en `config.yaml`. El contrato regenerado reemplaza el resumen anterior (`dependency_order`, `failback`, `rto_rpo`) por la configuración completa. No se quitó ninguna regla; cambian los nombres de las claves.
- **Relación con Recuperación limpia con credenciales independientes (Resiliencia ante Ransomware, dominio 13):** este patrón no modela la higiene de lo restaurado; si el desastre fue un ataque, esa parte es de Recuperación limpia. La credencial de recuperación vale 60 minutos aquí y 12 horas allí: son dos valores de laboratorio distintos, fijados por separado en cada patrón sin una justificación común. Ninguno manda sobre el otro; quien aplique ambos sobre un mismo servicio fija un único valor según su riesgo.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Inventariar dependencias del servicio y declarar el grafo por capas, en control de versiones, con una copia fuera del sitio y fuera de línea.
2. Definir RTO y RPO con el dueño del servicio y su análisis de impacto.
3. Verificar la integridad de las copias de forma periódica, no solo al usarlas, y guardar las claves fuera de las capas que se restauran.
4. Montar un entorno alterno aislado, sin credenciales de producción, con una credencial de recuperación propia y de corta vida.
5. Fijar un tope de tiempo por capa y a quién se escala.
6. Ensayar la restauración completa y medir; corregir el grafo con lo que falle.
7. Definir quién aprueba el regreso a producción y cómo se verifica la divergencia de datos.
8. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-2, CP-4, CP-9, CP-9(1), CP-10, AC-5, AC-6, IA-2, IA-5, AU-3 y AU-9. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final): §3.2.1, §3.5, §4.3.1, §4.4 y §5.1.2. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final): §2.2 y §2.3. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final): IS-SS-R7, RA-SS-R2, RA-SS-R5 y RA-SS-R10. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final): RC.RP-03, RC.RP-05 y RC.RP-06. Se leyó el texto de los resultados en el PDF el 2026-12-27.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): RS.AN-06. Se leyó el pasaje citado del PDF el 2026-12-27.
- [NIST IR 8374](https://csrc.nist.gov/pubs/ir/8374/final) (retirado el 2026-06-11; reemplazado por [IR 8374r1](https://csrc.nist.gov/pubs/ir/8374/r1/final)): PR.IP-9. Se leyó el pasaje del PDF retirado el 2026-12-27.
- [CISA #StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide) (fuente no registrada en sources.json): se leyó la sección de recuperación el 2026-12-27 y aporta la advertencia de no reinfectar sistemas limpios y de agregar solo sistemas limpios a una red de recuperación. No se usa como cita de un parámetro.
- [OSA SP-034 Cyber Resilience](../../../../osa/patterns/sp-034.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-034/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano: no trata solo de orden de restauración, sino de resiliencia ante ciberataques. Trae T-CR-011 (dependencia circular que impide la secuencia de recuperación; CP-02, CP-07, SA-08, PL-02), T-CR-010 (fallo de recuperación por procedimientos no probados; CP-04, IR-03, PM-14, CA-02) y T-CR-009 (pérdida de claves que impide leer las copias; SC-12, SC-13, CP-09, CP-06); coinciden con este patrón en CP-2, CP-4, CP-9 y CP-10. Ninguna trae una amenaza de aprobación del regreso a producción.
- Los demás valores (120 y 60 minutos, 45 minutos, 60 minutos de la credencial, un ejercicio al año y uno por trimestre, la aprobación del regreso y la verificación de divergencia) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
