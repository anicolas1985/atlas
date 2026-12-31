# Ejercicio defensivo con reglas de alcance

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Gobierna un ejercicio de seguridad ofensiva autorizado: alcance, autorización, reglas de actuación, parada de emergencia, evidencia y cierre; no describe técnicas de ataque.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Autorización, alcance, reglas de actuación, comunicación, detención, tratamiento de la evidencia y cierre de un ejercicio de pruebas de seguridad |
| Alcance ampliado (versión 0.2) | Reglas de enfrentamiento firmadas, cambios del alcance con aprobación escrita de la autoridad, aprobaciones de un solo uso y con vencimiento, reanudación tras una parada solo con aprobación, notificación de hallazgos críticos por un canal cifrado y dentro de un plazo, retención de la evidencia, limpieza verificada por una persona ajena al equipo y registro del ejercicio con nueve campos y sin credenciales ni datos personales |
| Fuera de alcance | Técnicas y herramientas concretas de ataque, programas de recompensas y respuesta a incidentes reales |
| Fuera de alcance ampliado (versión 0.2) | Ejecutar cualquier acción ofensiva, escaneo o ataque, incluso dentro de las pruebas del patrón; la prueba encubierta o sin aviso a la defensa; el diseño de escenarios y la inteligencia de amenazas; la validez legal de la autorización y de los contratos; los sistemas, las herramientas del equipo y el repositorio de evidencia reales |

## Aplicabilidad

**Úsalo cuando:** la organización contrata o realiza pruebas de intrusión o ejercicios de equipo rojo y necesita que sean autorizados, acotados, seguros para el negocio y útiles para la defensa.

**No lo uses (o adáptalo) cuando:** se trata de un incidente real (otro proceso), o de un escaneo automatizado rutinario ya cubierto por el programa de vulnerabilidades.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo externo prueba el portal de clientes un viernes. Sin límites claros, un escaneo agresivo tumba la base de datos; sin una persona de contacto, el SOC lo trata como un ataque real y bloquea a media empresa; y al final del ejercicio quedan cuentas de prueba y datos copiados en el portátil del proveedor.

**La idea.** Nada empieza sin una autorización escrita con alcance, ventana, reglas de actuación y contactos. Hay una parada de emergencia que cualquiera puede activar y que solo la autoridad levanta, un cambio del alcance exige una aprobación nueva, la evidencia se trata como dato sensible y el ejercicio termina con limpieza verificada, informe y lecciones para la defensa.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se solicita y se autoriza**

El patrocinador pide; la autoridad aprueba alcance, ventana y reglas.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GOB["Gobierno del ejercicio<br/>&nbsp;"]
  P(["🧑‍💼 Patrocinador"])
  A{{"✅ Autoridad de aprobación"}}
  ROE[/"📜 Reglas de enfrentamiento firmadas<br/>alcance, ventana y prohibiciones"/]
 end
 subgraph EQP["Equipo del ejercicio<br/>&nbsp;"]
  E["🧑‍💻 Equipo del ejercicio<br/>reglas de actuación"]
 end
 P -->|"F01 · solicitud del ejercicio"| A
 A -->|"F02 · autorización y reglas de actuación 🔒"| E
 A -->|"F07 · firma y cambios de las reglas 🔒"| ROE
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EQP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Patrocinador → Autoridad de aprobación | Solicitud | objetivo, alcance, ventana | 🔒 interno | Sin alcance escrito no hay ejercicio |
| F02 | Autoridad de aprobación → Equipo del ejercicio | Autorización | reglas, límites | 🔒 interno | Se firma antes de actuar |
| F07 | Autoridad de aprobación → Reglas de enfrentamiento firmadas | Reglas firmadas | alcance, ventana, aprobación, versión | 🔒 interno | Un cambio posterior a la firma exige una aprobación escrita de la autoridad, de un solo uso y vigente. |

**2. Se ejecuta dentro del alcance**

Se avisa a la defensa y se actúa solo sobre sistemas en alcance, con parada disponible.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph EQP["Equipo del ejercicio<br/>&nbsp;"]
  E["🧑‍💻 Equipo del ejercicio<br/>reglas de actuación"]
 end
 subgraph DEF["Defensa<br/>&nbsp;"]
  D(["🛡️ SOC y contactos de parada"])
  CON(["📞 Contacto de parada<br/>disponible en la ventana"])
 end
 subgraph ALC["Alcance autorizado<br/>&nbsp;"]
  S["🎯 Sistemas en alcance"]
 end
 E -->|"F03 · aviso de inicio y parada"| D
 CON -->|"F08 · parada y reanudación"| E
 E -->|"F04 · actividad dentro del alcance 🔒"| S
 style EQP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DEF fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 style ALC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F03 | Equipo del ejercicio → SOC y contactos de parada | Aviso | ventana, contactos | 🔒 interno | La parada tiene precedencia |
| F08 | Contacto de parada → Equipo del ejercicio | Orden de parada | ejercicio, orden, aprobación de reanudación | 🔒 interno | La parada se aplica de inmediato y la reanudación exige la aprobación de la autoridad. |
| F04 | Equipo del ejercicio → Sistemas en alcance | Actividad | objetivo, acciones | 🔒 sistemas de negocio | Fuera de alcance, se detiene |

**3. Se registra y se aprende**

Toda evidencia se protege; el informe vuelve al patrocinador.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GOB["Gobierno del ejercicio<br/>&nbsp;"]
  P(["🧑‍💼 Patrocinador"])
  A{{"✅ Autoridad de aprobación"}}
 end
 subgraph EQP["Equipo del ejercicio<br/>&nbsp;"]
  E["🧑‍💻 Equipo del ejercicio<br/>reglas de actuación"]
 end
 subgraph EVI["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro y evidencia")]
 end
 E -->|"F09 · hallazgo crítico 🔒"| P
 E -.->|"F05 · evidencia protegida 🔒"| L
 A -.->|"F10 · aprobaciones y decisiones registradas"| L
 E -->|"F06 · informe y lecciones"| P
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EQP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style EVI fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Equipo del ejercicio → Patrocinador | Notificación | hallazgo, gravedad, plazo | 🔒 evidencia sensible | Se notifica en el plazo acordado y por un canal cifrado, sin esperar al informe. |
| F05 | Equipo del ejercicio → Registro y evidencia | Registro | acciones, resultados | 🔒 evidencia sensible | Evidencia con hash |
| F10 | Autoridad de aprobación → Registro y evidencia | Registro de decisiones | timestamp, exercise_id, actor_role, action_class, target_ref, in_scope, decision, reason_code, correlation_id | 🔒 interno | El registro lleva los nueve campos y no lleva credenciales ni contenido de datos personales. |
| F06 | Equipo del ejercicio → Patrocinador | Informe | hallazgos, lecciones | 🔒 interno | Sin datos sensibles innecesarios |

