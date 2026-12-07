# Acceso móvil condicionado por postura e integridad

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El backend solo atiende a un dispositivo móvil cuya postura reciente es confiable, y trata las señales alteradas o vencidas como riesgo, no como éxito.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Reporte de postura, validación de atestación y frescura, decisión por postura y autorización por objeto |
| Fuera de alcance | Gestión del ciclo de vida del dispositivo y protección contra malware |

## Aplicabilidad

**Úsalo cuando:** los datos corporativos se consultan desde móviles cuyo estado de seguridad nadie verifica.

**No lo uses (o adáptalo) cuando:** no hay acceso móvil a datos corporativos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un teléfono con root y un sistema operativo sin actualizar accede a la aplicación corporativa con credenciales válidas. El backend solo comprueba la sesión; malware con permisos elevados lee los datos de clientes.

**La idea.** El dispositivo reporta su postura (versión, cumplimiento, atestación cuando existe) a un servicio que valida origen y frescura. El backend decide combinando token, postura confiable y permiso por objeto; una señal ausente, vieja o alterada degrada o niega el acceso.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El dispositivo prueba su integridad**

La app obtiene una atestación firmada de la plataforma y el MDM reporta la postura.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOV["App y dispositivo móvil<br/>&nbsp;"]
  A["👤 App y dispositivo<br/>reporta su estado"]
  ATE[("🛡️ Atestación de integridad<br/>del dispositivo y de la app")]
 end
 subgraph MDM["MDM y servicio de postura<br/>&nbsp;"]
  B["🛡️ MDM y servicio de postura<br/>atestación, frescura"]
 end
 A -->|"F05 · solicitar atestación 🔒"| ATE
 A -->|"F01 · reporte de postura"| B
 style MOV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MDM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | App y dispositivo → Atestación de integridad | Atestación de plataforma | nonce, integridad, versión | 🔒 confidencial | El nonce evita la reutilización |
| F01 | App y dispositivo → MDM y servicio de postura | HTTPS con reporte autenticado | device_ref, os_version, compliance, observed_at | 🔒 interno | El servicio valida la atestación cuando existe, el origen y la frescura; las señales no equivalen a una prueba de integridad. |

**2. Se decide según la sensibilidad**

El servicio cruza la atestación, la postura y el riesgo con la sensibilidad del recurso.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MOV["App y dispositivo móvil<br/>&nbsp;"]
  A["👤 App y dispositivo<br/>reporta su estado"]
 end
 subgraph MDM["MDM y servicio de postura<br/>&nbsp;"]
  B["🛡️ MDM y servicio de postura<br/>atestación, frescura"]
  RIE[("📊 Señal de riesgo")]
 end
 subgraph BAC["Backend de negocio<br/>&nbsp;"]
  POL{{"⚖️ Política de acceso<br/>sensibilidad × postura"}}
 end
 B -.->|"F06 · consultar riesgo del dispositivo"| RIE
 B -->|"F07 · evaluar sensibilidad × postura"| POL
 B -->|"F03 · resultado"| A
 style MOV fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style MDM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BAC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | MDM y servicio de postura → Señal de riesgo | Consulta de riesgo | device_id, señales | 🔒 interno | La ausencia de señal se trata como riesgo |
| F07 | MDM y servicio de postura → Política de acceso | Evaluación de política | recurso, postura | 🔒 interno | Denegar por defecto |
| F03 | MDM y servicio de postura → App y dispositivo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. El backend aplica la decisión**

El backend acepta solo decisiones vigentes y autoriza por objeto.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph MDM["MDM y servicio de postura<br/>&nbsp;"]
  B["🛡️ MDM y servicio de postura<br/>atestación, frescura"]
 end
 subgraph BAC["Backend de negocio<br/>&nbsp;"]
  C[("⚙️ Backend de negocio<br/>token, postura, permiso")]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · API con token y postura 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style MDM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style BAC fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | MDM y servicio de postura → Backend de negocio | HTTPS con token y decisión | subject, device_ref, posture_decision, decision_ref | 🔒 confidencial | El backend valida el token, la postura confiable y el permiso sobre el objeto. |
