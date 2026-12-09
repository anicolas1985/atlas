# Restauración ordenada por dependencias

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un servicio se restaura en un entorno aislado siguiendo un orden explícito de dependencias, y solo se declara recuperado cuando funciona de punta a punta, incluida su identidad.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Plan de recuperación versionado, orden de restauración por dependencias, verificación de copias, restauración en entorno aislado, criterio de «servicio recuperado» y regreso controlado a producción |
| Fuera de alcance | Diseño de la estrategia de copias y réplicas, continuidad del negocio no tecnológica y respuesta a un incidente de seguridad que originó el desastre |

## Aplicabilidad

**Úsalo cuando:** un servicio depende de varios componentes (identidad, red, datos, aplicación) y la recuperación se ejecuta bajo presión, con riesgo de restaurar en el orden equivocado.

**No lo uses (o adáptalo) cuando:** el servicio es de una sola pieza sin dependencias, o ya existe una plataforma de recuperación que impone y prueba el orden con evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Se pierde el centro de datos principal. El equipo restaura primero la base de datos porque es lo más urgente. La base queda «sana», pero la aplicación no arranca: el servicio de identidad todavía no existe en el sitio alterno y nadie puede iniciar sesión. Se declara el servicio recuperado a las dos horas; los usuarios siguen sin acceso seis horas más. El objetivo de recuperación se incumplió sin que ningún indicador lo mostrara.

**La idea.** El plan de recuperación declara un grafo de dependencias versionado. El orquestador restaura por capas (identidad y red primero, datos después, aplicación al final), verifica cada copia antes de usarla y restaura en un entorno aislado. «Recuperado» significa que el servicio completo pasó su verificación funcional, medida contra el RTO y el RPO aprobados; el regreso a producción es una decisión controlada, no automática.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se carga el plan versionado**

El plan define el orden de las capas y verifica copias antes de restaurar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph INV["Origen de copias<br/>&nbsp;"]
  I[("🗄️ Inventario y copias<br/>verificar antes de confiar")]
 end
 subgraph DR["Control de recuperación<br/>&nbsp;"]
  O["🎛️ Orquestador DR<br/>orden, integridad, salud"]
  PLA[/"🗺️ Plan por dependencias"/]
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
| F01 | Inventario y copias → Orquestador DR | Plan de recuperación versionado | service_id, backup_ref, huella de integridad, dependencia, target_env | 🔒 interno; copias según su clasificación | El orquestador verifica la huella de integridad, que el grafo no tenga ciclos y que haya capacidad antes de actuar. |
| F05 | Orquestador DR → Plan por dependencias | Lectura de plan | capas, orden | 🔒 interno | El orden se respeta |

**2. Se restaura capa por capa**

Identidad, red, datos y aplicación, en ese orden; no se avanza sin salud.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DR["Control de recuperación<br/>&nbsp;"]
  O["🎛️ Orquestador DR<br/>orden, integridad, salud"]
  SAL{{"💓 Verificación de salud por capa"}}
 end
 subgraph ALT["Entorno alterno aislado<br/>&nbsp;"]
  E["🏗️ Entorno alterno<br/>identidad, red, datos, aplicación"]
 end
 O -->|"F02 · restaurar capa y verificar salud 🔒"| E
 E -->|"F06 · comprobar salud de la capa"| SAL
 E -->|"F03 · resultado de la capa"| O
 style DR fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ALT fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Orquestador DR → Entorno alterno | Operaciones de restauración y healthcheck | service_id, tier, restore_ref, data_cutoff | 🔒 interno | El entorno alterno valida su capa; el orquestador no avanza a la siguiente si falla. |
| F06 | Entorno alterno → Verificación de salud por capa | Verificación de salud | capa, resultado | 🔒 interno | No se avanza sin salud verde |
| F03 | Entorno alterno → Orquestador DR | Estado de la restauración | service_id, tier, health, elapsed_minutes | 🔒 interno | El orquestador solo toma como recuperada una capa con verificación funcional, no por «proceso terminado». |

**3. Se cierra con evidencia**

