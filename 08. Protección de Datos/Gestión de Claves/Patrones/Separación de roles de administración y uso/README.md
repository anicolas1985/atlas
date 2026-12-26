# Separación de roles de administración y uso

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Quien administra una clave no puede usarla para descifrar, y quien la usa no puede administrarla; los permisos se dan por clave y contexto, los cambios los aprueba otra persona y el administrador no controla el registro de sus acciones.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Separación de roles, mínimo privilegio de uso, política por clave y rotación según riesgo |
| Alcance ampliado (versión 0.2) | Identidad individual del administrador, identidad autenticada del consumidor, clave no exportable, aprobación de cambios por una segunda persona, revisión periódica de asignaciones, registro fuera del control del administrador, respuesta mínima y nueve campos del evento |
| Fuera de alcance | Cifrado de datos y gestión de secretos |
| Fuera de alcance ampliado (versión 0.2) | El servicio de claves, el módulo de seguridad y el proveedor de identidad reales, la custodia, el respaldo y la destrucción de la clave, el cifrado en sí (otro patrón de la capacidad Cifrado) y las cuentas de emergencia |

## Aplicabilidad

**Úsalo cuando:** una misma persona puede crear, administrar y usar claves, y un administrador podría descifrar datos que no debería ver.

**No lo uses (o adáptalo) cuando:** hay una sola clave y una sola persona responsable con compensaciones documentadas.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El administrador de la plataforma de claves puede crear una clave, asignarse permiso de descifrar y leer los datos de clientes. Nadie lo detecta porque ambas funciones están en el mismo rol y el registro no distingue administrar de usar.

**La idea.** El rol que administra las claves (crear, rotar, deshabilitar) es distinto del que las usa (cifrar, descifrar). La política se define por clave y contexto, el administrador no obtiene uso por defecto, un cambio de política lo aprueba otra persona y la auditoría registra cada operación sin guardar el material de la clave y sin que el administrador pueda tocarla.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se administran las claves**

El rol administrador crea, rota y deshabilita claves, pero no puede usarlas para descifrar; los cambios de política los aprueba otra persona.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph KMS["KMS y HSM<br/>&nbsp;"]
  B["🛡 KMS y HSM<br/>política por clave, rol, contexto"]
  ADM(["🧑🔧 Rol de administración<br/>crea y rota claves"])
  APR(["🧑💼 Aprobador de cambios<br/>segunda persona"])
 end
 ADM -->|"F05 · administrar claves 🔒"| B
 APR -->|"F08 · aprobar el cambio 🔒"| B
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Rol de administración → KMS y HSM | Gestión de claves | key_id, acción, solicitante, justificación | 🔒 interno | El administrador no tiene permiso de descifrado; cada acción se atribuye a una identidad individual autenticada con un factor fuerte. |
| F08 | Aprobador de cambios → KMS y HSM | Aprobación de cambios de política | change_id, approver_ref, decisión | 🔒 interno | El aprobador es una persona distinta de quien pidió el cambio; sin aprobación la política no cambia. |

**2. Se usan las claves**

El servicio consumidor tiene el rol de uso, limitado a su clave y operación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SCO["Servicio consumidor<br/>&nbsp;"]
  A["👤 Servicio consumidor<br/>usa claves"]
 end
 subgraph KMS["KMS y HSM<br/>&nbsp;"]
  B["🛡 KMS y HSM<br/>política por clave, rol, contexto"]
  USO{{"🔓 Rol de uso<br/>cifra y descifra"}}
 end
 A -->|"F01 · uso de la clave"| B
 B -->|"F06 · verificar el rol de uso"| USO
 B -->|"F03 · resultado"| A
 style SCO fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Servicio consumidor → KMS y HSM | API autenticada de uso de clave | principal, key_id, operation, context | 🔒 interno | El servicio evalúa la política por clave, rol, contexto y estado; el administrador no obtiene uso por defecto. |
| F06 | KMS y HSM → Rol de uso | Autorización | rol, operación, key_id | 🔒 interno | Solo cifrar o descifrar con su clave, y solo con una asignación de rol revisada dentro del plazo. |
| F03 | KMS y HSM → Servicio consumidor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. La operación ocurre dentro del HSM**

