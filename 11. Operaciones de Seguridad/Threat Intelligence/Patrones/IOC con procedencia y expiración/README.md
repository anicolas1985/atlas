# IOC con procedencia y expiración

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. Los indicadores de amenaza se usan solo con su origen, vigencia y contexto, y se retiran al expirar; la confianza no se convierte en certeza.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Procedencia de la fuente, vigencia, contexto de uso, bloqueo automático por política separada y respeto de licencias de redistribución |
| Fuera de alcance | Análisis de campañas y atribución |

## Aplicabilidad

**Úsalo cuando:** se consumen listas de indicadores de varias fuentes y se bloquea tráfico sin saber de dónde vienen ni si siguen vigentes.

**No lo uses (o adáptalo) cuando:** no se consumen indicadores externos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una lista pública incluye una dirección que pertenecía a un atacante hace dos años; hoy es de un servicio legítimo que usa toda la empresa. La herramienta defensiva la bloquea automáticamente sin vigencia ni origen, y se cae un servicio crítico.

**La idea.** La curación comprueba el origen, la vigencia, el contexto y la licencia de redistribución de cada indicador. Los indicadores llevan fecha de validez y confianza; los vencidos o sin origen se excluyen. El bloqueo automático depende de una política aparte: confianza no es certeza.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se recibe el indicador de una fuente autorizada**

Con su procedencia y un nivel de confianza.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUE["Fuente de inteligencia autorizada<br/>&nbsp;"]
  A["👤 Fuente de inteligencia autorizada<br/>indicadores sin validar"]
 end
 subgraph CTI["Curación CTI<br/>&nbsp;"]
  B["🛡️ Curación CTI<br/>origen, vigencia, licencia"]
 end
 A -->|"F01 · indicadores de la fuente"| B
 B -->|"F03 · resultado"| A
 style FUE fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 style CTI fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Fuente de inteligencia autorizada → Curación CTI | STIX 2.1 o TAXII según la fuente | type, pattern, valid_from, confidence | 🔒 interno | El analista comprueba origen, vigencia, contexto, autorización de redistribución y confianza. |
| F03 | Curación CTI → Fuente de inteligencia autorizada | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se cura y se le pone fecha de expiración**

El analista contrasta, asigna confianza y expiración.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CTI["Curación CTI<br/>&nbsp;"]
  B["🛡️ Curación CTI<br/>origen, vigencia, licencia"]
  PRO[/"🧾 Procedencia y confianza"/]
  EXP{{"⏳ Expiración del indicador"}}
 end
 B -->|"F05 · registrar procedencia"| PRO
 B -->|"F06 · fijar expiración"| EXP
 style CTI fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Curación CTI → Procedencia y confianza | Registro | fuente, confianza | 🔒 interno | Sin procedencia no se publica |
| F06 | Curación CTI → Expiración del indicador | Evento programado | ioc, vencimiento | 🔒 interno | Todo indicador expira |

**3. Se aplica y se retira**

La herramienta defensiva lo usa mientras sea válido; los falsos positivos vuelven a la curación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CTI["Curación CTI<br/>&nbsp;"]
  B["🛡️ Curación CTI<br/>origen, vigencia, licencia"]
 end
 subgraph DEF["SIEM o herramienta defensiva<br/>&nbsp;"]
  C[("⚙️ SIEM o herramienta defensiva<br/>respeta el TTL")]
  FAL{{"🧯 Retroalimentación de falsos positivos"}}
  L[("🗄️ Registro protegido")]
 end
 B -->|"F02 · indicador curado"| C
 C -->|"F07 · reportar falso positivo"| FAL
 B -.->|"F04 · decisión y correlación"| L
 style CTI fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style DEF fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Curación CTI → SIEM o herramienta defensiva | Indicador curado | indicator_ref, action, valid_until, source_ref | 🔒 interno | El consumidor respeta la vigencia y la política; no convierte confianza en certeza. |