| F04 | MDM y servicio de postura → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada azul = consulta de identidad · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 App y dispositivo<br/>reporta su estado
 participant n_ATE as 🛡️ Atestación de integridad<br/>del dispositivo y de la app
 participant n_B as 🛡️ MDM y servicio de postura<br/>atestación, frescura
 participant n_RIE as 📊 Señal de riesgo
 participant n_C as ⚙️ Backend de negocio<br/>token, postura, permiso
 participant n_POL as ⚖️ Política de acceso<br/>sensibilidad × postura
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El dispositivo prueba su integridad
 n_A->>n_ATE: F05 · solicitar atestación 🔒
 n_A->>n_B: F01 · reporte de postura
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. Se decide según la sensibilidad
 n_B-->>n_RIE: F06 · consultar riesgo del dispositivo
 n_B->>n_POL: F07 · evaluar sensibilidad × postura
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. El backend aplica la decisión
 n_B->>n_C: F02 · API con token y postura 🔒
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
 subgraph S1["1 · Reportar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Versión mínima del sistema operativo"]:::ctl
  c1_2["Política ante root o jailbreak"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Verificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Antigüedad de la señal"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Autorizar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Autorización por objeto"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Postura falsificada o vencida"]:::amen
  g1_2["Un dispositivo con root accede"]:::amen
  g1_3["Sistema operativo sin soporte accede a datos"]:::amen
  g1_4["Una sesión sigue válida con un dispositivo ya comprometido"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_5["OWASP API Security Top 10 2023 · API1"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/Dispositivos%20M%C3%B3viles/Patrones/Acceso%20m%C3%B3vil%20condicionado%20por%20postura%20e%20integridad/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Reportar** — _¿Qué dice el dispositivo?_<br>Si falla: señales falsas.
- **2 · Verificar** — _¿Es reciente y confiable?_<br>Si falla: decidir con datos viejos.
- **3 · Autorizar** — _¿Puede ver este objeto?_<br>Si falla: buena postura = permiso.
- **4 · Registrar** — _¿Qué se decidió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Reportar | Versión mínima del sistema operativo | [Validacion.md#v01](Validacion.md#v01) |
|  | Política ante root o jailbreak | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Verificar | Antigüedad de la señal | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Autorizar | Autorización por objeto | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Postura falsificada o vencida](Validacion.md#v03) · [Un dispositivo con root accede](Validacion.md#v02) · [Sistema operativo sin soporte accede a datos](Validacion.md#v01) · [Una sesión sigue válida con un dispositivo ya comprometido](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [OWASP API Security Top 10 2023 · API1](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Postura falsificada o vencida | Validar origen y frescura de la señal | Antigüedad de la señal | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Un dispositivo con root accede | Política para root y jailbreak | Política ante root o jailbreak | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Sistema operativo sin soporte accede a datos | Versión mínima basada en riesgo | Versión mínima del sistema operativo | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Una sesión sigue válida con un dispositivo ya comprometido | Decidir con la postura vigente | Antigüedad de la señal | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | App y dispositivo → Atestación de integridad | Atestación de plataforma | nonce, integridad, versión | 🔒 confidencial | El nonce evita la reutilización |
| F01 | App y dispositivo → MDM y servicio de postura | HTTPS con reporte autenticado | device_ref, os_version, compliance, observed_at | 🔒 interno | El servicio valida la atestación cuando existe, el origen y la frescura; las señales no equivalen a una prueba de integridad. |
| F06 | MDM y servicio de postura → Señal de riesgo | Consulta de riesgo | device_id, señales | 🔒 interno | La ausencia de señal se trata como riesgo |
| F07 | MDM y servicio de postura → Política de acceso | Evaluación de política | recurso, postura | 🔒 interno | Denegar por defecto |
| F02 | MDM y servicio de postura → Backend de negocio | HTTPS con token y decisión | subject, device_ref, posture_decision, decision_ref | 🔒 confidencial | El backend valida el token, la postura confiable y el permiso sobre el objeto. |
| F03 | MDM y servicio de postura → App y dispositivo | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | MDM y servicio de postura → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"device_ref": "dev-01", "os_version": "supported", "compliance": "compliant", "observed_at": "2030-01-01T00:00:00Z", "posture_decision": "allow"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Versión mínima del sistema operativo | `con soporte, por riesgo` | MDM y servicio de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-2: Flaw Remediation; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: Configuration Settings | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Política ante root o jailbreak | `definida` | MDM y servicio de postura | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: Least Functionality | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Antigüedad de la señal | `según contexto` | Backend de negocio | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: System Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Autorización por objeto | `siempre` | Backend de negocio | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) · API1:2023 Broken Object Level Authorization; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Versión mínima del sistema operativo | `con soporte, por riesgo` | exigir versiones con soporte; el nivel exacto depende de la sensibilidad del dato | Dispositivos con vulnerabilidades conocidas acceden a datos. | Exigir la última versión deja sin acceso a usuarios legítimos. | V01 |
| Política ante root o jailbreak | `definida` | un dispositivo con root o jailbreak no accede a datos sensibles; la política indica qué hacer con el resto | Un dispositivo comprometido lee datos. | Detectar root falla en ambos sentidos; se combina con atestación. | V02 |
| Antigüedad de la señal | `según contexto` | la postura tiene una vigencia máxima según la sensibilidad; vencida, equivale a desconocida | Se decide con una postura vieja. | Vigencias cortas obligan a reportes frecuentes y gastan batería. | V03 |
| Autorización por objeto | `siempre` | aun con buena postura, el backend autoriza cada objeto | La postura buena se toma como permiso. | Reglas por objeto añaden desarrollo. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| MDM y servicio de postura | [Parámetros del componente](config.yaml) | [Versión mínima del sistema operativo](Validacion.md#v01)<br>[Política ante root o jailbreak](Validacion.md#v02) |
| Backend de negocio | [Parámetros del componente](config.yaml) | [Antigüedad de la señal](Validacion.md#v03)<br>[Autorización por objeto](Validacion.md#v04) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado: pasa; se comprobó que falla si se relaja un valor. |


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Servicio de postura caído: acceso reducido según sensibilidad, no abierto.
- Atestación no disponible: señal tratada como menos confiable.
- Falso positivo de root: proceso de apelación con revisión manual.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API1:2023 se citó para la autorización por objeto.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir la postura mínima por sensibilidad.
2. Validar atestación cuando exista.
3. Autorizar por objeto en el backend.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-2: Flaw Remediation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-6: Configuration Settings. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-7: Least Functionality. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-4: System Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/): API1:2023 Broken Object Level Authorization. Contrastado con su texto.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
