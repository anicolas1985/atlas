# IOC con procedencia y expiración

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los indicadores de amenaza se usan solo con su origen, vigencia y contexto, y se retiran al expirar; la confianza no se convierte en certeza.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.2 (borrador) |
| Última revisión | 2026-12-26, propuesta ampliada sin revisión humana independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Procedencia de la fuente, vigencia, contexto de uso, bloqueo automático por política separada y respeto de licencias de redistribución |
| Alcance ampliado (versión 0.2) | Lista cerrada de fuentes con aprobador, vigencia por defecto y máxima, confianza mínima para bloquear, activos propios que nunca se bloquean, suspensión por falso positivo, retiro de una fuente comprometida, redistribución según la marca TLP, respuesta mínima, ocho campos del evento y registro de solo anexar |
| Fuera de alcance | Análisis de campañas y atribución |
| Fuera de alcance ampliado (versión 0.2) | Contactar una fuente, un feed o un servidor TAXII reales; el formato STIX completo y su validación sintáctica; la verificación criptográfica real de la firma o del hash del indicador; el acuerdo de intercambio con cada fuente; la herramienta defensiva concreta |

## Aplicabilidad

**Úsalo cuando:** se consumen listas de indicadores de varias fuentes y se bloquea tráfico sin saber de dónde vienen ni si siguen vigentes.

**No lo uses (o adáptalo) cuando:** no se consumen indicadores externos.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una lista pública incluye una dirección que pertenecía a un atacante hace dos años; hoy es de un servicio legítimo que usa toda la empresa. La herramienta defensiva la bloquea automáticamente sin vigencia ni origen, y se cae un servicio crítico.

**La idea.** La curación comprueba el origen, la vigencia, el contexto y la licencia de redistribución de cada indicador. Los indicadores llevan fecha de validez, confianza y marca de uso; los vencidos o sin origen se excluyen. El bloqueo automático depende de una política aparte, de una confianza mínima y de una lista de activos propios que nunca se bloquean: confianza no es certeza. Un falso positivo suspende el bloqueo y una fuente comprometida se retira completa.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se recibe el indicador de una fuente autorizada**

Con su procedencia y un nivel de confianza; las fuentes salen de una lista cerrada.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph FUE["Fuente de inteligencia autorizada<br/>&nbsp;"]
  A["👤 Fuente de inteligencia autorizada<br/>indicadores sin validar"]
 end
 subgraph CTI["Curación CTI<br/>&nbsp;"]
  B["🛡 Curación CTI<br/>origen, vigencia, licencia"]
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
| F01 | Fuente de inteligencia autorizada → Curación CTI | STIX 2.1 o TAXII según la fuente | type, pattern, valid_from, valid_until, confidence, created_by_ref, tlp | 🔒 interno | El analista comprueba origen, vigencia, contexto, autorización de redistribución y confianza. |
| F03 | Curación CTI → Fuente de inteligencia autorizada | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Se cura y se le pone fecha de expiración**

El analista contrasta, asigna confianza y expiración; una fuente comprometida se revoca con todos sus indicadores.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CTI["Curación CTI<br/>&nbsp;"]
  B["🛡 Curación CTI<br/>origen, vigencia, licencia"]
  PRO[/"🧾 Procedencia y confianza"/]
  EXP{{"⏳ Expiración del indicador"}}
  SRC[("📋 Registro de fuentes autorizadas")]
 end
 B -->|"F09 · alta, baja o revocación de fuente"| SRC
 B -->|"F05 · registrar procedencia"| PRO
 B -->|"F06 · fijar expiración"| EXP
 style CTI fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F09 | Curación CTI → Registro de fuentes autorizadas | Administración del registro de fuentes | source_ref, accion, aprobador | 🔒 interno | El alta exige un aprobador; la revocación retira los indicadores de la fuente. |
| F05 | Curación CTI → Procedencia y confianza | Registro | fuente, confianza | 🔒 interno | Sin procedencia no se publica |
| F06 | Curación CTI → Expiración del indicador | Evento programado | ioc, vencimiento | 🔒 interno | Todo indicador expira |

**3. Se aplica y se retira**