| F07 | SIEM o herramienta defensiva → Retroalimentación de falsos positivos | Retroalimentación | ioc, caso | 🔒 interno | El indicador se revisa o se retira |
| F04 | Curación CTI → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟫 Terceros · 🟨 Gobierno y decisión · 🟩 Aplicación. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Fuente de inteligencia autorizada<br/>indicadores sin validar
 participant n_B as 🛡️ Curación CTI<br/>origen, vigencia, licencia
 participant n_PRO as 🧾 Procedencia y confianza
 participant n_EXP as ⏳ Expiración del indicador
 participant n_C as ⚙️ SIEM o herramienta defensiva<br/>respeta el TTL
 participant n_FAL as 🧯 Retroalimentación de falsos positivos
 participant n_L as 🗄️ Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se recibe el indicador de una fuente autorizada
 n_A->>n_B: F01 · indicadores de la fuente
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_EXP: 2. Se cura y se le pone fecha de expiración
 n_B->>n_PRO: F05 · registrar procedencia
 n_B->>n_EXP: F06 · fijar expiración
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se aplica y se retira
 n_B->>n_C: F02 · indicador curado
 n_C->>n_FAL: F07 · reportar falso positivo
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
 subgraph S1["1 · Verificar el origen"]
  direction TB
  sp1[" "]:::sep
  c1_1["Procedencia de la fuente obligatoria"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Vigencia"]
  direction TB
  sp2[" "]:::sep
  c2_1["Indicadores vencidos excluidos"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Decidir el uso"]
  direction TB
  sp3[" "]:::sep
  c3_1["Bloqueo automático con política separada"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Indicadores sin origen verificable"]:::amen
  g1_2["Un indicador vencido bloquea tráfico legítimo"]:::amen
  g1_3["Bloqueo automático por indicador de baja confianza"]:::amen
  g1_4["No se sabe de dónde vino el indicador"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · SI-5"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar el origen** — _¿De dónde viene?_<br>Si falla: datos de origen dudoso.
- **2 · Vigencia** — _¿Sigue vigente?_<br>Si falla: bloqueos con datos viejos.
- **3 · Decidir el uso** — _¿Se bloquea solo?_<br>Si falla: bloqueos por baja confianza.
- **4 · Registrar** — _¿Qué se distribuyó?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar el origen | Procedencia de la fuente obligatoria | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Vigencia | Indicadores vencidos excluidos | [Validacion.md#v01](Validacion.md#v01) |
| 3 · Decidir el uso | Bloqueo automático con política separada | [Validacion.md#v02](Validacion.md#v02) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Indicadores sin origen verificable](Validacion.md#v03) · [Un indicador vencido bloquea tráfico legítimo](Validacion.md#v01) · [Bloqueo automático por indicador de baja confianza](Validacion.md#v02) · [No se sabe de dónde vino el indicador](Validacion.md#v03)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Indicadores sin origen verificable | Procedencia obligatoria | Procedencia de la fuente obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F01 | D · Denegación de servicio | Un indicador vencido bloquea tráfico legítimo | Excluir los vencidos | Indicadores vencidos excluidos | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | D · Denegación de servicio | Bloqueo automático por indicador de baja confianza | Política de bloqueo separada | Bloqueo automático con política separada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | R · Repudio | No se sabe de dónde vino el indicador | Referencia de la fuente en el indicador | Procedencia de la fuente obligatoria | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Fuente de inteligencia autorizada → Curación CTI | STIX 2.1 o TAXII según la fuente | type, pattern, valid_from, confidence | 🔒 interno | El analista comprueba origen, vigencia, contexto, autorización de redistribución y confianza. |
| F05 | Curación CTI → Procedencia y confianza | Registro | fuente, confianza | 🔒 interno | Sin procedencia no se publica |
| F06 | Curación CTI → Expiración del indicador | Evento programado | ioc, vencimiento | 🔒 interno | Todo indicador expira |
| F02 | Curación CTI → SIEM o herramienta defensiva | Indicador curado | indicator_ref, action, valid_until, source_ref | 🔒 interno | El consumidor respeta la vigencia y la política; no convierte confianza en certeza. |
| F07 | SIEM o herramienta defensiva → Retroalimentación de falsos positivos | Retroalimentación | ioc, caso | 🔒 interno | El indicador se revisa o se retira |
| F03 | Curación CTI → Fuente de inteligencia autorizada | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Curación CTI → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"type": "indicator", "pattern": "[ipv4-addr:value = '203.0.113.10']", "valid_from": "2030-01-01T00:00:00Z", "valid_until": "2030-02-01T00:00:00Z", "confidence": 60}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Indicadores vencidos excluidos | `excluir` | Curación CTI | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · RA-3: Risk Assessment; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-5: Security Alerts, Advisories, and Directives | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Bloqueo automático con política separada | `política propia` | SIEM o herramienta defensiva | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: System Monitoring | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Procedencia de la fuente obligatoria | `requerida` | Curación CTI | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-5: Security Alerts, Advisories, and Directives | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Indicadores vencidos excluidos | `excluir` | un indicador vencido no se distribuye a las herramientas defensivas | Bloqueos basados en datos obsoletos. | Vigencias demasiado cortas pierden amenazas persistentes. | V01 |
| Bloqueo automático con política separada | `política propia` | el bloqueo automático depende de una política aparte según confianza y contexto | Un indicador dudoso bloquea servicios legítimos. | Sin bloqueo automático, la respuesta es más lenta. | V02 |
| Procedencia de la fuente obligatoria | `requerida` | cada indicador conserva su fuente, fecha y condiciones de uso | Indicadores de origen desconocido o con licencia restrictiva. | Descartar fuentes sin procedencia reduce volumen. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Curación CTI | [Parámetros del componente](config.yaml) | [Indicadores vencidos excluidos](Validacion.md#v01)<br>[Procedencia de la fuente obligatoria](Validacion.md#v03) |
| SIEM o herramienta defensiva | [Parámetros del componente](config.yaml) | [Bloqueo automático con política separada](Validacion.md#v02) |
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

- Fuente comprometida: retirar sus indicadores.
- Indicador que bloquea tráfico legítimo: quitar y revisar su confianza.
- Condiciones de redistribución: respetarlas al compartir.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Definir las fuentes autorizadas.
2. Establecer vigencia por tipo.
3. Separar la política de bloqueo.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): RA-3: Risk Assessment. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-5: Security Alerts, Advisories, and Directives. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-4: System Monitoring. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