La clave no sale del módulo; cada operación se registra y el administrador no toca el registro.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph KMS["KMS y HSM<br/>&nbsp;"]
  B["🛡 KMS y HSM<br/>política por clave, rol, contexto"]
 end
 subgraph OPE["Operación criptográfica<br/>&nbsp;"]
  C[("⚙ Operación criptográfica<br/>resultado y auditoría")]
  HSM[("🔒 HSM")]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · resultado y auditoría"| C
 C -->|"F07 · operar dentro del módulo 🔒"| HSM
 B -.->|"F04 · decisión y correlación"| L
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPE fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | KMS y HSM → Operación criptográfica | Resultado criptográfico y auditoría | key_id, operation, decision, event_id | 🔒 interno | El consumidor protege el resultado; la auditoría no registra material de claves. |
| F07 | Operación criptográfica → HSM | Operación en HSM | operación, key_id | 🔒 confidencial | La clave no se exporta; el resultado vuelve sin el material de la clave. |
| F04 | KMS y HSM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, key_id, role_class | 🔒 interno | El registro valida identidad, integridad y minimización; el administrador no escribe ni borra eventos. |

_Zonas: 🟩 Aplicación · 🟦 Identidad · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Servicio consumidor<br/>usa claves
 participant n_B as 🛡 KMS y HSM<br/>política por clave, rol, contexto
 actor n_ADM as 🧑🔧 Rol de administración<br/>crea y rota claves
 actor n_APR as 🧑💼 Aprobador de cambios<br/>segunda persona
 participant n_USO as 🔓 Rol de uso<br/>cifra y descifra
 participant n_C as ⚙ Operación criptográfica<br/>resultado y auditoría
 participant n_HSM as 🔒 HSM
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_B,n_APR: 1. Se administran las claves
 n_ADM->>n_B: F05 · administrar claves 🔒
 n_APR->>n_B: F08 · aprobar el cambio 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_USO: 2. Se usan las claves
 n_A->>n_B: F01 · uso de la clave
 n_B->>n_USO: F06 · verificar el rol de uso
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. La operación ocurre dentro del HSM
 n_B->>n_C: F02 · resultado y auditoría
 n_C->>n_HSM: F07 · operar dentro del módulo 🔒
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una clave administrada y usada por roles distintos

