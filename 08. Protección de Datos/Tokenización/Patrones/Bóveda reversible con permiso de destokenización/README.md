# Bóveda reversible con permiso de destokenización

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un valor sensible se sustituye por un token y recuperar el original exige un permiso distinto y un propósito definido.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Tokenización, bóveda de asociaciones, destokenización autorizada y alcance por propósito |
| Fuera de alcance | Cifrado de datos y gestión de claves |

## Aplicabilidad

**Úsalo cuando:** se necesita usar un dato sensible (por ejemplo, un número de tarjeta) en sistemas que no deben verlo en claro.

**No lo uses (o adáptalo) cuando:** el dato no es sensible o puede eliminarse por completo.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un sistema de reportes necesita agrupar clientes por su documento pero no verlo en claro. Guarda el documento original por «comodidad». Un desarrollador con acceso de lectura lo descarga completo: el sistema de reportes se volvió otro lugar con datos sensibles.

**La idea.** La aplicación pide un token a un servicio que verifica identidad, propósito y alcance, guarda la asociación cifrada en una bóveda y devuelve solo el token. El consumidor trabaja con tokens; recuperar el original requiere otro permiso, para un propósito acotado, y deja evidencia.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se tokeniza el dato sensible**

El originador envía el dato y recibe un token sin valor intrínseco; el original queda en la bóveda.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph ORI["Aplicación originadora<br/>&nbsp;"]
  A["👤 Aplicación originadora<br/>tiene el valor original"]
 end
 subgraph TOK["Servicio de tokenización<br/>&nbsp;"]
  B["🛡️ Servicio de tokenización<br/>identidad, propósito, bóveda"]
  BOV[("🗄️ Bóveda de valores originales")]
 end
 A -->|"F01 · solicitud de tokenización 🔒"| B
 B -->|"F05 · guardar el valor original 🔒"| BOV
 B -->|"F03 · resultado"| A
 style ORI fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style TOK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación originadora → Servicio de tokenización | API autenticada | value, context, request_id | 🔒 confidencial | La bóveda verifica identidad, propósito y alcance, y cifra la asociación bajo una clave controlada. |
| F05 | Servicio de tokenización → Bóveda de valores originales | Almacenamiento seguro | valor cifrado, token | 🔒 confidencial | La bóveda está aislada y cifrada |
| F03 | Servicio de tokenización → Aplicación originadora | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El consumidor trabaja con el token**

Los sistemas posteriores usan solo el token y no ven el dato original.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph TOK["Servicio de tokenización<br/>&nbsp;"]
  B["🛡️ Servicio de tokenización<br/>identidad, propósito, bóveda"]
 end
 subgraph CON["Consumidor del token<br/>&nbsp;"]
  C[("⚙️ Consumidor de token<br/>solo recibe tokens")]
 end
 B -->|"F02 · entrega del token"| C
 style TOK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style CON fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Servicio de tokenización → Consumidor de token | Respuesta de token | token, context, reversible | 🔒 interno | El consumidor solo recibe el token; destokenizar requiere otra autorización. |

**3. Destokenizar exige permiso**

Un permiso explícito por finalidad y un registro de cada recuperación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph TOK["Servicio de tokenización<br/>&nbsp;"]
  B["🛡️ Servicio de tokenización<br/>identidad, propósito, bóveda"]
  PER{{"🔐 Permiso de destokenización<br/>por finalidad"}}
 end
 subgraph CON["Consumidor del token<br/>&nbsp;"]
  C[("⚙️ Consumidor de token<br/>solo recibe tokens")]
  L[("🗄️ Registro protegido")]
 end
 C -->|"F06 · solicitar destokenización"| PER
 B -.->|"F04 · decisión y correlación"| L
 style TOK fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style CON fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Consumidor de token → Permiso de destokenización | Solicitud de destokenización | token, finalidad | 🔒 interno | Solo roles con permiso y finalidad |
