# Ejercicio defensivo con reglas de alcance

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Gobierna un ejercicio de seguridad ofensiva autorizado: alcance, autorización, reglas de actuación, parada de emergencia, evidencia y cierre; no describe técnicas de ataque.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Autorización, alcance, reglas de actuación, comunicación, detención, tratamiento de la evidencia y cierre de un ejercicio de pruebas de seguridad |
| Fuera de alcance | Técnicas y herramientas concretas de ataque, programas de recompensas y respuesta a incidentes reales |

## Aplicabilidad

**Úsalo cuando:** la organización contrata o realiza pruebas de intrusión o ejercicios de equipo rojo y necesita que sean autorizados, acotados, seguros para el negocio y útiles para la defensa.

**No lo uses (o adáptalo) cuando:** se trata de un incidente real (otro proceso), o de un escaneo automatizado rutinario ya cubierto por el programa de vulnerabilidades.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo externo prueba el portal de clientes un viernes. Sin límites claros, un escaneo agresivo tumba la base de datos; sin una persona de contacto, el SOC lo trata como un ataque real y bloquea a media empresa; y al final del ejercicio quedan cuentas de prueba y datos copiados en el portátil del proveedor.

**La idea.** Nada empieza sin una autorización escrita con alcance, ventana, reglas de actuación y contactos. Hay una parada de emergencia que cualquiera puede activar, la evidencia se trata como dato sensible y el ejercicio termina con limpieza, informe y lecciones para la defensa.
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
 end
 subgraph EQP["Equipo del ejercicio<br/>&nbsp;"]
  E["🧑‍💻 Equipo del ejercicio<br/>reglas de actuación"]
 end
 P -->|"F01 · solicitud del ejercicio"| A
 A -->|"F02 · autorización y reglas de actuación 🔒"| E
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EQP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Patrocinador → Autoridad de aprobación | Solicitud | objetivo, alcance, ventana | 🔒 interno | Sin alcance escrito no hay ejercicio |
| F02 | Autoridad de aprobación → Equipo del ejercicio | Autorización | reglas, límites | 🔒 interno | Se firma antes de actuar |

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
 end
 subgraph ALC["Alcance autorizado<br/>&nbsp;"]
  S["🎯 Sistemas en alcance"]
 end
 E -->|"F03 · aviso de inicio y parada"| D
 E -->|"F04 · actividad dentro del alcance 🔒"| S
 style EQP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DEF fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 style ALC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F03 | Equipo del ejercicio → SOC y contactos de parada | Aviso | ventana, contactos | 🔒 interno | La parada tiene precedencia |
| F04 | Equipo del ejercicio → Sistemas en alcance | Actividad | objetivo, acciones | 🔒 sistemas de negocio | Fuera de alcance, se detiene |

**3. Se registra y se aprende**

Toda evidencia se protege; el informe vuelve al patrocinador.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph GOB["Gobierno del ejercicio<br/>&nbsp;"]
  P(["🧑‍💼 Patrocinador"])
 end
 subgraph EQP["Equipo del ejercicio<br/>&nbsp;"]
  E["🧑‍💻 Equipo del ejercicio<br/>reglas de actuación"]
 end
 subgraph EVI["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro y evidencia")]
 end
 E -.->|"F05 · evidencia protegida 🔒"| L
 E -->|"F06 · informe y lecciones"| P
 style GOB fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style EQP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style EVI fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Equipo del ejercicio → Registro y evidencia | Registro | acciones, resultados | 🔒 evidencia sensible | Evidencia con hash |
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
 participant n_E as 🧑‍💻 Equipo del ejercicio<br/>reglas de actuación
 actor n_D as 🛡️ SOC y contactos de parada
 participant n_S as 🎯 Sistemas en alcance
 participant n_L as 🗄️ Registro y evidencia
 rect rgb(224,242,254)
 Note over n_P,n_E: 1. Se solicita y se autoriza
 n_P->>n_A: F01 · solicitud del ejercicio
 n_A->>n_E: F02 · autorización y reglas de actuación 🔒
 end
 rect rgb(236,253,245)
 Note over n_E,n_S: 2. Se ejecuta dentro del alcance
 n_E->>n_D: F03 · aviso de inicio y parada
 n_E->>n_S: F04 · actividad dentro del alcance 🔒
 end
 rect rgb(255,244,229)
 Note over n_P,n_L: 3. Se registra y se aprende
 n_E-->>n_L: F05 · evidencia protegida 🔒
 n_E->>n_P: F06 · informe y lecciones
 end