La herramienta defensiva lo usa mientras sea válido y la política lo permita; los falsos positivos suspenden el bloqueo y vuelven a la curación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CTI["Curación CTI<br/>&nbsp;"]
  B["🛡 Curación CTI<br/>origen, vigencia, licencia"]
 end
 subgraph DEF["SIEM o herramienta defensiva<br/>&nbsp;"]
  C[("⚙ SIEM o herramienta defensiva<br/>respeta el TTL")]
  FAL{{"🧯 Retroalimentación de falsos positivos"}}
 end
 subgraph REG["Registro<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · indicador curado"| C
 C -->|"F07 · reportar falso positivo"| FAL
 B -.->|"F04 · decisión y correlación"| L
 style CTI fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style DEF fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style REG fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Curación CTI → SIEM o herramienta defensiva | Indicador curado | indicator_ref, action, valid_until, source_ref, confidence | 🔒 interno | El consumidor respeta la vigencia y la política; no convierte confianza en certeza. |
| F07 | SIEM o herramienta defensiva → Retroalimentación de falsos positivos | Retroalimentación | ioc, caso | 🔒 interno | El indicador se revisa o se retira |
| F04 | Curación CTI → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, indicator_ref, source_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |

**4. Se comparte solo donde la marca lo permite**

La marca TLP del indicador decide si se comparte con la comunidad o con el público.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph CTI["Curación CTI<br/>&nbsp;"]
  B["🛡 Curación CTI<br/>origen, vigencia, licencia"]
 end
 subgraph EXT["Comunidad de intercambio<br/>&nbsp;"]
  COM["🤝 Comunidad y socios<br/>destinatarios según TLP"]
 end
 B -->|"F08 · compartir indicador 🔒"| COM
 style CTI fill:#fefce8,stroke:#ca8a04,stroke-width:1.5px,color:#1f2937
 style EXT fill:#f5f5f4,stroke:#78716c,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F08 | Curación CTI → Comunidad y socios | Intercambio con la comunidad | indicator_ref, tlp, destino | 🔒 confidencial | El destino debe estar permitido por la marca TLP del indicador. |

_Zonas: 🟫 Terceros · 🟨 Gobierno y decisión · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F09 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Fuente de inteligencia autorizada<br/>indicadores sin validar
 participant n_B as 🛡 Curación CTI<br/>origen, vigencia, licencia
 participant n_PRO as 🧾 Procedencia y confianza
 participant n_EXP as ⏳ Expiración del indicador
 participant n_SRC as 📋 Registro de fuentes autorizadas
 participant n_C as ⚙ SIEM o herramienta defensiva<br/>respeta el TTL
 participant n_FAL as 🧯 Retroalimentación de falsos positivos
 participant n_COM as 🤝 Comunidad y socios<br/>destinatarios según TLP
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_B: 1. Se recibe el indicador de una fuente autorizada
 n_A->>n_B: F01 · indicadores de la fuente
 n_B->>n_A: F03 · resultado
 end
 rect rgb(236,253,245)
 Note over n_B,n_SRC: 2. Se cura y se le pone fecha de expiración
 n_B->>n_SRC: F09 · alta, baja o revocación de fuente
 n_B->>n_PRO: F05 · registrar procedencia
 n_B->>n_EXP: F06 · fijar expiración
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se aplica y se retira
 n_B->>n_C: F02 · indicador curado
 n_C->>n_FAL: F07 · reportar falso positivo
 n_B-->>n_L: F04 · decisión y correlación
 end
 rect rgb(245,243,255)
 Note over n_B,n_COM: 4. Se comparte solo donde la marca lo permite
 n_B->>n_COM: F08 · compartir indicador 🔒
 end
```
<!-- /atlas:secuencia -->

## El recorrido de un indicador

Una fuente de la lista cerrada entrega un indicador, por ejemplo en STIX 2.1 o por TAXII, con su procedencia (`created_by_ref`), su confianza, su vigencia y su marca TLP (F01). La curación rechaza el indicador de una fuente que no está en el registro, que se agrega solo con un aprobador (F09), y el que no trae procedencia; registra la procedencia (F05) y le fija la vigencia por defecto o rechaza la que supera el máximo (F06). Excluye el indicador que ya venció. Entrega el indicador a la herramienta defensiva (F02), que lo bloquea solo si una política aparte lo habilita, si la confianza llega al mínimo y si no coincide con un activo propio. Un falso positivo suspende el bloqueo hasta que la curación lo revise (F07). Si una fuente se compromete, se revoca y se retiran todos sus indicadores (F09). Un indicador solo se comparte donde su marca TLP lo permite (F08). El origen recibe la decisión y un código de motivo (F03), y cada decisión deja un evento de ocho campos en un registro de solo anexar (F04).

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
  c1_2["Fuentes autorizadas con aprobación"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Vigencia"]
  direction TB
  sp2[" "]:::sep
  c2_1["Indicadores vencidos excluidos"]:::ctl
  c2_2["Vigencia por defecto y máxima"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2
 end
 subgraph S3["3 · Decidir el uso"]
  direction TB
  sp3[" "]:::sep
  c3_1["Bloqueo automático con política separada"]:::ctl
  c3_2["Confianza mínima para bloquear"]:::ctl
  c3_3["Protección de activos propios"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Retirar y compartir"]
  direction TB
  sp4[" "]:::sep
  c4_1["Falso positivo suspende el bloqueo"]:::ctl
  c4_2["Retiro de indicadores de una fuente comprometida"]:::ctl
  c4_3["Redistribución según TLP"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Datos excluidos del registro"]:::ctl
  c5_2["Campos del evento de CTI"]:::ctl
  c5_3["Registro de solo anexar"]:::ctl
  c5_4["Respuesta mínima al origen"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3 ~~~ c5_4
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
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
  g1_3["Un indicador llega de una fuente que nadie aprobó"]:::amen
  g1_4["Una fuente se agrega al registro sin aprobación del responsable"]:::amen
  g1_5["Una fuente comprometida sigue vigente y sus indicadores siguen activos"]:::amen
  g1_6["Un indicador sin vencimiento o con una vigencia excesiva sigue vigente después de perder su utilidad"]:::amen
  g1_7["Bloqueo automático por indicador de baja confianza"]:::amen
  g1_8["Un indicador de confianza baja bloquea tráfico legítimo"]:::amen
  g1_9["Un indicador que coincide con un servicio propio lo bloquea"]:::amen
  g1_10["No se sabe de dónde vino el indicador"]:::amen
  g1_11["Un falso positivo reportado no detiene el bloqueo mientras se revisa"]:::amen
  g1_12["Se comparte con la comunidad o con el público un indicador que la fuente restringió"]:::amen
  g1_13["La respuesta revela por qué falló la validación"]:::amen
  g1_14["No se puede demostrar qué decisión se tomó y por qué"]:::amen
  g1_15["El registro guarda credenciales o tokens"]:::amen
  g1_16["Se modifica o borra un indicador o un evento ya registrado"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15 ~~~ g1_16
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-150, STIX 2.1 y TLP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · SI-5"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-15"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · PM-16"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · SI-4"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AU-9"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · RA-3"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_16 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/11.%20Operaciones%20de%20Seguridad/Threat%20Intelligence/Patrones/IOC%20con%20procedencia%20y%20expiraci%C3%B3n/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Verificar el origen** — _¿De dónde viene?_<br>Si falla: datos de origen dudoso.
- **2 · Vigencia** — _¿Sigue vigente?_<br>Si falla: bloqueos con datos viejos.
- **3 · Decidir el uso** — _¿Se bloquea solo?_<br>Si falla: bloqueos por baja confianza o sobre servicios propios.
- **4 · Retirar y compartir** — _¿Qué se retira y qué se comparte?_<br>Si falla: indicadores dudosos que siguen activos o compartidos de más.
- **5 · Registrar** — _¿Qué se distribuyó?_<br>Si falla: sin trazabilidad.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Verificar el origen | Procedencia de la fuente obligatoria | [Validacion.md#v03](Validacion.md#v03) |
|  | Fuentes autorizadas con aprobación | [Validacion.md#v05](Validacion.md#v05) |
| 2 · Vigencia | Indicadores vencidos excluidos | [Validacion.md#v01](Validacion.md#v01) |
|  | Vigencia por defecto y máxima | [Validacion.md#v06](Validacion.md#v06) |
| 3 · Decidir el uso | Bloqueo automático con política separada | [Validacion.md#v02](Validacion.md#v02) |
|  | Confianza mínima para bloquear | [Validacion.md#v07](Validacion.md#v07) |
|  | Protección de activos propios | [Validacion.md#v09](Validacion.md#v09) |
| 4 · Retirar y compartir | Falso positivo suspende el bloqueo | [Validacion.md#v10](Validacion.md#v10) |
|  | Retiro de indicadores de una fuente comprometida | [Validacion.md#v11](Validacion.md#v11) |
|  | Redistribución según TLP | [Validacion.md#v08](Validacion.md#v08) |
| 5 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |
|  | Campos del evento de CTI | [Validacion.md#v12](Validacion.md#v12) |
|  | Registro de solo anexar | [Validacion.md#v13](Validacion.md#v13) |
|  | Respuesta mínima al origen | [Validacion.md#v14](Validacion.md#v14) |

**Riesgos cubiertos:** [Indicadores sin origen verificable](Validacion.md#v03) · [Un indicador vencido bloquea tráfico legítimo](Validacion.md#v01) · [Un indicador llega de una fuente que nadie aprobó](Validacion.md#v05) · [Una fuente se agrega al registro sin aprobación del responsable](Validacion.md#v05) · [Una fuente comprometida sigue vigente y sus indicadores siguen activos](Validacion.md#v11) · [Un indicador sin vencimiento o con una vigencia excesiva sigue vigente después de perder su utilidad](Validacion.md#v06) · [Bloqueo automático por indicador de baja confianza](Validacion.md#v02) · [Un indicador de confianza baja bloquea tráfico legítimo](Validacion.md#v07) · [Un indicador que coincide con un servicio propio lo bloquea](Validacion.md#v09) · [No se sabe de dónde vino el indicador](Validacion.md#v03) · [Un falso positivo reportado no detiene el bloqueo mientras se revisa](Validacion.md#v10) · [Se comparte con la comunidad o con el público un indicador que la fuente restringió](Validacion.md#v08) · [La respuesta revela por qué falló la validación](Validacion.md#v14) · [No se puede demostrar qué decisión se tomó y por qué](Validacion.md#v12) · [El registro guarda credenciales o tokens](Validacion.md#v04) · [Se modifica o borra un indicador o un evento ya registrado](Validacion.md#v13)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; SP 800-150, STIX 2.1 y TLP con su texto):** [NIST SP 800-53 Rev.5 · SI-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-15](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-16](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-9](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · RA-3](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | T · Manipulación | Indicadores sin origen verificable | Procedencia obligatoria | Procedencia de la fuente obligatoria | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F01 | D · Denegación de servicio | Un indicador vencido bloquea tráfico legítimo | Excluir los vencidos | Indicadores vencidos excluidos | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Un indicador llega de una fuente que nadie aprobó | Aceptar solo fuentes de la lista cerrada | Fuentes autorizadas con aprobación | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F09 | E · Elevación de privilegios | Una fuente se agrega al registro sin aprobación del responsable | Alta solo con aprobador registrado | Fuentes autorizadas con aprobación | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
| F09 | T · Manipulación | Una fuente comprometida sigue vigente y sus indicadores siguen activos | Al revocar la fuente se retiran todos sus indicadores | Retiro de indicadores de una fuente comprometida | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F06 | D · Denegación de servicio | Un indicador sin vencimiento o con una vigencia excesiva sigue vigente después de perder su utilidad | Vigencia por defecto y máxima | Vigencia por defecto y máxima | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Bloqueo automático por indicador de baja confianza | Política de bloqueo separada | Bloqueo automático con política separada | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Un indicador de confianza baja bloquea tráfico legítimo | Confianza mínima para bloquear | Confianza mínima para bloquear | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F02 | D · Denegación de servicio | Un indicador que coincide con un servicio propio lo bloquea | Lista de activos protegidos que nunca se bloquean | Protección de activos propios | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | R · Repudio | No se sabe de dónde vino el indicador | Referencia de la fuente en el indicador | Procedencia de la fuente obligatoria | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F07 | D · Denegación de servicio | Un falso positivo reportado no detiene el bloqueo mientras se revisa | Suspender el bloqueo hasta la revisión | Falso positivo suspende el bloqueo | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | Se comparte con la comunidad o con el público un indicador que la fuente restringió | Compartir solo donde la marca TLP lo permite | Redistribución según TLP | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión, con el indicador y la fuente | Campos del evento de CTI | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F04 | T · Manipulación | Se modifica o borra un indicador o un evento ya registrado | Registro de solo anexar | Registro de solo anexar | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Etiquetas STRIDE.** La fuente que nadie aprobó (F01) y una fuente agregada sin aprobador (F09) son suplantación y elevación de privilegios respectivamente. Los indicadores sin origen, la fuente comprometida que sigue vigente y el registro que se modifica (F01, F09, F04) afectan la integridad, es decir manipulación. El bloqueo por un indicador vencido, de baja confianza o que coincide con un servicio propio, el indicador sin vencimiento y el falso positivo que no frena el bloqueo (F01, F02, F06, F07) son denegación de servicio sobre los servicios propios. Compartir un indicador restringido (F08), la respuesta con detalle y el registro con secretos (F03, F04) son divulgación, y «no se sabe de dónde vino» y la falta de campos (F02, F04) son repudio.

**Riesgos de proceso.** Algunas filas no encajan del todo en la categoría STRIDE con que se etiquetan y se declaran aquí como riesgos de proceso, no como ataques: las filas D de F01, F02, F06 y F07 describen un efecto sobre la disponibilidad de los servicios propios por una decisión de curación errónea, y la fila T de F09 (fuente comprometida que sigue vigente) describe un fallo de mantenimiento del registro de fuentes. Se mantienen con esa etiqueta porque cada una tiene mitigación, parámetro y caso (revisión v1 de la tanda 1, punto 8).

**Filas reasignadas y nuevas.** Se conservan las filas existentes: F01 T con V03 y D con V01, F02 D con V02 y R con V03, y F04 R e I (V04). La fila R de F04 citaba «Datos excluidos del registro» (V04) para la falta de evidencia: ahora cita «Campos del evento de CTI» (V12). La de F03 citaba V04 para una respuesta con detalle: ahora cita «Respuesta mínima al origen» (V14). Son nuevas las demás filas, los flujos F08 y F09 y los nodos «Registro de fuentes autorizadas» y «Comunidad y socios»; el registro pasó a su propia zona.

### Flujos sin análisis STRIDE

Un flujo, con razón declarada ([ADR-003](../../../../.atlas/decisiones/ADR-003-flujos-sin-stride.md) y [ADR-010](../../../../.atlas/decisiones/ADR-010-lectura-de-flujos-sin-stride.md)):

- **F05 (procedencia y confianza):** registro dentro de la misma zona, sin secretos ni datos personales, que no cambia el estado de ningún indicador. Riesgo residual: una procedencia declarada pero falsa, que acota la lista cerrada de fuentes (V05) y que compensa la verificación real de la firma o del hash, que queda manual.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Fuente de inteligencia autorizada → Curación CTI | STIX 2.1 o TAXII según la fuente | type, pattern, valid_from, valid_until, confidence, created_by_ref, tlp | 🔒 interno | El analista comprueba origen, vigencia, contexto, autorización de redistribución y confianza. |
| F09 | Curación CTI → Registro de fuentes autorizadas | Administración del registro de fuentes | source_ref, accion, aprobador | 🔒 interno | El alta exige un aprobador; la revocación retira los indicadores de la fuente. |
| F05 | Curación CTI → Procedencia y confianza | Registro | fuente, confianza | 🔒 interno | Sin procedencia no se publica |
| F06 | Curación CTI → Expiración del indicador | Evento programado | ioc, vencimiento | 🔒 interno | Todo indicador expira |
| F02 | Curación CTI → SIEM o herramienta defensiva | Indicador curado | indicator_ref, action, valid_until, source_ref, confidence | 🔒 interno | El consumidor respeta la vigencia y la política; no convierte confianza en certeza. |
| F07 | SIEM o herramienta defensiva → Retroalimentación de falsos positivos | Retroalimentación | ioc, caso | 🔒 interno | El indicador se revisa o se retira |
| F08 | Curación CTI → Comunidad y socios | Intercambio con la comunidad | indicator_ref, tlp, destino | 🔒 confidencial | El destino debe estar permitido por la marca TLP del indicador. |
| F03 | Curación CTI → Fuente de inteligencia autorizada | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Curación CTI → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política, indicator_ref, source_ref | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"indicator_ref": "IOC-01", "pattern": "[ipv4-addr:value = '198.51.100.7']", "valid_until": "2030-02-15", "confidence": 85, "created_by_ref": "identity--synthetic", "tlp": "TLP:GREEN", "action": "monitor"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Indicadores vencidos excluidos | `excluir` | Curación CTI | [OASIS STIX 2.1](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html) · Indicator: valid_until es el momento en que el indicador deja de considerarse válido; si se omite, no hay límite para su validez, y debe ser posterior a valid_from (contrastada con el texto de la especificación, leído el 2026-12-26; fuente no registrada en sources.json (host docs.oasis-open.org)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Bloqueo automático con política separada | `política propia` | SIEM o herramienta defensiva | [NIST SP 800-150](https://csrc.nist.gov/pubs/sp/800/150/final) · §4.3: un indicador debería ser correcto, completo y sin ambigüedad; la información inexacta o incompleta puede estimular acciones innecesarias, y los receptores deben conocer las incertidumbres sobre su exactitud (contrastada con el texto del documento, leído el 2026-12-26; apoyo parcial: trata de la calidad del indicador, no de cuándo se bloquea); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-4: monitorear el sistema para detectar ataques e indicadores de posibles ataques, y analizar los eventos y anomalías detectados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V02 |
| Procedencia de la fuente obligatoria | `requerida` | Curación CTI | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-5: recibir alertas, avisos y directivas de seguridad de las fuentes definidas por la organización de forma continua, generar alertas internas cuando se considere necesario y difundirlas a los destinatarios definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-150](https://csrc.nist.gov/pubs/sp/800/150/final) · §4.3: el consumo de indicadores incluye la validación de la integridad del contenido y de la procedencia mediante firmas digitales, hashes criptográficos u otros medios (contrastada con el texto del documento, leído el 2026-12-26); [OASIS STIX 2.1](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html) · propiedades comunes: created_by_ref identifica la identidad que creó el objeto; si se omite, la fuente de la información no está definida (contrastada con el texto de la especificación, leído el 2026-12-26; fuente no registrada en sources.json (host docs.oasis-open.org)) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: evitar registrar datos sensibles innecesarios, como contraseñas; cuando sea posible, configurar el registro para no guardarlos (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Fuentes autorizadas con aprobación | `lista cerrada con aprobador` | Curación CTI | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-15: establecer y mantener contacto con grupos y asociaciones seleccionados de la comunidad de seguridad y privacidad para compartir información actual sobre amenazas, vulnerabilidades e incidentes (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-150](https://csrc.nist.gov/pubs/sp/800/150/final) · §3.5: las comunidades abiertas de intercambio en general no afirman nada sobre la calidad ni la exactitud de lo que publican sus miembros, y cuánto confiar en la información depende de la reputación de quien la publica (contrastada con el texto del documento, leído el 2026-12-26); [NIST CSF 2.0 (CSWP 29)](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20) · ID.RA-02: se recibe inteligencia de amenazas de foros y fuentes de intercambio de información (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V05 |
| Vigencia por defecto y máxima | `30 días por defecto y 90 como máximo` | Curación CTI | [OASIS STIX 2.1](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html) · Indicator: si se omite valid_until, no hay restricción sobre el último momento en que el indicador es válido (contrastada con el texto de la especificación, leído el 2026-12-26; fuente no registrada en sources.json (host docs.oasis-open.org)) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V06 |
| Confianza mínima para bloquear | `70 (inicio del rango High)` | SIEM o herramienta defensiva | [OASIS STIX 2.1](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html) · propiedades comunes y Apéndice A: confidence es la confianza del creador en la corrección de sus datos, un entero de 0 a 100; en la escala None/Low/Med/High, High corresponde a 70-100 (contrastada con el texto de la especificación, leído el 2026-12-26; fuente no registrada en sources.json (host docs.oasis-open.org)); [NIST SP 800-150](https://csrc.nist.gov/pubs/sp/800/150/final) · §4.3: al reunir información de varias fuentes con precisión distinta, conviene asignar etiquetas que describan la calidad o el nivel de confianza, sobre todo para resolver discrepancias entre fuentes; la priorización considera la confianza global en los datos (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V07 |
| Redistribución según TLP | `se respeta la marca TLP` | Curación CTI | [FIRST, Traffic Light Protocol (TLP) 2.0](https://www.first.org/tlp/) · TLP:RED no se comparte con nadie más; TLP:AMBER+STRICT restringe la difusión a la propia organización; TLP:GREEN permite compartir dentro de la comunidad pero no por canales públicos; TLP:CLEAR no tiene límite de difusión; sobre las etiquetas, el original dice «MUST not contain spaces and SHOULD be in capitals» (no deben llevar espacios y conviene que estén en mayúsculas) y «MUST remain in their original form» (deben conservar su forma original) (contrastada con el texto de la página, leída el 2026-12-26; fuente no registrada en sources.json (host www.first.org)); [NIST SP 800-150](https://csrc.nist.gov/pubs/sp/800/150/final) · §3.4.2, Tabla 3-3 (TLP versión 1.0): TLP:RED no se comparte fuera del intercambio original, TLP:AMBER solo con la propia organización y con clientes que necesiten conocerlo, y TLP:GREEN con pares de la comunidad pero no por canales públicos (contrastada con el texto del documento, leído el 2026-12-26; apoyo parcial: describe la versión 1.0 del TLP, ya reemplazada por la 2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Protección de activos propios | `nunca se bloquean` | SIEM o herramienta defensiva | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Falso positivo suspende el bloqueo | `suspender y revisar` | SIEM o herramienta defensiva | [NIST SP 800-61 Rev.3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) · DE.AE-08 (R1): aplicar los criterios de incidente a las características conocidas y supuestas de la actividad analizada y considerar los falsos positivos conocidos (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Retiro de indicadores de una fuente comprometida | `retirar todos` | Curación CTI | Sin fundamento normativo: criterio a resolver | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Campos del evento de CTI | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros establecen qué tipo de evento ocurrió, cuándo, dónde, la fuente, el resultado y la identidad de los sujetos u objetos asociados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido definido en AU-3 para los tipos de evento definidos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Registro de solo anexar | `solo anexar` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-9: proteger la información de auditoría y las herramientas de registro del acceso, la modificación y el borrado no autorizados (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final) · §5.1.3: los usuarios no deben poder renombrar, borrar ni hacer otras operaciones sobre los archivos de registro (contrastada con el texto del documento, leído el 2026-12-26) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V13 |
| Respuesta mínima al origen | `código de motivo` | Curación CTI | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para corregir, sin revelar información que pueda explotarse, y mostrarlos solo a quien corresponda (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V14 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

El catálogo OSCAL 5.2.0 (copia local) se leyó el 2026-12-26 para SI-5, PM-15, PM-16, SI-4, AU-3, AU-9, AU-12 y SI-11. Se extrajo el texto de los PDF de NIST SP 800-150 (2016), SP 800-92 (2006), SP 800-61 Rev. 3 y del NIST CSF 2.0 (CSWP 29) y se leyeron los pasajes citados; el estado vigente de SP 800-150 y SP 800-92 no se verificó porque la página de csrc.nist.gov exige JavaScript. De STIX 2.1 (OASIS) se leyó el texto de la especificación y de FIRST la página del TLP 2.0; **ambos hosts (`docs.oasis-open.org` y `www.first.org`) no están en `sources.json`**: se declaran como fuente no registrada y se proponen en la nota de la ola. No se leyó la especificación TAXII 2.1 de forma que respalde un parámetro. Las citas dicen qué texto se leyó y qué no cubre.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Indicadores vencidos excluidos | STIX 2.1 define `valid_until` como el momento en que el indicador deja de considerarse válido (fuente no registrada). **Parcial:** STIX define el campo; que el consumidor excluya el indicador vencido es regla del patrón |
| Bloqueo automático con política separada | SP 800-150 §4.3 advierte que la información inexacta puede estimular acciones innecesarias; SI-4 trata del monitoreo. **Hipótesis:** ninguna fuente pide separar la política de bloqueo de la curación |
| Procedencia de la fuente obligatoria | SI-5 pide recibir alertas de fuentes definidas; SP 800-150 §4.3 incluye validar la integridad y la procedencia con firmas o hashes; STIX 2.1 dice que sin `created_by_ref` la fuente queda indefinida (fuente no registrada). **Parcial:** el simulador solo comprueba que haya identidad, no que sea verdadera |
| Datos excluidos del registro | AU-3 dice qué debe contener un registro; SP 800-92 §5.1.3 pide evitar registrar datos sensibles innecesarios. **Parcial:** ninguna enumera credenciales, tokens y contenido de sesión; esa lista es del patrón |
| Fuentes autorizadas con aprobación | PM-15 pide contacto con grupos y asociaciones seleccionados; SP 800-150 §3.5 dice que las comunidades abiertas no afirman nada sobre la calidad de lo que publican y que la confianza depende de la reputación; CSF 2.0 ID.RA-02 trata de recibir inteligencia de foros y fuentes. **Hipótesis:** ninguna pide una lista cerrada ni un aprobador por fuente |
| Vigencia por defecto y máxima | STIX 2.1 dice que sin `valid_until` no hay límite de validez (fuente no registrada). **Hipótesis (valor):** los 30 y 90 días son del laboratorio; ninguna fuente fija un número |
| Confianza mínima para bloquear | STIX 2.1 define `confidence` de 0 a 100 y ubica el rango High en 70-100 (fuente no registrada); SP 800-150 §4.3 pide etiquetar la calidad o la confianza. **Hipótesis (valor):** que 70 sea el mínimo para bloquear es del patrón |
| Redistribución según TLP | FIRST TLP 2.0 define qué destinatarios permite cada marca (fuente no registrada); SP 800-150 Tabla 3-3 describe el TLP 1.0, ya reemplazado. **Hipótesis:** el modelo es más estricto que TLP:AMBER, que permite compartir con clientes que lo necesiten |
| Protección de activos propios | **Hipótesis sin cita:** el README ya describía el bloqueo de un servicio legítimo como escenario de fallo; la lista de protección es criterio del patrón |
| Falso positivo suspende el bloqueo | SP 800-61 Rev. 3 DE.AE-08 (R1) pide considerar los falsos positivos conocidos al declarar un incidente. **Hipótesis:** no trata de suspender un indicador |
| Retiro de indicadores de una fuente comprometida | **Hipótesis sin cita:** el README ya decía «Fuente comprometida: retirar sus indicadores»; ninguna fuente leída trata el retiro por fuente |
| Campos del evento de CTI | AU-3 y AU-12 dicen qué debe contener un registro y que se genere. **Hipótesis (valor):** los ocho campos son criterio del patrón |
| Registro de solo anexar | AU-9 y SP 800-92 §5.1.3 piden proteger los registros de modificaciones y borrados. **Parcial:** «solo anexar» sale de SP 800-92 para archivos de registro, no para un registro de indicadores |
| Respuesta mínima al origen | SI-11 pide mensajes de error sin información explotable y mostrados solo a quien corresponda. **Parcial:** no trata de fuentes de inteligencia |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Indicadores vencidos excluidos | `excluir` | un indicador con valid_until anterior a la fecha actual no se distribuye, y al vencer se retira de las herramientas defensivas | Un indicador de hace dos años bloquea un servicio legítimo que hoy usa la empresa. | Excluir de más retira indicadores de campañas que siguen activas; el analista puede renovar la vigencia con evidencia nueva. | V01 |
| Bloqueo automático con política separada | `política propia` | el bloqueo automático se decide con una política habilitada aparte de la curación; sin esa política, el indicador solo se monitorea | Cada indicador recibido se convierte en un bloqueo sin que nadie lo haya aprobado. | Sin bloqueo automático la respuesta es más lenta; el monitoreo y la revisión manual lo compensan. Ninguna fuente exige separar la política. | V02 |
| Procedencia de la fuente obligatoria | `requerida` | un indicador sin identidad de quien lo creó se rechaza; la procedencia se guarda con el indicador | No se sabe de dónde vino un indicador que bloquea tráfico y no se puede retirar por fuente. | Exigir procedencia rechaza indicadores anónimos que a veces son útiles; pueden entrar como monitoreo con revisión. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido de sesión | El registro de la curación se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con una referencia a la evidencia. | V04 |
| Fuentes autorizadas con aprobación | `lista cerrada con aprobador` | solo se aceptan indicadores de fuentes de una lista cerrada, y agregar una fuente exige un aprobador registrado | Cualquier fuente abierta introduce indicadores sin reputación ni condiciones de uso conocidas. | Una lista corta deja pasar inteligencia útil de otras fuentes. La lista y el aprobador son del patrón. | V05 |
| Vigencia por defecto y máxima | `30 días por defecto y 90 como máximo` | un indicador sin valid_until recibe la vigencia por defecto, y una vigencia mayor que el máximo se rechaza | Un indicador sin vencimiento queda vigente para siempre. | Un máximo corto obliga a renovar indicadores de campañas largas. Los valores 30 y 90 son del laboratorio: ninguna fuente fija un número. | V06 |
| Confianza mínima para bloquear | `70 (inicio del rango High)` | el bloqueo automático exige confianza de 70 o más; por debajo, el indicador solo se monitorea | Un indicador de baja confianza bloquea tráfico legítimo. | Un mínimo alto deja sin bloquear indicadores correctos con confianza baja. El 70 sale del límite inferior del rango High de STIX; que sea el mínimo para bloquear es del patrón. | V07 |
| Redistribución según TLP | `se respeta la marca TLP` | un indicador solo se comparte con destinatarios que su marca TLP permite; sin marca, no se comparte | Se comparte con terceros un indicador que la fuente restringió, con riesgo de violar un acuerdo. | Compartir menos reduce el beneficio a la comunidad. El modelo es más estricto que TLP:AMBER, que permite compartir con clientes que lo necesiten. | V08 |
| Protección de activos propios | `nunca se bloquean` | un indicador que coincide con un activo propio o un servicio esencial pasa a revisión y no se bloquea | Un indicador envenenado o mal asignado bloquea un servicio crítico de la propia organización. | Una lista de protección incompleta deja bloquear lo que no se listó; hay que mantenerla. | V09 |
| Falso positivo suspende el bloqueo | `suspender y revisar` | un falso positivo reportado suspende el bloqueo del indicador hasta que la curación lo revise | El indicador sigue bloqueando mientras se revisa el reporte. | Suspender ante cualquier reporte puede dejar de bloquear una amenaza real; la revisión debe ser rápida. DE.AE-08 trata de declarar incidentes, no de retirar indicadores. | V10 |
| Retiro de indicadores de una fuente comprometida | `retirar todos` | al revocar una fuente, todos sus indicadores se retiran de las herramientas defensivas | Una fuente comprometida sigue alimentando bloqueos o falsas pistas. | Retirar todo puede dejar sin cobertura indicadores correctos de esa fuente; se vuelven a cargar de otra fuente. | V11 |
| Campos del evento de CTI | `ocho campos` | cada decisión deja un evento con sello de tiempo, correlación, sujeto, decisión, motivo, versión de política, indicador y fuente | Sin esos campos no se reconstruye qué se hizo con qué indicador y de qué fuente. | Más campos exigen más cuidado para no registrar valores sensibles. AU-3 no fija ocho campos. | V12 |
| Registro de solo anexar | `solo anexar` | el registro de indicadores y de decisiones solo admite anexar; modificar o borrar una entrada se rechaza | Una decisión incómoda se borra o se reescribe y no queda rastro. | Corregir un error exige una entrada nueva que referencie la anterior. | V13 |
| Respuesta mínima al origen | `código de motivo` | el origen recibe la decisión y un código de motivo; el detalle va al registro | La respuesta enseña por qué un indicador se rechazó y cómo evitarlo. | Menos información para quien opera la fuente; el analista consulta el registro. | V14 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Curación CTI | [Parámetros del componente](config.yaml) | [Indicadores vencidos excluidos](Validacion.md#v01)<br>[Procedencia de la fuente obligatoria](Validacion.md#v03)<br>[Fuentes autorizadas con aprobación](Validacion.md#v05)<br>[Vigencia por defecto y máxima](Validacion.md#v06)<br>[Redistribución según TLP](Validacion.md#v08)<br>[Retiro de indicadores de una fuente comprometida](Validacion.md#v11)<br>[Respuesta mínima al origen](Validacion.md#v14) |
| SIEM o herramienta defensiva | [Parámetros del componente](config.yaml) | [Bloqueo automático con política separada](Validacion.md#v02)<br>[Confianza mínima para bloquear](Validacion.md#v07)<br>[Protección de activos propios](Validacion.md#v09)<br>[Falso positivo suspende el bloqueo](Validacion.md#v10) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v04)<br>[Campos del evento de CTI](Validacion.md#v12)<br>[Registro de solo anexar](Validacion.md#v13) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado contra un entorno real. |
| [`pruebas/test_ioc_simulado.py`](pruebas/test_ioc_simulado.py) | Criterio de V01 a V14 contra un servicio de curación simulado en 127.0.0.1 (el cliente ignora `HTTP_PROXY`), con indicadores de documentación (198.51.100.0/24 y 203.0.113.0/24), fuentes y activos propios sintéticos en memoria, y contra variantes defectuosas de `config.yaml`. No hay fuente de inteligencia, feed, TAXII, DNS ni herramienta defensiva reales; nada se contacta ni se bloquea. | Propuesto, sintético, no ejecutado contra un entorno real. |

```bash
python3 -m pytest pruebas/ -v   # offline, solo 127.0.0.1 y datos en memoria
```

## Operación y escenarios de fallo

- Fuente comprometida: se revoca y se retiran todos sus indicadores; los que sean correctos se vuelven a cargar de otra fuente.
- Indicador que bloquea tráfico legítimo: el reporte de falso positivo suspende el bloqueo; la curación lo restablece o lo retira.
- Indicador que coincide con un activo propio: no se bloquea y queda en revisión.
- Indicador sin vencimiento: recibe la vigencia por defecto; una vigencia mayor que el máximo se rechaza.
- Condiciones de redistribución: se respeta la marca TLP; sin marca, no se comparte.
- Registro mal anotado: se anexa una entrada que referencia la anterior; no se edita.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; SP 800-150, SP 800-92, SP 800-61 Rev. 3 y CSF 2.0 con su PDF; STIX 2.1 y TLP 2.0 con su página. OWASP API Security no aplica a este patrón, que no es una API.
- **Fuentes no registradas:** `docs.oasis-open.org` (STIX 2.1, TAXII 2.1) y `www.first.org` (TLP 2.0) no están en `sources.json`. Se citaron con esa advertencia y se proponen para su registro en la nota de la ola; no se editó `sources.json`.
- **TLP:** SP 800-150 describe el TLP 1.0; FIRST publicó la versión 2.0, que cambió las marcas (aparecen TLP:CLEAR y TLP:AMBER+STRICT). El simulador usa la 2.0 y es más estricto que TLP:AMBER; quien comparte debe leer las condiciones de cada fuente.
- **SP 800-150 y SP 800-92:** son de 2016 y 2006; el estado vigente no se verificó. Se usan como criterio de ingeniería, no como requisito.
- **Valores:** los de `config.yaml` (30 y 90 días de vigencia, 70 de confianza mínima) son hipótesis de laboratorio. Los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real. El simulador comprueba que `config.yaml` active las reglas del patrón, no que una herramienta real las cumpla. Quedan manuales el vencimiento real en la herramienta (V01), la política real de bloqueo (V02), la verificación real de la firma o del hash (V03), el registro real (V04, V12), la elección de fuentes y los acuerdos de intercambio (V05), los plazos por tipo de indicador (V06), el cálculo de confianza de cada fuente (V07), la lectura de las condiciones de cada fuente (V08), la lista real de activos propios (V09), la revisión real (V10), la propagación de un retiro (V11), la protección del almacenamiento (V13) y los mensajes de error reales (V14).
- **Dependencia con SIEM y Threat Hunting:** el SIEM consume los indicadores (dominio 02) y una búsqueda reproducible puede partir de ellos (capacidad Threat Hunting). Solo se registra; no se editó.
- **Citas:** no tuvieron revisión independiente.
- **`Baseline.md` y `contrato.json`:** se regeneraron desde `config.yaml`, `arquitectura.json` y `casos.json`.

## Adopción

1. Definir las fuentes autorizadas y quién aprueba cada alta.
2. Establecer la vigencia por defecto y máxima por tipo de indicador.
3. Separar la política de bloqueo y fijar la confianza mínima.
4. Listar los activos propios y los servicios esenciales que nunca se bloquean.
5. Registrar la marca TLP de cada indicador y quién puede compartirlo.
6. Guardar las decisiones en un registro de solo anexar, con los ocho campos y sin valores sensibles.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): SI-5, PM-15, PM-16, SI-4, AU-3, AU-9, AU-12 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-26; la página de csrc.nist.gov no se leyó. RA-3 y PM-16 se mencionan en el contexto del patrón y no respaldan un valor.
- [NIST SP 800-150](https://csrc.nist.gov/pubs/sp/800/150/final): §3.4.2 (Tabla 3-3), §3.5 y §4.3. Se leyeron los pasajes citados del PDF el 2026-12-26; el estado vigente no se verificó.
- [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final): §5.1.3. Se leyó el pasaje citado del PDF el 2026-12-26.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): DE.AE-08. Se leyó el pasaje citado del PDF el 2026-12-26.
- [NIST CSF 2.0](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20): ID.RA-02. Se leyó el PDF CSWP 29 (nvlpubs.nist.gov) el 2026-12-26; el enlace apunta a la página de la publicación en nist.gov (host registrado).
- [OASIS STIX 2.1](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html): `valid_until`, `created_by_ref`, `confidence` y Apéndice A. Se leyó el 2026-12-26. **Fuente no registrada** en `sources.json`.
- [FIRST, Traffic Light Protocol 2.0](https://www.first.org/tlp/): definiciones de las marcas. Se leyó el 2026-12-26. **Fuente no registrada** en `sources.json`.
- Open Security Architecture: no hay un patrón equivalente a este. Se leyeron las tarjetas locales [SP-031](../../../../osa/patterns/sp-031.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-031/)) y [SP-025](../../../../osa/patterns/sp-025.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-025/)), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/): SP-025 menciona la integración de inteligencia de amenazas dentro de la detección avanzada, y SP-031 lista PM-16, SI-05 y RA-03 entre sus controles; ninguna trata de la procedencia, la vigencia o la redistribución de indicadores. Coinciden en PM-16 y SI-5.
- Los demás valores (30 y 90 días, 70, los ocho campos) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción, salvo las lecturas descritas arriba. Current/Target/GAP corporativos no establecidos.
