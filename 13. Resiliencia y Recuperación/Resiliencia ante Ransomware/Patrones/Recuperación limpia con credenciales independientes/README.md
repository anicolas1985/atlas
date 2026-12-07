# Recuperación limpia con credenciales independientes

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. La recuperación tras un ataque de cifrado se hace en un entorno aislado, con identidades independientes de producción y reconexión solo con aprobación.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Dominio administrativo independiente, entorno limpio, verificación de la copia y reconexión aprobada |
| Fuera de alcance | Detección del ataque y negociación |

## Aplicabilidad

**Úsalo cuando:** un ataque de cifrado puede comprometer también la identidad de producción y las copias, y restaurar con las mismas credenciales reintroduciría al atacante.

**No lo uses (o adáptalo) cuando:** no hay riesgo de compromiso de la identidad de producción.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Tras un ataque de cifrado, el equipo restaura desde la copia usando las mismas cuentas de administración de producción. El atacante, que aún las controlaba, vuelve a cifrar todo en cuanto se reconecta la red. Se pierden dos días más.

**La idea.** El equipo de crisis recupera en un entorno aislado y limpio, con identidades administrativas independientes de producción. Verifica la integridad de la copia y la ausencia de señales de compromiso; el servicio restaurado solo se reconecta tras pruebas funcionales y de seguridad aprobadas por el dueño, y se monitorea la reaparición.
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

Credenciales nuevas y una copia verificada como limpia.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ADM["Recuperación aislada<br/>&nbsp;"]
  B["🛡️ Administración de recuperación aislada"]
  CRD[("🔑 Credenciales independientes<br/>del entorno comprometido")]
  COP{{"✔️ Copia verificada limpia"}}
 end
 B -->|"F05 · emitir credenciales independientes"| CRD
 B -->|"F06 · verificar copia limpia"| COP
 style ADM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Administración de recuperación aislada → Credenciales independientes | Emisión | cuentas nuevas | 🔒 interno | No se reutiliza nada del entorno comprometido |
| F06 | Administración de recuperación aislada → Copia verificada limpia | Verificación | copia, fecha, análisis | 🔒 interno | La copia debe preceder al compromiso |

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
 end
 subgraph OPS["Evidencia protegida<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · restauración y reconexión 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style ADM fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style SER fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Administración de recuperación aislada → Servicio restaurado | Restauración y habilitación controlada | restore_ref, scan_ref, functional_test, reconnect_approval | 🔒 confidencial | El dueño confirma funcionalidad y seguridad; se preserva la evidencia y se monitorea la reaparición. |
| F04 | Administración de recuperación aislada → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
 participant n_C as ⚙️ Servicio restaurado<br/>reconexión aprobada
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se autoriza la recuperación
 n_A->>n_B: F01 · autorización y copia 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_COP: 2. Se prepara con identidad independiente
 n_B->>n_CRD: F05 · emitir credenciales independientes
 n_B->>n_COP: F06 · verificar copia limpia
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se restaura y se reconecta con aprobación
 n_B->>n_C: F02 · restauración y reconexión 🔒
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
 subgraph S1["1 · Separar la identidad"]
  direction TB
  sp1[" "]:::sep
  c1_1["Identidad de recuperación independiente"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Verificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Restauración verificada"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Aislar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Red aislada hasta aprobar"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CP-9"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IR-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · CP-10"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/13.%20Resiliencia%20y%20Recuperaci%C3%B3n/Resiliencia%20ante%20Ransomware/Patrones/Recuperaci%C3%B3n%20limpia%20con%20credenciales%20independientes/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Separar la identidad** — _¿Con qué cuentas?_<br>Si falla: el atacante conserva el control.
- **2 · Verificar** — _¿La copia está limpia?_<br>Si falla: restaurar el mismo daño.
- **3 · Aislar** — _¿Cuándo se reconecta?_<br>Si falla: reinfección.
- **4 · Registrar** — _¿Qué se aprobó?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Separar la identidad | Identidad de recuperación independiente | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Verificar | Restauración verificada | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Aislar | Red aislada hasta aprobar | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [El atacante vuelve con las credenciales de producción](Validacion.md#v01) · [Se restaura una copia ya comprometida](Validacion.md#v03) · [Se reconecta antes de verificar](Validacion.md#v02) · [El ataque reaparece tras reconectar](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CP-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IR-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CP-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | El atacante vuelve con las credenciales de producción | Identidad de recuperación independiente | Identidad de recuperación independiente | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Se restaura una copia ya comprometida | Verificar la copia y buscar señales | Restauración verificada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se reconecta antes de verificar | Red aislada hasta aprobar | Red aislada hasta aprobar | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | El ataque reaparece tras reconectar | Monitoreo reforzado tras la reconexión | Restauración verificada | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Equipo de crisis → Administración de recuperación aislada | Manifiesto de copia y autorización de recuperación | incident_id, backup_ref, clean_env, credential_domain | 🔒 confidencial | El equipo verifica la independencia administrativa, la integridad y la ausencia de señales de compromiso. |
| F05 | Administración de recuperación aislada → Credenciales independientes | Emisión | cuentas nuevas | 🔒 interno | No se reutiliza nada del entorno comprometido |
| F06 | Administración de recuperación aislada → Copia verificada limpia | Verificación | copia, fecha, análisis | 🔒 interno | La copia debe preceder al compromiso |
| F02 | Administración de recuperación aislada → Servicio restaurado | Restauración y habilitación controlada | restore_ref, scan_ref, functional_test, reconnect_approval | 🔒 confidencial | El dueño confirma funcionalidad y seguridad; se preserva la evidencia y se monitorea la reaparición. |
| F03 | Administración de recuperación aislada → Equipo de crisis | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Administración de recuperación aislada → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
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
| Identidad de recuperación independiente | `independiente` | Administrador de recuperación aislada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-9: System Backup; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: Authenticator Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Red aislada hasta aprobar | `aislada` | Servicio restaurado | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IR-4: Incident Handling | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Restauración verificada | `verificada` | Administrador de recuperación aislada | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CP-10: System Recovery and Reconstitution; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: System Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Identidad de recuperación independiente | `independiente` | las cuentas que recuperan no comparten dominio ni credenciales con producción | El atacante conserva el control durante la recuperación. | Mantener un dominio paralelo cuesta y requiere ensayo. | V01 |
| Red aislada hasta aprobar | `aislada` | el servicio restaurado permanece aislado hasta que pasa pruebas funcionales y de seguridad | Se reconecta un sistema aún comprometido. | El aislamiento retrasa el regreso del servicio. | V02 |
| Restauración verificada | `verificada` | antes de reconectar, la copia y el sistema restaurado se analizan en busca de señales de compromiso | Se restaura el mismo código malicioso. | El análisis retrasa la recuperación; se hace en paralelo cuando es posible. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Administrador de recuperación aislada | [Parámetros del componente](config.yaml) | [Identidad de recuperación independiente](Validacion.md#v01)<br>[Restauración verificada](Validacion.md#v03) |
| Servicio restaurado | [Parámetros del componente](config.yaml) | [Red aislada hasta aprobar](Validacion.md#v02) |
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

- Copia dudosa: usar una anterior verificada.
- Reinfección detectada: volver al aislamiento.
- Credenciales independientes inexistentes: crear antes del ejercicio, no durante la crisis.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Crear el dominio de recuperación independiente.
2. Verificar copias de forma periódica.
3. Ensayar la recuperación limpia.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-9: System Backup. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5: Authenticator Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IR-4: Incident Handling. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CP-10: System Recovery and Reconstitution. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-4: System Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