Cada capa deja tiempos y resultado; lo aprendido vuelve al plan.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DR["Control de recuperación<br/>&nbsp;"]
  O["🎛️ Orquestador DR<br/>orden, integridad, salud"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 O -.->|"F04 · decisión y tiempos"| L
 style DR fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Orquestador DR → Registro protegido | Canal de auditoría aprobado | service_id, tier, decisión, tiempo transcurrido, integridad, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización; sin evidencia no se declara la recuperación. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F06 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_I as 🗄️ Inventario y copias<br/>verificar antes de confiar
 participant n_O as 🎛️ Orquestador DR<br/>orden, integridad, salud
 participant n_PLA as 🗺️ Plan por dependencias
 participant n_SAL as 💓 Verificación de salud por capa
 participant n_E as 🏗️ Entorno alterno<br/>identidad, red, datos, aplicación
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_I,n_PLA: 1. Se carga el plan versionado
 n_I->>n_O: F01 · plan versionado y copias 🔒
 n_O->>n_PLA: F05 · leer orden de dependencias
 end
 rect rgb(236,253,245)
 Note over n_O,n_E: 2. Se restaura capa por capa
 n_O->>n_E: F02 · restaurar capa y verificar salud 🔒
 n_E->>n_SAL: F06 · comprobar salud de la capa
 n_E->>n_O: F03 · resultado de la capa
 end
 rect rgb(255,244,229)
 Note over n_O,n_L: 3. Se cierra con evidencia
 n_O-->>n_L: F04 · decisión y tiempos
 end
```
<!-- /atlas:secuencia -->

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
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Verificar la copia"]
  direction TB
  sp2[" "]:::sep
  c2_1["Verificación de copia previa a restaurar"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Restaurar aislado"]
  direction TB
  sp3[" "]:::sep
  c3_1["Entorno aislado"]:::ctl
  sp3 ~~~ c3_1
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
  sp5 ~~~ c5_1 ~~~ c5_2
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
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v07" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Restaurar en orden equivocado"]:::amen
  g1_2["Copia corrupta o alterada"]:::amen
  g1_3["Éxito declarado sin identidad"]:::amen
  g1_4["Contaminar producción"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (contrastados con el catálogo OSCAL 5.2.0)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 · CP-2 prioridades de restauración"]:::fund
  g2_2["NIST SP 800-53 · CP-10 recuperación a un estado conocido"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Disaster%20Recovery/Patrones/Restauraci%C3%B3n%20ordenada%20por%20dependencias/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Verificar la copia | Verificación de copia previa a restaurar | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Restaurar aislado | Entorno aislado | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Declarar recuperado | Criterio de servicio recuperado | [Validacion.md#v03](Validacion.md#v03) |
|  | Objetivos RTO y RPO | [Validacion.md#v05](Validacion.md#v05) |
| 5 · Registrar y volver | Datos excluidos del registro | [Validacion.md#v06](Validacion.md#v06) |
|  | Regreso a producción controlado | [Validacion.md#v07](Validacion.md#v07) |

**Riesgos cubiertos:** [Restaurar en orden equivocado](Validacion.md#v01) · [Copia corrupta o alterada](Validacion.md#v02) · [Éxito declarado sin identidad](Validacion.md#v03) · [Contaminar producción](Validacion.md#v04)

**Fundamentos (contrastados con el catálogo OSCAL 5.2.0):** [NIST SP 800-53 · CP-2 prioridades de restauración](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · CP-10 recuperación a un estado conocido](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Copia alterada o corrupta que se restaura como válida | Verificar la integridad de la copia antes de restaurar | Verificación de copia previa a restaurar | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F01 | T · Manipulación | Plan modificado sin control (orden o destino distintos) | Grafo versionado y sin ciclos | Orden de dependencias | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | El entorno alterno usa credenciales de producción o toca producción | Entorno aislado sin credenciales de producción | Entorno aislado | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Restauración fuera de orden: la aplicación sube sin su identidad | Orden explícito por capas | Orden de dependencias | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | R · Repudio | Declarar recuperado un servicio cuya identidad no funciona | Criterio de recuperado exige salud funcional e identidad operativa | Criterio de servicio recuperado | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | El estado filtra datos de la copia | Solo estado y tiempos, sin contenido | Datos excluidos del registro | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar RTO ni RPO por falta de mediciones | Tiempos medidos y registrados por capa | Objetivos RTO y RPO | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda contenido de copias o credenciales | Excluir contenidos, credenciales y datos personales | Datos excluidos del registro | [V06](Validacion.md#v06) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Inventario y copias → Orquestador DR | Plan de recuperación versionado | service_id, backup_ref, huella de integridad, dependencia, target_env | 🔒 interno; copias según su clasificación | El orquestador verifica la huella de integridad, que el grafo no tenga ciclos y que haya capacidad antes de actuar. |
| F05 | Orquestador DR → Plan por dependencias | Lectura de plan | capas, orden | 🔒 interno | El orden se respeta |
| F02 | Orquestador DR → Entorno alterno | Operaciones de restauración y healthcheck | service_id, tier, restore_ref, data_cutoff | 🔒 interno | El entorno alterno valida su capa; el orquestador no avanza a la siguiente si falla. |
| F06 | Entorno alterno → Verificación de salud por capa | Verificación de salud | capa, resultado | 🔒 interno | No se avanza sin salud verde |
| F03 | Entorno alterno → Orquestador DR | Estado de la restauración | service_id, tier, health, elapsed_minutes | 🔒 interno | El orquestador solo toma como recuperada una capa con verificación funcional, no por «proceso terminado». |
| F04 | Orquestador DR → Registro protegido | Canal de auditoría aprobado | service_id, tier, decisión, tiempo transcurrido, integridad, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización; sin evidencia no se declara la recuperación. |
<!-- /atlas:interfaces -->

Ejemplo sintético de un paso de restauración (los valores son ficticios):

```json
{"service_id": "S-01", "tier": "identity", "restore_ref": "R-01", "backup_ref": "B-01", "integrity": "verified", "target_env": "isolated-dr", "data_cutoff": "2030-01-01T00:00:00Z", "health": "pass"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Orden de dependencias | `explícito, por capas, versionado` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: prioridades de restauración | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificación de copia previa a restaurar | `obligatoria` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(1): pruebas de fiabilidad e integridad de la copia | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Entorno aislado | `aislado, sin credenciales de producción` | Entorno alternativo | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Criterio de servicio recuperado | `salud funcional e identidad operativa` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: recuperación a un estado conocido | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Objetivos RTO y RPO | `aprobados por BIA` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-2: objetivos de recuperación y métricas | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Regreso a producción controlado | `aprobado y con verificación de divergencia` | Entorno alternativo | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Frecuencia de ejercicios | `1 completo al año y 1 parcial por trimestre` | Orquestador DR | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-4: pruebas del plan de contingencia | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Datos excluidos del registro | `credenciales, contenido de copias y datos personales` | Registro protegido | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Orden de dependencias | `explícito, por capas, versionado` | grafo explícito y versionado, sin ciclos; identidad y red antes que datos, datos antes que aplicación | Un orden implícito restaura la base sin identidad y el servicio no funciona. | Un grafo demasiado fino impide restaurar parcialmente cuando solo una pieza falló. | V01 |
| Verificación de copia previa a restaurar | `obligatoria` | verificar la huella de integridad de cada copia antes de usarla y caer a la anterior verificada si falla | Se restaura una copia corrupta o manipulada y se propaga el daño. | Verificar copias grandes alarga el RTO; se compensa verificando de forma periódica antes del desastre. | V02 |
| Entorno aislado | `aislado, sin credenciales de producción` | restaurar en una red aislada, con identidades propias y sin credenciales de producción | Un entorno de recuperación con acceso a producción puede sobrescribirla o filtrar datos. | Un aislamiento total complica pruebas de integración y retrasa la apertura al tráfico real. | V04 |
| Criterio de servicio recuperado | `salud funcional e identidad operativa` | recuperado solo si pasa la verificación funcional de punta a punta, identidad incluida | Se declara éxito con la base arriba y sin acceso de usuarios. | Un criterio demasiado exigente retrasa el aviso de recuperación y la reapertura parcial del servicio. | V03 |
| Objetivos RTO y RPO | `aprobados por BIA` | valores aprobados por el dueño del servicio según un análisis de impacto, medidos en cada ejercicio | Objetivos sin base: se prometen tiempos que la arquitectura no puede cumplir. | Objetivos muy agresivos exigen replicación continua y capacidad en espera, con costo alto. | V05 |
| Regreso a producción controlado | `aprobado y con verificación de divergencia` | el regreso requiere aprobación, comprobar que los datos no divergieron y un plan de reversión | Un regreso automático puede pisar datos escritos durante la contingencia. | Un regreso demasiado lento prolonga la operación en un entorno de menor capacidad. | V07 |
| Frecuencia de ejercicios | `1 completo al año y 1 parcial por trimestre` | al menos un ejercicio de restauración completo al año y uno parcial por trimestre; hipótesis a ajustar por criticidad | Un plan sin ejercicio se pudre: el grafo deja de reflejar la realidad. | Ejercicios muy frecuentes consumen capacidad y producen fatiga en el equipo. | V08 |
| Datos excluidos del registro | `credenciales, contenido de copias y datos personales` | el registro lleva identificadores, decisión y tiempos; nunca contenido de copias ni credenciales | El registro se convierte en otra copia de datos sensibles. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V06 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Orquestador DR | [Orden, copias y criterio de recuperado](config.yaml)<br>[Contrato de flujos](contrato.json) | [Orden de dependencias](Validacion.md#v01)<br>[Copia verificada](Validacion.md#v02)<br>[Criterio de recuperado](Validacion.md#v03)<br>[Medición de RTO y RPO](Validacion.md#v05) |
| Entorno alternativo | [Aislamiento y credenciales](config.yaml) | [Entorno aislado](Validacion.md#v04)<br>[Regreso controlado](Validacion.md#v07) |
| Registro protegido | [Campos y exclusiones](config.yaml) | [Registro sin datos sensibles](Validacion.md#v06) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Copia con integridad no verificable: no se restaura; se usa la copia anterior verificada y se registra la pérdida de datos adicional (RPO).
- Falla una capa intermedia: se detiene la secuencia; no se avanza a las capas que dependen de ella.
- Orquestador no disponible: ejecutar el plan manual versionado con el mismo orden y registro; el modo manual se ensaya.
- Registro protegido no disponible: continuar con registro local firmado y reconciliar después; sin evidencia no se declara recuperación.
- Regreso a producción: solo con aprobación, comprobación de que los datos no divergieron y plan de reversión.

## Riesgo residual y límites

- **Completitud del grafo:** una dependencia no declarada (por ejemplo un servicio de nombres) rompe el orden; se descubre solo ejercitando.
- **Valores:** RTO, RPO y frecuencia de ejercicios son hipótesis de laboratorio; los fija el dueño del servicio con base en un análisis de impacto (BIA).
- **Marcos:** NIST SP 800-53 se contrastó contra el catálogo OSCAL 5.2.0 (CP-2, CP-4, CP-9, CP-10). OWASP no aplica: el patrón no es una API ni una aplicación.
- **Alcance:** no cubre el incidente que causó el desastre; si fue un ataque, la restauración puede reintroducir al atacante.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar dependencias del servicio y declarar el grafo por capas, en control de versiones.
2. Definir RTO y RPO con el dueño del servicio y su análisis de impacto.
3. Verificar la integridad de las copias de forma periódica, no solo al usarlas.
4. Montar un entorno alterno aislado, sin credenciales de producción.
5. Ensayar la restauración completa y medir; corregir el grafo con lo que falle.
6. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-34 Rev.1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final): guía de planificación de contingencia. Correspondencia temática, sin contrastar el texto.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-2 (prioridades de restauración), CP-4 (pruebas del plan), CP-9(1) (integridad de copias), CP-10 (recuperación a un estado conocido). Existencia y tema contrastados con el catálogo OSCAL 5.2.0.

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
