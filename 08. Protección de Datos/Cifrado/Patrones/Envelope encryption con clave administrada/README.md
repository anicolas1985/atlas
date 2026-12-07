# Envelope encryption con clave administrada

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los datos se cifran con claves de datos que a su vez protege una clave administrada, y se verifica la autenticidad antes de usarlos.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Clave de datos, clave administrada, nonce único, datos asociados y verificación de autenticidad |
| Fuera de alcance | Gestión del ciclo de vida de claves (otro patrón) y cifrado de disco |

## Aplicabilidad

**Úsalo cuando:** se cifran datos pero la clave está junto a ellos o se reutilizan nonces, con riesgo de perder confidencialidad e integridad.

**No lo uses (o adáptalo) cuando:** los datos no son sensibles o el almacenamiento ya cifra con evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una aplicación cifra registros con una clave que guarda en el mismo repositorio. Quien accede al repositorio lee todo. Además reutiliza el valor de inicialización: en un modo como GCM, repetirlo con la misma clave permite recuperar claves y falsificar datos.

**La idea.** Cada objeto se cifra con una clave de datos propia y esa clave se guarda cifrada con una clave administrada en un servicio de claves, que valida identidad y propósito. Se usa cifrado autenticado con un nonce único y datos asociados coherentes; antes de usar un dato, se verifica su autenticidad.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. La aplicación cifra con una clave de datos**

Pide una clave de datos al KMS y cifra localmente con AEAD.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APL["Aplicación<br/>&nbsp;"]
  A["👤 Aplicación<br/>maneja datos en claro"]
  AEA{{"🔐 Biblioteca AEAD<br/>AES-GCM"}}
 end
 A -->|"F05 · cifrar con la clave de datos 🔒"| AEA
 style APL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Aplicación → Biblioteca AEAD | Cifrado local | plaintext, DEK, nonce | 🔒 confidencial | Nonce único por mensaje |

**2. La clave de datos se envuelve**

El KMS cifra la clave de datos con la clave maestra; la clave maestra nunca sale.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph APL["Aplicación<br/>&nbsp;"]
  A["👤 Aplicación<br/>maneja datos en claro"]
 end
 subgraph KMS["KMS y claves<br/>&nbsp;"]
  B["🛡️ KMS y biblioteca AEAD<br/>identidad, propósito, nonce"]
  KEK[("🗝️ Clave maestra KEK<br/>no sale del KMS")]
 end
 A -->|"F01 · operación criptográfica"| B
 B -->|"F06 · envolver con la clave maestra 🔒"| KEK
 B -->|"F03 · resultado"| A
 style APL fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación → KMS y biblioteca AEAD | API criptográfica autenticada | key_ref, context, plaintext_ref, operation | 🔒 interno | El servicio de claves valida identidad y propósito; la aplicación usa un nonce único y datos asociados coherentes. |
| F06 | KMS y biblioteca AEAD → Clave maestra KEK | Operación de KMS | DEK, contexto | 🔒 confidencial | La clave maestra no se exporta |
| F03 | KMS y biblioteca AEAD → Aplicación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se guarda el dato cifrado y su clave envuelta**

Al leer, se pide al KMS descifrar la clave de datos con autorización y registro.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph KMS["KMS y claves<br/>&nbsp;"]
  B["🛡️ KMS y biblioteca AEAD<br/>identidad, propósito, nonce"]
 end
 subgraph ALM["Almacenamiento<br/>&nbsp;"]
  C[("⚙️ Almacenamiento<br/>guarda solo cifrado")]
  DEK[/"📦 Clave de datos cifrada"/]
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · objeto cifrado 🔒"| C
 C -->|"F07 · guardar la clave envuelta"| DEK
 B -.->|"F04 · decisión y correlación"| L
 style KMS fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style ALM fill:#f5f3ff,stroke:#7c3aed,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | KMS y biblioteca AEAD → Almacenamiento | Objeto cifrado | ciphertext, encrypted_dek, nonce, aad_ref, key_ref | 🔒 confidencial | El consumidor verifica la autenticidad antes de usar el dato en claro y no persiste la clave de datos en claro. |
