# Recuperación limpia con credenciales independientes

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. La recuperación tras un ataque de cifrado se hace en un entorno aislado, con identidades independientes de producción y reconexión solo con aprobación.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-27, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Dominio administrativo independiente, entorno limpio, verificación de la copia y reconexión aprobada |
| Alcance ampliado (versión 0.2) | Inicio de la recuperación por el equipo de crisis designado, dominio administrativo independiente con credenciales nuevas, acotadas y de vida corta, copias fuera del alcance del entorno comprometido, verificadas contra un manifiesto independiente y anteriores al compromiso, entorno limpio y aislado, análisis del servicio restaurado, reconexión aprobada por el dueño, rotación de credenciales y claves antes de reconectar y monitoreo reforzado con reaislamiento |
| Fuera de alcance | Detección del ataque y negociación |
| Fuera de alcance ampliado (versión 0.2) | Los sistemas, las copias, los backups, las credenciales y las restauraciones reales; la contención y la erradicación del ataque y la estimación de la fecha del compromiso (dominio 12); la identidad de las personas y el emisor de las credenciales (dominio 04); el aislamiento de red como tal (dominio 06); la detección y el monitoreo como tales (dominio 11); la segregación de las copias y el orden de restauración (capacidades Backup y Restauración y Disaster Recovery); la comunicación con las partes interesadas |

## Aplicabilidad

**Úsalo cuando:** un ataque de cifrado puede comprometer también la identidad de producción y las copias, y restaurar con las mismas credenciales reintroduciría al atacante.

**No lo uses (o adáptalo) cuando:** no hay riesgo de compromiso de la identidad de producción.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Tras un ataque de cifrado, el equipo restaura desde la copia usando las mismas cuentas de administración de producción. El atacante, que aún las controlaba, vuelve a cifrar todo en cuanto se reconecta la red. Se pierden dos días más.

**La idea.** El equipo de crisis designado recupera en un entorno aislado y limpio, con identidades administrativas independientes de producción, nuevas y de vida corta. Solo restaura copias anteriores al compromiso, leídas con la identidad de recuperación y verificadas contra un manifiesto guardado fuera del dominio comprometido. El servicio restaurado solo se reconecta tras pruebas funcionales y de seguridad, con la aprobación del dueño y con las credenciales y claves rotadas, y se monitorea con más intensidad hasta que pasa el período reforzado.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se autoriza la recuperación**

El equipo de crisis aprueba restaurar fuera del entorno comprometido.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Equipo de crisis<br/>&nbsp;"]
  A["👤 Equipo de crisis<br/>autoriza la recuperación"]
 end
 subgraph ADM["Recuperación aislada<br/>&nbsp;"]
  B["🛡️ Administración de recuperación aislada"]
 end
 A -->|"F01 · autorización y copia 🔒"| B
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style ADM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Equipo de crisis → Administración de recuperación aislada | Manifiesto de copia y autorización de recuperación | incident_id, backup_ref, clean_env, credential_domain | 🔒 confidencial | El equipo verifica la independencia administrativa, la integridad y la ausencia de señales de compromiso. |
| F03 | Administración de recuperación aislada → Equipo de crisis | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se prepara con identidad independiente**

Credenciales nuevas, copias fuera del dominio comprometido y una copia verificada como limpia.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Recuperación aislada<br/>&nbsp;"]
  B["🛡️ Administración de recuperación aislada"]
  CRD[("🔑 Credenciales independientes<br/>del entorno comprometido")]
  COP{{"✔️ Copia verificada limpia"}}
 end
 subgraph ALM["Copias fuera del dominio comprometido<br/>&nbsp;"]
  BK[("💾 Copias y manifiesto de integridad")]
 end
 B -->|"F05 · emitir credenciales independientes"| CRD
 B -->|"F06 · verificar copia limpia"| COP
 BK -->|"F07 · leer copia y manifiesto 🔒"| B
 style ADM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ALM fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Administración de recuperación aislada → Credenciales independientes | Emisión | cuentas nuevas | 🔒 interno | No se reutiliza nada del entorno comprometido |
| F06 | Administración de recuperación aislada → Copia verificada limpia | Verificación | copia, fecha, análisis | 🔒 interno | La copia debe preceder al compromiso |
| F07 | Copias y manifiesto de integridad → Administración de recuperación aislada | Lectura de copias | backup_ref, fecha, huella, manifiesto | 🔒 confidencial | La copia solo se lee con la identidad de recuperación y se compara con el manifiesto guardado fuera del dominio comprometido. |

**3. Se restaura y se reconecta con aprobación**

