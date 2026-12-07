# Firewall entre zona de aplicación y datos

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Solo la aplicación puede llegar a la base de datos, por un puerto concreto, y el firewall deniega y registra todo lo demás.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Regla explícita entre zonas, denegación por defecto, registro de denegaciones y control propio de la base de datos |
| Fuera de alcance | Segmentación interna por identidad (otro patrón) y seguridad de la base de datos |

## Aplicabilidad

**Úsalo cuando:** los usuarios y otros servidores pueden conectarse directamente a la base de datos desde su red.

**No lo uses (o adáptalo) cuando:** no hay separación entre zonas ni datos sensibles.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un equipo de usuario infectado explora la red y encuentra el puerto de la base de datos abierto. Aunque requiere credenciales, puede intentar fuerza bruta durante semanas porque nadie bloquea ni registra esas conexiones.

**La idea.** El firewall entre zonas permite solo origen, destino y puerto necesarios para la aplicación, con regla vigente y justificada, y deniega el resto, registrando los intentos. Permitir la red no concede datos: la base autentica y limita roles por su cuenta.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se definen reglas explícitas**

Solo los orígenes, destinos y puertos necesarios; el resto se deniega.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FW["Firewall de zona<br/>&nbsp;"]
  B["🛡️ Firewall de zona<br/>reglas explícitas"]
  REG[/"📜 Reglas explícitas<br/>origen · destino · puerto"/]
 end
 REG -->|"F05 · reglas vigentes"| B
 style FW fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Reglas explícitas → Firewall de zona | Política de red | reglas, versión | 🔒 interno | Se aplican solo reglas revisadas |

**2. El firewall decide cada conexión**

