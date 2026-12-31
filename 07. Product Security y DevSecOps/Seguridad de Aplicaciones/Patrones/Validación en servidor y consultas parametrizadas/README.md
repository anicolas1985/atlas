# Validación en servidor y consultas parametrizadas

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. El servidor valida todo lo que recibe contra un esquema, consulta con parámetros y codifica lo que devuelve según el contexto, sin confiar en lo que valida el cliente.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente y revisión independiente de las citas aprobada; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Revisión independiente de citas: aprobada el 2026-12-22 (tanda 1 de la ola 1, [informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-014226-review.md)); revisión humana pendiente |
| Alcance | Validación de entrada, consultas parametrizadas, rol mínimo de base de datos, codificación de salida, errores genéricos y registro sin datos del usuario sin neutralizar |
| Fuera de alcance | Autenticación, gestión de sesión, autorización por objeto o por tenant (ver [API REST](../../../Seguridad%20de%20APIs/Patrones/API%20REST/README.md)) y validación de archivos |

## Aplicabilidad

**Úsalo cuando:** una aplicación construye consultas o respuestas con datos del usuario y se apoya en validaciones del navegador.

**No lo uses (o adáptalo) cuando:** hay una capa que ya impone esquema, parámetros y codificación con evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un formulario de búsqueda arma la consulta SQL concatenando el texto escrito. Un atacante escribe `' OR '1'='1` y obtiene todos los registros. Las validaciones de formato estaban en el navegador, que él evitó llamando directamente a la API.

**La idea.** El backend valida cada petición contra un esquema de lo permitido (tipos, longitudes, formatos), usa sentencias preparadas con parámetros y ejecuta con un rol de base de datos mínimo. La salida se codifica según dónde se inserta, de modo que un dato nunca se interprete como código.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. La entrada llega al servidor**

El cliente envía datos que se tratan como no confiables.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente web<br/>&nbsp;"]
  A["👤 Cliente web<br/>no confiable"]
 end
 subgraph APP["Backend de aplicación<br/>&nbsp;"]
  B["🛡️ Backend de aplicación<br/>esquema, autorización, codificación"]
 end
 A -->|"F01 · petición con datos del usuario"| B
 B -->|"F03 · resultado"| A
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente web → Backend de aplicación | HTTPS con JSON | request_id, resource_id, display_name | 🔒 interno | El backend valida esquema, longitud, autenticación, autorización de objeto y codificación de salida. |
| F03 | Backend de aplicación → Cliente web | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. El servidor valida y parametriza**

Valida contra un esquema y arma la consulta con parámetros, nunca por concatenación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APP["Backend de aplicación<br/>&nbsp;"]
  B["🛡️ Backend de aplicación<br/>esquema, autorización, codificación"]
  ESQ[/"📐 Esquema de entrada"/]
  ORM{{"🔧 Consulta parametrizada"}}
 end
 B -->|"F05 · validar contra el esquema"| ESQ
 B -->|"F06 · construir consulta parametrizada"| ORM
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Backend de aplicación → Esquema de entrada | Validación | campos, tipos, longitudes | 🔒 interno | Se rechaza lo que no cumple el esquema |
| F06 | Backend de aplicación → Consulta parametrizada | Construcción de consulta | plantilla, parámetros | 🔒 interno | Los valores nunca se concatenan |

**3. La base ejecuta con mínimo privilegio**

