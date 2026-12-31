# Promoción de release por evidencia

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Un artefacto solo se promueve si la evidencia que lo respalda corresponde a ese mismo artefacto (por digest), no a uno parecido.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-22, citas leídas contra la fuente por un agente y revisión independiente de las citas aprobada; sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Revisión independiente de citas por agente: aprobada el 2026-12-22 (tanda 3 de la ola 1, [informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-021601-review.md)); revisión humana pendiente |
| Alcance | Verificación de evidencia de pruebas, decisión de promoción por digest, vigencia de excepciones y despliegue del mismo artefacto evaluado |
| Fuera de alcance | Diseño de las pruebas de seguridad y gestión de vulnerabilidades |

## Aplicabilidad

**Úsalo cuando:** se promueven versiones a producción con revisiones manuales de «ya pasó las pruebas» sin vincular el resultado al artefacto concreto.

**No lo uses (o adáptalo) cuando:** el despliegue ya exige firma y evidencia por digest con revisión independiente.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** El pipeline escanea la imagen `app:1.4` y todo pasa. Antes del despliegue alguien reconstruye `app:1.4` con una dependencia nueva; la etiqueta es la misma, el contenido no. Se despliega la imagen sin escanear, con una vulnerabilidad crítica, y el informe dice «aprobado».

**La idea.** La promoción se decide por digest, no por etiqueta: el motor de política comprueba que los resultados requeridos corresponden al digest exacto, que las excepciones siguen vigentes y que el desplegador instalará ese mismo digest.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se construye y se reúne la evidencia**

El pipeline produce el artefacto y adjunta pruebas, SBOM y firma.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COD["Repositorio de código<br/>&nbsp;"]
  A["👤 Repositorio de código<br/>evidencia aún no verificada"]
 end
 subgraph PIP["Pipeline y motor de política<br/>&nbsp;"]
  B["🛡️ Pipeline y motor de política<br/>digest, resultados, excepciones"]
  EVI[("📎 Evidencia de la release<br/>pruebas · SBOM · firma")]
 end
 A -->|"F01 · evidencia de build y pruebas"| B
 B -->|"F05 · adjuntar evidencia"| EVI
 style COD fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Repositorio de código → Pipeline y motor de política | Evento Git y artefactos de prueba | commit, build_id, test_ref, artifact_digest | 🔒 interno | El pipeline verifica identidad, digest, resultados requeridos y excepciones vigentes. |
| F05 | Pipeline y motor de política → Evidencia de la release | Publicación de evidencia | pruebas, sbom, firma | 🔒 interno | La evidencia se asocia al digest del artefacto |

**2. Se evalúa la política**

El motor compara la evidencia con la política del entorno de destino.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph COD["Repositorio de código<br/>&nbsp;"]
  A["👤 Repositorio de código<br/>evidencia aún no verificada"]
 end
 subgraph PIP["Pipeline y motor de política<br/>&nbsp;"]
  B["🛡️ Pipeline y motor de política<br/>digest, resultados, excepciones"]
  POL{{"⚖️ Política de promoción"}}
 end
 B -->|"F06 · evaluar con política"| POL
 B -->|"F03 · resultado"| A
 style COD fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F06 | Pipeline y motor de política → Política de promoción | Evaluación de política | evidencia, destino | 🔒 interno | Denegar por defecto |
| F03 | Pipeline y motor de política → Repositorio de código | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se promueve o se bloquea**

Si cumple, se promueve; si el riesgo lo exige, se pide aprobación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph PIP["Pipeline y motor de política<br/>&nbsp;"]
  B["🛡️ Pipeline y motor de política<br/>digest, resultados, excepciones"]
  POL{{"⚖️ Política de promoción"}}
 end
 subgraph DES["Entornos de despliegue<br/>&nbsp;"]
  C[("⚙️ Entorno de despliegue<br/>solo el digest decidido")]
  APR["✅ Aprobación por riesgo"]
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 POL -->|"F07 · solicitar aprobación si el riesgo lo exige"| APR
 B -->|"F02 · despliegue por digest 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DES fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F07 | Política de promoción → Aprobación por riesgo | Solicitud de aprobación | release, riesgo | 🔒 interno | Un rol distinto al del autor |