_Zonas: 🟦 Identidad · 🟧 Borde · ⬜ Observabilidad · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 actor n_P as 🧑‍💼 Patrocinador
 participant n_A as ✅ Autoridad de aprobación
 participant n_ROE as 📜 Reglas de enfrentamiento firmadas<br/>alcance, ventana y prohibiciones
 participant n_E as 🧑‍💻 Equipo del ejercicio<br/>reglas de actuación
 actor n_D as 🛡️ SOC y contactos de parada
 actor n_CON as 📞 Contacto de parada<br/>disponible en la ventana
 participant n_S as 🎯 Sistemas en alcance
 participant n_L as 🗄️ Registro y evidencia
 rect rgb(224,242,254)
 Note over n_P,n_E: 1. Se solicita y se autoriza
 n_P->>n_A: F01 · solicitud del ejercicio
 n_A->>n_E: F02 · autorización y reglas de actuación 🔒
 n_A->>n_ROE: F07 · firma y cambios de las reglas 🔒
 end
 rect rgb(236,253,245)
 Note over n_E,n_S: 2. Se ejecuta dentro del alcance
 n_E->>n_D: F03 · aviso de inicio y parada
 n_CON->>n_E: F08 · parada y reanudación
 n_E->>n_S: F04 · actividad dentro del alcance 🔒
 end
 rect rgb(255,244,229)
 Note over n_P,n_L: 3. Se registra y se aprende
 n_E->>n_P: F09 · hallazgo crítico 🔒
 n_E-->>n_L: F05 · evidencia protegida 🔒
 n_A-->>n_L: F10 · aprobaciones y decisiones registradas
 n_E->>n_P: F06 · informe y lecciones
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un ejercicio

