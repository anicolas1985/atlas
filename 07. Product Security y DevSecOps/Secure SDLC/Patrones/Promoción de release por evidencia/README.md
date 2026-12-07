# Promoción de release por evidencia

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Un artefacto solo se promueve si la evidencia que lo respalda corresponde a ese mismo artefacto (por digest), no a uno parecido.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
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
  L[("🗄️ Registro protegido")]
 end
 POL -->|"F07 · solicitar aprobación si el riesgo lo exige"| APR
 B -->|"F02 · despliegue por digest 🔒"| C
 B -.->|"F04 · decisión y correlación"| L
 style PIP fill:#fff4e5,stroke:#f59e0b,stroke-width:1.5px,color:#1f2937
 style DES fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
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

_Zonas: 🟥 Zona no confiable · 🟧 Borde · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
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
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Excepciones"]
  direction TB
  sp3[" "]:::sep
  c3_1["Vencimiento de excepciones"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v04" "Abrir en el repositorio" _blank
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
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CM-14"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SA-11"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/07.%20Product%20Security%20y%20DevSecOps/Secure%20SDLC/Patrones/Promoci%C3%B3n%20de%20release%20por%20evidencia/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Reunir evidencia** — _¿Qué se probó y sobre qué artefacto?_<br>Si falla: evidencia sin vínculo al artefacto.
- **2 · Vincular** — _¿La evidencia es del mismo digest?_<br>Si falla: se despliega algo no evaluado.
- **3 · Excepciones** — _¿Siguen vigentes?_<br>Si falla: riesgos aceptados para siempre.
- **4 · Registrar** — _¿Qué se decidió y por qué?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Reunir evidencia | Verificaciones requeridas por contexto | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Vincular | Promoción por digest | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Excepciones | Vencimiento de excepciones | [Validacion.md#v03](Validacion.md#v03) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Se sustituye el artefacto después del escaneo](Validacion.md#v01) · [Se promueve con una excepción vencida](Validacion.md#v03) · [Se despliega una etiqueta mutable distinta a la evaluada](Validacion.md#v01) · [Falta un resultado requerido y se promueve igual](Validacion.md#v02)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CM-14](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SA-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Se sustituye el artefacto después del escaneo | Vincular la evidencia al digest | Promoción por digest | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F01 | E · Elevación de privilegios | Se promueve con una excepción vencida | Excepciones con vencimiento obligatorio | Vencimiento de excepciones | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se despliega una etiqueta mutable distinta a la evaluada | Desplegar solo por digest | Promoción por digest | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Falta un resultado requerido y se promueve igual | Un resultado ausente equivale a rechazo | Verificaciones requeridas por contexto | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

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
| Promoción por digest | `digest` | Entorno de despliegue | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-14: Signed Components | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Verificaciones requeridas por contexto | `contextual` | Pipeline y motor de política | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SA-11: Developer Testing and Evaluation | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Vencimiento de excepciones | `obligatorio` | Pipeline y motor de política | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Promoción por digest | `digest` | el desplegador solo acepta referencias por digest; las etiquetas se rechazan | Se despliega algo distinto de lo evaluado. | Los digests son menos legibles; se compensa con metadatos y trazabilidad. | V01 |
| Verificaciones requeridas por contexto | `contextual` | la lista de verificaciones obligatorias depende del riesgo del servicio; un resultado ausente equivale a rechazo | Un servicio crítico se promueve sin escaneo. | Exigir todo a todo frena a los servicios de bajo riesgo y empuja a evadir el control. | V02 |
| Vencimiento de excepciones | `obligatorio` | toda excepción tiene responsable, motivo y fecha de vencimiento; vencida, deja de aplicar | Excepciones que se vuelven permanentes. | Vencimientos muy cortos obligan a renovar de forma automática sin revisar. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Entorno de despliegue | [Parámetros del componente](config.yaml) | [Promoción por digest](Validacion.md#v01) |
| Pipeline y motor de política | [Parámetros del componente](config.yaml) | [Verificaciones requeridas por contexto](Validacion.md#v02)<br>[Vencimiento de excepciones](Validacion.md#v03) |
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

- Motor de política no disponible: no se promueve; no hay vía implícita.
- Evidencia incompleta: rechazo; se completa y se reevalúa.
- Excepción urgente: autorización explícita con vencimiento corto y revisión posterior.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Pasar todo despliegue a digest.
2. Definir las verificaciones por contexto.
3. Gestionar excepciones con vencimiento.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CM-14: Signed Components. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SA-11: Developer Testing and Evaluation. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