| F04 | Servicio de tokenización → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟩 Aplicación · 🟦 Identidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Aplicación originadora<br/>tiene el valor original
 participant n_B as 🛡️ Servicio de tokenización<br/>identidad, propósito, bóveda
 participant n_PER as 🔐 Permiso de destokenización<br/>por finalidad
 participant n_BOV as 🗄️ Bóveda de valores originales
 participant n_C as ⚙️ Consumidor de token<br/>solo recibe tokens
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_BOV: 1. Se tokeniza el dato sensible
 n_A->>n_B: F01 · solicitud de tokenización 🔒
 n_B->>n_BOV: F05 · guardar el valor original 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. El consumidor trabaja con el token
 n_B->>n_C: F02 · entrega del token
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Destokenizar exige permiso
 n_C->>n_PER: F06 · solicitar destokenización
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
 subgraph S1["1 · Tokenizar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Alcance del token por propósito"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Proteger la bóveda"]
  direction TB
  sp2[" "]:::sep
  c2_1["Acceso a la bóveda restringido"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Separar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Rol de destokenización separado"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["La asociación valor y token queda accesible"]:::amen
  g1_2["Un consumidor destokeniza sin permiso"]:::amen
  g1_3["Un token se usa para otro propósito"]:::amen
  g1_4["El token revela el valor original"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PT-2"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Tokenizaci%C3%B3n/Patrones/B%C3%B3veda%20reversible%20con%20permiso%20de%20destokenizaci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Tokenizar** — _¿Qué valor y para qué?_<br>Si falla: valores en claro por todas partes.
- **2 · Proteger la bóveda** — _¿Quién llega a la asociación?_<br>Si falla: bóveda como punto único.
- **3 · Separar** — _¿Quién recupera el original?_<br>Si falla: destokenización libre.
- **4 · Registrar** — _¿Quién recuperó qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Tokenizar | Alcance del token por propósito | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Proteger la bóveda | Acceso a la bóveda restringido | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Separar | Rol de destokenización separado | [Validacion.md#v01](Validacion.md#v01) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [La asociación valor y token queda accesible](Validacion.md#v03) · [Un consumidor destokeniza sin permiso](Validacion.md#v01) · [Un token se usa para otro propósito](Validacion.md#v02) · [El token revela el valor original](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | I · Divulgación de información | La asociación valor y token queda accesible | Acceso restringido a la bóveda | Acceso a la bóveda restringido | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Un consumidor destokeniza sin permiso | Rol de destokenización separado | Rol de destokenización separado | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Un token se usa para otro propósito | Alcance por propósito | Alcance del token por propósito | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | El token revela el valor original | Token sin relación derivable | Alcance del token por propósito | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación originadora → Servicio de tokenización | API autenticada | value, context, request_id | 🔒 confidencial | La bóveda verifica identidad, propósito y alcance, y cifra la asociación bajo una clave controlada. |
| F05 | Servicio de tokenización → Bóveda de valores originales | Almacenamiento seguro | valor cifrado, token | 🔒 confidencial | La bóveda está aislada y cifrada |
| F02 | Servicio de tokenización → Consumidor de token | Respuesta de token | token, context, reversible | 🔒 interno | El consumidor solo recibe el token; destokenizar requiere otra autorización. |
| F06 | Consumidor de token → Permiso de destokenización | Solicitud de destokenización | token, finalidad | 🔒 interno | Solo roles con permiso y finalidad |
| F03 | Servicio de tokenización → Aplicación originadora | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Servicio de tokenización → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"request_id": "R-01", "token": "tok-01", "context": "reportes", "reversible": true}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Rol de destokenización separado | `separado` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: Separation of Duties; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Alcance del token por propósito | `por propósito` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-2: Authority to Process Personally Identifiable Information | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Acceso a la bóveda restringido | `restringido` | Servicio de tokenización | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: Protection of Information at Rest; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: Access Enforcement | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Rol de destokenización separado | `separado` | destokenizar requiere un permiso distinto del de tokenizar y consumir | Quien usa el token puede recuperar el original. | Más roles que mantener. | V01 |
| Alcance del token por propósito | `por propósito` | un token solo vale para el propósito para el que se emitió | Un token se reutiliza en contextos no previstos. | Tokens por propósito multiplican las asociaciones. | V02 |
| Acceso a la bóveda restringido | `restringido` | la bóveda de asociaciones es accesible solo para el servicio, con cifrado y registro | La bóveda se convierte en el mayor objetivo. | Una bóveda muy aislada complica la operación. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Servicio de tokenización | [Parámetros del componente](config.yaml) | [Rol de destokenización separado](Validacion.md#v01)<br>[Alcance del token por propósito](Validacion.md#v02)<br>[Acceso a la bóveda restringido](Validacion.md#v03) |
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

- Servicio no disponible: los consumidores operan con tokens; no se recurre al valor en claro.
- Bóveda comprometida: rotar claves y revisar asociaciones.
- Destokenización masiva: alerta y revisión.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Identificar los valores a tokenizar.
2. Definir los roles de destokenización.
3. Proteger la bóveda.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5: Separation of Duties. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PT-2: Authority to Process Personally Identifiable Information. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-28: Protection of Information at Rest. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-3: Access Enforcement. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