La consulta corre con un rol limitado; el error no revela la estructura.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APP["Backend de aplicación<br/>&nbsp;"]
  B["🛡️ Backend de aplicación<br/>esquema, autorización, codificación"]
 end
 subgraph DAT["Base de datos<br/>&nbsp;"]
  C[("⚙️ Base de datos<br/>sentencia preparada y rol mínimo")]
  ROL["🛡️ Rol con mínimo privilegio"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · consulta a la base de datos 🔒"| C
 C -->|"F07 · ejecutar con el rol limitado"| ROL
 B -.->|"F04 · decisión y correlación"| L
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style DAT fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Backend de aplicación → Base de datos | Controlador SQL con parámetros | statement, param_resource_id, tenant_id | 🔒 confidencial | La base ejecuta una sentencia preparada con rol mínimo; no concatena entrada. |
| F07 | Base de datos → Rol con mínimo privilegio | Autorización de base | rol, operación | 🔒 interno | El rol no puede alterar el esquema |
| F04 | Backend de aplicación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟩 Aplicación · 🟪 Datos · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente web<br/>no confiable
 participant n_B as 🛡️ Backend de aplicación<br/>esquema, autorización, codificación
 participant n_ESQ as 📐 Esquema de entrada
 participant n_ORM as 🔧 Consulta parametrizada
 participant n_C as ⚙️ Base de datos<br/>sentencia preparada y rol mínimo
 participant n_ROL as 🛡️ Rol con mínimo privilegio
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. La entrada llega al servidor
 n_A->>n_B: F01 · petición con datos del usuario
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_ORM: 2. El servidor valida y parametriza
 n_B->>n_ESQ: F05 · validar contra el esquema
 n_B->>n_ORM: F06 · construir consulta parametrizada
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. La base ejecuta con mínimo privilegio
 n_B->>n_C: F02 · consulta a la base de datos 🔒
 n_C->>n_ROL: F07 · ejecutar con el rol limitado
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
 subgraph S1["1 · Validar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Esquema por lista permitida"]:::ctl
  c1_2["Límites antes del análisis"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Consultar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Consultas parametrizadas"]:::ctl
  c2_2["Rol de base de datos mínimo"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Responder"]
  direction TB
  sp3[" "]:::sep
  c3_1["Codificación según contexto"]:::ctl
  c3_2["Detalle de errores"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2
 end
 subgraph S4["4 · Registrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Neutralización de datos del usuario en el registro"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v07" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Entrada con caracteres especiales que altera la consulta o la página"]:::amen
  g1_2["Respuesta que interpreta datos como código"]:::amen
  g1_3["Inyección SQL por concatenación"]:::amen
  g1_4["Rol de aplicación con más permisos de los necesarios"]:::amen
  g1_5["Un cuerpo enorme o muy anidado agota el analizador antes de que el esquema lo rechace"]:::amen
  g1_6["La respuesta revela por qué falló la validación"]:::amen
  g1_7["Un valor del usuario con saltos de línea o delimitadores falsifica entradas del registro"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-10"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-11 y AU-3"]:::fund
  g2_4["OWASP Cheat Sheet Series · Input Validation, Query Parameterization, XSS Prevention, Error Handling y Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Seguridad%20de%20Aplicaciones/Patrones/Validaci%C3%B3n%20en%20servidor%20y%20consultas%20parametrizadas/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Validar** — _¿Solo entra lo esperado?_<br>Si falla: entradas que alteran la lógica.
- **2 · Consultar** — _¿Se concatena?_<br>Si falla: inyección SQL.
- **3 · Responder** — _¿Cómo se codifica la salida?_<br>Si falla: datos interpretados como código.
- **4 · Registrar** — _¿Qué queda registrado?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Validar | Esquema por lista permitida | [Validacion.md#v01](Validacion.md#v01) |
|  | Límites antes del análisis | [Validacion.md#v08](Validacion.md#v08) |
| 2 · Consultar | Consultas parametrizadas | [Validacion.md#v02](Validacion.md#v02) |
|  | Rol de base de datos mínimo | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Responder | Codificación según contexto | [Validacion.md#v04](Validacion.md#v04) |
|  | Detalle de errores | [Validacion.md#v06](Validacion.md#v06) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |
|  | Neutralización de datos del usuario en el registro | [Validacion.md#v07](Validacion.md#v07) |

**Riesgos cubiertos:** [Entrada con caracteres especiales que altera la consulta o la página](Validacion.md#v01) · [Respuesta que interpreta datos como código](Validacion.md#v04) · [Inyección SQL por concatenación](Validacion.md#v02) · [Rol de aplicación con más permisos de los necesarios](Validacion.md#v03) · [Un cuerpo enorme o muy anidado agota el analizador antes de que el esquema lo rechace](Validacion.md#v08) · [La respuesta revela por qué falló la validación](Validacion.md#v06) · [Un valor del usuario con saltos de línea o delimitadores falsifica entradas del registro](Validacion.md#v07)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SI-10](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11 y AU-3](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Input Validation, Query Parameterization, XSS Prevention, Error Handling y Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Entrada con caracteres especiales que altera la consulta o la página | Validación por lista permitida y salida codificada | Esquema por lista permitida | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | T · Manipulación | Respuesta que interpreta datos como código | Codificación según el contexto de salida | Codificación según contexto | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Un cuerpo enorme o muy anidado agota el analizador antes de que el esquema lo rechace | Límites de tamaño y anidamiento antes de analizar | Límites antes del análisis | [V08](Validacion.md#v08) | guía manual, no ejecutado |
| F02 | T · Manipulación | Inyección SQL por concatenación | Consultas parametrizadas | Consultas parametrizadas | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | Rol de aplicación con más permisos de los necesarios | Rol de base de datos mínimo | Rol de base de datos mínimo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F07 | E · Elevación de privilegios | El rol de la aplicación puede alterar el esquema y convierte una inyección en un cambio estructural | Rol de base de datos mínimo, sin permisos de definición de datos | Rol de base de datos mínimo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Detalle de errores | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | El registro se convierte en otra fuente de secretos. | Datos excluidos del registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | T · Manipulación | Un valor del usuario con saltos de línea o delimitadores falsifica entradas del registro | Formato estructurado y valores escapados y acotados | Neutralización de datos del usuario en el registro | [V07](Validacion.md#v07) | guía manual, no ejecutado |
<!-- /atlas:stride -->

### Flujos sin análisis STRIDE

Dos flujos no tienen fila STRIDE a propósito (decisión [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md)). Quedan como riesgo residual visible y `medir_profundidad.py` los sigue contando como brecha.

| Flujo | Razón |
|---|---|
| F05 · validar contra el esquema | Ocurre dentro del Backend de aplicación: no cruza un límite de confianza, no transporta identidad ni secretos y no es administrativo. Que una entrada eluda el esquema se analiza en F01 (V01 y V08). |
| F06 · construir consulta parametrizada | Ocurre dentro del Backend de aplicación: no cruza un límite de confianza, no transporta identidad ni secretos y no es administrativo. La inyección por concatenación se analiza en F02 (V02). |

La misma razón consta en el campo `sin_stride` de cada flujo en [`arquitectura.json`](arquitectura.json).

**Criterio de ADR-003 de la fila de F07.** F07 (Base de datos → Rol con mínimo privilegio) tiene ambos extremos en la zona de datos y no cruza un límite en el diagrama. Tiene fila porque es administrativo: los permisos de definición de datos del rol son administración de la base, y que la aplicación los tenga convierte una inyección en un cambio estructural. La amenaza es distinta de la de la fila E de F02, que trata la lectura de tablas no relacionadas (mínimo privilegio sobre los datos); F07 trata la alteración del esquema. Comparten parámetro («Rol de base de datos mínimo») y caso V03 porque V03 tiene un paso para cada una (lectura de una tabla no relacionada y una sentencia que altera el esquema); si el parámetro se separa en el futuro, el paso de esquema pasa a un caso propio.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente web → Backend de aplicación | HTTPS con JSON | request_id, resource_id, display_name | 🔒 interno | El backend valida esquema, longitud, autenticación, autorización de objeto y codificación de salida. |
| F05 | Backend de aplicación → Esquema de entrada | Validación | campos, tipos, longitudes | 🔒 interno | Se rechaza lo que no cumple el esquema |
| F06 | Backend de aplicación → Consulta parametrizada | Construcción de consulta | plantilla, parámetros | 🔒 interno | Los valores nunca se concatenan |
| F02 | Backend de aplicación → Base de datos | Controlador SQL con parámetros | statement, param_resource_id, tenant_id | 🔒 confidencial | La base ejecuta una sentencia preparada con rol mínimo; no concatena entrada. |
| F07 | Base de datos → Rol con mínimo privilegio | Autorización de base | rol, operación | 🔒 interno | El rol no puede alterar el esquema |
| F03 | Backend de aplicación → Cliente web | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Backend de aplicación → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"request_id": "R-01", "resource_id": "obj-01", "display_name": "ejemplo", "tenant_id": "T-A"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Esquema por lista permitida | `lista permitida` | Backend de aplicación | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) · Input Validation Cheat Sheet, «Allowlist vs Denylist»: «Define what the application accepts and reject values outside those rules.»; «Common Pitfalls»: «Validate on the server even when the browser checks the same fields. Client-side validation is bypassable; use it for immediate feedback.»; las reglas por campo (tipo, formato, mínimos y máximos, longitud de cadenas, campos permitidos de un objeto) son las que lista la hoja; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10 Information Input Validation (verificar la validez de las entradas; la guía menciona juego de caracteres, longitud, rango numérico y valores aceptables) y SI-10(5) (restringir las entradas a fuentes confiables y formatos aprobados) (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Consultas parametrizadas | `siempre` | Backend de aplicación | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html) · Query Parameterization Cheat Sheet: «SQL Injection is best prevented through the use of parameterized queries» y «Please ensure that query parameterization is done server-side!»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10 Information Input Validation: la guía describe que construir mensajes estructurados (comandos o consultas) con entradas del atacante sin codificarlas permite inyectar comandos; cubre el objetivo, no fija la técnica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Rol de base de datos mínimo | `solo lo necesario` | Base de datos | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6 Least Privilege: «Employ the principle of least privilege, allowing only authorized accesses for users (or processes acting on behalf of users) that are necessary to accomplish assigned organizational tasks.»; aplicarlo a un rol de base de datos de la aplicación es decisión del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Codificación según contexto | `contextual` | Backend de aplicación | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html) · Cross Site Scripting Prevention Cheat Sheet, «XSS Defense Philosophy»: «When inserting data into a context that interprets syntax, use the appropriate context-specific output encoding.» y «Input validation can enforce expected formats, but it does not replace these protections.»; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-10 Information Input Validation: la guía atribuye a la validación de entrada la prevención de ataques como cross-site scripting, pero el control trata la entrada y no la codificación de la salida; cobertura parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · Logging Cheat Sheet, «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, session identification values, authentication passwords y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records (el registro establece tipo de evento, cuándo, dónde, fuente, resultado e identidad); respalda los campos que sí se registran, no la exclusión de credenciales; la guía advierte que los registros pueden revelar datos personales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Límites antes del análisis | `antes de analizar la petición` | Backend de aplicación | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html) · Input Validation Cheat Sheet, «Parse Safely, Then Validate»: «Apply request size limits before buffering or parsing input, and configure parser limits such as maximum nesting depth.»; la hoja no fija cifras y el patrón tampoco: las define el dueño según la interfaz; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V08 |
| Detalle de errores | `genérico al origen` | Backend de aplicación | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11 Error Handling: «Generate error messages that provide information necessary for corrective actions without revealing information that could be exploited»; la guía cita trazas de pila y detalles de implementación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) · Error Handling Cheat Sheet, «Objective»: «a generic response is returned by the application but the error details are logged server side for investigation, and not returned to the user»; la hoja habla de errores inesperados y el patrón lo extiende a los fallos de validación; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Neutralización de datos del usuario en el registro | `formato estructurado y valores escapados` | Registro protegido | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · Logging Cheat Sheet, «Event collection»: «Perform sanitization on all event data to prevent log injection attacks e.g. carriage return (CR), line feed (LF) and delimiter characters (and optionally to remove sensitive data)»; «Attacks on Logs»: «Do not use unstructured text log formats.», «Instead, use structured log formats, such as JSON.» y «Limit the size of the user input value used to create the log message.»; contrastada con el texto fuente de OWASP | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Esquema por lista permitida | `lista permitida` | aceptar solo campos, tipos, longitudes y formatos esperados; rechazar lo demás | Entradas inesperadas llegan a la lógica y a la base. | Esquemas muy estrictos rechazan datos legítimos poco comunes; se revisan con los equipos. | V01 |
| Consultas parametrizadas | `siempre` | toda consulta usa parámetros; nada se concatena | Una inyección permite leer o alterar datos. | Consultas dinámicas complejas (ordenamiento, columnas) requieren listas permitidas. | V02 |
| Rol de base de datos mínimo | `solo lo necesario` | la aplicación usa un rol sin permisos de administración ni acceso a otras tablas | Una inyección con un rol amplio compromete toda la base. | Roles muy estrechos obligan a mantener permisos por funcionalidad. | V03 |
| Codificación según contexto | `contextual` | codificar la salida según donde se inserta (HTML, atributo, JavaScript, URL) | Datos del usuario se ejecutan como código en el navegador de otros. | Doble codificación rompe la visualización; se codifica una vez, en el punto de salida. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Límites antes del análisis | `antes de analizar la petición` | el tamaño del cuerpo y la profundidad de anidamiento se acotan antes de analizar; las cifras las fija el dueño según la interfaz | Un cuerpo enorme o muy anidado agota memoria o CPU antes de que el esquema lo rechace. | Un límite bajo rechaza cargas legítimas grandes; se ajusta por ruta. | V08 |
| Detalle de errores | `genérico al origen` | ante un fallo de validación o de base, el origen recibe un mensaje genérico con el correlation_id; el motivo detallado va solo al registro | La respuesta revela el esquema, la consulta o rutas internas y ayuda a afinar una inyección. | El cliente legítimo recibe menos pistas y soporte depende del correlation_id para buscar el detalle en el registro. | V06 |
| Neutralización de datos del usuario en el registro | `formato estructurado y valores escapados` | el registro usa un formato estructurado como JSON; los valores que vienen del usuario se escapan y se acotan en tamaño antes de escribirse | Un valor con saltos de línea crea entradas falsas y confunde la investigación. | Escapar y truncar deforma el valor original; se conserva una referencia a la evidencia. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Backend de aplicación | [Parámetros del componente](config.yaml) | [Esquema por lista permitida](Validacion.md#v01)<br>[Consultas parametrizadas](Validacion.md#v02)<br>[Codificación según contexto](Validacion.md#v04)<br>[Límites antes del análisis](Validacion.md#v08)<br>[Detalle de errores](Validacion.md#v06) |
| Base de datos | [Parámetros del componente](config.yaml) | [Rol de base de datos mínimo](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Neutralización de datos del usuario en el registro](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 21 verificaciones pasan. En una copia con seis valores relajados (`schema`, `query`, `errors`, `format`, `limits_before_parse` y `exclude`), seis fallan. |

Los ocho casos de [Validacion.md](Validacion.md) son guías manuales en un laboratorio autorizado. Ninguno se escribió como prueba automática: el patrón no define una interfaz concreta (ruta, esquema ni código de rechazo) contra la cual escribir una petición, y V02, V03, V06 y V08 necesitan observar la base, el registro o el consumo del backend. No se ejecutó nada contra un entorno real.


```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Entrada rechazada: respuesta de error genérica; el detalle solo en el registro.
- Esquema desactualizado: rechazo hasta actualizarlo; no se relaja la validación.
- Consulta dinámica necesaria: usar listas permitidas para los identificadores.

## Riesgo residual y límites

- **Autenticación y autorización por objeto o tenant:** F01 dice que el backend las valida, pero este patrón no las trata ni tiene parámetro ni caso para ellas. Las cubre [API REST](../../../Seguridad%20de%20APIs/Patrones/API%20REST/README.md) (Autorización por objeto, Filtro por tenant). Una validación de esquema correcta no impide que un usuario pida el objeto de otro.
- **Consultas dinámicas:** la hoja de parametrización de OWASP cubre valores. Los nombres de columna o de tabla y el orden no se pueden parametrizar y requieren una lista permitida (criterio de ingeniería, ver el riesgo de «Consultas parametrizadas»). El patrón no tiene caso para eso.
- **Salida distinta de HTML:** V04 prueba un contexto HTML. Los contextos de atributo, JavaScript y URL de «Codificación según contexto» no tienen caso propio.
- **Flujos sin análisis STRIDE:** F05 y F06 (ver «Flujos sin análisis STRIDE»).
- **Cifras de los límites:** el patrón exige que existan límites de tamaño y anidamiento antes de analizar, y no fija números; los define el dueño según la interfaz.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Siete de los ocho parámetros citan hojas de esa serie. Si no se aprueba, cinco quedan apoyados solo en NIST (parcial en varios) y «Límites antes del análisis» y «Neutralización de datos del usuario en el registro» pasan a hipótesis.
- **Marcos:** NIST SP 800-53 se contrastó con el catálogo OSCAL 5.2.0 y las hojas de OWASP con su texto el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API. Una revisión independiente de las citas fue aprobada el 2026-12-22 ([informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-014226-review.md)).
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Definir esquemas por ruta.
2. Reemplazar consultas concatenadas.
3. Reducir el rol de base de datos.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-10 (con SI-10(5)), AC-6, SI-11 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. AU-3 respalda los campos del registro, no la exclusión de credenciales.
- [OWASP Cheat Sheet Series, Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html): lista permitida, validación en el servidor y límites antes de analizar.
- [OWASP Cheat Sheet Series, Query Parameterization](https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html): consultas parametrizadas en el servidor.
- [OWASP Cheat Sheet Series, Cross Site Scripting Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html): codificación de salida según el contexto.
- [OWASP Cheat Sheet Series, Error Handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) y [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): respuesta genérica, datos excluidos e inyección en el registro.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md) (activo): amenaza T-DSO-013 (inyecciones SQL, NoSQL, de comandos y XSS por entrada sin validar), con SI-10, SI-15, SA-11 y SA-15. [OSA SP-041](../../../../osa/patterns/sp-041.md) (obsoleto, reemplazado por SP-028): T-41-005, con SI-10 como control crítico y SI-15 e SC-08 como complemento. [OSA SP-008](../../../../osa/patterns/sp-008.md): T-WS-001 (inyección SQL y de comandos) y T-WS-002 (XSS). OSA coincide en las amenazas de inyección y XSS; no trata las de errores, registro ni límites de análisis de este patrón. SI-15 (filtrado de la salida) de OSA no se usa como parámetro.

Mapeos orientativos; no equivalencia normativa. Current/Target/GAP corporativos no establecidos.