El servicio vuelve solo con reconexión aprobada y monitoreo reforzado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Recuperación aislada<br/>&nbsp;"]
  B["🛡️ Administración de recuperación aislada"]
 end
 subgraph SER["Servicio restaurado<br/>&nbsp;"]
  C[("⚙️ Servicio restaurado<br/>reconexión aprobada")]
  V{{"🔍 Pruebas funcionales y de seguridad"}}
 end
 subgraph GOB["Aprobación de la reconexión<br/>&nbsp;"]
  D["🧑💼 Dueño del servicio<br/>aprueba la reconexión"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · restauración y reconexión 🔒"| C
 C -->|"F08 · pruebas funcionales y de seguridad"| V
 V -->|"F09 · resultados para la aprobación"| D
 D -->|"F10 · aprobación de la reconexión 🔒"| B
 B -.->|"F04 · decisión y correlación"| L
 style ADM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style SER fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style GOB fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
 linkStyle 3 stroke:#2563eb,stroke-width:1.6px
 linkStyle 4 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Administración de recuperación aislada → Servicio restaurado | Restauración y habilitación controlada | restore_ref, scan_ref, functional_test, reconnect_approval | 🔒 confidencial | El dueño confirma funcionalidad y seguridad; se preserva la evidencia y se monitorea la reaparición. |
| F08 | Servicio restaurado → Pruebas funcionales y de seguridad | Pruebas del servicio restaurado | service_id, functional_test, scan_ref | 🔒 interno | Las pruebas corren dentro del entorno aislado y su resultado lo registra el orquestador. |
| F09 | Pruebas funcionales y de seguridad → Dueño del servicio | Solicitud de aprobación con resultados | service_id, functional_test, scan_ref, solicitante | 🔒 interno | La aprobación solo se pide con el resultado que registró el orquestador, no con uno declarado a mano. |
| F10 | Dueño del servicio → Administración de recuperación aislada | Respuesta de aprobación autenticada | approval_ref, approver_ref, service_id | 🔒 confidencial | El orquestador comprueba que el aprobador esté autenticado, sea el dueño y no sea quien opera la recuperación. |
| F04 | Administración de recuperación aislada → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se reconecta y se vigila la reaparición**

La reconexión exige credenciales y claves rotadas y el servicio se vigila con más intensidad; una señal lo vuelve a aislar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Recuperación aislada<br/>&nbsp;"]
  B["🛡️ Administración de recuperación aislada"]
 end
 subgraph SER["Servicio restaurado<br/>&nbsp;"]
  C[("⚙️ Servicio restaurado<br/>reconexión aprobada")]
 end
 subgraph PRD["Producción<br/>&nbsp;"]
  P["🏭 Red de producción"]
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  M[("📡 Monitoreo reforzado")]
 end
 B -->|"F11 · reconexión a producción 🔒"| P
 C -.->|"F12 · señales tras la reconexión"| M
 style ADM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style SER fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style PRD fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F11 | Administración de recuperación aislada → Red de producción | Reconexión controlada | service_id, approval_ref, rotation_ref | 🔒 confidencial | Solo se reconecta con aprobación vigente, servicio verificado y credenciales y claves rotadas. |
| F12 | Servicio restaurado → Monitoreo reforzado | Eventos del monitoreo reforzado | service_id, señal, timestamp | 🔒 interno | Una señal de reaparición dentro del período reforzado vuelve a aislar el servicio. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟪 Datos · 🟩 Aplicación · 🟨 Gobierno y decisión · 🟧 Borde · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F12 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Equipo de crisis<br/>autoriza la recuperación
 participant n_B as 🛡️ Administración de recuperación aislada
 participant n_CRD as 🔑 Credenciales independientes<br/>del entorno comprometido
 participant n_COP as ✔️ Copia verificada limpia
 participant n_BK as 💾 Copias y manifiesto de integridad
 participant n_C as ⚙️ Servicio restaurado<br/>reconexión aprobada
 participant n_V as 🔍 Pruebas funcionales y de seguridad
 participant n_D as 🧑💼 Dueño del servicio<br/>aprueba la reconexión
 participant n_P as 🏭 Red de producción
 participant n_L as 🗄️ Registro protegido
 participant n_M as 📡 Monitoreo reforzado
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se autoriza la recuperación
 n_A->>n_B: F01 · autorización y copia 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_BK: 2. Se prepara con identidad independiente
 n_B->>n_CRD: F05 · emitir credenciales independientes
 n_B->>n_COP: F06 · verificar copia limpia
 n_BK->>n_B: F07 · leer copia y manifiesto 🔒
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se restaura y se reconecta con aprobación
 n_B->>n_C: F02 · restauración y reconexión 🔒
 n_C->>n_V: F08 · pruebas funcionales y de seguridad
 n_V->>n_D: F09 · resultados para la aprobación
 n_D->>n_B: F10 · aprobación de la reconexión 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_B,n_M: 4. Se reconecta y se vigila la reaparición
 n_B->>n_P: F11 · reconexión a producción 🔒
 n_C-->>n_M: F12 · señales tras la reconexión
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una recuperación limpia

Un ataque de cifrado compromete producción. El equipo de crisis designado autoriza la recuperación para ese incidente (F01). El orquestador emite credenciales nuevas desde el dominio de recuperación, acotadas al entorno de recuperación y con vencimiento (F05). Lee la copia solo con esa identidad (F07), comprueba que su huella coincida con el manifiesto guardado fuera del dominio comprometido y que sea anterior a la fecha estimada del compromiso (F06), y restaura en el entorno aislado (F02). Analiza el servicio en busca de señales de compromiso y le hace su prueba funcional (F08). Con el resultado que registró el orquestador pide la aprobación del dueño (F09), que tiene que ser una persona autenticada distinta de quien opera (F10). Antes de reconectar se rotan las credenciales y las claves; el servicio vuelve a producción (F11) y se monitorea con más intensidad. Una señal de reaparición dentro del período lo vuelve a aislar (F12). Cada decisión deja un evento sin credenciales (F04) y el origen recibe solo la decisión y el motivo (F03).

**Qué es nuevo y qué se conservó.** Se conservaron las siete filas STRIDE, los flujos F01 a F06, los casos V01 a V04, los cuatro parámetros, las cuatro etapas por nombre, las tres vistas (la vista 2 cambia su texto), la historia (ampliada) y los nombres de zonas y nodos. Son nuevos los flujos F07 a F12, las zonas «Copias fuera del dominio comprometido», «Aprobación de la reconexión» y «Producción», los nodos de las copias y el manifiesto, de las pruebas, del dueño, de producción y del monitoreo, la vista 4, la etapa 5 y las filas de autoridad, credenciales, fecha de la copia, integridad, acceso a las copias, resultados, aprobación, rotación y reaparición. F05 y F06, que no tenían análisis STRIDE ni razón, ahora tienen una fila cada uno.

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Separar la identidad"]
  direction TB
  sp1[" "]:::sep
  c1_1["Autoridad que inicia la recuperación"]:::ctl
  c1_2["Identidad de recuperación independiente"]:::ctl
  c1_3["Credenciales nuevas, acotadas y de vida corta"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Verificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Copias fuera del alcance del entorno comprometido"]:::ctl
  c2_2["Integridad de la copia contra un manifiesto independiente"]:::ctl
  c2_3["Copia anterior al compromiso"]:::ctl
  c2_4["Restauración verificada"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Aislar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Red aislada hasta aprobar"]:::ctl
  c3_2["Aprobación de la reconexión atada y de un solo uso"]:::ctl
  c3_3["Rotación de credenciales y claves antes de reconectar"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1
 end
 subgraph S5["5 · Vigilar la reaparición"]
  direction TB
  sp5[" "]:::sep
  c5_1["Monitoreo reforzado tras la reconexión"]:::ctl
  sp5 ~~~ c5_1
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v10" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["El atacante vuelve con las credenciales de producción"]:::amen
  g1_2["Se restaura una copia ya comprometida"]:::amen
  g1_3["Se reconecta antes de verificar"]:::amen
  g1_4["El ataque reaparece tras reconectar"]:::amen
  g1_5["Se autoriza la recuperación desde fuera del equipo de crisis"]:::amen
  g1_6["La credencial de recuperación vale en producción, no vence o se reutiliza una anterior"]:::amen
  g1_7["Se da por limpia una copia posterior al compromiso o sin fecha conocida"]:::amen
  g1_8["La copia se altera en el almacén y se restaura como íntegra"]:::amen
  g1_9["La reconexión la aprueba quien opera o no es el dueño, o se reutiliza una aprobación"]:::amen
  g1_10["Se reconecta con credenciales o claves que el atacante aún conoce"]:::amen
  g1_11["El atacante alcanza las copias con las credenciales de producción"]:::amen
  g1_12["La respuesta o el registro revelan por qué falló una validación o guardan credenciales"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-184, SP 800-209, SP 1800-11, IR 8374r1 y CSF 2.0 con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CP-9"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CP-10"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · CP-9(1)"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · CP-9(3)"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · SC-7(21)"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · AC-2"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Separar la identidad** — _¿Con qué cuentas?_<br>Si falla: el atacante conserva el control.
- **2 · Verificar** — _¿La copia está limpia?_<br>Si falla: restaurar el mismo daño.
- **3 · Aislar** — _¿Cuándo se reconecta?_<br>Si falla: reinfección.
- **4 · Registrar** — _¿Qué se aprobó?_<br>Si falla: sin trazabilidad.
- **5 · Vigilar la reaparición** — _¿El ataque vuelve?_<br>Si falla: se cifra todo otra vez sin que nadie lo vea.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Separar la identidad | Autoridad que inicia la recuperación | [Validacion.md#v05](Validacion.md#v05) |
|  | Identidad de recuperación independiente | [Validacion.md#v01](Validacion.md#v01) |
|  | Credenciales nuevas, acotadas y de vida corta | [Validacion.md#v06](Validacion.md#v06) |
| 2 · Verificar | Copias fuera del alcance del entorno comprometido | [Validacion.md#v12](Validacion.md#v12) |
|  | Integridad de la copia contra un manifiesto independiente | [Validacion.md#v08](Validacion.md#v08) |
|  | Copia anterior al compromiso | [Validacion.md#v07](Validacion.md#v07) |
|  | Restauración verificada | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Aislar | Red aislada hasta aprobar | [Validacion.md#v02](Validacion.md#v02) |
|  | Aprobación de la reconexión atada y de un solo uso | [Validacion.md#v09](Validacion.md#v09) |
|  | Rotación de credenciales y claves antes de reconectar | [Validacion.md#v11](Validacion.md#v11) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
| 5 · Vigilar la reaparición | Monitoreo reforzado tras la reconexión | [Validacion.md#v10](Validacion.md#v10) |

**Riesgos cubiertos:** [El atacante vuelve con las credenciales de producción](Validacion.md#v01) · [Se restaura una copia ya comprometida](Validacion.md#v03) · [Se reconecta antes de verificar](Validacion.md#v02) · [El ataque reaparece tras reconectar](Validacion.md#v03) · [Se autoriza la recuperación desde fuera del equipo de crisis](Validacion.md#v05) · [La credencial de recuperación vale en producción, no vence o se reutiliza una anterior](Validacion.md#v06) · [Se da por limpia una copia posterior al compromiso o sin fecha conocida](Validacion.md#v07) · [La copia se altera en el almacén y se restaura como íntegra](Validacion.md#v08) · [La reconexión la aprueba quien opera o no es el dueño, o se reutiliza una aprobación](Validacion.md#v09) · [Se reconecta con credenciales o claves que el atacante aún conoce](Validacion.md#v11) · [El atacante alcanza las copias con las credenciales de producción](Validacion.md#v12) · [La respuesta o el registro revelan por qué falló una validación o guardan credenciales](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-184, SP 800-209, SP 1800-11, IR 8374r1 y CSF 2.0 con su texto):** [NIST SP 800-53 Rev.5 · CP-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-9(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7(21)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | El atacante vuelve con las credenciales de producción | Identidad de recuperación independiente | Identidad de recuperación independiente | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | T · Manipulación | Se restaura una copia ya comprometida | Verificar la copia y buscar señales | Restauración verificada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Autoriza la recuperación quien no es del equipo de crisis designado | Solo el equipo de crisis designado inicia la recuperación | Autoridad que inicia la recuperación | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | E · Elevación de privilegios | La credencial de recuperación se emite desde el dominio comprometido, se reutiliza una anterior o vale en producción o no vence | Credenciales nuevas, acotadas al entorno de recuperación y con vencimiento | Credenciales nuevas, acotadas y de vida corta | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Se da por limpia una copia posterior al compromiso o sin fecha de compromiso conocida | La copia debe ser anterior a la fecha estimada del compromiso; sin fecha no se restaura | Copia anterior al compromiso | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | La copia se altera en el almacén y se restaura como íntegra | Comparar la huella con un manifiesto guardado fuera del dominio comprometido | Integridad de la copia contra un manifiesto independiente | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F07 | E · Elevación de privilegios | El atacante alcanza las copias con las credenciales de producción | Las copias solo se leen con la identidad de recuperación | Copias fuera del alcance del entorno comprometido | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F02 | E · Elevación de privilegios | Se reconecta antes de verificar | Red aislada hasta aprobar | Red aislada hasta aprobar | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | El ataque reaparece tras reconectar | Monitoreo reforzado tras la reconexión | Restauración verificada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Se presentan resultados incompletos o alterados para obtener la aprobación | La aprobación exige el resultado de las pruebas registrado por el orquestador | Restauración verificada | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F10 | S · Suplantación | La reconexión la aprueba quien no está autenticado, quien no es el dueño o quien opera la recuperación | Aprobador autenticado, dueño del servicio y distinto de quien ejecuta | Aprobación de la reconexión atada y de un solo uso | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F10 | E · Elevación de privilegios | Se reutiliza una aprobación ya usada o la de otro servicio | La aprobación se ata al servicio y se consume con la reconexión | Aprobación de la reconexión atada y de un solo uso | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F11 | E · Elevación de privilegios | Se reconecta con credenciales o claves de producción que el atacante aún conoce | Rotar las credenciales y las claves antes de reconectar | Rotación de credenciales y claves antes de reconectar | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F12 | D · Denegación de servicio | La reaparición del ataque no se detecta o no revierte la reconexión | Monitoreo reforzado con reaislamiento ante una señal | Monitoreo reforzado tras la reconexión | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

### Flujos sin análisis STRIDE

Uno, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F08 (pruebas funcionales y de seguridad):** lectura del estado del servicio dentro del entorno aislado; no sale de él, no lleva secretos y no cambia estado. La amenaza de presentar resultados incompletos o alterados para obtener la aprobación está en F09 (V03). Riesgo residual: pruebas demasiado superficiales, que acota el criterio de restauración verificada (V03).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Equipo de crisis → Administración de recuperación aislada | Manifiesto de copia y autorización de recuperación | incident_id, backup_ref, clean_env, credential_domain | 🔒 confidencial | El equipo verifica la independencia administrativa, la integridad y la ausencia de señales de compromiso. |
| F05 | Administración de recuperación aislada → Credenciales independientes | Emisión | cuentas nuevas | 🔒 interno | No se reutiliza nada del entorno comprometido |
| F06 | Administración de recuperación aislada → Copia verificada limpia | Verificación | copia, fecha, análisis | 🔒 interno | La copia debe preceder al compromiso |
| F07 | Copias y manifiesto de integridad → Administración de recuperación aislada | Lectura de copias | backup_ref, fecha, huella, manifiesto | 🔒 confidencial | La copia solo se lee con la identidad de recuperación y se compara con el manifiesto guardado fuera del dominio comprometido. |
| F02 | Administración de recuperación aislada → Servicio restaurado | Restauración y habilitación controlada | restore_ref, scan_ref, functional_test, reconnect_approval | 🔒 confidencial | El dueño confirma funcionalidad y seguridad; se preserva la evidencia y se monitorea la reaparición. |
| F08 | Servicio restaurado → Pruebas funcionales y de seguridad | Pruebas del servicio restaurado | service_id, functional_test, scan_ref | 🔒 interno | Las pruebas corren dentro del entorno aislado y su resultado lo registra el orquestador. |
| F09 | Pruebas funcionales y de seguridad → Dueño del servicio | Solicitud de aprobación con resultados | service_id, functional_test, scan_ref, solicitante | 🔒 interno | La aprobación solo se pide con el resultado que registró el orquestador, no con uno declarado a mano. |
| F10 | Dueño del servicio → Administración de recuperación aislada | Respuesta de aprobación autenticada | approval_ref, approver_ref, service_id | 🔒 confidencial | El orquestador comprueba que el aprobador esté autenticado, sea el dueño y no sea quien opera la recuperación. |
| F03 | Administración de recuperación aislada → Equipo de crisis | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Administración de recuperación aislada → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
| F11 | Administración de recuperación aislada → Red de producción | Reconexión controlada | service_id, approval_ref, rotation_ref | 🔒 confidencial | Solo se reconecta con aprobación vigente, servicio verificado y credenciales y claves rotadas. |
| F12 | Servicio restaurado → Monitoreo reforzado | Eventos del monitoreo reforzado | service_id, señal, timestamp | 🔒 interno | Una señal de reaparición dentro del período reforzado vuelve a aislar el servicio. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"incident_id": "INC-01", "backup_ref": "bk-01", "clean_env": true, "credential_domain": "independiente", "restore_ref": "R-01", "reconnect_approval": "AP-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Identidad de recuperación independiente | `independiente` | Administrador de recuperación aislada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: gestionar los autenticadores, con procedimientos para su distribución inicial, para los perdidos, comprometidos o dañados y para revocarlos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §2.3.4: si se pasa por alto una debilidad, como credenciales de cuentas comprometidas que se usaron para restaurar servicios críticos, el personal de recuperación puede dejar abierta una vía que los adversarios vuelven a explotar de inmediato (contrastada con el texto del documento, leído el 2026-12-27); [NIST IR 8374r1](https://csrc.nist.gov/pubs/ir/8374/r1/final) · PR.AA-01: como los ataques de cifrado suelen empezar con el compromiso de credenciales, gestionar bien cómo se emiten, administran, revocan y recuperan es una mitigación esencial (contrastada con el texto del documento (junio de 2026), leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Red aislada hasta aprobar | `aislada hasta aprobar` | Servicio restaurado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: monitorear y controlar las comunicaciones en las interfaces externas y en las internas clave, y conectarse a redes externas solo por interfaces gestionadas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7(21): aislar componentes con mecanismos de protección de frontera, lo que limita los flujos no autorizados entre ellos y el daño de ataques hostiles (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: la capacidad de manejo de incidentes cubre preparación, detección y análisis, contención, erradicación y recuperación, y se coordina con la planificación de contingencia (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RC.RP-05: se verifica la integridad de los activos restaurados, se restauran los sistemas y servicios y se confirma el estado operativo normal (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Restauración verificada | `verificada` | Administrador de recuperación aislada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: recuperar y reconstituir el sistema a un estado conocido; la reconstitución incluye evaluar las capacidades restauradas y restablecer el monitoreo continuo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicadores de ataques potenciales y analizar los eventos y anomalías detectados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · IR-SS-R3: asegurar que los ejecutables, aplicaciones, contenedores e imágenes de sistema operativo recuperados estén libres de infección antes de ponerlos en producción (contrastada con el texto del documento, leído el 2026-12-27); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RC.RP-03: verificar la integridad de las copias y de otros activos de restauración antes de usarlos para restaurar (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro de auditoría establece qué ocurrió, cuándo, dónde, su origen, su resultado y la identidad asociada; la guía advierte que puede revelar datos personales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RS.AN-06: las acciones de una investigación se registran y se preserva la integridad y la procedencia de esos registros (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Autoridad que inicia la recuperación | `equipo de crisis designado` | Administrador de recuperación aislada | [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §2.3.3: la decisión de iniciar la recuperación puede no ser del personal de recuperación sino del equipo de respuesta, el CISO o los dueños del negocio; empezar antes de entender la huella del adversario puede alertarlo, y la organización debería definir y documentar quién tiene autoridad para invocar el plan (el texto dice should) (contrastada con el texto del documento, leído el 2026-12-27); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RS.MA-05: se aplican los criterios para iniciar la recuperación tras un incidente (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RC.RP-01: la parte de recuperación del plan de respuesta se ejecuta una vez iniciada desde el proceso de respuesta (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Credenciales nuevas, acotadas y de vida corta | `nuevas, de vida corta y acotadas` | Administrador de recuperación aislada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: cambiar o renovar los autenticadores y revocarlos, con procedimientos para los comprometidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: la guía dice que las cuentas de emergencia y temporales son de uso corto y que activar una cuenta de emergencia puede saltarse los procesos de autorización normales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST IR 8374r1](https://csrc.nist.gov/pubs/ir/8374/r1/final) · PR.AA-01: cómo se emiten, administran, revocan y recuperan las credenciales es una consideración crítica (contrastada con el texto del documento (junio de 2026), leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Copia anterior al compromiso | `anterior a la fecha estimada del compromiso` | Administrador de recuperación aislada | [NIST SP 1800-11](https://csrc.nist.gov/pubs/sp/1800/11/final) · §4.1.1: las pruebas de corrupción y los registros ayudan a identificar el último estado conocido como bueno, y la capacidad de copia restaura al punto anterior al evento (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §2.3.4: no siempre se puede descubrir la causa raíz completa, y a veces la recuperación se inicia antes de conocerla (contrastada con el texto del documento, leído el 2026-12-27); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RC.RP-03: verificar la integridad de las copias y de otros activos de restauración antes de usarlos para restaurar (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Integridad de la copia contra un manifiesto independiente | `huella comparada con un manifiesto independiente` | Administrador de recuperación aislada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(1): probar la información de respaldo para verificar la fiabilidad del medio y la integridad de la información (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9: la guía menciona las firmas digitales y los hash criptográficos como mecanismos para proteger la integridad de las copias (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RC.RP-03: verificar la integridad de las copias y de otros activos de restauración antes de usarlos para restaurar (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Aprobación de la reconexión atada y de un solo uso | `dueño distinto de quien opera, de ese servicio y de un solo uso` | Servicio restaurado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: dividir las funciones entre personas o roles distintos reduce el riesgo de abuso de privilegios sin colusión (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) · RC.RP-06: el fin de la recuperación se declara según criterios y se completa la documentación relacionada (contrastada con el texto del documento (CSWP 29, 26 de febrero de 2024), leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Monitoreo reforzado tras la reconexión | `reforzado por 14 días, con reaislamiento` | Servicio restaurado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: ajustar el nivel de monitoreo cuando cambia el riesgo para las operaciones y los activos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §2.3.2: entre las acciones de recuperación están cambiar contraseñas, aumentar la intensidad del monitoreo y reforzar el perímetro de red (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: la reconstitución incluye restablecer las actividades de monitoreo continuo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Rotación de credenciales y claves antes de reconectar | `rotadas antes de reconectar` | Servicio restaurado | [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final) · §6.2.2 (escenario de ejemplo): entre las acciones de ejecución están remediar el almacén de credenciales, las cuentas de usuario y los tokens de acceso (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: cambiar o renovar los autenticadores cuando ocurren los eventos definidos, como un compromiso, y revocarlos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST IR 8374r1](https://csrc.nist.gov/pubs/ir/8374/r1/final) · PR.AA-01: cómo se emiten, administran, revocan y recuperan las credenciales es una consideración crítica (contrastada con el texto del documento (junio de 2026), leído el 2026-12-27) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Copias fuera del alcance del entorno comprometido | `solo accesibles con la identidad de recuperación` | Administrador de recuperación aislada | [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · §4.7: debería garantizarse un aislamiento suficiente entre los activos de datos y sus copias de recuperación (el texto dice should); describe la recuperación ante un ciberataque como un caso de uso que trabaja con copias endurecidas, bloqueadas y mantenidas en aislamiento (el texto dice requiring en una descripción del caso de uso, no en una cláusula normativa) (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final) · IR-SS-R2: las copias de recuperación deberían permanecer aisladas durante el manejo del incidente (el texto dice should) (contrastada con el texto del documento, leído el 2026-12-27); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9(3): guardar las copias de la información crítica en una instalación separada o en un contenedor que no esté junto al sistema operativo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-27 para IA-5, SC-7, SC-7(21), IR-4, CP-10, SI-4, AU-3, AU-9, AC-2, AC-5, CP-9, CP-9(1) y CP-9(3). Se extrajo el texto de los PDF de NIST SP 800-184 (2016), SP 800-209 (2020), SP 1800-11 (volúmenes A y B), NIST CSF 2.0 (CSWP 29, 2024) y NIST IR 8374r1 (junio de 2026) y se leyeron los pasajes citados. No se leyeron el Reglamento DORA (EUR-Lex devolvió una página sin el texto del reglamento), ISO 22301 ni ISO 27001 (de pago) ni la guía de resiliencia cibernética de la CISA (la URL probada devolvió «page not found»). Las citas dicen qué texto se leyó y qué no cubre. Convención de lectura: cuando una cita dice «pide», «conviene» o «debería», la fuente usa «should» (recomendación) y no «must» o «shall» (requisito); en los pasajes de SP 800-209 (IR-SS y la sección 4.7) la fuente enuncia recomendaciones, de modo que un verbo en imperativo («asegurar») no las convierte en requisito.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Identidad de recuperación independiente | IA-5 pide procedimientos para autenticadores comprometidos; SP 800-184 §2.3.4 advierte de que las credenciales comprometidas usadas para restaurar dejan una vía abierta; IR 8374r1 PR.AA-01 dice que la gestión de credenciales es una mitigación esencial. **Hipótesis:** ninguna dice que el dominio de recuperación deba ser independiente del de producción |
| Red aislada hasta aprobar | SC-7 y SC-7(21) piden controlar y aislar; IR-4 incluye la recuperación; CSF 2.0 RC.RP-05 pide verificar y confirmar el estado operativo normal. **Hipótesis:** ninguna pide que el dueño apruebe la reconexión. La guía #StopRansomware de CISA (fuente no registrada) dice que, si se crea una red de recuperación, se agreguen solo sistemas limpios |
| Restauración verificada | CP-10 incluye evaluar lo restaurado; SI-4 pide analizar eventos; SP 800-209 IR-SS-R3 pide asegurar que lo recuperado esté libre de infección antes de producción; CSF 2.0 RC.RP-03 pide verificar la integridad antes de restaurar. **Parcial:** qué indicadores buscar depende del caso |
| Datos excluidos del registro | AU-3 dice qué contiene un registro, AU-9 pide protegerlo y CSF 2.0 RS.AN-06 pide preservar su integridad. **Parcial:** ninguna enumera las exclusiones |
| Autoridad que inicia la recuperación | SP 800-184 §2.3.3 dice quién puede decidir iniciar, advierte de que empezar antes de entender la huella del adversario puede alertarlo y pide definir quién tiene autoridad; CSF 2.0 RS.MA-05 y RC.RP-01 piden criterios para iniciar. Coinciden con el valor |
| Credenciales nuevas, acotadas y de vida corta | IA-5 pide renovar y revocar; la guía de AC-2 dice que las cuentas de emergencia son de uso corto; IR 8374r1 PR.AA-01 trata de cómo se emiten y revocan. **Hipótesis (valor):** las 12 horas son del laboratorio; ninguna fija una vida |
| Copia anterior al compromiso | SP 1800-11B §4.1.1 usa registros y pruebas de corrupción para identificar el último estado bueno y restaurar al punto anterior; SP 800-184 §2.3.4 reconoce que no siempre se conoce la causa raíz. **Hipótesis:** ninguna fija la regla de la fecha ni qué hacer sin una fecha estimada |
| Integridad de la copia contra un manifiesto independiente | CP-9(1) pide probar la integridad, la guía de CP-9 menciona firmas y hash y CSF 2.0 RC.RP-03 pide verificar antes de restaurar. **Parcial:** ninguna pide guardar la referencia fuera del dominio comprometido |
| Aprobación de la reconexión atada y de un solo uso | AC-5 pide dividir funciones y CSF 2.0 RC.RP-06 pide declarar el fin según criterios. **Hipótesis:** ninguna pide la aprobación del dueño ni que sea de un solo uso. La guía #StopRansomware de CISA (fuente no registrada) dice que una autoridad designada declara el fin del incidente |
| Monitoreo reforzado tras la reconexión | SI-4 pide ajustar el monitoreo cuando cambia el riesgo, SP 800-184 §2.3.2 incluye aumentar la intensidad del monitoreo y CP-10 incluye restablecer el monitoreo continuo. **Hipótesis (valor):** los 14 días y el reaislamiento ante una señal son del laboratorio |
| Rotación de credenciales y claves antes de reconectar | SP 800-184 §6.2.2 (escenario de ejemplo) incluye remediar el almacén de credenciales, las cuentas y los tokens; IA-5 pide cambiar los autenticadores ante un compromiso. **Hipótesis:** ninguna fija que sea antes de reconectar. La guía #StopRansomware de CISA (fuente no registrada) pide restablecer contraseñas y actualizar las claves de cifrado gestionadas por el cliente cuando el entorno esté limpio |
| Copias fuera del alcance del entorno comprometido | SP 800-209 §4.7 e IR-SS-R2 piden aislar las copias de recuperación; CP-9(3) pide guardarlas en una instalación separada. **Parcial:** ninguna dice que la identidad de recuperación sea el único acceso |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Identidad de recuperación independiente | `independiente` | las cuentas que recuperan no comparten dominio ni credenciales con producción, y una credencial de producción no opera la recuperación | El atacante conserva el control durante la recuperación y la vuelve a cifrar. | Mantener un dominio paralelo cuesta y requiere ensayo. Ninguna fuente dice que el dominio de recuperación deba ser independiente del de producción: es del patrón. | V01 |
| Red aislada hasta aprobar | `aislada hasta aprobar` | el servicio restaurado permanece aislado hasta que pasa pruebas funcionales y de seguridad y el dueño aprueba la reconexión | Se reconecta un sistema aún comprometido. | El aislamiento retrasa el regreso del servicio. Ninguna de las fuentes leídas pide que sea el dueño quien apruebe la reconexión: es del patrón. | V02 |
| Restauración verificada | `verificada` | antes de reconectar, la copia está verificada y el servicio restaurado se analiza en busca de señales de compromiso y pasa su prueba funcional | Se restaura el mismo código malicioso. | El análisis retrasa la recuperación; se hace en paralelo cuando es posible. Las fuentes piden verificar y analizar; qué indicadores buscar depende del caso. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible; la respuesta al origen no explica por qué falló | El registro se convierte en otra fuente de secretos, y justo la credencial de recuperación es lo que el atacante busca. | Menos detalle para investigar; se compensa con referencias a la evidencia. Ninguna fuente enumera las exclusiones: son del patrón. | V04 |
| Autoridad que inicia la recuperación | `equipo de crisis designado` | la recuperación la inicia el equipo de crisis designado, atada al incidente | Cualquiera inicia una recuperación y puede alertar al adversario o restaurar antes de contener. | Una sola vía de autorización retrasa si el equipo no está disponible; conviene un suplente documentado. | V05 |
| Credenciales nuevas, acotadas y de vida corta | `nuevas, de vida corta y acotadas` | las credenciales de recuperación se emiten de cero, valen solo en el entorno de recuperación, vencen en 12 horas y se revocan al cerrar | Una credencial reutilizada o con alcance sobre producción le sirve al atacante, y una sin vencimiento queda como cuenta olvidada. | Una vida corta exige un emisor disponible durante la crisis. Los 12 horas son del laboratorio; ninguna fuente fija una vida. | V06 |
| Copia anterior al compromiso | `anterior a la fecha estimada del compromiso` | solo se restaura una copia anterior a la fecha estimada del compromiso; sin fecha estimada no se restaura | Se restaura una copia que ya trae al atacante. | Una fecha de compromiso muy conservadora aumenta la pérdida de datos. Ninguna fuente fija la regla de la fecha: es del patrón; la estimación de la fecha depende del caso. | V07 |
| Integridad de la copia contra un manifiesto independiente | `huella comparada con un manifiesto independiente` | la huella de cada copia se compara con un manifiesto guardado fuera del dominio comprometido; una copia sin coincidencia no se restaura | Una copia alterada junto con su propia huella pasa por íntegra. | Mantener un manifiesto aparte añade un proceso a cada copia. Las fuentes piden verificar la integridad; guardar la referencia fuera del dominio comprometido es del patrón. | V08 |
| Aprobación de la reconexión atada y de un solo uso | `dueño distinto de quien opera, de ese servicio y de un solo uso` | la reconexión la aprueba el dueño del servicio, autenticado y distinto de quien ejecuta, con una aprobación de ese servicio que se consume al reconectar | Quien opera la recuperación se aprueba a sí mismo, o una aprobación vieja sirve para otro servicio. | Una aprobación por reconexión añade un paso en plena crisis. Ninguna fuente pide la aprobación del dueño ni que sea de un solo uso: es del patrón. | V09 |
| Monitoreo reforzado tras la reconexión | `reforzado por 14 días, con reaislamiento` | tras la reconexión el servicio se monitorea con más intensidad durante un período, y una señal de reaparición lo vuelve a aislar | El ataque reaparece y nadie lo ve hasta que cifra todo otra vez. | Un monitoreo reforzado genera más alertas y carga al equipo. Los 14 días son del laboratorio; ninguna fuente fija el período. | V10 |
| Rotación de credenciales y claves antes de reconectar | `rotadas antes de reconectar` | las credenciales y las claves que el atacante pudo conocer se rotan antes de reconectar el servicio | Se reconecta con credenciales que el atacante aún conoce. | Rotar todo retrasa la reconexión y puede romper integraciones. Las fuentes piden remediar las credenciales; que sea antes de reconectar es del patrón. | V11 |
| Copias fuera del alcance del entorno comprometido | `solo accesibles con la identidad de recuperación` | las copias solo se leen con la identidad de recuperación; las credenciales de producción no las alcanzan | El atacante cifra o borra las copias con las credenciales de producción y no queda de dónde recuperar. | Aislar las copias complica su gestión diaria y las pruebas de restauración. Las fuentes piden aislarlas; usar la identidad de recuperación como único acceso es del patrón. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Administrador de recuperación aislada | [Parámetros del componente](config.yaml) | [Identidad de recuperación independiente](Validacion.md#v01)<br>[Restauración verificada](Validacion.md#v03)<br>[Autoridad que inicia la recuperación](Validacion.md#v05)<br>[Credenciales nuevas, acotadas y de vida corta](Validacion.md#v06)<br>[Copia anterior al compromiso](Validacion.md#v07)<br>[Integridad de la copia contra un manifiesto independiente](Validacion.md#v08)<br>[Copias fuera del alcance del entorno comprometido](Validacion.md#v12) |
| Servicio restaurado | [Parámetros del componente](config.yaml) | [Red aislada hasta aprobar](Validacion.md#v02)<br>[Aprobación de la reconexión atada y de un solo uso](Validacion.md#v09)<br>[Monitoreo reforzado tras la reconexión](Validacion.md#v10)<br>[Rotación de credenciales y claves antes de reconectar](Validacion.md#v11) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_recuperacion_simulada.py`](pruebas/test_recuperacion_simulada.py) | Criterio de V01 a V12 contra un orquestador de recuperación simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con copias, manifiesto y credenciales sintéticos y efímeros generados al ejecutar, y contra variantes defectuosas de `config.yaml`. No hay copias, backups, restauraciones, credenciales ni sistemas reales: ninguna prueba restaura, borra ni toca otro sistema. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Copia dudosa: usar una anterior verificada.
- Reinfección detectada: volver al aislamiento; una señal dentro del período reforzado reaísla el servicio y la reconexión pide una aprobación nueva.
- Credenciales independientes inexistentes: crear antes del ejercicio, no durante la crisis.
- Fecha del compromiso desconocida: no se restaura; se pide la estimación al equipo de respuesta a incidentes.
- Emisor de credenciales no disponible: la recuperación se detiene hasta que el dominio de recuperación emita; no se usa una credencial de producción.
- Credencial de recuperación comprometida: se revoca y se emite otra; no se reutiliza.
- Aprobador no disponible: no hay aprobación y el servicio sigue aislado hasta que el dueño apruebe. El patrón no modela un aprobador de respaldo: es una decisión abierta del autor y, si se decide uno, necesitará su propio parámetro y su propio caso.

## Riesgo residual y límites

- **Fecha del compromiso:** la regla de la copia depende de una estimación que hace el equipo de respuesta; una estimación errónea deja pasar una copia comprometida o descarta una buena. SP 800-184 §2.3.4 reconoce que no siempre se conoce la causa raíz.
- **Valores:** las 12 horas de las credenciales y los 14 días del monitoreo reforzado son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-184, SP 800-209, SP 1800-11, CSF 2.0 e IR 8374r1 con su PDF. OWASP no aplica: el patrón no es una API ni una aplicación. No se leyó el Reglamento DORA (EUR-Lex devolvió una página sin el texto del reglamento); ISO 22301 e ISO 27001 son de pago y no se contrastaron; la guía de resiliencia cibernética de la CISA no estuvo accesible.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que un orquestador real las cumpla. Quedan manuales que el dominio real sea independiente (V01), las reglas reales de red (V02), el análisis real de compromiso y la prueba funcional (V03), el registro real (V04), la designación real del equipo (V05), el emisor y la revocación reales (V06), la estimación de la fecha (V07), el almacén real del manifiesto (V08), la autenticación real y el aprobador de respaldo (V09), la detección real (V10), la rotación real (V11) y el aislamiento real del almacén de copias (V12).
- **Límite del simulador:** la aprobación se ata al servicio y se consume con la reconexión, pero no vence con el tiempo; su vencimiento real queda manual (V09). El tiempo es un número que manda la prueba.
- **No modelado:** la contención y la erradicación, la forense, la comunicación con las partes interesadas (CSF 2.0 RC.CO-03) y la negociación quedan fuera.
- **Dependencia con el dominio 04:** el dominio de recuperación, el emisor de las credenciales y la identidad del aprobador dependen de los patrones de identidades. Solo se registra.
- **Dependencia con el dominio 06:** el aislamiento de red del entorno de recuperación lo ejecuta la red. Solo se registra.
- **Dependencia con el dominio 09:** el entorno limpio y las copias en plataformas de nube dependen de Cloud y Plataformas. Solo se registra.
- **Dependencia con el dominio 11:** la detección y el monitoreo reforzado dependen de Operaciones de Seguridad. Solo se registra.
- **Dependencia con el dominio 12:** la contención, la erradicación, la causa raíz y la fecha estimada del compromiso son de Respuesta a Incidentes. Solo se registra.
- **Dependencia con Backup y Restauración y Disaster Recovery (dominio 13):** la segregación de las copias y el orden de restauración son de esas capacidades. Solo se registra.
- **Citas:** no tuvieron revisión independiente.
- **Relación con Restauración ordenada por dependencias (Disaster Recovery, dominio 13):** el orden de restauración es de ese patrón, que no modela la higiene de lo restaurado y remite a este. La credencial de recuperación vale 12 horas aquí y 60 minutos allí: son dos valores de laboratorio distintos, no una contradicción. Ninguno manda sobre el otro; quien aplique ambos sobre un mismo servicio fija un único valor según su riesgo.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Crear el dominio de recuperación independiente, con un emisor de credenciales fuera del dominio de producción, y designar al equipo de crisis y a su suplente.
2. Guardar las copias y un manifiesto de integridad fuera del alcance de las credenciales de producción; verificar las copias de forma periódica.
3. Acordar con respuesta a incidentes cómo se estima la fecha del compromiso.
4. Definir quién es el dueño que aprueba la reconexión y cómo se rotan las credenciales y las claves.
5. Definir el período y el nivel del monitoreo reforzado y el reaislamiento ante una señal.
6. Ensayar la recuperación limpia.
7. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5, SC-7, SC-7(21), IR-4, CP-10, SI-4, AU-3, AU-9, AC-2, AC-5, CP-9, CP-9(1) y CP-9(3). Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-27; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final): §2.3.2, §2.3.3, §2.3.4 y §6.2.2. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 800-209](https://csrc.nist.gov/pubs/sp/800/209/final): §4.7, IR-SS-R2 e IR-SS-R3. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST SP 1800-11](https://csrc.nist.gov/pubs/sp/1800/11/final): volumen B, §4.1.1 y §4.1.2. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [NIST CSF 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final): RC.RP-01, RC.RP-03, RC.RP-05, RC.RP-06, RS.MA-05 y RS.AN-06. Se leyó el texto de los resultados en el PDF el 2026-12-27.
- [NIST IR 8374 Rev.1](https://csrc.nist.gov/pubs/ir/8374/r1/final): PR.AA-01 y las recomendaciones para facilitar la recuperación de un futuro ataque. Se leyeron los pasajes citados del PDF el 2026-12-27.
- [CISA #StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide) (fuente no registrada en sources.json): se leyó la sección de recuperación el 2026-12-27 y aporta agregar solo sistemas limpios a una red de recuperación, restablecer contraseñas y actualizar claves de cifrado gestionadas por el cliente cuando el entorno esté limpio, y que una autoridad designada declare el fin del incidente. No se usa como cita de un parámetro.
- [OSA SP-034 Cyber Resilience](../../../../osa/patterns/sp-034.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-034/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Es el equivalente más cercano y coincide con este patrón en CP-9, CP-10, SC-7, IA-5, AC-5 y AC-2. Trae T-CR-001 (ransomware que cifra producción; CP-09, CP-06, SC-28, CP-10), T-CR-003 (compromiso de la infraestructura de copias; SC-07, AC-02, CP-06, SC-32) que corresponde a V12, T-CR-004 (compromiso del controlador de dominio; IA-02, AC-02, CP-02, CP-09) que corresponde a V01, T-CR-006 (sabotaje interno de la recuperación; AC-05, AC-02, AU-02, CP-09) que corresponde a V09 y T-CR-007 (ataque coordinado a producción y copias; SC-07, SC-32, CP-06, CP-07). Ninguna trae una amenaza de reconexión prematura ni de la fecha del compromiso.
- [OSA SP-031 Security Monitoring and Response](../../../../osa/patterns/sp-031.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-031/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. Trae T-SMR-002 (despliegue de ransomware; SI-04, IR-04, CP-09, CP-10) y T-SMR-005 (compromiso de credenciales; AU-02, AC-07, IA-05, SI-04), que coinciden con V10 y V06.
- Los demás valores (12 horas de las credenciales, 14 días del monitoreo reforzado, la aprobación del dueño y que sea de un solo uso) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