Compara la conexión con las reglas y registra lo permitido y lo negado.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APZ["Zona de aplicación<br/>&nbsp;"]
  A["👤 Aplicación origen<br/>origen permitido"]
 end
 subgraph FW["Firewall de zona<br/>&nbsp;"]
  B["🛡️ Firewall de zona<br/>reglas explícitas"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 A -->|"F01 · conexión entre zonas"| B
 B -->|"F03 · resultado"| A
 B -.->|"F04 · decisión y correlación"| L
 style APZ fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style FW fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación origen → Firewall de zona | TCP sobre red controlada | src_zone, dst_zone, dst_port, protocol, flow_ref | 🔒 interno | El firewall evalúa una regla explícita por origen, destino, dirección y vigencia. |
| F03 | Firewall de zona → Aplicación origen | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Firewall de zona → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

**3. La base autentica igualmente**

Aunque el firewall permita la conexión, la base exige credenciales propias.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FW["Firewall de zona<br/>&nbsp;"]
  B["🛡️ Firewall de zona<br/>reglas explícitas"]
 end
 subgraph DAT["Zona de datos<br/>&nbsp;"]
  C[("⚙️ Base de datos<br/>autentica y limita rol")]
  BAS["🛡️ Autenticación de la base"]
 end
 B -->|"F02 · conexión permitida 🔒"| C
 C -->|"F06 · autenticar la conexión"| BAS
 style FW fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Firewall de zona → Base de datos | TCP permitido y TLS de aplicación | src, dst, port, decision | 🔒 confidencial | La base autentica al cliente y limita el rol; permitir red no concede acceso a datos. |
| F06 | Base de datos → Autenticación de la base | Autenticación de base | usuario, método | 🔒 interno | Sin credenciales, se rechaza |

_Zonas: 🟩 Aplicación · 🟧 Borde · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Aplicación origen<br/>origen permitido
 participant n_B as 🛡️ Firewall de zona<br/>reglas explícitas
 participant n_REG as 📜 Reglas explícitas<br/>origen · destino · puerto
 participant n_C as ⚙️ Base de datos<br/>autentica y limita rol
 participant n_BAS as 🛡️ Autenticación de la base
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_B,n_REG: 1. Se definen reglas explícitas
 n_REG->>n_B: F05 · reglas vigentes
 end
 rect rgb(236,253,245)
 Note over n_A,n_L: 2. El firewall decide cada conexión
 n_A->>n_B: F01 · conexión entre zonas
 n_B->>n_A: F03 · resultado
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(255,244,229)
 Note over n_B,n_BAS: 3. La base autentica igualmente
 n_B->>n_C: F02 · conexión permitida 🔒
 n_C->>n_BAS: F06 · autenticar la conexión
 end
```
<!-- /atlas:secuencia -->

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Cerrar por defecto"]
  direction TB
  sp1[" "]:::sep
  c1_1["Denegación por defecto"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Permitir lo necesario"]
  direction TB
  sp2[" "]:::sep
  c2_1["Regla explícita app a base"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Autenticar en destino"]
  direction TB
  sp3[" "]:::sep
  c3_1["Autenticación propia de la base"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Registro de denegaciones"]:::ctl
  c4_2["Datos excluidos del registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un equipo no autorizado alcanza el puerto de la base"]:::amen
  g1_2["Reglas amplias y obsoletas"]:::amen
  g1_3["Se asume que quien llega a la red puede leer datos"]:::amen
  g1_4["Los intentos denegados no se registran"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-7"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CM-7"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · IA-5"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/06.%20Redes%20e%20Infraestructura/Segmentaci%C3%B3n/Patrones/Firewall%20entre%20zona%20de%20aplicaci%C3%B3n%20y%20datos/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Cerrar por defecto** — _¿Qué está prohibido?_<br>Si falla: accesos amplios.
- **2 · Permitir lo necesario** — _¿Qué flujo se declara?_<br>Si falla: reglas amplias.
- **3 · Autenticar en destino** — _¿La base confía en la red?_<br>Si falla: acceso con solo llegar.
- **4 · Registrar** — _¿Qué se denegó?_<br>Si falla: escaneos invisibles.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Cerrar por defecto | Denegación por defecto | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Permitir lo necesario | Regla explícita app a base | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Autenticar en destino | Autenticación propia de la base | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Registro de denegaciones | [Validacion.md#v04](Validacion.md#v04) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Un equipo no autorizado alcanza el puerto de la base](Validacion.md#v01) · [Reglas amplias y obsoletas](Validacion.md#v02) · [Se asume que quien llega a la red puede leer datos](Validacion.md#v03) · [Los intentos denegados no se registran](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-7](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un equipo no autorizado alcanza el puerto de la base | Denegación por defecto | Denegación por defecto | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Reglas amplias y obsoletas | Regla explícita con vigencia | Regla explícita app a base | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Se asume que quien llega a la red puede leer datos | La base autentica y limita roles | Autenticación propia de la base | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Los intentos denegados no se registran | Registrar denegaciones y permisos contextuales | Registro de denegaciones | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Reglas explícitas → Firewall de zona | Política de red | reglas, versión | 🔒 interno | Se aplican solo reglas revisadas |
| F01 | Aplicación origen → Firewall de zona | TCP sobre red controlada | src_zone, dst_zone, dst_port, protocol, flow_ref | 🔒 interno | El firewall evalúa una regla explícita por origen, destino, dirección y vigencia. |
| F02 | Firewall de zona → Base de datos | TCP permitido y TLS de aplicación | src, dst, port, decision | 🔒 confidencial | La base autentica al cliente y limita el rol; permitir red no concede acceso a datos. |
| F06 | Base de datos → Autenticación de la base | Autenticación de base | usuario, método | 🔒 interno | Sin credenciales, se rechaza |
| F03 | Firewall de zona → Aplicación origen | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Firewall de zona → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"src_zone": "app", "dst_zone": "data", "dst_port": 5432, "protocol": "tcp", "decision": "allow", "flow_ref": "FL-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Denegación por defecto | `deny` | Firewall de zona | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-7: Boundary Protection; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: Information Flow Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Regla explícita app a base | `origen, destino y puerto concretos` | Firewall de zona | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-7: Least Functionality | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Autenticación propia de la base | `requerida` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-5: Authenticator Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Registro de denegaciones | `denegaciones y permisos contextuales` | Firewall de zona | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: Audit Record Generation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Denegación por defecto | `deny` | todo lo que no esté explícitamente permitido se deniega | Cualquier equipo de la red llega a los datos. | Denegar sin inventario de flujos rompe aplicaciones. | V01 |
| Regla explícita app a base | `origen, destino y puerto concretos` | una regla por flujo necesario, con origen y puerto concretos, responsable y fecha de revisión | Reglas amplias que permiten más de lo necesario. | Reglas muy específicas requieren cambios por cada ajuste. | V02 |
| Autenticación propia de la base | `requerida` | la base autentica a cada cliente y limita el rol por su cuenta, aunque la red lo permita | Quien llega a la red lee datos. | Gestionar credenciales por aplicación añade operación. | V03 |
| Registro de denegaciones | `denegaciones y permisos contextuales` | registrar denegaciones y permisos relevantes con alertas por patrón | Los escaneos pasan sin que nadie los vea. | Registrar todo genera volumen; se acota a lo relevante. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Firewall de zona | [Parámetros del componente](config.yaml) | [Denegación por defecto](Validacion.md#v01)<br>[Regla explícita app a base](Validacion.md#v02)<br>[Registro de denegaciones](Validacion.md#v04) |
| Base de datos | [Parámetros del componente](config.yaml) | [Autenticación propia de la base](Validacion.md#v03) |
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

- Firewall caído: comportamiento definido (cerrar por defecto).
- Regla temporal: con responsable y vencimiento.
- Aplicación nueva: flujo declarado y revisado antes de abrir.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar flujos aplicación a datos.
2. Cerrar por defecto y abrir lo necesario.
3. Revisar las reglas periódicamente.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-7: Boundary Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-4: Information Flow Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-7: Least Functionality. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): IA-5: Authenticator Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-12: Audit Record Generation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