Un administrador pide una acción sobre una clave con su cuenta individual y un factor fuerte (F05). Si la acción cambia la política, otra persona la aprueba (F08); el servicio rechaza darle el rol de uso a quien administra. Un servicio consumidor pide usar la clave y el servicio de claves lo autentica y evalúa la política por clave, rol y contexto (F01); verifica que su asignación de rol esté revisada dentro del plazo (F06). La operación ocurre dentro del módulo y la clave no sale de él (F07), y el resultado y la auditoría vuelven al servicio (F02). El consumidor recibe el identificador, la decisión y un código de motivo (F03). Cada decisión deja un evento con nueve campos y sin credenciales ni tokens en un registro que el administrador no puede escribir ni borrar (F04). La rotación vence según el tipo de clave y el riesgo, y la hace el administrador (F05).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Separar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Administración separada del uso"]:::ctl
  c1_2["Identidad individual del administrador"]:::ctl
  c1_3["Aprobación por una segunda persona"]:::ctl
  c1_4["Revisión periódica de asignaciones"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3 ~~~ c1_4
 end
 subgraph S2["2 · Limitar el uso"]
  direction TB
  sp2[" "]:::sep
  c2_1["Uso con mínimo privilegio"]:::ctl
  c2_2["Identidad autenticada del consumidor"]:::ctl
  c2_3["Clave no exportable"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Rotar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Rotación según tipo de clave y riesgo"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Auditar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Datos excluidos del registro"]:::ctl
  c4_2["Campos del evento de clave"]:::ctl
  c4_3["Registro fuera del control del administrador"]:::ctl
  c4_4["Respuesta mínima al origen"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v11" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Un administrador de claves se otorga permiso de descifrar"]:::amen
  g1_2["Un consumidor con permisos de más"]:::amen
  g1_3["No se distingue quién administró y quién usó"]:::amen
  g1_4["Claves sin rotar durante años"]:::amen
  g1_5["Una cuenta de administración compartida"]:::amen
  g1_6["Otro servicio se hace pasar por el consumidor"]:::amen
  g1_7["La clave sale del módulo"]:::amen
  g1_8["Quien pide un cambio también lo aprueba"]:::amen
  g1_9["Una persona conserva roles tras cambiar de función"]:::amen
  g1_10["El administrador borra la huella de sus acciones"]:::amen
  g1_11["La respuesta revela por qué falló la validación"]:::amen
  g1_12["El registro guarda credenciales o tokens"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-57 Parte 1 y las hojas de OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-3"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-2"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · IA-2"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Separar** — _¿Quién administra y quién usa?_<br>Si falla: un rol lo puede todo.
- **2 · Limitar el uso** — _¿Qué clave y qué operación?_<br>Si falla: consumidor con acceso a todo.
- **3 · Rotar** — _¿Cuánto vive?_<br>Si falla: claves antiguas.
- **4 · Auditar** — _¿Quién hizo qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Separar | Administración separada del uso | [Validacion.md#v01](Validacion.md#v01) |
|  | Identidad individual del administrador | [Validacion.md#v05](Validacion.md#v05) |
|  | Aprobación por una segunda persona | [Validacion.md#v08](Validacion.md#v08) |
|  | Revisión periódica de asignaciones | [Validacion.md#v09](Validacion.md#v09) |
| 2 · Limitar el uso | Uso con mínimo privilegio | [Validacion.md#v02](Validacion.md#v02) |
|  | Identidad autenticada del consumidor | [Validacion.md#v06](Validacion.md#v06) |
|  | Clave no exportable | [Validacion.md#v07](Validacion.md#v07) |
| 3 · Rotar | Rotación según tipo de clave y riesgo | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Auditar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de clave | [Validacion.md#v12](Validacion.md#v12) |
|  | Registro fuera del control del administrador | [Validacion.md#v10](Validacion.md#v10) |
|  | Respuesta mínima al origen | [Validacion.md#v11](Validacion.md#v11) |

**Riesgos cubiertos:** [Un administrador de claves se otorga permiso de descifrar](Validacion.md#v01) · [Un consumidor con permisos de más](Validacion.md#v02) · [No se distingue quién administró y quién usó](Validacion.md#v12) · [Claves sin rotar durante años](Validacion.md#v03) · [Una cuenta de administración compartida](Validacion.md#v05) · [Otro servicio se hace pasar por el consumidor](Validacion.md#v06) · [La clave sale del módulo](Validacion.md#v07) · [Quien pide un cambio también lo aprueba](Validacion.md#v08) · [Una persona conserva roles tras cambiar de función](Validacion.md#v09) · [El administrador borra la huella de sus acciones](Validacion.md#v10) · [La respuesta revela por qué falló la validación](Validacion.md#v11) · [El registro guarda credenciales o tokens](Validacion.md#v04)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-57 Parte 1 y las hojas de OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | E · Elevación de privilegios | Un administrador de claves se otorga permiso de descifrar | Separación de administración y uso: la política rechaza dar el rol de uso a quien tiene el de administración | Administración separada del uso | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F05 | S · Suplantación | Una cuenta de administración compartida o sin autenticación fuerte impide saber quién actuó | Cuenta individual con autenticación fuerte para cada acción de administración | Identidad individual del administrador | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F05 | I · Divulgación de información | Claves sin rotar durante años amplían lo que expone un compromiso | Rotación según tipo y riesgo, con un plazo máximo | Rotación según tipo de clave y riesgo | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F08 | E · Elevación de privilegios | Quien pide un cambio de política también lo aprueba y se otorga acceso sin que intervenga otra persona | Todo cambio de política exige la aprobación de una segunda persona | Aprobación por una segunda persona | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un consumidor con permisos de más | Uso con mínimo privilegio por clave | Uso con mínimo privilegio | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Otro servicio se hace pasar por el consumidor autorizado y usa su clave | El servicio autentica al consumidor antes de evaluar la política | Identidad autenticada del consumidor | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F06 | E · Elevación de privilegios | Una persona que cambió de función conserva roles y acumula permisos | Revisión periódica de las asignaciones de rol y retiro del acceso al cambiar de función | Revisión periódica de asignaciones | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se distingue quién administró y quién usó | Cada evento lleva la clase de rol (administración o uso) y la operación | Campos del evento de clave | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | La clave sale del módulo y se usa fuera del control del servicio | Las operaciones ocurren dentro del módulo y la clave no se exporta | Clave no exportable | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con versión de política | Campos del evento de clave | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Un administrador altera o borra los eventos de sus propias acciones | El rol de administración no tiene acceso de escritura ni de borrado sobre el registro | Registro fuera del control del administrador | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** Las filas de F05 son elevación de privilegios (el administrador se da el uso), suplantación (cuenta compartida que impide atribuir) y divulgación (la clave sin rotar amplía lo que expone un compromiso). La de F08 es elevación de privilegios: quien pide el cambio también lo aprueba. En F01 el consumidor con permisos de más es elevación de privilegios y el servicio que se hace pasar por otro es suplantación. La de F06 es elevación de privilegios por permisos acumulados tras un cambio de función. La de F02 y la primera de F04 son repudio (no se prueba quién hizo qué ni por qué). La de F07 es divulgación: la clave sale del módulo. La de F03 es divulgación de información (el motivo del rechazo) y la segunda de F04 también (credenciales en el registro). La tercera de F04 es manipulación: el administrador altera el registro de sus acciones.

**Filas reasignadas y nuevas.** La fila del administrador que se otorga el descifrado estaba en F01 y pasó a F05, que es el flujo de administración; su caso (V01) no cambia. La fila de «Claves sin rotar durante años» estaba en F02 como denegación de servicio: pasó a F05 y a divulgación, porque el daño es que un compromiso expone más durante más tiempo. La fila de F03 citaba «Datos excluidos del registro» (V04) para una respuesta con detalle: ahora cita «Respuesta mínima al origen» (V11). La de F02 citaba «Administración separada del uso» (V01) para el registro de quién administró y quién usó: ahora cita «Campos del evento de clave» (V12). Se conservan la de F01 sobre el consumidor con permisos de más (V02), la de F04 sobre la decisión (que pasa a V12) y la de F04 sobre credenciales (V04). Son nuevas las demás filas, el flujo F08 y el nodo «Aprobador de cambios».

### Flujos sin análisis STRIDE

Ninguno: todos los flujos cruzan un límite de confianza o tocan identidad, secretos, claves o datos sensibles, y tienen filas STRIDE (ADR-003 y ADR-010).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Rol de administración → KMS y HSM | Gestión de claves | key_id, acción, solicitante, justificación | 🔒 interno | El administrador no tiene permiso de descifrado; cada acción se atribuye a una identidad individual autenticada con un factor fuerte. |
| F08 | Aprobador de cambios → KMS y HSM | Aprobación de cambios de política | change_id, approver_ref, decisión | 🔒 interno | El aprobador es una persona distinta de quien pidió el cambio; sin aprobación la política no cambia. |
| F01 | Servicio consumidor → KMS y HSM | API autenticada de uso de clave | principal, key_id, operation, context | 🔒 interno | El servicio evalúa la política por clave, rol, contexto y estado; el administrador no obtiene uso por defecto. |
| F06 | KMS y HSM → Rol de uso | Autorización | rol, operación, key_id | 🔒 interno | Solo cifrar o descifrar con su clave, y solo con una asignación de rol revisada dentro del plazo. |
| F02 | KMS y HSM → Operación criptográfica | Resultado criptográfico y auditoría | key_id, operation, decision, event_id | 🔒 interno | El consumidor protege el resultado; la auditoría no registra material de claves. |
| F07 | Operación criptográfica → HSM | Operación en HSM | operación, key_id | 🔒 confidencial | La clave no se exporta; el resultado vuelve sin el material de la clave. |
| F03 | KMS y HSM → Servicio consumidor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | KMS y HSM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, operation, key_id, role_class | 🔒 interno | El registro valida identidad, integridad y minimización; el administrador no escribe ni borra eventos. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"principal": "<rol-redacted>", "key_id": "key-01", "operation": "decrypt", "decision": "deny", "event_id": "E-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Administración separada del uso | `separada` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: definir autorizaciones de acceso que respalden la separación de funciones; la guía incluye repartir funciones de misión y de apoyo entre personas o roles distintos para reducir el riesgo de actividad maliciosa sin colusión. Cobertura parcial: no menciona administrar claves frente a usarlas (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves según los requisitos que define la organización. Cobertura parcial: no dice que quien administra una clave no pueda usarla (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 9.1: el sistema de control de acceso concede permiso para iniciar un servicio o función de gestión de claves solo tras verificar la identidad y la autorización de quien lo pide para esa función. Cobertura parcial: pide autorizar cada función, no que administrar y usar sean roles excluyentes (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V01 |
| Uso con mínimo privilegio | `por clave` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: aplicar el mínimo privilegio, con solo los accesos autorizados que sean necesarios para las tareas asignadas, también a procesos que actúan en nombre de usuarios; la guía pide considerar crear roles y cuentas adicionales para lograrlo (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 9.1: cada función de gestión de claves se inicia solo si la entidad que la pide está autorizada para esa función. Cobertura parcial: no fija que la autorización sea por clave (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)); [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) · el acceso a las claves, a las interfaces de gestión y al material secreto se restringe a los roles, servicios y cargas autorizados con una necesidad operativa verificada (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Rotación según tipo de clave y riesgo | `por tipo y riesgo (365 días en el laboratorio)` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves según los requisitos que define la organización. Cobertura parcial: no fija plazos de rotación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 5.3.1: entre los factores del criptoperiodo están el volumen de datos, la vida de seguridad de los datos y el número de copias de la clave; en general los criptoperiodos cortos mejoran la seguridad, pero si la distribución manual es propensa a errores, cambiar más seguido puede aumentar el riesgo de exposición (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 5.3.6, tabla 1: para una clave simétrica de envoltura y para una de cifrado de datos se sugiere un periodo de uso del originador menor de 2 años y uno del receptor menor que ese periodo más 3 años; pueden convenir periodos más largos o más cortos según la aplicación y el entorno. Cobertura parcial: no fija 365 días (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría: qué ocurrió, cuándo, dónde, fuente, resultado e identidad asociada; la guía pide considerar que el registro puede revelar información de personas. Cobertura parcial: dice qué contiene un registro y no qué excluir (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los valores de identificación de sesión, los tokens de acceso y las contraseñas de autenticación no se registran directamente (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Identidad individual del administrador | `individual, con autenticación fuerte` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2: identificar y autenticar de forma única a los usuarios de la organización y asociar esa identificación con los procesos que actúan en su nombre; la guía dice que se puede exigir identificación única de las personas incluso en cuentas de grupo, para rendir cuentas por la actividad individual (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 9.1: hace falta un medio para identificar a las entidades que acceden a las claves; entre los métodos de uso común están la autenticación de dos factores y los certificados de firma digital. Cobertura parcial: lo cita como ejemplo y no como obligación (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 9.3: todo acceso a una clave en claro debe poder rastrearse hasta la entidad que accedió, sea una persona, un dispositivo, una aplicación o un proceso (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Identidad autenticada del consumidor | `autenticada y autorizada` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-3: hacer cumplir las autorizaciones aprobadas para el acceso lógico a la información y a los recursos. Cobertura parcial: no trata de claves ni de identidades de servicios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 9.1: el sistema de control de acceso verifica la identidad y la autorización de quien pide una función de gestión de claves antes de concederla (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)); [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) · el acceso a las claves se restringe a los roles, servicios y cargas autorizados con una necesidad operativa verificada (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Clave no exportable | `sin exportación` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: establecer y gestionar las claves. Cobertura parcial: no dice que la clave no se exporte (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) · las operaciones criptográficas (generar, cifrar, descifrar, firmar) se hacen dentro del módulo criptográfico aislado para que el material de la clave en claro nunca quede fuera de él; la hoja también pide no permitir la exportación de claves del almacén de confianza sin autenticación y autorización. Cobertura parcial: describe el módulo y el almacén de confianza, no una política de exportación del servicio (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Aprobación por una segunda persona | `segunda persona` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: la guía dice que la separación de funciones reduce el riesgo de actividad maliciosa sin colusión. Cobertura parcial: no menciona aprobar cambios de política de claves (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Revisión periódica de asignaciones | `cada 90 días` | KMS y HSM | [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 9.4: las auditorías de cumplimiento confirman que los roles y responsabilidades están definidos, que los controles de acceso están bien implementados y que se retira el acceso cuando el personal cambia de función. Cobertura parcial: no fija una frecuencia (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2: revisar las cuentas para comprobar que cumplen los requisitos de gestión de cuentas con la frecuencia que defina la organización, y avisar cuando un usuario se transfiere o cambia su necesidad de acceso. Cobertura parcial: no trata de roles de claves (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Registro fuera del control del administrador | `sin escritura ni borrado` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: la guía incluye que el personal de seguridad que administra funciones de control de acceso no administre también las de auditoría. Cobertura parcial: trata del control de acceso en general, no de claves (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro contra el acceso, la modificación y el borrado no autorizados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · los mecanismos de registro y los datos recogidos se protegen del acceso, la modificación y el borrado no autorizados una vez almacenados, y se incorpora detección de manipulación para saber si un registro se modificó o se borró (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V10 |
| Respuesta mínima al origen | `solo el código de motivo` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir sin revelar información explotable, y mostrarlos solo a quien defina la organización. Cobertura parcial: trata de errores de sistemas y no de respuestas de un servicio de claves (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Campos del evento de clave | `nueve campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: el registro establece qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija nueve campos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-57 Parte 1 Rev.5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) · apartado 9.3: registrar cualquier actividad relacionada con las claves o sus metadatos, incluidas la generación, el acceso, la modificación, la revocación y la destrucción, e identificar de forma única las claves (contrastada con el texto de la publicación, leído el 2026-12-26 en el PDF de nvlpubs.nist.gov; fuente no registrada: nvlpubs.nist.gov no figura en sources.json (falta el prefijo del PDF de SP 800-57)); [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · entre las funciones de mayor riesgo cuyo uso se registra están las acciones de administración de usuarios (altas, bajas y cambios de privilegios) y el uso de privilegios administrativos, con todas las acciones de esas personas (contrastada con el texto de la hoja, leída el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov de SP 800-53 no se leyó. De NIST SP 800-57 Parte 1 Rev. 5 se leyó el PDF completo en nvlpubs.nist.gov, y de ahí los apartados 5.3.1, 5.3.6 (con la tabla 1), 9.1, 9.3 y 9.4; ese host no figura en `sources.json` (falta el prefijo del PDF de SP 800-57) y cada cláusula lo dice; el enlace de la cita es la página registrada de csrc.nist.gov. De OWASP se leyeron las hojas Key Management y Logging en cheatsheetseries.owasp.org (host registrado). No se leyeron SP 800-130 ni SP 800-152 (roles y requisitos de un sistema de gestión de claves, que SP 800-57 cita), ni ASVS de forma directa: las referencias a ASVS que traen las hojas de OWASP no se contrastaron. Se leyeron las tarjetas locales de OSA SP-037, SP-013 y SP-039. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Administración separada del uso | **Hipótesis.** AC-5 trata de separar funciones y SP 800-57 9.1 de autorizar cada función de gestión de claves; ninguna dice que quien administra una clave no pueda usarla. Es una regla del patrón |
| Uso con mínimo privilegio | AC-6 pide mínimo privilegio, SP 800-57 9.1 pide autorizar cada función y OWASP restringe el acceso a roles, servicios y cargas con necesidad verificada. **Parcial:** ninguna fija que la autorización sea por clave; la granularidad por clave es del patrón |
| Rotación según tipo de clave y riesgo | **Hipótesis (valor).** SP 800-57 5.3.1 lista los factores del criptoperiodo y la tabla 1 de 5.3.6 sugiere menos de 2 años de uso para claves simétricas de datos y de envoltura, y admite periodos distintos. Ninguna fija 365 días: el valor y el tope de 730 días de las pruebas son del laboratorio |
| Datos excluidos del registro | **Parcial.** La hoja de registros de OWASP nombra los tokens de acceso, los identificadores de sesión y las contraseñas; AU-3 dice qué debe contener un registro y no qué excluir. Depende de una fuente cuyo uso es una decisión abierta (ADR-009) |
| Identidad individual del administrador | IA-2 pide identificación única y su guía admite exigirla incluso en cuentas de grupo; SP 800-57 9.1 menciona la autenticación de dos factores como método de uso común y 9.3 pide rastrear todo acceso a claves en claro hasta quien accede. **Parcial:** el factor fuerte aparece como ejemplo, no como requisito |
| Identidad autenticada del consumidor | AC-3 y SP 800-57 9.1 piden verificar la identidad y la autorización antes de conceder una función; OWASP lo repite para servicios y cargas. **Parcial:** cómo se autentican las aplicaciones reales queda fuera del patrón (dominio 04) |
| Clave no exportable | **Parcial.** OWASP pide hacer las operaciones dentro del módulo para que la clave en claro no salga, y no permitir exportar claves del almacén de confianza sin autenticación y autorización; SC-12 no trata de la exportación. Depende de una fuente cuyo uso es una decisión abierta (ADR-009) |
| Aprobación por una segunda persona | **Hipótesis.** La guía de AC-5 habla de reducir el riesgo de actividad maliciosa sin colusión; ninguna fuente leída pide que un cambio de política de claves lo apruebe otra persona. OSA SP-037 (T-PUM-005, administradores que abusan de su acceso) lista AC-05 entre sus controles, sin describir esa aprobación |
| Revisión periódica de asignaciones | **Hipótesis (valor).** SP 800-57 9.4 pide confirmar roles y retirar el acceso al cambiar de función, y AC-2 pide revisar cuentas con una frecuencia que define la organización; ninguna fija 90 días. Que la asignación sin revisar deje de valer es una decisión del modelo del simulador |
| Registro fuera del control del administrador | **Parcial.** AC-5 (guía) separa a quien administra el control de acceso de quien administra la auditoría; AU-9 y OWASP piden proteger el registro del borrado y la modificación. Ninguna lo dice de un administrador de claves en particular |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes de error sin información explotable; no trata de respuestas de un servicio de claves |
| Campos del evento de clave | **Hipótesis (valor).** AU-3 y SP 800-57 9.3 dicen qué debe registrarse sobre las claves (generación, acceso, modificación, revocación, destrucción) y OWASP lista las acciones de administración y el uso de privilegios; los nueve campos y la clase de rol son criterio del patrón |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Administración separada del uso | `separada` | los roles de administración y de uso son distintos y no se pueden otorgar a la misma identidad | Un administrador lee datos que no debía. | Equipos pequeños deben compensar con aprobación de dos personas. | V01 |
| Uso con mínimo privilegio | `por clave` | cada consumidor puede usar solo las claves y operaciones que necesita | Un consumidor comprometido usa todas las claves. | Políticas por clave aumentan la gestión. | V02 |
| Rotación según tipo de clave y riesgo | `por tipo y riesgo (365 días en el laboratorio)` | rotar según el tipo de clave y la exposición, con un plazo máximo | Claves antiguas amplían el daño de un compromiso. | Rotar con demasiada frecuencia exige recifrar y puede causar fallos. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Identidad individual del administrador | `individual, con autenticación fuerte` | cada acción de administración se hace con una cuenta individual y un factor fuerte, nunca con una cuenta compartida | Con una cuenta compartida nadie responde por una acción de administración. | Exigir un factor fuerte demora una intervención urgente; se compensa con cuentas de emergencia registradas. | V05 |
| Identidad autenticada del consumidor | `autenticada y autorizada` | quien pide usar una clave se autentica y está autorizado para esa clave | Un servicio ajeno o un atacante usa una clave que no le corresponde. | La autenticación de cada consumidor suma credenciales que rotar. | V06 |
| Clave no exportable | `sin exportación` | la clave no sale del módulo; las operaciones se piden al servicio y devuelven solo el resultado | Una copia de la clave permite usarla fuera de control y sin registro. | Sin exportación no hay copia de respaldo propia; se depende de la réplica del servicio. | V07 |
| Aprobación por una segunda persona | `segunda persona` | un cambio de política de claves lo aprueba una persona distinta de quien lo pide | Un administrador cambia la política y se da acceso él solo. | Una segunda persona demora los cambios urgentes y exige tener quien apruebe. | V08 |
| Revisión periódica de asignaciones | `cada 90 días` | las asignaciones de rol sobre claves se revisan dentro de un plazo y las que no se revisan dejan de valer | Quien cambió de función conserva permisos sobre claves durante años. | Revisar muy seguido carga a los responsables y empuja a aprobar sin mirar. | V09 |
| Registro fuera del control del administrador | `sin escritura ni borrado` | el rol de administración no tiene permiso de escritura ni de borrado sobre el registro de sus acciones | Un administrador borra la huella de lo que hizo. | Separar el registro exige otro responsable que lo opere. | V10 |
| Respuesta mínima al origen | `solo el código de motivo` | el consumidor recibe el identificador, la decisión y un código de motivo; el detalle queda solo en el registro | La respuesta indica si falló el rol, la clave o la identidad y ayuda a probar combinaciones. | Un mensaje demasiado genérico dificulta corregir una llamada; se compensa con un código de motivo documentado. | V11 |
| Campos del evento de clave | `nueve campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, operación, referencia de la clave y clase de rol | Sin esos campos no se puede reconstruir quién administró y quién usó cada clave. | Más campos exigen más cuidado para no registrar contenido sensible. | V12 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| KMS y HSM | [Parámetros del componente](config.yaml) | [Administración separada del uso](Validacion.md#v01)<br>[Uso con mínimo privilegio](Validacion.md#v02)<br>[Rotación según tipo de clave y riesgo](Validacion.md#v03)<br>[Identidad individual del administrador](Validacion.md#v05)<br>[Identidad autenticada del consumidor](Validacion.md#v06)<br>[Clave no exportable](Validacion.md#v07)<br>[Aprobación por una segunda persona](Validacion.md#v08)<br>[Revisión periódica de asignaciones](Validacion.md#v09)<br>[Respuesta mínima al origen](Validacion.md#v11) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Registro fuera del control del administrador](Validacion.md#v10)<br>[Campos del evento de clave](Validacion.md#v12) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_roles_simulado.py`](pruebas/test_roles_simulado.py) | Criterio de V01 a V12 contra un servicio de claves simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), y contra variantes defectuosas de `config.yaml`. Las credenciales y las claves son efímeras, generadas al ejecutar y nunca guardadas; no hay servicio de claves, proveedor de identidad ni datos reales. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1
```

## Operación y escenarios de fallo

- Servicio de claves caído: sin operaciones hasta recuperar; no se guardan claves de emergencia locales.
- Administrador comprometido: no puede usar claves ni borrar su huella; se revisa su actividad en el registro y se revoca su cuenta.
- Clave comprometida: deshabilitar, reemitir y recifrar.
- Aprobador ausente: los cambios de política esperan; una cuenta de emergencia registrada y revisada después compensa, y no la cubre este patrón.
- Asignación sin revisar: el modelo la suspende hasta que un responsable la revise; en un servicio real, la revisión puede ser un proceso y no un vencimiento automático.
- Identidad de una aplicación comprometida: se revoca su asignación; lo que ya hizo queda en el registro.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y NIST SP 800-57 Parte 1 Rev. 5 y las hojas de OWASP con su texto (SP 800-57 se leyó en un host que no figura en `sources.json`). OSA se leyó en tarjetas locales y no tiene un patrón equivalente. OWASP API Security no aplica a este patrón, que no es una API.
- **Aplicabilidad:** SP 800-57 es una publicación de NIST para sistemas federales de Estados Unidos; fuera de ellos es referencia y no requisito.
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Lo usan, como apoyo principal, «Datos excluidos del registro» y «Clave no exportable»; sin su aprobación quedan apoyados solo en AU-3 y SC-12, que cubren el objetivo de forma parcial. Los demás parámetros combinan una fuente NIST con la hoja y no dependen de ella para el valor.
- **Valores:** los 365 días de rotación (tope de las pruebas 730), los 90 días de revisión y el resto de `config.yaml` son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador es un modelo: comprueba que `config.yaml` active las reglas del patrón, no que un servicio real las cumpla. La suspensión de una asignación sin revisar es una regla del modelo.
- **Roles reales:** el patrón no dice quién ocupa cada rol ni cómo se autentican las aplicaciones y las personas; eso queda manual y depende de otros patrones.
- **Cuentas de emergencia:** una cuenta de emergencia que reúna los roles anula la separación; el patrón la deja fuera de alcance y pide que, si existe, esté registrada, revisada y rara.
- **Dependencias:** otros patrones de la capacidad (ciclo de vida y custodia de la clave), la identidad de personas y aplicaciones (dominio 04) y el registro de auditoría de la plataforma (dominio 10) se registran y no se tocan.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Separar los roles y retirar el uso a quien administra.
2. Definir políticas por clave y asignar cada clave a su consumidor.
3. Exigir cuentas individuales con un factor fuerte a quienes administran.
4. Exigir aprobación de una segunda persona para cambiar la política.
5. Programar rotaciones y revisiones de asignaciones.
6. Dejar el registro fuera del control de quien administra.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5, SC-12, AC-6, AC-3, AC-2, IA-2, AU-3, AU-9, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-57 Parte 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final): se leyó el PDF en nvlpubs.nist.gov (host no registrado en `sources.json`): los apartados 5.3.1 (factores del criptoperiodo), 5.3.6 con la tabla 1 (periodos sugeridos por tipo de clave), 9.1 (control de acceso e identificación), 9.3 (responsabilidad y trazabilidad) y 9.4 (auditoría).
- [OWASP Key Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) y [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): se leyeron los textos completos el 2026-12-26 (host registrado). Las referencias a ASVS que traen las hojas no se contrastaron.
- [OSA SP-037 Privileged User Management](../../../../osa/patterns/sp-037.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-037/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): se leyó la tarjeta local. No hay un patrón de OSA equivalente a este. SP-037 trata la gestión de accesos privilegiados en general: su amenaza T-PUM-005 (administradores que abusan de su acceso legítimo; AU-12, AU-03, AC-05, entre otros) coincide con el riesgo central de este patrón, T-PUM-007 (cuentas compartidas sin rendición de cuentas; IA-02, AU-03) con el de V05, y T-PUM-008 (uso indebido de cuentas de emergencia) con el límite declarado arriba.
- [OSA SP-013 Data Security Pattern](../../../../osa/patterns/sp-013.md) y [OSA SP-039 Client-Side Encryption and Data Privacy](../../../../osa/patterns/sp-039.md) ([originales](https://www.opensecurityarchitecture.org/patterns/sp-013/), misma licencia): se leyeron las tarjetas locales; SP-039 trae SC-12 contra la filtración de datos en reposo del servidor (T-CE-001); ninguna trata de separar la administración del uso de las claves.
- Los demás valores (365 días, 90 días y los nueve campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