| F02 | Pipeline y motor de política → Entorno de despliegue | API de despliegue por digest | release_id, digest, decision, policy_version | 🔒 confidencial | El desplegador verifica que el digest promovido coincide con el evaluado. |
| F04 | Pipeline y motor de política → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F07 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Repositorio de código<br/>evidencia aún no verificada
 participant n_B as 🛡️ Pipeline y motor de política<br/>digest, resultados, excepciones
 participant n_EVI as 📎 Evidencia de la release<br/>pruebas · SBOM · firma
 participant n_POL as ⚖️ Política de promoción
 participant n_C as ⚙️ Entorno de despliegue<br/>solo el digest decidido
 participant n_APR as ✅ Aprobación por riesgo
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_EVI: 1. Se construye y se reúne la evidencia
 n_A->>n_B: F01 · evidencia de build y pruebas
 n_B->>n_EVI: F05 · adjuntar evidencia
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. Se evalúa la política
 n_B->>n_POL: F06 · evaluar con política
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se promueve o se bloquea
 n_POL->>n_APR: F07 · solicitar aprobación si el riesgo lo exige
 n_B->>n_C: F02 · despliegue por digest 🔒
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
 subgraph S1["1 · Reunir evidencia"]
  direction TB
  sp1[" "]:::sep
  c1_1["Verificaciones requeridas por contexto"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Vincular"]
  direction TB
  sp2[" "]:::sep
  c2_1["Promoción por digest"]:::ctl
  c2_2["Evidencia inmutable por digest"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Excepciones"]
  direction TB
  sp3[" "]:::sep
  c3_1["Vencimiento de excepciones"]:::ctl
  sp3 ~~~ c3_1
 end
 subgraph S4["4 · Decidir"]
  direction TB
  sp4[" "]:::sep
  c4_1["Denegar por defecto"]:::ctl
  c4_2["Aprobación por un rol distinto al del autor"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se sustituye el artefacto después del escaneo"]:::amen
  g1_2["Se promueve con una excepción vencida"]:::amen
  g1_3["Se despliega una etiqueta mutable distinta a la evaluada"]:::amen
  g1_4["Falta un resultado requerido y se promueve igual"]:::amen
  g1_5["La evidencia adjunta se modifica o se reasigna"]:::amen
  g1_6["La promoción continúa cuando el motor no responde"]:::amen
  g1_7["El autor aprueba su propia promoción"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; SLSA y OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-14"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-5"]:::fund
  g2_5["SLSA v1.2 · Verifying artifacts"]:::fund
  g2_6["OWASP Cheat Sheet Series · Logging"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Reunir evidencia** — _¿Qué se probó y sobre qué artefacto?_<br>Si falla: evidencia sin vínculo al artefacto.
- **2 · Vincular** — _¿La evidencia es del mismo digest?_<br>Si falla: se despliega algo no evaluado.
- **3 · Excepciones** — _¿Siguen vigentes?_<br>Si falla: riesgos aceptados para siempre.
- **4 · Decidir** — _¿Quién decide y qué pasa si el motor falla?_<br>Si falla: se promueve sin evaluar o sin revisión independiente.
- **5 · Registrar** — _¿Qué se decidió y por qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Reunir evidencia | Verificaciones requeridas por contexto | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Vincular | Promoción por digest | [Validacion.md#v01](Validacion.md#v01) |
|  | Evidencia inmutable por digest | [Validacion.md#v05](Validacion.md#v05) |
| 3 · Excepciones | Vencimiento de excepciones | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Decidir | Denegar por defecto | [Validacion.md#v06](Validacion.md#v06) |
|  | Aprobación por un rol distinto al del autor | [Validacion.md#v07](Validacion.md#v07) |
| 5 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se sustituye el artefacto después del escaneo](Validacion.md#v01) · [Se promueve con una excepción vencida](Validacion.md#v03) · [Se despliega una etiqueta mutable distinta a la evaluada](Validacion.md#v01) · [Falta un resultado requerido y se promueve igual](Validacion.md#v02) · [La evidencia adjunta se modifica o se reasigna](Validacion.md#v05) · [La promoción continúa cuando el motor no responde](Validacion.md#v06) · [El autor aprueba su propia promoción](Validacion.md#v07)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; SLSA y OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-14](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-5](README.md#estándares-y-fundamentos-técnicos) · [SLSA v1.2 · Verifying artifacts](README.md#estándares-y-fundamentos-técnicos) · [OWASP Cheat Sheet Series · Logging](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se sustituye el artefacto después del escaneo | Vincular la evidencia al digest | Promoción por digest | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Se promueve con una excepción vencida | Excepciones con vencimiento obligatorio | Vencimiento de excepciones | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F05 | T · Manipulación | La evidencia ya adjunta se modifica o se reasigna a otro digest y la promoción se aprueba con datos falsos | La evidencia se guarda ligada al digest y no se puede modificar | Evidencia inmutable por digest | [V05](Validacion.md#v05) | guía manual, no ejecutado |
| F06 | E · Elevación de privilegios | El motor no responde o no tiene regla para el destino y la promoción continúa sin evaluar | Denegar por defecto y registrar el motivo | Denegar por defecto | [V06](Validacion.md#v06) | guía manual, no ejecutado |
| F07 | E · Elevación de privilegios | El autor de la release aprueba su propia promoción | La aprobación por riesgo la da un rol distinto al del autor | Aprobación por un rol distinto al del autor | [V07](Validacion.md#v07) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se despliega una etiqueta mutable distinta a la evaluada | Desplegar solo por digest | Promoción por digest | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Falta un resultado requerido y se promueve igual | Un resultado ausente equivale a rechazo | Verificaciones requeridas por contexto | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

Todos los flujos tienen al menos una fila STRIDE. La fila de F03 («la respuesta revela por qué falló la validación») es el texto de la plantilla común que comparten 79 patrones de la biblioteca; no se modificó y su relación con la promoción es débil.

**Criterio de [ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) de las filas nuevas.**

| Flujo | Criterio | Razón |
|---|---|---|
| F05 · adjuntar evidencia | Excepción declarada del patrón: no cumple ninguno de los tres criterios de ADR-003 (la evidencia es «interno», sin dato confidencial); se analiza porque es el insumo que decide el control | Ambos extremos están en la zona «Pipeline y motor de política», así que el diagrama no muestra un límite. Quien altera la evidencia cambia el resultado de la decisión sin tocar el artefacto. |
| F06 · evaluar con política | Excepción declarada del patrón: es una evaluación de política, no un flujo de administración ni cruza un límite; se analiza porque decide el control | Ambos extremos están en la misma zona. La política decide qué se promueve; un motor sin respuesta o un destino sin regla definen si el control existe. |
| F07 · solicitar aprobación | Cruza un límite de confianza y toca identidad | Va del motor (zona «Pipeline y motor de política») a la aprobación (zona «Entornos de despliegue»). La aprobación depende de quién la da. |

La fila de F06 con «Denegar por defecto» (V06) es una hipótesis: ninguna fuente leída dice qué debe hacer el motor cuando no responde (ver «Parámetros sin fundamento normativo»).

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Repositorio de código → Pipeline y motor de política | Evento Git y artefactos de prueba | commit, build_id, test_ref, artifact_digest | 🔒 interno | El pipeline verifica identidad, digest, resultados requeridos y excepciones vigentes. |
| F05 | Pipeline y motor de política → Evidencia de la release | Publicación de evidencia | pruebas, sbom, firma | 🔒 interno | La evidencia se asocia al digest del artefacto |
| F06 | Pipeline y motor de política → Política de promoción | Evaluación de política | evidencia, destino | 🔒 interno | Denegar por defecto |
| F07 | Política de promoción → Aprobación por riesgo | Solicitud de aprobación | release, riesgo | 🔒 interno | Un rol distinto al del autor |
| F02 | Pipeline y motor de política → Entorno de despliegue | API de despliegue por digest | release_id, digest, decision, policy_version | 🔒 confidencial | El desplegador verifica que el digest promovido coincide con el evaluado. |
| F03 | Pipeline y motor de política → Repositorio de código | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Pipeline y motor de política → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"release_id": "R-01", "digest": "sha256:<redacted>", "decision": "allow", "policy_version": "v1", "exception_ref": null}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Promoción por digest | `digest` | Entorno de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-14 Signed Components: pide impedir la instalación de componentes «without verification that the component has been digitally signed using a certificate that is recognized and approved by the organization»; el control no trata la promoción ni los digests: decidir y desplegar por digest es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts) · «Verify that statement’s subject matches the digest of the artifact in question.»; la página liga la declaración al digest del artefacto y no habla de etiquetas de imagen ni de promoción entre entornos; contrastada con el texto de la especificación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificaciones requeridas por contexto | `contextual` | Pipeline y motor de política | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11 Developer Testing and Evaluation: pide al desarrollador «Produce evidence of the execution of the assessment plan and the results of the testing and evaluation»; la guía dice que el plan incluye «the types of analyses, testing, evaluation, and reviews» y «the frequency of the ongoing testing and evaluation». El control no habla de contextos ni de entornos de destino ni de bloquear una promoción (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Vencimiento de excepciones | `obligatorio` | Pipeline y motor de política | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5 Plan of Action and Milestones: pide un plan que documente «the planned remediation actions» para corregir debilidades y que se actualice según los hallazgos; no trata excepciones a una política ni su vencimiento, de modo que la cobertura es parcial (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) · «Data to exclude»: «The following should usually not be recorded directly in the logs, but instead should be removed, masked, sanitized, hashed, or encrypted», con access tokens, authentication passwords, database connection strings y encryption keys and other primary secrets entre los datos listados; la hoja dice «usually» y el patrón lo exige siempre; contrastada con el texto fuente de OWASP; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3 Content of Audit Records: define qué debe contener un registro de auditoría; no trata la exclusión de credenciales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Evidencia inmutable por digest | `inmutable` | Evidencia de la release | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11 Developer Testing and Evaluation, guía: «Methods for reviewing and protecting assessment plans, evidence, and documentation are commensurate with the security category or classification level of the system»; el control no dice cómo se protege la evidencia ni que sea inmutable (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts) · «Verify that statement’s subject matches the digest of the artifact in question.»; es la comprobación de que la declaración aplica al artefacto, no una exigencia de inmutabilidad; contrastada con el texto de la especificación | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Denegar por defecto | `denegar` | Política de promoción | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Aprobación por un rol distinto al del autor | `rol distinto` | Aprobación por riesgo | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-5 Separation of Duties: pide «Define system access authorizations to support separation of duties»; la guía incluye «dividing mission or business functions and support functions among different individuals or roles». El control no dice que el aprobador de una release deba ser distinto de su autor; esa regla concreta es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
<!-- /atlas:parametros -->

### Parámetros sin fundamento normativo

| Parámetro | Valor | Qué se buscó y qué falta |
|---|---|---|
| Denegar por defecto | `denegar` | Se buscó en NIST (CM-14, SA-11, CA-5, CA-2, CM-4) y en SLSA «Verifying artifacts». Ninguna dice qué debe hacer el motor de promoción cuando no responde o no hay regla. Hipótesis de laboratorio; el escenario ya figuraba en «Operación y escenarios de fallo» |
| Promoción por digest | `digest` | CM-14 pide verificar la firma antes de instalar y SLSA liga la declaración al digest del artefacto. Ninguna trata la promoción entre entornos ni descarta las etiquetas; es criterio del patrón |
| Verificaciones requeridas por contexto | `contextual` | SA-11 pide producir la evidencia de las pruebas y la guía habla de tipos y frecuencia. Ninguna habla de contextos de destino ni de bloquear una promoción; el valor `contextual` es criterio del patrón |
| Vencimiento de excepciones | `obligatorio` | CA-5 documenta acciones de remediación con hitos. No trata excepciones a una política ni su vencimiento; la obligatoriedad y el plazo son criterio del patrón |
| Evidencia inmutable por digest | `inmutable` | SA-11 pide proteger la evidencia en proporción a la clasificación del sistema y SLSA compara el sujeto de la declaración con el digest. Ninguna exige que la evidencia sea inmutable |
| Aprobación por un rol distinto al del autor | `rol distinto` | AC-5 pide definir autorizaciones que apoyen la separación de funciones. No dice que el aprobador de una release deba ser distinto de su autor |

Para el resto, la cláusula contrastada respalda el parámetro como práctica; el valor concreto sigue siendo criterio del patrón.

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Promoción por digest | `digest` | el desplegador solo acepta referencias por digest; las etiquetas se rechazan | Se despliega algo distinto de lo evaluado. | Los digests son menos legibles; se compensa con metadatos y trazabilidad. | V01 |
| Verificaciones requeridas por contexto | `contextual` | la lista de verificaciones obligatorias depende del riesgo del servicio; un resultado ausente equivale a rechazo | Un servicio crítico se promueve sin escaneo. | Exigir todo a todo frena a los servicios de bajo riesgo y empuja a evadir el control. | V02 |
| Vencimiento de excepciones | `obligatorio` | toda excepción tiene responsable, motivo y fecha de vencimiento; vencida, deja de aplicar | Excepciones que se vuelven permanentes. | Vencimientos muy cortos obligan a renovar de forma automática sin revisar. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
| Evidencia inmutable por digest | `inmutable` | la evidencia se guarda ligada al digest del artefacto y no se puede modificar ni reasignar; una evidencia nueva es un registro nuevo | Quien tiene escritura en la evidencia cambia un resultado o la liga a otro digest y la promoción se aprueba con datos falsos. | Corregir un error de carga obliga a adjuntar una evidencia nueva y reevaluar. | V05 |
| Denegar por defecto | `denegar` | si el motor no responde, no hay regla para el destino o la evaluación falla, la promoción se bloquea y se registra el motivo | Una caída del motor o un destino sin regla deja pasar una promoción sin evaluar. | Una caída del motor detiene todas las promociones; se cubre con alta disponibilidad y una vía de excepción con vencimiento. | V06 |
| Aprobación por un rol distinto al del autor | `rol distinto` | la aprobación por riesgo la da un rol distinto al del autor de la release; el sistema rechaza la autoaprobación | El autor aprueba su propia promoción y la revisión por riesgo no es independiente. | Un equipo pequeño no siempre tiene otro rol disponible y la promoción espera; se cubre con un suplente designado. | V07 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Entorno de despliegue | [Parámetros del componente](config.yaml) | [Promoción por digest](Validacion.md#v01) |
| Pipeline y motor de política | [Parámetros del componente](config.yaml) | [Verificaciones requeridas por contexto](Validacion.md#v02)<br>[Vencimiento de excepciones](Validacion.md#v03) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04) |
| Evidencia de la release | [Parámetros del componente](config.yaml) | [Evidencia inmutable por digest](Validacion.md#v05) |
| Política de promoción | [Parámetros del componente](config.yaml) | [Denegar por defecto](Validacion.md#v06) |
| Aprobación por riesgo | [Parámetros del componente](config.yaml) | [Aprobación por un rol distinto al del autor](Validacion.md#v07) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Ejecutado sin conexión el 2026-12-22: 19 verificaciones pasan. En una copia con siete valores relajados (`promotion.by`, `required_checks`, `exception_expiry`, `evidence_immutable`, `default_decision`, `approver_differs_from_author` y `audit.exclude`), una regla falla por cada valor, siete en total. |


Los siete casos de [Validacion.md](Validacion.md) son guías manuales en un laboratorio autorizado. Ninguno se escribió como prueba automática: necesitan un pipeline, un almacén de evidencia, un motor de política y un desplegador reales, y el patrón no define cuáles. No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline

```

## Operación y escenarios de fallo

- Motor de política no disponible: no se promueve; no hay vía implícita.
- Evidencia incompleta: rechazo; se completa y se reevalúa.
- Excepción urgente: autorización explícita con vencimiento corto y revisión posterior.

## Riesgo residual y límites

- **Umbral de riesgo:** F07 dice «solicitar aprobación si el riesgo lo exige», pero el patrón no define qué riesgo exige aprobación ni quién es el rol aprobador; solo exige que sea distinto del autor.
- **Autorización de excepciones:** «Operación» pide autorización explícita para una excepción urgente. El patrón fija su vencimiento, no quién la autoriza ni el plazo máximo; ninguna fuente leída lo fija.
- **Evidencia de otros controles:** el patrón comprueba que la evidencia corresponda al digest, no que las pruebas que la generaron sean buenas (fuera de alcance).
- **Uso del OWASP Cheat Sheet Series como fuente:** decisión abierta del programa ([ADR-009](../../../../.atlas/decisiones/ADR-009-decisiones-abiertas.md)). Solo lo usa «Datos excluidos del registro»; sin su aprobación queda apoyado solo en AU-3, que no cubre la exclusión.
- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0, SLSA con el texto de «Verifying artifacts» (v1.2) y la hoja de Logging de OWASP con su texto, el 2026-12-22. OWASP API Security no aplica a este patrón, que no es una API. Una revisión independiente de las citas fue aprobada el 2026-12-22 ([informe](../../../../.atlas/decisiones/evidencia/ola-07/revisiones/2026-12-22-021601-review.md)); la revisión humana sigue pendiente.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real.

## Adopción

1. Pasar todo despliegue a digest.
2. Definir las verificaciones por contexto.
3. Gestionar excepciones con vencimiento.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-14, SA-11, CA-5, AC-5 y AU-3. Texto y guía contrastados con el catálogo OSCAL 5.2.0. CM-14 no trata la promoción; SA-11 no habla de contextos ni de inmutabilidad; CA-5 no trata excepciones; AC-5 no nombra al autor de una release; AU-3 no cubre la exclusión de credenciales. Cobertura parcial dicha en cada cita.
- [SLSA v1.2, Build: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts): el sujeto de la declaración debe coincidir con el digest del artefacto. Leída el 2026-12-22. El [contrato](contrato.json) hereda como referencia NIST SP 800-218 (SSDF), cuyas cláusulas no se revisaron en esta tanda; de SLSA solo se leyó esta página.
- [OWASP Cheat Sheet Series, Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): datos que no deben registrarse.
- [OSA SP-028 Secure DevOps Pipeline](../../../../osa/patterns/sp-028.md): amenazas T-DSO-010 (despliegue sin verificación de la compuerta de seguridad; CM-04, AC-05, CA-02, AU-02) y T-DSO-012 (manipulación de la evidencia de cumplimiento; AU-02, AU-03, AU-12, SI-07). Correspondencia: T-DSO-010 con «Verificaciones requeridas por contexto» (V02), «Denegar por defecto» (V06) y «Aprobación por un rol distinto al del autor» (V07), esta última por AC-05; T-DSO-012 con «Evidencia inmutable por digest» (V05). OSA no trata la promoción por digest ni el vencimiento de excepciones; esos dos parámetros no tienen respaldo en OSA. Los controles CA-02, AU-12 y SI-07 de OSA no se usan como parámetros.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
