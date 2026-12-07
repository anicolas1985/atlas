# Separación de roles de administración y uso

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Quien administra una clave no puede usarla para descifrar, y quien la usa no puede administrarla; los permisos se dan por clave y contexto.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Separación de roles, mínimo privilegio de uso, política por clave y rotación según riesgo |
| Fuera de alcance | Cifrado de datos y gestión de secretos |

## Aplicabilidad

**Úsalo cuando:** una misma persona puede crear, administrar y usar claves, y un administrador podría descifrar datos que no debería ver.

**No lo uses (o adáptalo) cuando:** hay una sola clave y una sola persona responsable con compensaciones documentadas.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El administrador de la plataforma de claves puede crear una clave, asignarse permiso de descifrar y leer los datos de clientes. Nadie lo detecta porque ambas funciones están en el mismo rol y el registro no distingue administrar de usar.

**La idea.** El rol que administra las claves (crear, rotar, deshabilitar) es distinto del que las usa (cifrar, descifrar). La política se define por clave y contexto, el administrador no obtiene uso por defecto y la auditoría registra cada operación sin guardar el material de la clave.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se administran las claves**

El rol administrador crea, rota y deshabilita claves, pero no puede usarlas para descifrar.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph KMS["KMS y HSM<br/>&nbsp;"]
  B["🛡️ KMS y HSM<br/>política por clave, rol, contexto"]
  ADM(["🧑‍🔧 Rol de administración<br/>crea y rota claves"])
 end
 ADM -->|"F05 · administrar claves"| B
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Rol de administración → KMS y HSM | Gestión de claves | key_id, acción | 🔒 interno | El administrador no tiene permiso de descifrado |

**2. Se usan las claves**

El servicio consumidor tiene el rol de uso, limitado a su clave y operación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph SCO["Servicio consumidor<br/>&nbsp;"]
  A["👤 Servicio consumidor<br/>usa claves"]
 end
 subgraph KMS["KMS y HSM<br/>&nbsp;"]
  B["🛡️ KMS y HSM<br/>política por clave, rol, contexto"]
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
| F06 | KMS y HSM → Rol de uso | Autorización | rol, operación, key_id | 🔒 interno | Solo cifrar o descifrar con su clave |
| F03 | KMS y HSM → Servicio consumidor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. La operación ocurre dentro del HSM**

La clave no sale del módulo; cada operación se registra.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph KMS["KMS y HSM<br/>&nbsp;"]
  B["🛡️ KMS y HSM<br/>política por clave, rol, contexto"]
 end
 subgraph OPE["Operación criptográfica<br/>&nbsp;"]
  C[("⚙️ Operación criptográfica<br/>resultado y auditoría")]
  HSM[("🔒 HSM")]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · resultado y auditoría"| C
 C -->|"F07 · operar dentro del módulo"| HSM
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
| F07 | Operación criptográfica → HSM | Operación en HSM | operación, key_id | 🔒 interno | La clave no se exporta |
| F04 | KMS y HSM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟩 Aplicación · 🟦 Identidad · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Servicio consumidor<br/>usa claves
 participant n_B as 🛡️ KMS y HSM<br/>política por clave, rol, contexto
 actor n_ADM as 🧑‍🔧 Rol de administración<br/>crea y rota claves
 participant n_USO as 🔓 Rol de uso<br/>cifra y descifra
 participant n_C as ⚙️ Operación criptográfica<br/>resultado y auditoría
 participant n_HSM as 🔒 HSM
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_B,n_ADM: 1. Se administran las claves
 n_ADM->>n_B: F05 · administrar claves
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
 n_C->>n_HSM: F07 · operar dentro del módulo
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
 subgraph S1["1 · Separar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Administración separada del uso"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Limitar el uso"]
  direction TB
  sp2[" "]:::sep
  c2_1["Uso con mínimo privilegio"]:::ctl
  sp2 ~~~ c2_1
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
  sp4 ~~~ c4_1
 end
 S1 --> S2 --> S3 --> S4
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Gesti%C3%B3n%20de%20Claves/Patrones/Separaci%C3%B3n%20de%20roles%20de%20administraci%C3%B3n%20y%20uso/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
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
| 2 · Limitar el uso | Uso con mínimo privilegio | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Rotar | Rotación según tipo de clave y riesgo | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Auditar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Un administrador de claves se otorga permiso de descifrar](Validacion.md#v01) · [Un consumidor con permisos de más](Validacion.md#v02) · [No se distingue quién administró y quién usó](Validacion.md#v01) · [Claves sin rotar durante años](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Un administrador de claves se otorga permiso de descifrar | Separación de administración y uso | Administración separada del uso | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Un consumidor con permisos de más | Uso con mínimo privilegio por clave | Uso con mínimo privilegio | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se distingue quién administró y quién usó | Auditoría separada por operación | Administración separada del uso | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Claves sin rotar durante años | Rotación según tipo y riesgo | Rotación según tipo de clave y riesgo | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Rol de administración → KMS y HSM | Gestión de claves | key_id, acción | 🔒 interno | El administrador no tiene permiso de descifrado |
| F01 | Servicio consumidor → KMS y HSM | API autenticada de uso de clave | principal, key_id, operation, context | 🔒 interno | El servicio evalúa la política por clave, rol, contexto y estado; el administrador no obtiene uso por defecto. |
| F06 | KMS y HSM → Rol de uso | Autorización | rol, operación, key_id | 🔒 interno | Solo cifrar o descifrar con su clave |
| F02 | KMS y HSM → Operación criptográfica | Resultado criptográfico y auditoría | key_id, operation, decision, event_id | 🔒 interno | El consumidor protege el resultado; la auditoría no registra material de claves. |
| F07 | Operación criptográfica → HSM | Operación en HSM | operación, key_id | 🔒 interno | La clave no se exporta |
| F03 | KMS y HSM → Servicio consumidor | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | KMS y HSM → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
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
| Administración separada del uso | `separada` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5: Separation of Duties; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: Cryptographic Key Establishment and Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Uso con mínimo privilegio | `por clave` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: Least Privilege | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Rotación según tipo de clave y riesgo | `por tipo y riesgo` | KMS y HSM | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: Cryptographic Key Establishment and Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Administración separada del uso | `separada` | los roles de administración y de uso son distintos y no se pueden otorgar a la misma identidad | Un administrador lee datos que no debía. | Equipos pequeños deben compensar con aprobación de dos personas. | V01 |
| Uso con mínimo privilegio | `por clave` | cada consumidor puede usar solo las claves y operaciones que necesita | Un consumidor comprometido usa todas las claves. | Políticas por clave aumentan la gestión. | V02 |
| Rotación según tipo de clave y riesgo | `por tipo y riesgo` | rotar según el tipo de clave y la exposición, con un plazo máximo | Claves antiguas amplían el daño de un compromiso. | Rotar con demasiada frecuencia exige recifrar y puede causar fallos. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| KMS y HSM | [Parámetros del componente](config.yaml) | [Administración separada del uso](Validacion.md#v01)<br>[Uso con mínimo privilegio](Validacion.md#v02)<br>[Rotación según tipo de clave y riesgo](Validacion.md#v03) |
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

- Servicio de claves caído: sin operaciones hasta recuperar; no se guardan claves de emergencia locales.
- Administrador comprometido: no puede usar claves; se revisa su actividad.
- Clave comprometida: deshabilitar, reemitir y recifrar.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Separar los roles.
2. Definir políticas por clave.
3. Programar rotaciones.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-5: Separation of Duties. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-12: Cryptographic Key Establishment and Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-6: Least Privilege. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