| F07 | Almacenamiento → Clave de datos cifrada | Almacenamiento | dek_cifrada, ciphertext | 🔒 interno | Nunca se guarda la clave en claro |
| F04 | KMS y biblioteca AEAD → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟩 Aplicación · 🟦 Identidad · 🟪 Datos. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Aplicación<br/>maneja datos en claro
 participant n_AEA as 🔐 Biblioteca AEAD<br/>AES-GCM
 participant n_B as 🛡️ KMS y biblioteca AEAD<br/>identidad, propósito, nonce
 participant n_KEK as 🗝️ Clave maestra KEK<br/>no sale del KMS
 participant n_C as ⚙️ Almacenamiento<br/>guarda solo cifrado
 participant n_DEK as 📦 Clave de datos cifrada
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_AEA: 1. La aplicación cifra con una clave de datos
 n_A->>n_AEA: F05 · cifrar con la clave de datos 🔒
 end
 rect rgb(236,253,245)
 Note over n_A,n_KEK: 2. La clave de datos se envuelve
 n_A->>n_B: F01 · operación criptográfica
 n_B->>n_KEK: F06 · envolver con la clave maestra 🔒
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se guarda el dato cifrado y su clave envuelta
 n_B->>n_C: F02 · objeto cifrado 🔒
 n_C->>n_DEK: F07 · guardar la clave envuelta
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
 subgraph S1["1 · Elegir bien"]
  direction TB
  sp1[" "]:::sep
  c1_1["Algoritmo autenticado"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Parámetros seguros"]
  direction TB
  sp2[" "]:::sep
  c2_1["Nonce único por clave"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Claves"]
  direction TB
  sp3[" "]:::sep
  c3_1["Clave administrada por propósito"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · No filtrar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Material de claves fuera de los registros"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Una aplicación usa una clave para otro propósito"]:::amen
  g1_2["Reutilizar un nonce con la misma clave"]:::amen
  g1_3["Alteración del dato cifrado o de sus datos asociados"]:::amen
  g1_4["Claves o datos en claro en los registros"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-13"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-28"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Cifrado/Patrones/Envelope%20encryption%20con%20clave%20administrada/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Elegir bien** — _¿Cifrado autenticado?_<br>Si falla: cifrado sin integridad.
- **2 · Parámetros seguros** — _¿Nonce único?_<br>Si falla: compromiso de clave.
- **3 · Claves** — _¿Quién puede usarlas y para qué?_<br>Si falla: uso indebido.
- **4 · No filtrar** — _¿Qué queda en registros?_<br>Si falla: material expuesto.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Elegir bien | Algoritmo autenticado | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Parámetros seguros | Nonce único por clave | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Claves | Clave administrada por propósito | [Validacion.md#v03](Validacion.md#v03) |
| 4 · No filtrar | Material de claves fuera de los registros | [Validacion.md#v04](Validacion.md#v04) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Una aplicación usa una clave para otro propósito](Validacion.md#v03) · [Reutilizar un nonce con la misma clave](Validacion.md#v02) · [Alteración del dato cifrado o de sus datos asociados](Validacion.md#v01) · [Claves o datos en claro en los registros](Validacion.md#v04)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-13](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-28](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | E · Elevación de privilegios | Una aplicación usa una clave para otro propósito | Política de la clave por propósito | Clave administrada por propósito | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F01 | T · Manipulación | Reutilizar un nonce con la misma clave | Nonce único por clave | Nonce único por clave | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | T · Manipulación | Alteración del dato cifrado o de sus datos asociados | Cifrado autenticado verificado antes de usar | Algoritmo autenticado | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | I · Divulgación de información | Claves o datos en claro en los registros | No registrar material de claves | Material de claves fuera de los registros | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Aplicación → KMS y biblioteca AEAD | API criptográfica autenticada | key_ref, context, plaintext_ref, operation | 🔒 interno | El servicio de claves valida identidad y propósito; la aplicación usa un nonce único y datos asociados coherentes. |
| F05 | Aplicación → Biblioteca AEAD | Cifrado local | plaintext, DEK, nonce | 🔒 confidencial | Nonce único por mensaje |
| F06 | KMS y biblioteca AEAD → Clave maestra KEK | Operación de KMS | DEK, contexto | 🔒 confidencial | La clave maestra no se exporta |
| F02 | KMS y biblioteca AEAD → Almacenamiento | Objeto cifrado | ciphertext, encrypted_dek, nonce, aad_ref, key_ref | 🔒 confidencial | El consumidor verifica la autenticidad antes de usar el dato en claro y no persiste la clave de datos en claro. |
| F07 | Almacenamiento → Clave de datos cifrada | Almacenamiento | dek_cifrada, ciphertext | 🔒 interno | Nunca se guarda la clave en claro |
| F03 | KMS y biblioteca AEAD → Aplicación | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | KMS y biblioteca AEAD → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"ciphertext": "<redacted>", "encrypted_dek": "<redacted>", "nonce": "<unique>", "aad_ref": "ctx-01", "key_ref": "key-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Algoritmo autenticado | `AES-GCM (ejemplo)` | KMS y biblioteca AEAD | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-13: Cryptographic Protection; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-28: Protection of Information at Rest | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Nonce único por clave | `único` | KMS y biblioteca AEAD | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-13: Cryptographic Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Clave administrada por propósito | `por propósito` | KMS y biblioteca AEAD | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: Cryptographic Key Establishment and Management | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Material de claves fuera de los registros | `denegar` | Almacenamiento | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: Content of Audit Records | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Algoritmo autenticado | `AES-GCM (ejemplo)` | un cifrado autenticado con parámetros probados, de una biblioteca revisada | Un cifrado sin autenticación permite modificar datos sin que se note. | Algoritmos menos comunes tienen peor soporte. | V01 |
| Nonce único por clave | `único` | el nonce no se repite con la misma clave; se genera de forma segura o por contador | Una repetición compromete clave e integridad en modos como GCM. | Gestionar contadores añade complejidad; se prefiere generación aleatoria con rotación de clave. | V02 |
| Clave administrada por propósito | `por propósito` | cada clave tiene un propósito y solo ciertas identidades la usan | Una aplicación usa una clave que no le corresponde. | Muchas claves añaden operación. | V03 |
| Material de claves fuera de los registros | `denegar` | nunca registrar claves, claves de datos ni datos en claro | El registro se convierte en la mayor fuga. | Menos detalle para diagnosticar; se compensa con referencias. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| KMS y biblioteca AEAD | [Parámetros del componente](config.yaml) | [Algoritmo autenticado](Validacion.md#v01)<br>[Nonce único por clave](Validacion.md#v02)<br>[Clave administrada por propósito](Validacion.md#v03) |
| Almacenamiento | [Parámetros del componente](config.yaml) | [Material de claves fuera de los registros](Validacion.md#v04) |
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

- Servicio de claves caído: sin descifrado hasta recuperarlo; no se guardan claves locales de emergencia.
- Dato alterado: se rechaza y se investiga.
- Rotación: nuevas escrituras con la clave nueva; se recifra lo antiguo según riesgo.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar datos cifrados.
2. Usar una biblioteca revisada.
3. Revisar registros por material de claves.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-13: Cryptographic Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-28: Protection of Information at Rest. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-12: Cryptographic Key Establishment and Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AU-3: Content of Audit Records. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
