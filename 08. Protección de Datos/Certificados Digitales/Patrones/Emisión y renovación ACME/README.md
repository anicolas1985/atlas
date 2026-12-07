# Emisión y renovación ACME

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los certificados se emiten y renuevan de forma automática solo a quien demuestra controlar el identificador, con la clave privada protegida localmente.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Orden y desafío ACME, emisión por política, renovación anticipada y despliegue con verificación de cadena |
| Fuera de alcance | Gestión de la CA raíz y revocación detallada |

## Aplicabilidad

**Úsalo cuando:** los certificados se piden a mano y caducan por sorpresa, o se emiten sin demostrar control del dominio.

**No lo uses (o adáptalo) cuando:** hay pocos certificados con un proceso manual controlado y evidencia equivalente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Un certificado de un servicio crítico caduca un sábado porque la renovación dependía de una persona. El servicio cae. En otro caso, alguien obtiene un certificado para un dominio que no controla porque la emisión no verificaba el desafío.

**La idea.** El cliente ACME crea una orden y demuestra control del identificador (por ejemplo, por DNS). La CA emite según su política y el cliente guarda la clave privada solo localmente. La renovación se dispara antes del vencimiento y según el riesgo, y el endpoint comprueba que clave y certificado correspondan.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. El cliente pide el certificado**

Crea una orden y demuestra el control del dominio con un desafío.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CLI["Cliente ACME<br/>&nbsp;"]
  A["👤 Cliente ACME<br/>pide certificados"]
  CHA{{"🧩 Desafío de dominio<br/>HTTP-01 · DNS-01"}}
 end
 subgraph CA["Autoridad certificadora<br/>&nbsp;"]
  B["🛡️ CA<br/>verifica control e identificador"]
 end
 A -->|"F01 · orden, desafío y solicitud"| B
 B -->|"F05 · verificar control del dominio"| CHA
 B -->|"F03 · resultado"| A
 style CLI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style CA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente ACME → CA | HTTPS ACME con orden y desafío | identifier, order_ref, csr, challenge | 🔒 interno | La CA verifica el control del identificador y la política de emisión; el cliente protege la clave privada. |
| F05 | CA → Desafío de dominio | Desafío ACME | token, dominio | 🔒 interno | La CA valida control del dominio antes de emitir |
| F03 | CA → Cliente ACME | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. La CA valida y emite**

Comprueba el desafío, emite el certificado y lo registra en transparencia.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CA["Autoridad certificadora<br/>&nbsp;"]
  B["🛡️ CA<br/>verifica control e identificador"]
  CT[/"📜 Registro de transparencia<br/>Certificate Transparency"/]
 end
 subgraph END["Endpoint TLS<br/>&nbsp;"]
  C[("⚙️ Endpoint TLS<br/>instala y valida la cadena")]
 end
 B -.->|"F06 · registrar certificado emitido"| CT
 B -->|"F02 · certificado emitido"| C
 style CA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style END fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | CA → Registro de transparencia | Registro público | certificado, SCT | 🔒 interno | Todo certificado queda en transparencia |
| F02 | CA → Endpoint TLS | Descarga y despliegue del certificado | cert_ref, san, not_after, chain | 🔒 interno | El endpoint comprueba la correspondencia clave y certificado; los clientes validan la cadena. |

**3. Se instala y se renueva solo**

El endpoint carga el certificado; el monitor renueva antes del vencimiento.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CA["Autoridad certificadora<br/>&nbsp;"]
  B["🛡️ CA<br/>verifica control e identificador"]
 end
 subgraph END["Endpoint TLS<br/>&nbsp;"]
  C[("⚙️ Endpoint TLS<br/>instala y valida la cadena")]
  MON{{"⏱️ Monitor de vencimiento"}}
  L[("🗄️ Registro protegido")]
 end
 C -->|"F07 · programar renovación"| MON
 B -.->|"F04 · decisión y correlación"| L
 style CA fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style END fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Endpoint TLS → Monitor de vencimiento | Evento programado | vencimiento, umbral | 🔒 interno | Se renueva antes del vencimiento, no después |