```
<!-- /atlas:secuencia -->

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
  sp1 ~~~ c1_1 ~~~ c1_2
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
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Avisar a la defensa"]
  direction TB
  sp4[" "]:::sep
  c4_1["Aviso previo a la defensa"]:::ctl
  sp4 ~~~ c4_1
 end
 subgraph S5["5 · Proteger la evidencia y cerrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Evidencia protegida"]:::ctl
  c5_2["Limpieza verificada"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v07" "Abrir en el repositorio" _blank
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
  g1_3["Interrupción del servicio"]:::amen
  g1_4["Evidencia sensible expuesta"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (por tema, sin contrastar)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-115"]:::fund
  g2_2["PTES · pre-engagement"]:::fund
  g2_3["NIST SP 800-53 · CA-8"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Offensive%20Security/Patrones/Ejercicio%20defensivo%20con%20reglas%20de%20alcance/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Acotar el alcance | Alcance explícito | [Validacion.md#v02](Validacion.md#v02) |
|  | Ventana de tiempo | [Validacion.md#v05](Validacion.md#v05) |
| 3 · Reglas y parada | Acciones prohibidas | [Validacion.md#v05](Validacion.md#v05) |
|  | Parada de emergencia | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Avisar a la defensa | Aviso previo a la defensa | [Validacion.md#v04](Validacion.md#v04) |
| 5 · Proteger la evidencia y cerrar | Evidencia protegida | [Validacion.md#v06](Validacion.md#v06) |
|  | Limpieza verificada | [Validacion.md#v07](Validacion.md#v07) |

**Riesgos cubiertos:** [Pruebas sin autorización](Validacion.md#v01) · [Actividad fuera del alcance](Validacion.md#v02) · [Interrupción del servicio](Validacion.md#v05) · [Evidencia sensible expuesta](Validacion.md#v06)

**Fundamentos (por tema, sin contrastar):** [NIST SP 800-115](README.md#estándares-y-fundamentos-técnicos) · [PTES · pre-engagement](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 · CA-8](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Pruebas sin autorización | Autorización escrita obligatoria | Autorización escrita | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Actividad fuera del alcance | Alcance explícito y fuera de alcance denegado | Alcance explícito | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | T · Manipulación | Aprobación por la misma persona que ejecuta | Autoridad independiente del equipo | Autoridad independiente | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | D · Denegación de servicio | El SOC trata el ejercicio como un incidente real | Aviso previo y contacto de parada | Aviso previo a la defensa; Parada de emergencia | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | D · Denegación de servicio | Una prueba agresiva interrumpe un servicio | Acciones prohibidas y ventana acotada | Acciones prohibidas; Ventana de tiempo | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F05 | I · Divulgación de información | La evidencia, con datos reales, se filtra o queda en equipos del proveedor | Evidencia cifrada, acceso restringido, retención y limpieza | Evidencia protegida; Limpieza verificada | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F06 | R · Repudio | Cuentas de prueba y accesos que quedan tras el ejercicio | Limpieza verificada en el cierre | Limpieza verificada | [V07](Validacion.md#v07) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Patrocinador → Autoridad de aprobación | Solicitud | objetivo, alcance, ventana | 🔒 interno | Sin alcance escrito no hay ejercicio |
| F02 | Autoridad de aprobación → Equipo del ejercicio | Autorización | reglas, límites | 🔒 interno | Se firma antes de actuar |
| F03 | Equipo del ejercicio → SOC y contactos de parada | Aviso | ventana, contactos | 🔒 interno | La parada tiene precedencia |
| F04 | Equipo del ejercicio → Sistemas en alcance | Actividad | objetivo, acciones | 🔒 sistemas de negocio | Fuera de alcance, se detiene |
| F05 | Equipo del ejercicio → Registro y evidencia | Registro | acciones, resultados | 🔒 evidencia sensible | Evidencia con hash |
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
| Autorización escrita | `obligatoria` | Autorización y alcance | [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) · planificación y autorización (sección sin contrastar) | sugerido | identificada, sin contrastar con la cláusula | V01 |
| Alcance explícito | `lista de sistemas` | Autorización y alcance | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Autoridad independiente | `requerida` | Autorización y alcance | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-8 Penetration Testing (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Ventana de tiempo | `máximo 14 días` | Reglas y comunicación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Acciones prohibidas | `denegación de servicio y exfiltración más allá de la prueba` | Reglas y comunicación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Aviso previo a la defensa | `antes del inicio` | Reglas y comunicación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Parada de emergencia | `habilitada` | Reglas y comunicación | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V04 |
| Evidencia protegida | `cifrada y con acceso restringido` | Evidencia y cierre | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Retención de la evidencia | `180 días` | Evidencia y cierre | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Limpieza verificada | `obligatoria` | Evidencia y cierre | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Autorización escrita | `obligatoria` | ningún ejercicio sin una autorización escrita y firmada; su validez legal la revisa el responsable competente | Pruebas sin respaldo con consecuencias legales y operativas. | Retrasa pruebas urgentes; definir un camino ágil pero documentado. | V01 |
| Alcance explícito | `lista de sistemas` | alcance como lista de sistemas; lo que no figura está fuera | Se toca un sistema que no se debía. | Un alcance demasiado estrecho limita el valor del ejercicio. | V02 |
| Autoridad independiente | `requerida` | quien aprueba no pertenece al equipo que ejecuta | El equipo se autoriza a sí mismo. | Más coordinación para aprobar. | V03 |
| Ventana de tiempo | `máximo 14 días` | ventana definida y acotada; el máximo es criterio de ingeniería (hipótesis) | Actividad sin fin que se confunde con un ataque real. | Una ventana corta puede impedir pruebas profundas. | V05 |
| Acciones prohibidas | `denegación de servicio y exfiltración más allá de la prueba` | lista explícita de acciones no permitidas sin aprobación específica | Una prueba agresiva interrumpe el negocio o saca datos reales. | Limita la profundidad de algunas pruebas. | V05 |
| Aviso previo a la defensa | `antes del inicio` | la defensa conoce la ventana y los orígenes esperados; el nivel de detalle depende del objetivo | El SOC reacciona como ante un incidente real. | Avisar de más reduce el valor de medir la detección (ejercicios ciegos requieren un contacto único informado). | V04 |
| Parada de emergencia | `habilitada` | una persona de contacto disponible durante la ventana puede detener el ejercicio | No hay forma de detener una actividad que causa daño. | Una parada ágil puede interrumpir pruebas por falsas alarmas. | V04 |
| Evidencia protegida | `cifrada y con acceso restringido` | cifrar, restringir el acceso y definir la retención; el plazo lo fija el requisito aplicable (criterio a resolver) | La evidencia con datos reales se filtra. | Retener de más aumenta la exposición; retener de menos impide revisar. | V06 |
| Retención de la evidencia | `180 días` | plazo definido por el responsable según el requisito aplicable (hipótesis) | Se pierde la evidencia antes de la revisión. | Mayor exposición de datos sensibles. | V08 |
| Limpieza verificada | `obligatoria` | cuentas de prueba, herramientas y datos copiados se retiran y se verifica | Quedan accesos y datos del ejercicio abiertos. | Costo de verificar al cierre. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Autorización y alcance | [Autorización y reglas de actuación](config.yaml) | [Sin autorización](Validacion.md#v01)<br>[Actividad fuera del alcance](Validacion.md#v02)<br>[Autoridad independiente](Validacion.md#v03) |
| Reglas y comunicación | [Reglas, aviso y parada](config.yaml) | [Parada de emergencia](Validacion.md#v04)<br>[Acción prohibida](Validacion.md#v05) |
| Evidencia y cierre | [Evidencia y limpieza](config.yaml) | [Evidencia protegida](Validacion.md#v06)<br>[Limpieza verificada](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Parada de emergencia: cualquier contacto autorizado puede detener el ejercicio; el equipo cesa de inmediato y se informa al patrocinador.
- Hallazgo crítico en curso: se comunica de inmediato por el canal acordado, sin esperar al informe.
- Salida del alcance: se detiene, se registra y se evalúa el impacto; no se continúa sin nueva autorización.
- Fin de la ventana: la actividad termina y se verifica la limpieza antes del cierre.

## Riesgo residual y límites

- **Autorización:** la validez legal de la autorización depende de cada jurisdicción y contrato; no es asesoría jurídica y debe revisarla el responsable competente.
- **Riesgo operativo:** cualquier prueba puede afectar la disponibilidad; las reglas reducen, no eliminan, ese riesgo.
- **Alcance:** no cubre técnicas de ataque ni la respuesta a incidentes reales.
- **Valores:** ventanas y plazos son hipótesis de laboratorio; referencias sin contrastar; ninguna prueba se ejecutó.
- **Supuestos:** hay un patrocinador con autoridad, una persona de contacto disponible durante la ventana y un canal seguro para la evidencia.

## Adopción

1. Definir quién puede autorizar ejercicios y con qué criterios de riesgo.
2. Crear una plantilla de autorización con alcance, ventana, reglas, contactos y parada.
3. Definir cómo se avisa al SOC y qué se espera de él.
4. Definir dónde y cuánto tiempo se guarda la evidencia, y quién accede.
5. Hacer un primer ejercicio piloto de bajo riesgo.
6. Ejecutar los casos de `Validacion.md` en el piloto y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final): guía técnica de pruebas y evaluación de seguridad (planificación, reglas de actuación, informe). Correspondencia temática, sin contrastar.
- [PTES](http://www.pentest-standard.org/): fases de un ejercicio de intrusión (pre-engagement). Versión sin contrastar.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-8 (pruebas de penetración) y AU-2. Controles contrastados con el catálogo OSCAL de NIST (Rev. 5.2.0).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