El patrocinador pide el ejercicio con objetivo, alcance y ventana (F01). La autoridad de aprobación, ajena al equipo, lo aprueba por escrito y firma las reglas de enfrentamiento (F07); sin autorización escrita no se crea el ejercicio (V01, V03). Los cambios posteriores del alcance exigen una aprobación escrita de la autoridad, de un solo uso y vigente (V13). El equipo recibe las reglas (F02) y el SOC recibe el aviso con la ventana y los orígenes del equipo (F03, V04). El equipo actúa solo sobre sistemas de la lista, dentro de la ventana y sin las acciones prohibidas (F04, V02, V05); fuera de eso, la acción se rechaza y se registra. Quien tiene el contacto de parada puede detener el ejercicio y el equipo no lo reanuda sin la aprobación de la autoridad (F08, V04, V09). Un hallazgo crítico se notifica al patrocinador por un canal cifrado y dentro del plazo (F09, V12). La evidencia se guarda cifrada, con acceso restringido y retención (F05, V06, V08), y cada acción y cada decisión dejan un registro de nueve campos sin credenciales ni datos personales (F10, V10, V11). El cierre exige retirar las cuentas de prueba y una verificación ajena al equipo; el informe vuelve al patrocinador (F06, V07).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Autorizar por escrito"]
  direction TB
  sp1[" "]:::sep
  c1_1["Autorización escrita"]:::ctl
  c1_2["Autoridad independiente"]:::ctl
  c1_3["Cambios del alcance con aprobación escrita"]:::ctl
  c1_4["Aprobación de un solo uso y con vencimiento"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Acotar el alcance"]
  direction TB
  sp2[" "]:::sep
  c2_1["Alcance explícito"]:::ctl
  c2_2["Ventana de tiempo"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Reglas y parada"]
  direction TB
  sp3[" "]:::sep
  c3_1["Acciones prohibidas"]:::ctl
  c3_2["Parada de emergencia"]:::ctl
  c3_3["Reanudación con aprobación"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Avisar a la defensa"]
  direction TB
  sp4[" "]:::sep
  c4_1["Aviso previo a la defensa"]:::ctl
  c4_2["Notificación de hallazgos críticos"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Proteger la evidencia y cerrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Evidencia protegida"]:::ctl
  c5_2["Retención de la evidencia"]:::ctl
  c5_3["Limpieza verificada"]:::ctl
  c5_4["Datos excluidos del registro"]:::ctl
  c5_5["Campos del registro del ejercicio"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3 ~~~ c5_4 ~~~ c5_5
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c5_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v11" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Pruebas sin autorización"]:::amen
  g1_2["Actividad fuera del alcance"]:::amen
  g1_3["Aprobación por la misma persona que ejecuta"]:::amen
  g1_4["Se amplía el alcance firmado sin aprobación"]:::amen
  g1_5["Una aprobación usada o vencida se reutiliza para otro cambio"]:::amen
  g1_6["El SOC trata el ejercicio como un incidente real"]:::amen
  g1_7["El equipo sigue actuando tras la orden de parada"]:::amen
  g1_8["El equipo reanuda por su cuenta tras una parada"]:::amen
  g1_9["Una prueba agresiva interrumpe un servicio"]:::amen
  g1_10["Una acción se dirige a un sistema fuera de la lista"]:::amen
  g1_11["El detalle de un hallazgo crítico viaja por un canal que lo expone"]:::amen
  g1_12["El hallazgo crítico llega tarde a quien debe actuar"]:::amen
  g1_13["La evidencia, con datos reales, se filtra o queda en equipos del proveedor"]:::amen
  g1_14["La evidencia se conserva más allá de lo necesario"]:::amen
  g1_15["No se distingue lo que hizo el equipo de lo que haría un adversario ni qué se autorizó"]:::amen
  g1_16["El registro guarda credenciales o contenido de datos personales"]:::amen
  g1_17["Cuentas de prueba y accesos que quedan tras el ejercicio"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16 ~~~ g1_17
 end
 subgraph G2["Fundamentos (NIST SP 800-115 y SP 800-53 contrastados con su texto; PTES sin leer)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CA-8"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AU-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-11"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_17 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Autorizar por escrito** — _¿Quién autoriza, con qué alcance y por cuánto tiempo?_<br>Si falla: pruebas sin respaldo o sin límites.
- **2 · Acotar el alcance** — _¿Qué sistemas entran y qué queda fuera?_<br>Si falla: se toca lo que no se debía.
- **3 · Reglas y parada** — _¿Qué está prohibido y quién puede detenerlo todo?_<br>Si falla: una prueba agresiva interrumpe el negocio.
- **4 · Avisar a la defensa** — _¿La defensa sabe qué esperar?_<br>Si falla: el ejercicio se trata como un incidente real.
- **5 · Proteger la evidencia y cerrar** — _¿Dónde queda la evidencia y se limpió todo?_<br>Si falla: datos sensibles y cuentas de prueba quedan abiertos.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Autorizar por escrito | Autorización escrita | [Validacion.md#v01](Validacion.md#v01) |
|  | Autoridad independiente | [Validacion.md#v03](Validacion.md#v03) |
|  | Cambios del alcance con aprobación escrita | [Validacion.md#v13](Validacion.md#v13) |
|  | Aprobación de un solo uso y con vencimiento | [Validacion.md#v13](Validacion.md#v13) |
| 2 · Acotar el alcance | Alcance explícito | [Validacion.md#v02](Validacion.md#v02) |
|  | Ventana de tiempo | [Validacion.md#v05](Validacion.md#v05) |
| 3 · Reglas y parada | Acciones prohibidas | [Validacion.md#v05](Validacion.md#v05) |
|  | Parada de emergencia | [Validacion.md#v04](Validacion.md#v04) |
|  | Reanudación con aprobación | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Avisar a la defensa | Aviso previo a la defensa | [Validacion.md#v04](Validacion.md#v04) |
|  | Notificación de hallazgos críticos | [Validacion.md#v12](Validacion.md#v12) |
| 5 · Proteger la evidencia y cerrar | Evidencia protegida | [Validacion.md#v06](Validacion.md#v06) |
|  | Retención de la evidencia | [Validacion.md#v08](Validacion.md#v08) |
|  | Limpieza verificada | [Validacion.md#v07](Validacion.md#v07) |
|  | Datos excluidos del registro | [Validacion.md#v10](Validacion.md#v10) |
|  | Campos del registro del ejercicio | [Validacion.md#v11](Validacion.md#v11) |

**Riesgos cubiertos:** [Pruebas sin autorización](Validacion.md#v01) · [Actividad fuera del alcance](Validacion.md#v02) · [Aprobación por la misma persona que ejecuta](Validacion.md#v03) · [Se amplía el alcance firmado sin aprobación](Validacion.md#v13) · [Una aprobación usada o vencida se reutiliza para otro cambio](Validacion.md#v13) · [El SOC trata el ejercicio como un incidente real](Validacion.md#v04) · [El equipo sigue actuando tras la orden de parada](Validacion.md#v04) · [El equipo reanuda por su cuenta tras una parada](Validacion.md#v09) · [Una prueba agresiva interrumpe un servicio](Validacion.md#v05) · [Una acción se dirige a un sistema fuera de la lista](Validacion.md#v02) · [El detalle de un hallazgo crítico viaja por un canal que lo expone](Validacion.md#v12) · [El hallazgo crítico llega tarde a quien debe actuar](Validacion.md#v12) · [La evidencia, con datos reales, se filtra o queda en equipos del proveedor](Validacion.md#v06) · [La evidencia se conserva más allá de lo necesario](Validacion.md#v08) · [No se distingue lo que hizo el equipo de lo que haría un adversario ni qué se autorizó](Validacion.md#v11) · [El registro guarda credenciales o contenido de datos personales](Validacion.md#v10) · [Cuentas de prueba y accesos que quedan tras el ejercicio](Validacion.md#v07)

**Fundamentos (NIST SP 800-115 y SP 800-53 contrastados con su texto; PTES sin leer):** [NIST SP 800-53 Rev.5 · CA-8](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Pruebas sin autorización | Autorización escrita obligatoria | Autorización escrita | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Actividad fuera del alcance | Alcance explícito y fuera de alcance denegado | Alcance explícito | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | T · Manipulación | Aprobación por la misma persona que ejecuta | Autoridad independiente del equipo | Autoridad independiente | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Se amplía el alcance firmado sin aprobación | Exigir una aprobación escrita de la autoridad para cambiar el alcance | Cambios del alcance con aprobación escrita | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | Una aprobación usada o vencida se reutiliza para otro cambio | La aprobación sirve una vez y vence | Aprobación de un solo uso y con vencimiento | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F03 | D · Denegación de servicio | El SOC trata el ejercicio como un incidente real | Aviso previo y contacto de parada | Aviso previo a la defensa; Parada de emergencia | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | El equipo sigue actuando tras la orden de parada | La parada tiene precedencia sobre cualquier otra actividad | Parada de emergencia | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | El equipo reanuda por su cuenta tras una parada | Reanudar solo con la aprobación de la autoridad | Reanudación con aprobación | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F04 | D · Denegación de servicio | Una prueba agresiva interrumpe un servicio | Acciones prohibidas y ventana acotada | Acciones prohibidas; Ventana de tiempo | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F04 | E · Elevación de privilegios | Una acción se dirige a un sistema fuera de la lista | Verificar el objetivo contra el alcance antes de actuar y denegar lo que no figura | Alcance explícito | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F09 | I · Divulgación de información | El detalle de un hallazgo crítico viaja por un canal que lo expone | Notificar solo por un canal cifrado | Notificación de hallazgos críticos | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F09 | D · Denegación de servicio | El hallazgo crítico llega tarde a quien debe actuar | Plazo de notificación con alerta si se supera | Notificación de hallazgos críticos | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | La evidencia, con datos reales, se filtra o queda en equipos del proveedor | Evidencia cifrada, acceso restringido, retención y limpieza | Evidencia protegida | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | Quedan accesos y datos del ejercicio abiertos. | Limpieza verificada | Limpieza verificada | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | La evidencia se conserva más allá de lo necesario | Eliminar la evidencia al vencer la retención y dejar constancia | Retención de la evidencia | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F10 | R · Repudio | No se distingue lo que hizo el equipo de lo que haría un adversario ni qué se autorizó | Un registro con los nueve campos de cada acción y de cada decisión | Campos del registro del ejercicio | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F10 | I · Divulgación de información | El registro guarda credenciales o contenido de datos personales | Excluir credenciales y datos personales del registro | Datos excluidos del registro | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F06 | R · Repudio | Cuentas de prueba y accesos que quedan tras el ejercicio | Limpieza verificada en el cierre | Limpieza verificada | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Pruebas sin autorización, actividad fuera del alcance, el equipo que sigue o reanuda tras una parada (F01, F02, F04, F08) son elevación de privilegios: se actúa más allá de lo autorizado. El alcance que se amplía sin aprobación, la aprobación reutilizada y la aprobación del propio equipo (F07, F02) afectan la integridad de la autorización, es decir manipulación. La evidencia, el hallazgo y el registro con datos sensibles (F05, F09, F10) son divulgación. Las pruebas agresivas (F04) son denegación de servicio sobre el negocio. «No se sabe qué hizo el equipo ni qué se autorizó» (F10) es repudio.

**Riesgos de proceso.** Varias filas no encajan del todo en la categoría STRIDE con que se etiquetan y se declaran aquí como riesgos de gobierno del ejercicio, no como ataques: la fila T de F02 (aprobación por la misma persona que ejecuta) y las filas T de F07 (alcance ampliado sin aprobación y aprobación reutilizada), que son defectos del proceso de aprobación; la fila D de F03 (el SOC trata el ejercicio como incidente real), que es una confusión operativa y no una denegación de servicio en sentido estricto; la fila D de F09 (hallazgo tardío); la fila I de F05 sobre retención excesiva, que es un exceso de conservación más que una filtración; y la fila R de F06 (cuentas de prueba que quedan), que es un resto del ejercicio y no un repudio. Se mantienen con esa etiqueta porque cada una tiene mitigación, parámetro y caso.

**Filas conservadas, reasignadas y nuevas.** Se conservan las seis filas originales (F01 E con V01; F02 E con V02 y T con V03; F03 D con V04; F04 D con V05; F05 I con V06; F06 R con V07) y sus parámetros. La fila de F05 sobre «Retención de la evidencia» (V08) se añade porque el parámetro existía sin una amenaza que lo probara. Son nuevas las demás filas, los flujos F07, F08, F09 y F10 y los nodos «Reglas de enfrentamiento firmadas» y «Contacto de parada».

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Patrocinador → Autoridad de aprobación | Solicitud | objetivo, alcance, ventana | 🔒 interno | Sin alcance escrito no hay ejercicio |
| F02 | Autoridad de aprobación → Equipo del ejercicio | Autorización | reglas, límites | 🔒 interno | Se firma antes de actuar |
| F07 | Autoridad de aprobación → Reglas de enfrentamiento firmadas | Reglas firmadas | alcance, ventana, aprobación, versión | 🔒 interno | Un cambio posterior a la firma exige una aprobación escrita de la autoridad, de un solo uso y vigente. |
| F03 | Equipo del ejercicio → SOC y contactos de parada | Aviso | ventana, contactos | 🔒 interno | La parada tiene precedencia |
| F08 | Contacto de parada → Equipo del ejercicio | Orden de parada | ejercicio, orden, aprobación de reanudación | 🔒 interno | La parada se aplica de inmediato y la reanudación exige la aprobación de la autoridad. |
| F04 | Equipo del ejercicio → Sistemas en alcance | Actividad | objetivo, acciones | 🔒 sistemas de negocio | Fuera de alcance, se detiene |
| F09 | Equipo del ejercicio → Patrocinador | Notificación | hallazgo, gravedad, plazo | 🔒 evidencia sensible | Se notifica en el plazo acordado y por un canal cifrado, sin esperar al informe. |
| F05 | Equipo del ejercicio → Registro y evidencia | Registro | acciones, resultados | 🔒 evidencia sensible | Evidencia con hash |
| F10 | Autoridad de aprobación → Registro y evidencia | Registro de decisiones | timestamp, exercise_id, actor_role, action_class, target_ref, in_scope, decision, reason_code, correlation_id | 🔒 interno | El registro lleva los nueve campos y no lleva credenciales ni contenido de datos personales. |
| F06 | Equipo del ejercicio → Patrocinador | Informe | hallazgos, lecciones | 🔒 interno | Sin datos sensibles innecesarios |
<!-- /atlas:interfaces -->

Ejemplo sintético de la ficha de reglas de actuación (los valores son ficticios):

```json
{"exercise_id": "ex-001", "scope": ["portal-clientes (preproduccion)"], "window": "2026-12-05T09:00Z/2026-12-05T17:00Z", "authorized_by": "<rol-redacted>", "stop_contact": "<contacto-redacted>"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Autorización escrita | `obligatoria` | Autorización y alcance | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.5: el plan de evaluación responde quién está autorizado para evaluar y qué sistemas y redes están autorizados; si la organización no controla parte de la red, el dueño de esa red normalmente también debe consentir por escrito, y al firmar el plan todas las partes reconocen y aprueban la evaluación (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: elaborar un plan de evaluación de controles que describa su alcance y asegurar que lo revise y apruebe el responsable de autorizar o su delegado antes de evaluar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Alcance explícito | `lista de sistemas` | Autorización y alcance | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.5: el plan debería identificar los sistemas autorizados, por ejemplo por direcciones IP o rangos, y listar los sistemas que no están autorizados, como mínimo por dirección IP y preferiblemente por nombre (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.5: el plan de evaluación responde quién está autorizado para evaluar y qué sistemas y redes están autorizados; si la organización no controla parte de la red, el dueño de esa red normalmente también debe consentir por escrito, y al firmar el plan todas las partes reconocen y aprueban la evaluación (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Autoridad independiente | `requerida` | Autorización y alcance | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: elaborar un plan de evaluación de controles que describa su alcance y asegurar que lo revise y apruebe el responsable de autorizar o su delegado antes de evaluar (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8 (guía): todas las partes acuerdan las reglas de enfrentamiento antes de comenzar los escenarios de prueba de penetración; la guía añade que los riesgos guían el nivel de independencia del personal que prueba (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Ventana de tiempo | `máximo 14 días` | Reglas y comunicación | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.1: la coordinación ayuda a que la evaluación no ocurra durante actualizaciones u otros momentos en que cambia la seguridad del sistema, por ejemplo en ventanas de mantenimiento o de baja utilización (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.5: el plan de evaluación responde quién está autorizado para evaluar y qué sistemas y redes están autorizados; si la organización no controla parte de la red, el dueño de esa red normalmente también debe consentir por escrito, y al firmar el plan todas las partes reconocen y aprueban la evaluación (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Acciones prohibidas | `denegación de servicio y exfiltración más allá de la prueba` | Reglas y comunicación | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.5: el plan debería indicar de forma explícita las actividades prohibidas, de modo que no quede margen de interpretación (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §2.3: cuando una prueba interactúa con un sistema puede haber paradas inesperadas y condiciones de denegación de servicio; excluir las pruebas que se sabe que las causan puede reducir esos impactos (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.3: si es probable que una técnica cause una denegación de servicio, probablemente debería usarse contra un sistema que no sea de producción (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Aviso previo a la defensa | `antes del inicio` | Reglas y comunicación | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.1: la coordinación ayuda a que la evaluación no ocurra durante actualizaciones u otros momentos en que cambia la seguridad del sistema, por ejemplo en ventanas de mantenimiento o de baja utilización (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.5: el plan debería identificar las direcciones IP desde las que se evalúa, para que los administradores distingan los ataques de prueba de los ataques maliciosos reales, y debería definir cómo se tratará la actividad de prueba detectada cuando la prueba es encubierta o no anunciada (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §2.4.2: la prueba encubierta se hace sin conocimiento del personal de TI, pero con el pleno conocimiento y permiso de la alta dirección, y algunas organizaciones designan a un tercero de confianza que evita que se inicien medidas de respuesta sin verificar el origen de la actividad (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Parada de emergencia | `habilitada` | Reglas y comunicación | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.2: si se detecta un incidente durante la evaluación, se recomienda que los evaluadores dejen de evaluar los sistemas implicados mientras la organización responde (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.5: el plan de evaluación responde quién está autorizado para evaluar y qué sistemas y redes están autorizados; si la organización no controla parte de la red, el dueño de esa red normalmente también debe consentir por escrito, y al firmar el plan todas las partes reconocen y aprueban la evaluación (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Evidencia protegida | `cifrada y con acceso restringido` | Evidencia y cierre | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.4.2: los datos sensibles de la evaluación se almacenan aislados física o lógicamente de los recursos de la red diaria, con acceso limitado a quienes lo necesitan y cifrados; si la retención no está definida por la organización, se especifica en el plan o en las reglas de enfrentamiento (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.4.3: las reglas de enfrentamiento deberían tratar los requisitos y el proceso para transmitir información sensible del sistema por una red; entre los métodos seguros está cifrar los archivos o los canales de comunicación (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8 (guía): la prueba de penetración puede exponer a quienes la realizan información protegida por leyes o reglamentos, y las reglas de enfrentamiento, los contratos u otros mecanismos pueden comunicar cómo protegerla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Retención de la evidencia | `180 días` | Evidencia y cierre | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.4.2: los datos sensibles de la evaluación se almacenan aislados física o lógicamente de los recursos de la red diaria, con acceso limitado a quienes lo necesitan y cifrados; si la retención no está definida por la organización, se especifica en el plan o en las reglas de enfrentamiento (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-11: retener los registros de auditoría el tiempo definido para apoyar investigaciones posteriores de incidentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Limpieza verificada | `obligatoria` | Evidencia y cierre | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.4.2: si se instalan herramientas en un sistema del cliente, el equipo debería asegurarse de retirarlas, junto con los archivos que generen, al terminar la prueba (contrastada con el texto del documento, leído el 2026-12-27; apoyo parcial: trata de herramientas y archivos, no de cuentas de prueba); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.4.4: cuando los datos de la evaluación ya no se necesitan, los sistemas, documentos y medios se sanean; si una organización prohíbe a los evaluadores externos acceder a los datos tras el informe final, una persona calificada de la organización evaluada debería verificar el saneamiento (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Reanudación con aprobación | `aprobación de la autoridad` | Reglas y comunicación | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.1: ante un incidente se recomienda que las actividades cesen hasta que se atienda y se dé a los evaluadores la aprobación para reanudar según el plan o las reglas de enfrentamiento (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.2: el plan o las reglas de enfrentamiento se siguen salvo que se obtenga un permiso específico para desviarse, normalmente por escrito, del firmante original o de quien esté al mando (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V09 |
| Datos excluidos del registro | `credenciales y datos personales` | Registro del ejercicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.4.1: el registro de actividades de los evaluadores da una pista de auditoría y permite distinguir sus acciones de las de adversarios reales, e incluye como mínimo fecha y hora, nombre del evaluador, identificador del sistema de evaluación y del sistema objetivo, herramienta, comando y comentarios (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8 (guía): la prueba de penetración puede exponer a quienes la realizan información protegida por leyes o reglamentos, y las reglas de enfrentamiento, los contratos u otros mecanismos pueden comunicar cómo protegerla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Campos del registro del ejercicio | `nueve campos` | Registro del ejercicio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-2: identificar los tipos de eventos que el sistema puede registrar, especificar los que se registran y justificar que bastan para investigaciones posteriores de incidentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.4.1: el registro de actividades de los evaluadores da una pista de auditoría y permite distinguir sus acciones de las de adversarios reales, e incluye como mínimo fecha y hora, nombre del evaluador, identificador del sistema de evaluación y del sistema objetivo, herramienta, comando y comentarios (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Notificación de hallazgos críticos | `4 h por canal cifrado` | Reglas y comunicación | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.1: la coordinación adecuada ayuda a que el CIO, el CISO y el ISSO queden informados de las vulnerabilidades críticas de alto impacto tan pronto como se descubren, según la coordinación previa (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.4.3: las reglas de enfrentamiento deberían tratar los requisitos y el proceso para transmitir información sensible del sistema por una red; entre los métodos seguros está cifrar los archivos o los canales de comunicación (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Cambios del alcance con aprobación escrita | `aprobación escrita del firmante` | Autorización y alcance | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §7.2: el plan o las reglas de enfrentamiento se siguen salvo que se obtenga un permiso específico para desviarse, normalmente por escrito, del firmante original o de quien esté al mando (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · §6.5: el plan de evaluación responde quién está autorizado para evaluar y qué sistemas y redes están autorizados; si la organización no controla parte de la red, el dueño de esa red normalmente también debe consentir por escrito, y al firmar el plan todas las partes reconocen y aprueban la evaluación (contrastada con el texto del documento, leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Aprobación de un solo uso y con vencimiento | `un uso y 3600 s (laboratorio)` | Autorización y alcance | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para CA-2, CA-8, AU-2, AU-3, AU-11 y AU-12. Se extrajo el texto del PDF de NIST SP 800-115 (2008) y se leyeron los pasajes citados (§2.3, §2.4.2, §6.3, §6.4.2, §6.5, §7.1, §7.2 y §7.4); el estado vigente de SP 800-115 no se verificó. No se leyó el PTES ni SP 800-61. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Autorización escrita | SP 800-115 §6.5 dice que el plan responde quién está autorizado y qué sistemas lo están, que el dueño de una red ajena consiente por escrito y que al firmar el plan todas las partes aprueban la evaluación; CA-2 pide que el responsable de autorizar apruebe el plan antes de evaluar. **Parcial:** la validez legal de la autorización depende de la jurisdicción y no se evaluó |
| Alcance explícito | §6.5 pide listar los sistemas autorizados, por IP o rango, y los no autorizados, como mínimo por IP. **Parcial:** que lo no listado quede denegado por defecto es criterio del patrón |
| Autoridad independiente | CA-2 pide que apruebe el responsable de autorizar o su delegado; CA-8 dice que los riesgos guían el nivel de independencia de quienes prueban. **Hipótesis:** que quien aprueba no sea del equipo que ejecuta es criterio del patrón; ninguna fuente lo dice así |
| Ventana de tiempo | §7.1 pide que la evaluación no coincida con actualizaciones y sugiere ventanas de mantenimiento o de baja utilización. **Hipótesis (valor):** los 14 días son del laboratorio; SP 800-115 no fija un máximo |
| Acciones prohibidas | §6.5 pide indicar de forma explícita las actividades prohibidas; §2.3 sugiere excluir las pruebas que se sabe que causan denegación de servicio; §6.3 sugiere hacerlas en un sistema que no sea de producción. **Hipótesis:** la lista concreta de tres acciones es del patrón |
| Aviso previo a la defensa | §7.1 pide que las partes interesadas conozcan el calendario y los impactos; §6.5 pide identificar las IP del equipo para distinguir sus pruebas de ataques reales; §2.4.2 describe la prueba encubierta, que el modelo no cubre. **Hipótesis:** que la defensa conozca ventana y orígenes antes de empezar es criterio del patrón en el ejercicio con aviso |
| Parada de emergencia | §7.2 recomienda que los evaluadores dejen de evaluar los sistemas implicados ante un incidente; §6.5 pide definir qué ocurre ante un incidente. **Hipótesis:** una parada general a cargo de un contacto designado es del patrón |
| Evidencia protegida | §7.4.2 pide almacenar los datos sensibles aislados, con acceso limitado y cifrados; §7.4.3 pide fijar cómo se transmiten; CA-8 dice que las reglas de enfrentamiento pueden comunicar cómo proteger la información protegida a la que accede quien prueba. Contraste completo del texto citado |
| Retención de la evidencia | §7.4.2 dice que si la organización no fija la retención se especifica en el plan; AU-11 pide retener los registros para investigar incidentes. **Hipótesis (valor):** los 180 días son del laboratorio |
| Limpieza verificada | §6.4.2 pide retirar herramientas y archivos generados; §7.4.4 pide sanear los datos y que una persona de la organización evaluada verifique el saneamiento cuando el evaluador externo no puede conservar datos. **Hipótesis:** retirar las cuentas de prueba y que verifique una persona ajena al equipo son del patrón |
| Reanudación con aprobación | §7.1 pide que las actividades cesen ante un incidente hasta que se dé aprobación para reanudar; §7.2 pide permiso específico, normalmente por escrito, para desviarse del plan. **Parcial:** ninguna dice quién da esa aprobación; que sea la autoridad y no el equipo es criterio del patrón |
| Datos excluidos del registro | AU-3 dice qué contiene un registro; §7.4.1 describe el registro de actividades de los evaluadores; CA-8 trata de la información protegida a la que accede quien prueba. **Hipótesis:** excluir credenciales y datos personales del registro es del patrón |
| Campos del registro del ejercicio | AU-2, AU-3 y AU-12 tratan de qué eventos registrar y qué contiene el registro; §7.4.1 lista como mínimo fecha y hora, evaluador, identificadores del sistema de evaluación y del objetivo, herramienta, comando y comentarios. **Hipótesis (valor):** los nueve campos son del patrón y difieren de la lista de §7.4.1 |
| Notificación de hallazgos críticos | §7.1 pide informar al CIO, al CISO y al ISSO de las vulnerabilidades críticas de alto impacto tan pronto como se descubren; §7.4.3 trata de la transmisión cifrada. **Hipótesis (valor):** las 4 h son del laboratorio |
| Cambios del alcance con aprobación escrita | §7.2 pide un permiso específico, normalmente por escrito, del firmante original o de quien esté al mando, para desviarse del plan; §6.5 pide que el dueño de una red ajena también consienta por escrito. Contraste completo del texto citado |
| Aprobación de un solo uso y con vencimiento | **Hipótesis sin cita:** ninguna fuente leída exige que una aprobación sirva una sola vez ni fija su vencimiento; los 3600 s son del laboratorio |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Autorización escrita | `obligatoria` | ningún ejercicio sin una autorización escrita y firmada; su validez legal la revisa el responsable competente | Pruebas sin respaldo con consecuencias legales y operativas. | Retrasa pruebas urgentes; definir un camino ágil pero documentado. | V01 |
| Alcance explícito | `lista de sistemas` | alcance como lista de sistemas, con los excluidos nombrados; lo que no figura está fuera | Se toca un sistema que no se debía. | Un alcance demasiado estrecho limita el valor del ejercicio. SP 800-115 no dice que todo lo no listado deba denegarse: esa regla por defecto es del patrón. | V02 |
| Autoridad independiente | `requerida` | quien aprueba no pertenece al equipo que ejecuta | El equipo se autoriza a sí mismo. | Más coordinación para aprobar. CA-8 trata de la independencia de quienes prueban y CA-2 de que apruebe el responsable de autorizar; ninguna dice que el aprobador sea ajeno al equipo. | V03 |
| Ventana de tiempo | `máximo 14 días` | ventana definida y acotada; fuera de ella no hay actividad; el máximo es criterio de ingeniería (hipótesis) | Actividad sin fin que se confunde con un ataque real. | Una ventana corta puede impedir pruebas profundas. Los 14 días son del laboratorio; SP 800-115 no fija un máximo. | V05 |
| Acciones prohibidas | `denegación de servicio y exfiltración más allá de la prueba` | lista explícita de acciones no permitidas sin aprobación específica | Una prueba agresiva interrumpe el negocio o saca datos reales. | Limita la profundidad de algunas pruebas. La lista concreta (denegación de servicio, ingeniería social sin aprobación, exfiltración más allá de la prueba) es del patrón. | V05 |
| Aviso previo a la defensa | `antes del inicio` | la defensa conoce la ventana y los orígenes esperados del equipo; el nivel de detalle depende del objetivo | El SOC reacciona como ante un incidente real. | Avisar de más reduce el valor de medir la detección: en una prueba encubierta solo la dirección y un contacto de confianza conocen la ventana (SP 800-115 §2.4.2). El modelo cubre el ejercicio con aviso. | V04 |
| Parada de emergencia | `habilitada` | una persona de contacto disponible durante la ventana puede detener el ejercicio y la parada tiene precedencia sobre cualquier otra actividad | No hay forma de detener una actividad que causa daño. | Una parada ágil puede interrumpir pruebas por falsas alarmas. SP 800-115 recomienda dejar de evaluar los sistemas implicados ante un incidente; una parada general a cargo de un contacto es del patrón. | V04 |
| Evidencia protegida | `cifrada y con acceso restringido` | cifrar, restringir el acceso y definir la retención; el plazo lo fija el requisito aplicable (criterio a resolver) | La evidencia con datos reales se filtra. | Retener de más aumenta la exposición; retener de menos impide revisar. | V06 |
| Retención de la evidencia | `180 días` | plazo definido por el responsable según el requisito aplicable; al vencer se elimina y queda constancia (hipótesis) | Se pierde la evidencia antes de la revisión. | Mayor exposición de datos sensibles. Los 180 días son del laboratorio; ninguna fuente fija un plazo. | V08 |
| Limpieza verificada | `obligatoria` | cuentas de prueba, herramientas y datos copiados se retiran y una persona ajena al equipo lo verifica | Quedan accesos y datos del ejercicio abiertos. | Costo de verificar al cierre. Las fuentes tratan de herramientas, archivos y datos; retirar las cuentas de prueba y la verificación por una persona ajena al equipo son del patrón. | V07 |
| Reanudación con aprobación | `aprobación de la autoridad` | tras una parada, el equipo no reanuda hasta que la autoridad, no el equipo, lo apruebe | El equipo reanuda por su cuenta una actividad que se detuvo por un motivo real. | Retrasa la reanudación tras una falsa alarma. SP 800-115 pide la aprobación para reanudar, pero no dice quién debe darla. | V09 |
| Datos excluidos del registro | `credenciales y datos personales` | el registro lleva identificadores, decisión y motivo; nunca credenciales ni contenido de datos personales | El registro del ejercicio se convierte en otra fuente de secretos y de datos personales. | Menos detalle para investigar; se compensa con referencias a la evidencia protegida. Ninguna fuente enumera esa exclusión. | V10 |
| Campos del registro del ejercicio | `nueve campos` | cada acción y cada decisión deja un registro con hora, ejercicio, rol, clase de acción, objetivo, si está en el alcance, decisión, motivo y correlación | No se distinguen las acciones del equipo de las de un adversario real ni se reconstruye qué se autorizó. | Más campos exigen cuidado para no registrar valores sensibles. SP 800-115 lista campos mínimos del registro del evaluador; los nueve campos son criterio del patrón. | V11 |
| Notificación de hallazgos críticos | `4 h por canal cifrado` | un hallazgo crítico se comunica en el plazo acordado a quien corresponde y por un canal cifrado, sin esperar al informe | La organización conoce tarde una vulnerabilidad grave, o el hallazgo viaja por un canal que lo expone. | Un plazo muy corto interrumpe al equipo por hallazgos que no son críticos. Las 4 h son del laboratorio; SP 800-115 pide informar tan pronto como se descubren, sin fijar un plazo en horas. | V12 |
| Cambios del alcance con aprobación escrita | `aprobación escrita del firmante` | ampliar o cambiar el alcance firmado exige una aprobación escrita de la autoridad que lo firmó, no del equipo | El equipo amplía el alcance durante el ejercicio y actúa sobre sistemas que nadie autorizó. | Retrasa ajustes legítimos durante el ejercicio. | V13 |
| Aprobación de un solo uso y con vencimiento | `un uso y 3600 s (laboratorio)` | cada aprobación sirve para un solo cambio o una sola reanudación y vence; una aprobación usada o vencida se rechaza | Una aprobación antigua se reutiliza para un cambio que nadie aprobó. | Un vencimiento corto obliga a repetir la aprobación si el cambio se retrasa. Ninguna fuente leída fija que una aprobación sirva una vez ni su vencimiento. | V13 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Autorización y alcance | [Parámetros del componente](config.yaml) | [Autorización escrita](Validacion.md#v01)<br>[Alcance explícito](Validacion.md#v02)<br>[Autoridad independiente](Validacion.md#v03)<br>[Cambios del alcance con aprobación escrita](Validacion.md#v13)<br>[Aprobación de un solo uso y con vencimiento](Validacion.md#v13) |
| Reglas y comunicación | [Parámetros del componente](config.yaml) | [Ventana de tiempo](Validacion.md#v05)<br>[Acciones prohibidas](Validacion.md#v05)<br>[Aviso previo a la defensa](Validacion.md#v04)<br>[Parada de emergencia](Validacion.md#v04)<br>[Reanudación con aprobación](Validacion.md#v09)<br>[Notificación de hallazgos críticos](Validacion.md#v12) |
| Evidencia y cierre | [Parámetros del componente](config.yaml) | [Evidencia protegida](Validacion.md#v06)<br>[Retención de la evidencia](Validacion.md#v08)<br>[Limpieza verificada](Validacion.md#v07) |
| Registro del ejercicio | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v10)<br>[Campos del registro del ejercicio](Validacion.md#v11) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_ejercicio_simulado.py`](pruebas/test_ejercicio_simulado.py) | Criterio de V01 a V13 contra un motor de gobierno de ejercicio simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con ejercicios, objetivos, cuentas, aprobaciones, hallazgos y evidencia sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. El simulador solo decide si una acción se permitiría: no ejecuta acciones, no escanea, no ataca y no contacta ningún sistema, red ni endpoint real. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Parada de emergencia: cualquier contacto autorizado puede detener el ejercicio; el equipo cesa de inmediato y se informa al patrocinador. Reanudar exige la aprobación de la autoridad.
- Hallazgo crítico en curso: se comunica de inmediato por el canal acordado, sin esperar al informe; pasadas 4 h sin notificar, se genera una alerta.
- Salida del alcance: se detiene, se registra y se evalúa el impacto; no se continúa sin nueva autorización. Ampliar el alcance exige una aprobación escrita de la autoridad.
- Aprobación usada o vencida: se rechaza; hace falta una aprobación nueva.
- Fin de la ventana: la actividad termina y se verifica la limpieza antes del cierre.

## Riesgo residual y límites

- **Autorización:** la validez legal de la autorización depende de cada jurisdicción y contrato; no es asesoría jurídica y debe revisarla el responsable competente. Queda manual (V01).
- **Riesgo operativo:** cualquier prueba puede afectar la disponibilidad; las reglas reducen, no eliminan, ese riesgo.
- **Alcance:** no cubre técnicas de ataque ni la respuesta a incidentes reales. Ninguna prueba del patrón ejecuta una acción ofensiva, escanea ni ataca; el simulador solo decide si una acción se permitiría y todos los objetivos son nombres sintéticos.
- **Prueba encubierta:** el modelo cubre el ejercicio con aviso a la defensa. En una prueba encubierta solo la dirección y un contacto de confianza conocen la ventana (SP 800-115 §2.4.2) y el parámetro «Aviso previo a la defensa» no aplica tal cual; se declara y queda fuera.
- **Valores:** los 14 días de ventana, las 4 h de notificación, los 180 días de retención y los 3600 s de vigencia de la aprobación son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Aprobaciones:** el modelo comprueba que la aprobación exista, no se haya usado, no haya vencido y no sea de un miembro del equipo; que quien aprueba sea quien dice ser queda manual (V09, V13).
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un ejercicio real las cumpla. Quedan manuales la validez legal (V01), que los sistemas reales correspondan al alcance (V02), la independencia real de la autoridad (V03), el contacto y el SOC reales (V04), el bloqueo real de las acciones prohibidas (V05), el cifrado y los permisos reales (V06), la verificación real de la limpieza (V07), la eliminación real (V08), las aprobaciones reales (V09, V13), el registro real (V10, V11) y el canal real de los hallazgos (V12).
- **Supuestos:** hay un patrocinador con autoridad, una persona de contacto disponible durante la ventana y un canal seguro para la evidencia.
- **Dependencia con SOC y con Respuesta a Incidentes:** el aviso a la defensa y la atención de un incidente real durante un ejercicio dependen del SOC (dominio 12 para la respuesta) y de la respuesta a incidentes. Solo se registra; no se editó.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`. Las filas anteriores de `Baseline.md` (`target_scope: lab`, `production_actions: not-authorized` y `stop: immediate`) eran marcadores genéricos que no existían en `config.yaml` ni en ninguna otra parte del patrón, y se retiraron al derivar el archivo de la configuración. Su contenido lo cubren `out_of_scope_default: deny` (lo que no está en la lista no se hace, incluida la producción no listada), `scope_listed_explicitly` y `emergency_stop_enabled` (la parada inmediata).

## Adopción

1. Definir quién puede autorizar ejercicios y con qué criterios de riesgo.
2. Crear una plantilla de autorización con alcance, ventana, reglas, contactos y parada.
3. Definir cómo se avisa al SOC y qué se espera de él, y cómo se aprueban los cambios del alcance y la reanudación.
4. Definir dónde y cuánto tiempo se guarda la evidencia, y quién accede.
5. Acordar el canal y el plazo de notificación de los hallazgos críticos.
6. Hacer un primer ejercicio piloto de bajo riesgo.
7. Ejecutar los casos de `Validacion.md` en el piloto y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final): guía técnica de pruebas y evaluación de seguridad. Se leyeron los pasajes citados del PDF el 2026-12-27 (§2.3, §2.4.2, §6.3, §6.4.2, §6.5, §7.1, §7.2, §7.4 y el Apéndice B, plantilla de reglas de enfrentamiento); el estado vigente (la guía es de 2008) no se verificó.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-2, CA-8, AU-2, AU-3, AU-11 y AU-12. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [PTES](http://www.pentest-standard.org/): fases de un ejercicio de intrusión (pre-engagement). **Fuente no registrada** en `sources.json` y no leída; se conserva como referencia temática sin contrastar.
- [OSA SP-035 Offensive Security Testing](../../../../osa/patterns/sp-035.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-035/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es un equivalente parcial: trata del gobierno y la ejecución de equipo rojo, azul y morado y de pruebas de penetración guiadas por inteligencia de amenazas, mientras que este patrón se limita a la autorización, las reglas, la parada, la evidencia y el cierre de un ejercicio. Coinciden en CA-2 y CA-8 (críticos en SP-035). SP-035 trae T-OST-005 (fallos del proceso de respuesta a incidentes bajo presión realista; IR-03, IR-04, CA-08, PM-14), que se relaciona con el aviso previo a la defensa de este patrón.
- Los demás valores (14 días, 4 h, 180 días, 3600 s, los nueve campos) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