| F04 | CA → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Cliente ACME<br/>pide certificados
 participant n_CHA as 🧩 Desafío de dominio<br/>HTTP-01 · DNS-01
 participant n_B as 🛡️ CA<br/>verifica control e identificador
 participant n_CT as 📜 Registro de transparencia<br/>Certificate Transparency
 participant n_C as ⚙️ Endpoint TLS<br/>instala y valida la cadena
 participant n_MON as ⏱️ Monitor de vencimiento
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. El cliente pide el certificado
 n_A->>n_B: F01 · orden, desafío y solicitud
 n_B->>n_CHA: F05 · verificar control del dominio
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_C: 2. La CA valida y emite
 n_B-->>n_CT: F06 · registrar certificado emitido
 n_B->>n_C: F02 · certificado emitido
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se instala y se renueva solo
 n_C->>n_MON: F07 · programar renovación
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
 subgraph S1["1 · Demostrar control"]
  direction TB
  sp1[" "]:::sep
  c1_1["Desafío de control del identificador"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Proteger la clave"]
  direction TB
  sp2[" "]:::sep
  c2_1["Clave privada local protegida"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Renovar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Renovación anticipada"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se emite un certificado a quien no controla el dominio"]:::amen
  g1_2["La clave privada se copia o se envía a otros"]:::amen
  g1_3["El certificado caduca sin renovarse"]:::amen
  g1_4["Se instala un certificado que no corresponde a la clave"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SC-17"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SC-12"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SC-13"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/08.%20Protecci%C3%B3n%20de%20Datos/Certificados%20Digitales/Patrones/Emisi%C3%B3n%20y%20renovaci%C3%B3n%20ACME/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Demostrar control** — _¿Quién controla el dominio?_<br>Si falla: emisión a impostores.
- **2 · Proteger la clave** — _¿Dónde vive?_<br>Si falla: suplantación.
- **3 · Renovar** — _¿Antes de caducar?_<br>Si falla: caídas por vencimiento.
- **4 · Registrar** — _¿Qué se emitió?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Demostrar control | Desafío de control del identificador | [Validacion.md#v01](Validacion.md#v01) |
| 2 · Proteger la clave | Clave privada local protegida | [Validacion.md#v03](Validacion.md#v03) |
| 3 · Renovar | Renovación anticipada | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se emite un certificado a quien no controla el dominio](Validacion.md#v01) · [La clave privada se copia o se envía a otros](Validacion.md#v03) · [El certificado caduca sin renovarse](Validacion.md#v02) · [Se instala un certificado que no corresponde a la clave](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · SC-17](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SC-13](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | S · Suplantación | Se emite un certificado a quien no controla el dominio | Desafío que demuestra control | Desafío de control del identificador | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | I · Divulgación de información | La clave privada se copia o se envía a otros | Clave privada protegida localmente | Clave privada local protegida | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | El certificado caduca sin renovarse | Renovación anticipada según riesgo | Renovación anticipada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se instala un certificado que no corresponde a la clave | Comprobar correspondencia antes de desplegar | Clave privada local protegida | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Cliente ACME → CA | HTTPS ACME con orden y desafío | identifier, order_ref, csr, challenge | 🔒 interno | La CA verifica el control del identificador y la política de emisión; el cliente protege la clave privada. |
| F05 | CA → Desafío de dominio | Desafío ACME | token, dominio | 🔒 interno | La CA valida control del dominio antes de emitir |
| F06 | CA → Registro de transparencia | Registro público | certificado, SCT | 🔒 interno | Todo certificado queda en transparencia |
| F02 | CA → Endpoint TLS | Descarga y despliegue del certificado | cert_ref, san, not_after, chain | 🔒 interno | El endpoint comprueba la correspondencia clave y certificado; los clientes validan la cadena. |
| F07 | Endpoint TLS → Monitor de vencimiento | Evento programado | vencimiento, umbral | 🔒 interno | Se renueva antes del vencimiento, no después |
| F03 | CA → Cliente ACME | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | CA → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"identifier": "svc.lab.example", "order_ref": "O-01", "cert_ref": "C-01", "not_after": "2030-04-01T00:00:00Z"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Desafío de control del identificador | `DNS u otro` | CA | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-17: Public Key Infrastructure Certificates | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Renovación anticipada | `antes del vencimiento, según riesgo` | Cliente ACME | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-17: Public Key Infrastructure Certificates | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Clave privada local protegida | `local` | Endpoint TLS | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-12: Cryptographic Key Establishment and Management; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SC-13: Cryptographic Protection | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Desafío de control del identificador | `DNS u otro` | la emisión exige un desafío que demuestre control del identificador | Se emiten certificados a quien no corresponde. | Los desafíos por DNS requieren delegar permisos de DNS; se acotan. | V01 |
| Renovación anticipada | `antes del vencimiento, según riesgo` | renovar con margen suficiente (por ejemplo, un tercio de la vida restante) y alertar si falla | Caídas por certificados vencidos. | Renovar con demasiada frecuencia carga a la CA y a la operación. | V02 |
| Clave privada local protegida | `local` | la clave privada se genera y permanece en el endpoint, protegida con permisos mínimos | La clave se copia o filtra y se suplanta al servicio. | Claves en un módulo seguro añaden costo; se aplican según criticidad. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| CA | [Parámetros del componente](config.yaml) | [Desafío de control del identificador](Validacion.md#v01) |
| Cliente ACME | [Parámetros del componente](config.yaml) | [Renovación anticipada](Validacion.md#v02) |
| Endpoint TLS | [Parámetros del componente](config.yaml) | [Clave privada local protegida](Validacion.md#v03) |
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

- CA no disponible: renovar con margen; no se cae a certificados autofirmados.
- Clave comprometida: revocar y reemitir con una clave nueva.
- Desafío por DNS falla: revisar permisos y propagación.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Inventariar certificados.
2. Automatizar la renovación.
3. Alertar renovaciones fallidas.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-17: Public Key Infrastructure Certificates. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-12: Cryptographic Key Establishment and Management. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SC-13: Cryptographic Protection. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
