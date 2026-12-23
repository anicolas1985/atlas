# Acceso a aplicación mediante contenedor administrado

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Los dispositivos personales acceden a datos laborales solo mediante una aplicación administrada, sin que la empresa gestione ni vea el resto del dispositivo; ante una baja se revoca el acceso y se borra solo lo laboral, con confirmación. Ninguna prueba borra, inscribe ni modifica un dispositivo.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-23, controles NIST SP 800-53 contrastados con el catálogo OSCAL 5.2.0; NIST SP 800-124 Rev. 2 contrastada con el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en `sources.json`); OWASP MASVS y MASWE contrastados con el texto de las páginas de mas.owasp.org; tarjetas OSA SP-003, SP-015, SP-024 y SP-050 leídas por un agente (ola 5, tanda 2); sin revisión humana ni revisión independiente |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Aviso de privacidad y alta, autenticación con segundo factor, aplicación autorizada y postura mínima, política antes de abrir datos, cifrado con clave gestionada, clasificación y exportación, y baja con revocación inmediata, borrado selectivo con autoridad y confirmación |
| Cobertura de la ola 5 | Además del alcance original: aviso aceptado antes del alta, segundo factor, postura mínima del dispositivo personal, política aplicada antes de abrir, cifrado con clave gestionada, revocación independiente del borrado, confirmación del borrado, orden de borrado con autoridad, respuesta mínima y campos del evento |
| Fuera de alcance | Gestión de dispositivos corporativos, protección de los datos personales del dispositivo, la identidad y el segundo factor reales (dominio 04) y el respaldo de los datos laborales para la recuperación (dominio 13) |

## Aplicabilidad

**Úsalo cuando:** las personas usan sus propios dispositivos y la empresa necesita proteger sus datos sin administrar el dispositivo completo.

**No lo uses (o adáptalo) cuando:** todos los dispositivos son corporativos y están gestionados.

## El problema y la idea

<!-- atlas:relato -->
**El problema.** Una persona usa su teléfono personal para leer correo y documentos de la empresa. Al irse, los datos laborales quedan en el dispositivo; si la empresa lo borra entero, destruye también sus fotos y contactos, y si pide control total, la persona rechaza el programa o lo evade copiando datos a sus aplicaciones personales.

**La idea.** La empresa administra la aplicación y sus datos, no el dispositivo. La persona acepta un aviso de qué se ve y qué se puede hacer; la aplicación pide un segundo factor, el broker comprueba la aplicación y una postura mínima, y el contenedor solo abre datos con la política vigente, los guarda cifrados con una clave revocable y limita la exportación. Ante una baja se revoca el acceso de inmediato, se borra solo el contenedor por orden de un rol autorizado y el borrado se confirma o se escala.
<!-- /atlas:relato -->

## Arquitectura

Cada vista cuenta una idea y muestra los componentes reales del patrón, agrupados por zona de confianza. Los códigos F01, F02… se detallan en «Detalle de interfaces y datos» y en el modelo de amenazas.

<!-- atlas:arquitectura -->
**1. Se da de alta y se autentica en la app administrada**

La persona acepta el aviso de privacidad y la aplicación del contenedor obtiene un token del proveedor de identidad con MFA.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DIS["Dispositivo personal (no administrado)<br/>&nbsp;"]
  A["👤 Dispositivo personal<br/>no gestionado"]
 end
 subgraph BRO["Broker y gestión de aplicaciones<br/>&nbsp;"]
  B["🛡 Broker y gestión de app<br/>app autorizada, postura mínima"]
  IDP["🔑 Proveedor de identidad<br/>MFA"]
 end
 A -.->|"F05 · inicio de sesión con MFA 🔒"| IDP
 A -->|"F08 · alta con aviso de privacidad"| B
 style DIS fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BRO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#0891b2,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dispositivo personal → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 identidad | La aplicación administrada exige un segundo factor; el proveedor de identidad lo valida (dominio 04). |
| F08 | Dispositivo personal → Broker y gestión de app | Alta del dispositivo | device_ref, aviso_version, aceptado, os_version | 🔒 interno | El alta no se completa sin la aceptación del aviso, y el broker guarda solo los campos definidos. |

**2. El broker aplica la política del contenedor**

El broker comprueba la aplicación y la postura y entrega la política que limita copiar, guardar y compartir; los datos viven cifrados dentro del contenedor.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph DIS["Dispositivo personal (no administrado)<br/>&nbsp;"]
  A["👤 Dispositivo personal<br/>no gestionado"]
 end
 subgraph BRO["Broker y gestión de aplicaciones<br/>&nbsp;"]
  B["🛡 Broker y gestión de app<br/>app autorizada, postura mínima"]
  POL[/"📜 Política de contenedor<br/>copiar · guardar · cifrado"/]
 end
 A -->|"F01 · acceso desde el dispositivo personal"| B
 B -->|"F06 · entregar política de contenedor"| POL
 B -->|"F03 · resultado"| A
 style DIS fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style BRO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dispositivo personal → Broker y gestión de app | HTTPS autenticado | subject, app_id, device_ref, data_class | 🔒 interno | El broker verifica la aplicación autorizada y la postura mínima; no recolecta datos personales innecesarios. |
| F06 | Broker y gestión de app → Política de contenedor | Política de aplicación | restricciones, cifrado, versión | 🔒 interno | La política se aplica antes de abrir datos; sin política vigente el contenedor falla cerrado. |
| F03 | Broker y gestión de app → Dispositivo personal | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**3. Se accede y se borra selectivamente**

El acceso a la aplicación usa el token del contenedor; ante baja o pérdida se revoca el acceso y se borra solo el contenedor, con confirmación.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 34, "rankSpacing": 70, "padding": 16, "curve": "basis"}}}%%
flowchart LR
 subgraph BRO["Broker y gestión de aplicaciones<br/>&nbsp;"]
  B["🛡 Broker y gestión de app<br/>app autorizada, postura mínima"]
 end
 subgraph APP["Aplicación corporativa<br/>&nbsp;"]
  C[("⚙ Aplicación corporativa<br/>clasifica y limita exportación")]
  WIP{{"🧹 Borrado selectivo"}}
 end
 subgraph OPS["Observabilidad segregada<br/>&nbsp;"]
  L[("🗄 Registro protegido")]
 end
 B -->|"F02 · acceso al recurso 🔒"| C
 B -->|"F07 · ordenar borrado selectivo"| WIP
 B -.->|"F04 · decisión y correlación"| L
 style BRO fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style APP fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F02 | Broker y gestión de app → Aplicación corporativa | HTTPS por recurso | session_ref, resource, export_policy | 🔒 confidencial | La aplicación aplica la clasificación, restringe la exportación según la política y guarda los datos cifrados. |
| F07 | Broker y gestión de app → Borrado selectivo | Comando de gestión | device_id, contenedor, solicitante_ref, estado | 🔒 interno | Solo roles autorizados ordenan el borrado, que alcanza solo el contenedor corporativo y se confirma. |
| F04 | Broker y gestión de app → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, device_ref, operación | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea punteada azul = consulta de identidad · línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F08 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

La misma arquitectura como secuencia, agrupada por vista y generada desde los flujos.

<!-- atlas:secuencia -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "actorBkg": "#ffffff", "actorBorder": "#007EA7", "actorTextColor": "#1f2937", "signalColor": "#475569", "signalTextColor": "#1f2937", "noteBkgColor": "#fff7d6", "noteTextColor": "#1f2937", "noteBorderColor": "#ca8a04", "lineColor": "#64748b", "fontSize": "14px"}}}%%
sequenceDiagram
 autonumber
 participant n_A as 👤 Dispositivo personal<br/>no gestionado
 participant n_B as 🛡 Broker y gestión de app<br/>app autorizada, postura mínima
 participant n_IDP as 🔑 Proveedor de identidad<br/>MFA
 participant n_POL as 📜 Política de contenedor<br/>copiar · guardar · cifrado
 participant n_C as ⚙ Aplicación corporativa<br/>clasifica y limita exportación
 participant n_WIP as 🧹 Borrado selectivo
 participant n_L as 🗄 Registro protegido
 rect rgb(224,242,254)
 Note over n_A,n_IDP: 1. Se da de alta y se autentica en la app administrada
 n_A-->>n_IDP: F05 · inicio de sesión con MFA 🔒
 n_A->>n_B: F08 · alta con aviso de privacidad
 end
 rect rgb(236,253,245)
 Note over n_A,n_POL: 2. El broker aplica la política del contenedor
 n_A->>n_B: F01 · acceso desde el dispositivo personal
 n_B->>n_POL: F06 · entregar política de contenedor
 n_B->>n_A: F03 · resultado
 end
 rect rgb(255,244,229)
 Note over n_B,n_L: 3. Se accede y se borra selectivamente
 n_B->>n_C: F02 · acceso al recurso 🔒
 n_B->>n_WIP: F07 · ordenar borrado selectivo
 n_B-->>n_L: F04 · decisión y correlación
 end
```
<!-- /atlas:secuencia -->

## El recorrido de una persona con su dispositivo

La persona acepta un aviso que dice qué ve y qué puede hacer la empresa; sin la aceptación el alta no se completa y el broker guarda solo los campos de postura definidos (F08). La aplicación administrada pide un segundo factor al proveedor de identidad para obtener el token del contenedor (F05). Al abrir, el broker comprueba que la aplicación esté autorizada y que el dispositivo cumpla una postura mínima, sin recolectar datos personales (F01), y entrega la política de contenedor; si la versión vigente no está aplicada, los datos no se abren (F06). La aplicación corporativa clasifica el dato, limita la exportación hacia destinos personales y lo guarda cifrado con una clave que la empresa puede revocar (F02). Ante una baja, un rol autorizado ordena el borrado (F07): el acceso se revoca de inmediato, la orden alcanza solo el contenedor corporativo y queda pendiente hasta que el dispositivo la confirma o se escala. El rechazo vuelve a la aplicación solo con un identificador de correlación, la decisión y un código de motivo (F03); el registro guarda el detalle con ocho campos y sin credenciales ni tokens (F04).

## Controles por etapa

Apoyo a la arquitectura: los controles del patrón, en el orden en que actúan.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Dar de alta"]
  direction TB
  sp1[" "]:::sep
  c1_1["Aviso de privacidad aceptado antes del alta"]:::ctl
  c1_2["Recolección de datos personales mínima"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2
 end
 subgraph S2["2 · Autenticar y admitir"]
  direction TB
  sp2[" "]:::sep
  c2_1["Autenticación multifactor al abrir el contenedor"]:::ctl
  c2_2["Alcance solo de la aplicación"]:::ctl
  c2_3["Postura mínima del dispositivo personal"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3
 end
 subgraph S3["3 · Proteger los datos"]
  direction TB
  sp3[" "]:::sep
  c3_1["Política aplicada antes de abrir los datos"]:::ctl
  c3_2["Datos del contenedor cifrados con clave gestionada"]:::ctl
  c3_3["Restricción de exportación"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3
 end
 subgraph S4["4 · Dar de baja"]
  direction TB
  sp4[" "]:::sep
  c4_1["Orden de borrado con autoridad"]:::ctl
  c4_2["Revocación del acceso independiente del borrado"]:::ctl
  c4_3["Borrado selectivo de datos laborales"]:::ctl
  c4_4["Confirmación del borrado"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3 ~~~ c4_4
 end
 subgraph S5["5 · Registrar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Respuesta mínima al origen"]:::ctl
  c5_2["Campos del evento de decisión"]:::ctl
  c5_3["Datos excluidos del registro"]:::ctl
  sp5 ~~~ c5_1 ~~~ c5_2 ~~~ c5_3
 end
 S1 --> S2 --> S3 --> S4 --> S5
 style S1 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S2 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S3 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S4 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 style S5 fill:#e0f2fe,stroke:#007EA7,color:#1f2937
 classDef ctl fill:#ffffff,stroke:#007EA7,color:#003459
 classDef sep fill:none,stroke:none,color:none
 click c1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v15" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v07" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v08" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v09" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v06" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v12" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v10" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c4_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v11" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v13" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v14" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v05" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Se accede desde una aplicación no autorizada"]:::amen
  g1_2["El broker recolecta datos personales del dispositivo"]:::amen
  g1_3["Los datos laborales salen a almacenamiento personal"]:::amen
  g1_4["El borrado alcanza datos personales"]:::amen
  g1_5["Los datos del contenedor quedan legibles"]:::amen
  g1_6["Una credencial robada abre el contenedor"]:::amen
  g1_7["Un dispositivo con root abre el contenedor"]:::amen
  g1_8["Los datos se abren sin la política vigente"]:::amen
  g1_9["Una persona dada de baja sigue leyendo datos"]:::amen
  g1_10["Se da por borrado un dispositivo que no confirmó"]:::amen
  g1_11["Una orden de borrado sin autoridad destruye datos"]:::amen
  g1_12["La respuesta revela por qué falló la validación"]:::amen
  g1_13["No se puede demostrar qué decisión se tomó"]:::amen
  g1_14["El registro guarda credenciales o tokens"]:::amen
  g1_15["La persona no sabe qué ve la empresa"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4 ~~~ g1_5 ~~~ g1_6 ~~~ g1_7 ~~~ g1_8 ~~~ g1_9 ~~~ g1_10 ~~~ g1_11 ~~~ g1_12 ~~~ g1_13 ~~~ g1_14 ~~~ g1_15
 end
 subgraph G2["Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-124 Rev. 2 con el texto del PDF; OWASP MASVS y MASWE con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · AC-19"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · AC-19(5)"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · AC-2(3)"]:::fund
  g2_4["NIST SP 800-53 Rev.5 · AC-20"]:::fund
  g2_5["NIST SP 800-53 Rev.5 · AC-20(1)"]:::fund
  g2_6["NIST SP 800-53 Rev.5 · AC-4"]:::fund
  g2_7["NIST SP 800-53 Rev.5 · AC-6"]:::fund
  g2_8["NIST SP 800-53 Rev.5 · AU-12"]:::fund
  g2_9["NIST SP 800-53 Rev.5 · AU-3"]:::fund
  g2_10["NIST SP 800-53 Rev.5 · CM-6"]:::fund
  g2_11["NIST SP 800-53 Rev.5 · IA-2(2)"]:::fund
  g2_12["NIST SP 800-53 Rev.5 · MP-6"]:::fund
  g2_13["NIST SP 800-53 Rev.5 · PT-2"]:::fund
  g2_14["NIST SP 800-53 Rev.5 · PT-5"]:::fund
  g2_15["NIST SP 800-53 Rev.5 · SI-11"]:::fund
  g2_16["NIST SP 800-124 Rev. 2"]:::fund
  g2_17["OWASP MASVS · PRIVACY-1, STORAGE-1 y MASWE-0051"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5 ~~~ g2_6 ~~~ g2_7 ~~~ g2_8 ~~~ g2_9 ~~~ g2_10 ~~~ g2_11 ~~~ g2_12 ~~~ g2_13 ~~~ g2_14 ~~~ g2_15 ~~~ g2_16 ~~~ g2_17
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v04" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v06" "Abrir en el repositorio" _blank
 click g1_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v07" "Abrir en el repositorio" _blank
 click g1_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v08" "Abrir en el repositorio" _blank
 click g1_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v09" "Abrir en el repositorio" _blank
 click g1_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v10" "Abrir en el repositorio" _blank
 click g1_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v11" "Abrir en el repositorio" _blank
 click g1_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v12" "Abrir en el repositorio" _blank
 click g1_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v13" "Abrir en el repositorio" _blank
 click g1_13 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v14" "Abrir en el repositorio" _blank
 click g1_14 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v05" "Abrir en el repositorio" _blank
 click g1_15 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/Validacion.md#v15" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_6 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_7 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_8 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_9 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_10 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_11 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_12 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_13 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_14 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_15 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_16 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_17 "https://github.com/anicolas1985/atlas/blob/main/05.%20Dispositivos%20y%20Endpoints/BYOD/Patrones/Acceso%20a%20aplicaci%C3%B3n%20mediante%20contenedor%20administrado/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Dar de alta** — _¿Sabe la persona qué ve la empresa?_<br>Si falla: recolección sin conocimiento ni límite.
- **2 · Autenticar y admitir** — _¿Quién entra, con qué app y desde qué dispositivo?_<br>Si falla: credenciales robadas, apps ajenas o dispositivos comprometidos.
- **3 · Proteger los datos** — _¿Qué puede hacer el contenedor con ellos?_<br>Si falla: datos legibles, copiados o abiertos sin política.
- **4 · Dar de baja** — _¿Se corta el acceso y se borra solo lo laboral?_<br>Si falla: acceso que sobrevive a la baja o borrado de datos personales.
- **5 · Registrar** — _¿Qué se decidió y sin exponer qué?_<br>Si falla: sin trazabilidad o con secretos en el registro.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Dar de alta | Aviso de privacidad aceptado antes del alta | [Validacion.md#v15](Validacion.md#v15) |
|  | Recolección de datos personales mínima | [Validacion.md#v02](Validacion.md#v02) |
| 2 · Autenticar y admitir | Autenticación multifactor al abrir el contenedor | [Validacion.md#v07](Validacion.md#v07) |
|  | Alcance solo de la aplicación | [Validacion.md#v01](Validacion.md#v01) |
|  | Postura mínima del dispositivo personal | [Validacion.md#v08](Validacion.md#v08) |
| 3 · Proteger los datos | Política aplicada antes de abrir los datos | [Validacion.md#v09](Validacion.md#v09) |
|  | Datos del contenedor cifrados con clave gestionada | [Validacion.md#v06](Validacion.md#v06) |
|  | Restricción de exportación | [Validacion.md#v04](Validacion.md#v04) |
| 4 · Dar de baja | Orden de borrado con autoridad | [Validacion.md#v12](Validacion.md#v12) |
|  | Revocación del acceso independiente del borrado | [Validacion.md#v10](Validacion.md#v10) |
|  | Borrado selectivo de datos laborales | [Validacion.md#v03](Validacion.md#v03) |
|  | Confirmación del borrado | [Validacion.md#v11](Validacion.md#v11) |
| 5 · Registrar | Respuesta mínima al origen | [Validacion.md#v13](Validacion.md#v13) |
|  | Campos del evento de decisión | [Validacion.md#v14](Validacion.md#v14) |
|  | Datos excluidos del registro | [Validacion.md#v05](Validacion.md#v05) |

**Riesgos cubiertos:** [Se accede desde una aplicación no autorizada](Validacion.md#v01) · [El broker recolecta datos personales del dispositivo](Validacion.md#v02) · [Los datos laborales salen a almacenamiento personal](Validacion.md#v04) · [El borrado alcanza datos personales](Validacion.md#v03) · [Los datos del contenedor quedan legibles](Validacion.md#v06) · [Una credencial robada abre el contenedor](Validacion.md#v07) · [Un dispositivo con root abre el contenedor](Validacion.md#v08) · [Los datos se abren sin la política vigente](Validacion.md#v09) · [Una persona dada de baja sigue leyendo datos](Validacion.md#v10) · [Se da por borrado un dispositivo que no confirmó](Validacion.md#v11) · [Una orden de borrado sin autoridad destruye datos](Validacion.md#v12) · [La respuesta revela por qué falló la validación](Validacion.md#v13) · [No se puede demostrar qué decisión se tomó](Validacion.md#v14) · [El registro guarda credenciales o tokens](Validacion.md#v05) · [La persona no sabe qué ve la empresa](Validacion.md#v15)

**Fundamentos (NIST SP 800-53 contrastado con OSCAL 5.2.0; NIST SP 800-124 Rev. 2 con el texto del PDF; OWASP MASVS y MASWE con su texto):** [NIST SP 800-53 Rev.5 · AC-19](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-19(5)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-2(3)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-20](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-20(1)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-4](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AC-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-12](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · AU-3](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · IA-2(2)](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · MP-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PT-5](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · SI-11](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-124 Rev. 2](README.md#estándares-y-fundamentos-técnicos) · [OWASP MASVS · PRIVACY-1, STORAGE-1 y MASWE-0051](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F05 | S · Suplantación | Una credencial robada abre el contenedor desde cualquier dispositivo | Exigir un segundo factor para emitir el token del contenedor | Autenticación multifactor al abrir el contenedor | [V07](Validacion.md#v07) | escrito en parte, no ejecutado |
| F08 | I · Divulgación de información | La empresa recolecta o ve datos del dispositivo personal sin que la persona lo sepa | No completar el alta sin aviso aceptado | Aviso de privacidad aceptado antes del alta | [V15](Validacion.md#v15) | escrito en parte, no ejecutado |
| F01 | I · Divulgación de información | El broker recolecta datos personales del dispositivo | Minimizar la recolección | Recolección de datos personales mínima | [V02](Validacion.md#v02) | escrito en parte, no ejecutado |
| F01 | S · Suplantación | Una aplicación no autorizada se hace pasar por la autorizada para acceder | Solo aplicaciones autorizadas | Alcance solo de la aplicación | [V01](Validacion.md#v01) | escrito en parte, no ejecutado |
| F01 | E · Elevación de privilegios | Un dispositivo con root o sistema sin soporte abre el contenedor | Comprobar la postura mínima antes de abrir | Postura mínima del dispositivo personal | [V08](Validacion.md#v08) | escrito en parte, no ejecutado |
| F06 | T · Manipulación | Los datos se abren antes de que llegue la política o con una versión vieja | Abrir datos solo con la versión vigente de la política | Política aplicada antes de abrir los datos | [V09](Validacion.md#v09) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Los datos laborales salen a almacenamiento personal | Restringir exportación y copia según la clasificación | Restricción de exportación | [V04](Validacion.md#v04) | escrito en parte, no ejecutado |
| F02 | I · Divulgación de información | Los datos del contenedor quedan legibles en el almacenamiento del dispositivo | Cifrarlos con una clave que la empresa pueda revocar | Datos del contenedor cifrados con clave gestionada | [V06](Validacion.md#v06) | escrito en parte, no ejecutado |
| F07 | S · Suplantación | Una orden de borrado falsificada o de quien no tiene autoridad destruye datos | Aceptar la orden solo de un rol autorizado y registrar quién la pidió | Orden de borrado con autoridad | [V12](Validacion.md#v12) | escrito en parte, no ejecutado |
| F07 | T · Manipulación | El borrado alcanza datos personales de la persona | Limitar la orden al contenedor corporativo | Borrado selectivo de datos laborales | [V03](Validacion.md#v03) | escrito en parte, no ejecutado |
| F07 | I · Divulgación de información | Una persona dada de baja sigue leyendo datos laborales mientras el borrado no llega | Revocar el acceso de inmediato, sin esperar el borrado | Revocación del acceso independiente del borrado | [V10](Validacion.md#v10) | escrito en parte, no ejecutado |
| F07 | R · Repudio | Se da por borrado un dispositivo que nunca confirmó la orden | Mantener la orden pendiente hasta la confirmación y escalarla pasado el plazo | Confirmación del borrado | [V11](Validacion.md#v11) | escrito en parte, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Respuesta mínima al origen | [V13](Validacion.md#v13) | escrito en parte, no ejecutado |
| F04 | R · Repudio | No se puede demostrar quién abrió, exportó o borró qué y por qué | Evento correlacionado por decisión con ocho campos | Campos del evento de decisión | [V14](Validacion.md#v14) | escrito en parte, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V05](Validacion.md#v05) | escrito en parte, no ejecutado |
<!-- /atlas:stride -->

**Clasificación de F05.** F05 lleva la identidad de la persona y su segundo factor; pasa de «interno» a «identidad», con el indicador de confidencial que lleva el diagrama. Criterio de clasificación en este patrón: «identidad» si el flujo lleva la identidad de una persona; «confidencial» si lleva el dato laboral o una credencial; «interno» si solo lleva referencias, versiones o cumplimiento. Por eso el reporte de postura de F01 y F08 (referencia del dispositivo, versión y cumplimiento) es interno aquí, y en Acceso móvil condicionado por postura e integridad es confidencial porque lleva además la atestación, que funciona como credencial del dispositivo.

**Correcciones de la revisión v1 de la tanda 2.** La fila de F01 «aplicación no autorizada» pasa de Elevación de privilegios a Suplantación: el mecanismo es una aplicación que se hace pasar por la autorizada. La restricción de exportación es una lista de bloqueo de tres destinos personales (portapapeles, aplicación y almacenamiento personales): un destino que no figura en la lista se permite, y eso se declara como límite del modelo y de V04 (una política real debería preferir una lista de permitidos). La excepción de clase «pública» queda declarada y V04 la prueba.

**Filas reasignadas y nuevas.** La fila de F02 «Los datos laborales salen a almacenamiento personal» citaba «Alcance solo de la aplicación» (V01), que decide qué aplicación abre el contenedor; ahora la sostiene «Restricción de exportación» (V04), que hasta entonces no tenía ninguna fila. La fila de F02 «Datos laborales quedan en el dispositivo tras la baja» (V03) se movió a F07, que es donde se ordena el borrado, y pasó de «Repudio» a «Manipulación» (el borrado que alcanza datos personales) más una fila nueva de «Divulgación» para el acceso que sobrevive a la baja (V10). La fila de F03 «La respuesta revela por qué falló la validación» y la de F04 «No se puede demostrar qué decisión se tomó y por qué» citaban «Datos excluidos del registro» (V05); ahora las sostienen «Respuesta mínima al origen» (V13) y «Campos del evento de decisión» (V14). F05, F06 y F07 no tenían análisis y ahora lo tienen. F08 es un flujo nuevo (alta con aviso de privacidad). Los IDs de flujos F01 a F07, de nodos, de vistas, de parámetros y de V01 a V05 se conservaron.

### Flujos sin análisis STRIDE

Ninguno. F05, F06 y F07 estaban sin análisis en la versión anterior y ahora lo tienen: F05 lleva la identidad, F06 decide si los datos se abren y F07 es una acción administrativa que destruye datos.

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F05 | Dispositivo personal → Proveedor de identidad | Autenticación fuerte | identidad, MFA | 🔒 identidad | La aplicación administrada exige un segundo factor; el proveedor de identidad lo valida (dominio 04). |
| F08 | Dispositivo personal → Broker y gestión de app | Alta del dispositivo | device_ref, aviso_version, aceptado, os_version | 🔒 interno | El alta no se completa sin la aceptación del aviso, y el broker guarda solo los campos definidos. |
| F01 | Dispositivo personal → Broker y gestión de app | HTTPS autenticado | subject, app_id, device_ref, data_class | 🔒 interno | El broker verifica la aplicación autorizada y la postura mínima; no recolecta datos personales innecesarios. |
| F06 | Broker y gestión de app → Política de contenedor | Política de aplicación | restricciones, cifrado, versión | 🔒 interno | La política se aplica antes de abrir datos; sin política vigente el contenedor falla cerrado. |
| F02 | Broker y gestión de app → Aplicación corporativa | HTTPS por recurso | session_ref, resource, export_policy | 🔒 confidencial | La aplicación aplica la clasificación, restringe la exportación según la política y guarda los datos cifrados. |
| F07 | Broker y gestión de app → Borrado selectivo | Comando de gestión | device_id, contenedor, solicitante_ref, estado | 🔒 interno | Solo roles autorizados ordenan el borrado, que alcanza solo el contenedor corporativo y se confirma. |
| F03 | Broker y gestión de app → Dispositivo personal | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Broker y gestión de app → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, subject_ref, decisión, reason_code, versión de política, device_ref, operación | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"subject": "u-01", "app_id": "managed-client", "device_ref": "d-01", "data_class": "internal", "os_version": 15, "politica_aplicada": "p7"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Alcance solo de la aplicación | `solo la aplicación` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Los sistemas de gestión de aplicaciones móviles no exigen que la persona propietaria inscriba el dispositivo ni acepte un perfil de la empresa; en BYOD, usar la gestión de aplicaciones en lugar de la del dispositivo puede ayudar a resolver las preocupaciones de privacidad de las personas usuarias (sección 4.2.2). Los contenedores seguros aíslan las aplicaciones y los datos corporativos de las personales (sección 4.2.7). Cobertura parcial: no dice que la empresa deba limitarse a la aplicación; es la decisión de alcance del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-19: establecer requisitos de configuración, de conexión y guía de implementación para los dispositivos móviles controlados por la organización y autorizar su conexión a los sistemas de la organización. Cobertura parcial: habla de dispositivos controlados por la organización; el dispositivo personal de BYOD no lo es, y el patrón gestiona solo la aplicación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-20: permitir o prohibir el acceso al sistema desde sistemas externos y el procesamiento, almacenamiento o transmisión de información de la organización en ellos, conforme a las relaciones de confianza establecidas. Cobertura parcial: no dice cómo limitar el alcance a una aplicación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Recolección de datos personales mínima | `mínima` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Los sistemas de gestión de movilidad pueden recolectar información sensible de las personas empleadas; la recolección de datos sin consentimiento puede ser una violación de privacidad, y la ubicación debería requerir consentimiento y una descripción de qué información personal puede ver la empresa (sección 3.1.11). Cobertura parcial: no lista qué campos se recolectan en BYOD (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [OWASP MASVS](https://mas.owasp.org/MASVS/controls/MASVS-PRIVACY-1/) · MASVS-PRIVACY-1: las aplicaciones deberían pedir acceso solo a los datos que necesitan para su funcionalidad y con consentimiento informado, practicando la minimización de datos. Cobertura parcial: habla de las aplicaciones, no del broker; el patrón lo aplica a lo que recolecta el broker (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-2: determinar y documentar la autoridad que permite el procesamiento de información personal y restringir ese procesamiento a lo autorizado. Cobertura parcial: no dice qué campos de un dispositivo personal son necesarios (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Borrado selectivo de datos laborales | `solo datos administrados` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · La opción de borrado de empresa elimina solo los ajustes, datos y aplicaciones que la empresa entregó para uso laboral y es el nivel que se usa de forma típica para los datos de trabajo en el dispositivo personal de una persona empleada (sección 4.3.3). Borrar datos que no son de la empresa puede causar problemas legales (sección 4.3.12). Cobertura parcial: no obliga a usar el borrado de empresa; es la regla del patrón (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · MP-6: sanear los soportes antes de su eliminación, salida del control de la organización o reutilización con mecanismos acordes con la categoría de la información. Cobertura parcial: habla de saneamiento de soportes y no distingue datos laborales de personales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Restricción de exportación | `según clasificación` | Aplicación corporativa | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Para BYOD, el personal de TI puede usar una herramienta de gestión para aplicar prevención de pérdida de datos con restricciones como desactivar copiar y pegar en las aplicaciones corporativas (sección 5.1.3.3). La gestión de aplicaciones puede restringir los servicios de sincronización y uso compartido del sistema y de la aplicación (sección 4.2.2). Cobertura parcial: no define clases de datos ni qué destinos se bloquean (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-4: imponer las autorizaciones aprobadas para controlar el flujo de información dentro del sistema y entre sistemas conectados. Cobertura parcial: no habla de dispositivos personales (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben contener qué ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: dice qué debe contener un registro, no qué excluir; excluir credenciales y tokens es criterio del patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V05 |
| Datos del contenedor cifrados con clave gestionada | `cifrado con clave gestionada` | Aplicación corporativa | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · En las plataformas móviles modernas la información dentro del directorio de una aplicación se cifra por defecto, y una implementación más extensible de contenedor a nivel de aplicación permite que la empresa gestione la clave criptográfica que protege el contenedor (sección 4.2.7). La gestión puede exigir cifrar con fuerza los datos almacenados (sección 4.2.1.3). Cobertura parcial: no exige que la clave sea gestionada por la empresa (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-19(5): emplear los mecanismos que la organización defina para proteger la confidencialidad y la integridad de la información en los dispositivos móviles que defina; el título del control es cifrado de dispositivo completo o basado en contenedor. Cobertura parcial: deja a la organización definir el mecanismo y los dispositivos (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [OWASP MASVS](https://mas.owasp.org/MASVS/controls/MASVS-STORAGE-1/) · MASVS-STORAGE-1: las aplicaciones que guardan datos sensibles de forma local deben protegerlos con independencia de la ubicación de almacenamiento. Cobertura parcial: habla de la aplicación y no de la clave gestionada (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V06 |
| Autenticación multifactor al abrir el contenedor | `requerida` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · La gestión puede exigir una contraseña u otro mecanismo de autenticación para acceder a los recursos de la organización, como un token o un certificado digital (sección 4.2.1.2). Cobertura parcial: no impone un segundo factor para las personas usuarias (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · IA-2(2): implementar autenticación multifactor para el acceso a las cuentas sin privilegios. (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V07 |
| Postura mínima del dispositivo personal | `sistema con soporte y sin root ni jailbreak` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Un dispositivo BYOD puede tener root o jailbreak y aplicaciones no confiables, y la empresa no sabe cómo se originó ni si se modificó; la falta de una línea base la deja en desventaja al permitir el acceso (sección 5.1.3.3). La gestión puede limitar el acceso según la versión del sistema operativo, incluido si tiene root o jailbreak (sección 4.2.1.1). Cobertura parcial: no fija una versión mínima (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [OWASP MASWE](https://mas.owasp.org/MASWE/MASVS-RESILIENCE/MASWE-0051/) · MASWE-0051: la detección local de root o jailbreak debería combinarse con atestación verificada por el servidor, porque puede evadirse. Cobertura parcial: describe la detección en la aplicación (contrastada con el texto de la página de mas.owasp.org, leído el 2026-12-23); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-20(1): permitir que las personas autorizadas usen un sistema externo para acceder al sistema o procesar información de la organización solo después de verificar la implementación de los controles en el sistema externo o de conservar los acuerdos aprobados. Cobertura parcial: no define qué postura se verifica (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V08 |
| Política aplicada antes de abrir los datos | `antes de abrir` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Las organizaciones deberían asegurarse de que los mecanismos de aislamiento estén activados y bien configurados (sección 4.3.7). La gestión puede aplicar políticas y vigilar las violaciones de política (sección 4.2.1.1). Cobertura parcial: no dice que los datos no se abran hasta que la política esté aplicada (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CM-6: establecer y documentar los valores de configuración con el modo más restrictivo compatible con los requisitos operativos, e implementarlos. Cobertura parcial: no habla de contenedores ni del orden de aplicación (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V09 |
| Revocación del acceso independiente del borrado | `inmediata` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · El borrado remoto no debería ser el único control: es una capa de un enfoque de varias capas y por sí solo es poco fiable, por ejemplo si se apaga el dispositivo para que no reciba la señal (sección 4.3.3). Las acciones de remediación incluyen revocar el acceso a los datos y servicios de la empresa antes de pasos más agresivos (sección 4.3.12). Cobertura parcial: no fija que la revocación sea inmediata ni que no dependa del borrado (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-2(3): deshabilitar las cuentas dentro del plazo definido cuando ya no están asociadas a una persona usuaria o violan la política. Cobertura parcial: habla de cuentas y no de tokens ni de aplicaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V10 |
| Confirmación del borrado | `confirmación requerida, escalada a los 3 días` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · La consola de gestión actualiza el estado del dispositivo después del borrado para que la administración confirme que se realizó (sección 4.3.3). El borrado nativo exige que el dispositivo esté encendido y conectado (sección 4.3.3). Cobertura parcial: no fija un plazo para escalar un borrado sin confirmar (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · MP-6: sanear los soportes con mecanismos de fuerza e integridad acordes con la información. Cobertura parcial: no habla de confirmar el resultado de un borrado remoto (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V11 |
| Orden de borrado con autoridad | `solo roles autorizados` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Las credenciales de la consola de gestión permiten conceder y revocar accesos, recolectar información privada como la ubicación del dispositivo y borrar un dispositivo completo y no solo los datos de la empresa; por eso las credenciales deberían cumplir las reglas de fortaleza y, si la gestión lo permite, también debería usarse autenticación multifactor (sección 4.3.13; amenaza en 3.2.2). Cobertura parcial: no dice quién puede ordenar un borrado (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AC-6: emplear el principio de mínimo privilegio, permitiendo solo los accesos autorizados necesarios para las tareas asignadas. Cobertura parcial: no habla de órdenes de borrado (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V12 |
| Respuesta mínima al origen | `solo identificador, decisión y código de motivo` | Broker y gestión de app | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · SI-11: generar mensajes de error con la información necesaria para las acciones correctivas sin revelar información que pueda explotarse, y mostrarlos solo al personal definido. Cobertura parcial: no habla de brokers de gestión de aplicaciones; el canal de respuesta es una decisión de diseño (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V13 |
| Campos del evento de decisión | `ocho campos` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: los registros de auditoría deben contener qué ocurrió, cuándo, dónde, su origen, su resultado y la identidad de los sujetos u objetos asociados. Cobertura parcial: no fija una lista de campos para este patrón (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-12: generar registros de auditoría con el contenido de AU-3 para los tipos de evento definidos. Cobertura parcial: no dice qué decisiones del broker se auditan (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | hipótesis de laboratorio, sin fundamento normativo | V14 |
| Aviso de privacidad aceptado antes del alta | `requerido` | Broker y gestión de app | [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final) · Para organizaciones con una postura menos estricta sobre el uso de dispositivos, como en BYOD, las personas deberían conocer la política de uso del dispositivo móvil y manifestar que la aceptan (sección 5.3.3). La recolección de datos sin consentimiento puede ser una violación de privacidad (sección 3.1.11). Cobertura parcial: no dice qué debe contener el aviso (contrastada con el texto de la publicación, leído el 2026-12-23 en el PDF que enlaza la página de csrc.nist.gov (alojado en nvlpubs.nist.gov, host no registrado en sources.json)); [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PT-5: dar a las personas un aviso sobre el procesamiento de su información personal, claro y en lenguaje sencillo, que identifique la autoridad y los propósitos del procesamiento. Cobertura parcial: no habla de dispositivos personales ni de gestión de aplicaciones (contrastada con el catálogo OSCAL de NIST, Rev. 5.2.0) | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V15 |
<!-- /atlas:parametros -->

### Qué respalda cada cita y qué falta

Los controles de NIST SP 800-53 se contrastaron con el texto del catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; no se leyó la página de csrc.nist.gov de SP 800-53. De NIST SP 800-124 Rev. 2 (mayo de 2023) la página de csrc.nist.gov solo trae el resumen; el texto se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov, host que no figura en `sources.json` (registra `https://csrc.nist.gov/`), así que cada cláusula lo dice y los enlaces apuntan a csrc.nist.gov. Se leyeron las secciones 3.1.7, 3.1.11, 3.2.2, 4.2.1 a 4.2.3, 4.2.7, 4.3.3, 4.3.7, 4.3.12, 4.3.13, 5.1.3.3 y 5.3.3. OWASP MASVS y MASWE se contrastaron con el texto de sus páginas de mas.owasp.org. No se leyó NIST SP 1800-22 (solo la página de resumen): es la guía de práctica de NIST para BYOD y es la fuente que más se acerca a este patrón. Donde la fuente dice «should» o «must», la cláusula lo conserva («debería», «debe»). Los parámetros con valor numérico o con un mecanismo propio del patrón llevan la etiqueta «hipótesis» aunque la cláusula respalde la parte cualitativa.

| Parámetro | Qué se buscó y qué falta |
|---|---|
| Alcance solo de la aplicación | **Parcial.** SP 800-124 Rev. 2 (4.2.2 y 4.2.7) respalda la gestión de aplicaciones y los contenedores para BYOD; AC-19 habla de dispositivos controlados por la organización y AC-20 de sistemas externos. Limitar el alcance a una aplicación es la decisión del patrón |
| Recolección de datos personales mínima | **Parcial.** SP 800-124 Rev. 2 (3.1.11), MASVS-PRIVACY-1 y PT-2 respaldan la minimización; la lista de campos y la de datos que nunca se recolectan es criterio |
| Borrado selectivo de datos laborales | **Parcial.** SP 800-124 Rev. 2 (4.3.3) describe el borrado de empresa y (4.3.12) advierte del riesgo legal de borrar datos que no son de la empresa; MP-6 habla de saneamiento de soportes. No obligan al borrado selectivo |
| Restricción de exportación | **Parcial.** SP 800-124 Rev. 2 (5.1.3.3 y 4.2.2) y AC-4 respaldan limitar copiar, pegar y sincronizar; no definen clases ni destinos |
| Datos excluidos del registro | **Parcial.** AU-3 dice qué debe contener un registro, no qué excluir |
| Datos del contenedor cifrados con clave gestionada | **Parcial.** SP 800-124 Rev. 2 (4.2.7 y 4.2.1.3), AC-19(5) y MASVS-STORAGE-1 respaldan cifrar los datos del contenedor; que la empresa gestione y pueda revocar la clave es una opción que la guía menciona, no una exigencia |
| Autenticación multifactor al abrir el contenedor | **Parcial.** IA-2(2) pide multifactor para cuentas sin privilegios y SP 800-124 Rev. 2 (4.2.1.2) pide un autenticador para acceder a los recursos; el proveedor de identidad real y el factor son del dominio 04 |
| Postura mínima del dispositivo personal | **Hipótesis.** SP 800-124 Rev. 2 (5.1.3.3 y 4.2.1.1), MASWE-0051 y AC-20(1) respaldan condicionar el acceso a lo que se pueda verificar del dispositivo; la postura concreta y la versión mínima son del laboratorio. La detección local de root puede evadirse |
| Política aplicada antes de abrir los datos | **Hipótesis.** SP 800-124 Rev. 2 (4.3.7 y 4.2.1.1) y CM-6 piden que el aislamiento y las políticas estén activos y bien configurados; abrir datos solo con la política vigente (falla cerrada) es criterio del patrón |
| Revocación del acceso independiente del borrado | **Hipótesis.** SP 800-124 Rev. 2 (4.3.3 y 4.3.12) dice que el borrado remoto es poco fiable por sí solo y lista la revocación entre las acciones; AC-2(3) habla de deshabilitar cuentas. Que sea inmediata e independiente del borrado es la lectura del patrón |
| Confirmación del borrado | **Hipótesis (valor).** SP 800-124 Rev. 2 (4.3.3) dice que la consola actualiza el estado tras el borrado para que se confirme; el plazo de 3 días para escalar es del laboratorio |
| Orden de borrado con autoridad | **Hipótesis.** SP 800-124 Rev. 2 (3.2.2, 3.2.3 y 4.3.13) advierte que quien tiene credenciales de la consola puede borrar un dispositivo completo; AC-6 pide mínimo privilegio. Qué roles ordenan un borrado es criterio |
| Respuesta mínima al origen | **Hipótesis.** SI-11 pide mensajes sin información explotable, pero no habla de brokers de gestión de aplicaciones |
| Campos del evento de decisión | **Hipótesis (valor).** AU-3 y AU-12 dicen qué debe contener un registro y que se genere; los ocho campos son criterio |
| Aviso de privacidad aceptado antes del alta | **Parcial.** SP 800-124 Rev. 2 (5.3.3 y 3.1.11) pide que en BYOD las personas conozcan la política y manifiesten que la aceptan; PT-5 pide un aviso claro. El contenido del aviso y su validez legal no se evalúan |

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Alcance solo de la aplicación | `solo la aplicación` | la empresa administra la aplicación y sus datos, no el dispositivo completo; solo una aplicación autorizada abre el contenedor | Se pide control total del dispositivo y las personas lo rechazan o lo evaden. | Un alcance muy acotado limita lo que se puede exigir de postura. | V01 |
| Recolección de datos personales mínima | `mínima` | recolectar solo lo necesario para evaluar la postura, sin contenidos, contactos, fotos, aplicaciones personales ni ubicación | Se invade la privacidad y se pierde confianza. | Recolectar poco limita las señales de riesgo. | V02 |
| Borrado selectivo de datos laborales | `solo datos administrados` | al revocar el acceso se borran los datos laborales y no los personales | Datos laborales quedan en dispositivos de ex empleados. | Un borrado total destruye datos personales y genera conflictos. | V03 |
| Restricción de exportación | `según clasificación` | la exportación y la copia hacia destinos personales se limitan según la clasificación del dato | Los datos salen a nubes y aplicaciones personales. | Restringir de más impide el trabajo y empuja a canales no administrados. | V04 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V05 |
| Datos del contenedor cifrados con clave gestionada | `cifrado con clave gestionada` | los datos del contenedor se guardan cifrados con una clave que la empresa puede revocar, de modo que quitar la clave inutiliza lo que quede en el dispositivo | Los datos quedan legibles en el almacenamiento del dispositivo personal, a la vista de otras aplicaciones o de quien lo robe. | Gestionar la clave añade operación y un punto de fallo; perderla deja los datos inaccesibles. | V06 |
| Autenticación multifactor al abrir el contenedor | `requerida` | la aplicación administrada exige un segundo factor para obtener el token del contenedor; el proveedor de identidad lo valida | Una credencial robada abre el contenedor desde cualquier dispositivo. | Un segundo factor añade fricción y depende de que la persona tenga el factor a mano. | V07 |
| Postura mínima del dispositivo personal | `sistema con soporte y sin root ni jailbreak` | antes de abrir el contenedor el broker comprueba, con lo que el contenedor pueda verificar, que el sistema tiene soporte y no tiene root ni jailbreak | Un dispositivo comprometido abre el contenedor y expone los datos laborales. | Un dispositivo personal que no puede probar su estado queda fuera; la detección tiene falsos positivos. | V08 |
| Política aplicada antes de abrir los datos | `antes de abrir` | el contenedor no abre datos hasta recibir la versión vigente de la política; sin política o con una versión vieja falla cerrado | Los datos se abren sin restricciones de copia, guardado o cifrado. | Si el broker no responde, las personas no pueden trabajar; se acepta como falla cerrada. | V09 |
| Revocación del acceso independiente del borrado | `inmediata` | al dar de baja a una persona se revoca su acceso de inmediato, sin esperar a que el dispositivo confirme el borrado | Una persona dada de baja sigue leyendo datos laborales mientras el dispositivo está sin conexión. | Revocar sin aviso puede cortar un trabajo en curso; se acepta como costo de la baja. | V10 |
| Confirmación del borrado | `confirmación requerida, escalada a los 3 días` | una orden de borrado queda pendiente hasta que el dispositivo la confirma; sin confirmación tras el plazo, se escala y el acceso sigue revocado | Se da por borrado un dispositivo que nunca recibió la orden. | Un plazo corto escala por dispositivos de personas de viaje o de licencia. | V11 |
| Orden de borrado con autoridad | `solo roles autorizados` | solo los roles autorizados ordenan un borrado y cada orden queda registrada con quién la pidió | Una orden falsificada o de alguien sin autoridad destruye datos o deja a una persona sin acceso. | Limitar los roles retrasa una baja urgente si la persona autorizada no está disponible. | V12 |
| Respuesta mínima al origen | `solo identificador, decisión y código de motivo` | el rechazo vuelve a la aplicación solo con el identificador de correlación, la decisión y un código de motivo; el detalle queda en el registro | La respuesta enseña a un atacante qué comprobación falló. | Un mensaje genérico dificulta que la persona entienda por qué no entra; se compensa con códigos documentados. | V13 |
| Campos del evento de decisión | `ocho campos` | cada decisión deja un evento con marca de tiempo, correlación, sujeto, decisión, motivo, versión de política, dispositivo y operación | No se puede reconstruir quién abrió, exportó o borró qué y por qué. | Más campos, más volumen y más datos personales en el registro; los ocho son los mínimos del laboratorio. | V14 |
| Aviso de privacidad aceptado antes del alta | `requerido` | el alta del dispositivo no se completa hasta que la persona acepta un aviso que dice qué ve y qué puede hacer la empresa en su dispositivo | La persona descubre después que la empresa puede borrar o ver cosas que no esperaba y abandona el programa. | Un aviso largo no se lee; se compensa con una versión corta y un detalle enlazado. | V15 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Broker y gestión de app | [Parámetros del componente](config.yaml) | [Alcance solo de la aplicación](Validacion.md#v01)<br>[Recolección de datos personales mínima](Validacion.md#v02)<br>[Borrado selectivo de datos laborales](Validacion.md#v03)<br>[Autenticación multifactor al abrir el contenedor](Validacion.md#v07)<br>[Postura mínima del dispositivo personal](Validacion.md#v08)<br>[Política aplicada antes de abrir los datos](Validacion.md#v09)<br>[Revocación del acceso independiente del borrado](Validacion.md#v10)<br>[Confirmación del borrado](Validacion.md#v11)<br>[Orden de borrado con autoridad](Validacion.md#v12)<br>[Respuesta mínima al origen](Validacion.md#v13)<br>[Aviso de privacidad aceptado antes del alta](Validacion.md#v15) |
| Aplicación corporativa | [Parámetros del componente](config.yaml) | [Restricción de exportación](Validacion.md#v04)<br>[Datos del contenedor cifrados con clave gestionada](Validacion.md#v06) |
| Registro protegido | [Parámetros del componente](config.yaml) | [Datos excluidos del registro](Validacion.md#v05)<br>[Campos del evento de decisión](Validacion.md#v14) |
<!-- /atlas:ingenieria -->

## Scripts de pruebas

| Script | Qué hace | Estado |
|---|---|---|
| [`pruebas/test_politica.py`](pruebas/test_politica.py) | Política como código: verifica que `config.yaml` cumpla la regla recomendada de cada parámetro (reglas en [`politica.json`](politica.json)) y la coherencia entre parámetros, casos y modelo de amenazas. No necesita infraestructura. | Propuesto, sintético, no ejecutado. El script define las verificaciones de las reglas, de parámetro a caso y de coherencia. |
| [`pruebas/test_byod_simulado.py`](pruebas/test_byod_simulado.py) | Escrito a mano, no generado. Levanta un broker de gestión de aplicaciones y contenedor simulado en 127.0.0.1 que lee `config.yaml`: exige el aviso aceptado, guarda solo los campos de postura permitidos, exige el segundo factor, comprueba la aplicación, la postura y la política vigente, bloquea destinos de exportación personales, guarda el dato cifrado o en claro, exige un rol autorizado para la baja, revoca el acceso, devuelve qué categorías alcanzaría el borrado (una lista de nombres: no se borra nada), escala el borrado sin confirmar y deja un evento de decisión. Los dispositivos, personas, tokens, claves y reloj son inventados y viven en memoria. Comprueba por HTTP el criterio de V01 a V15; cada prueba exige que las variantes defectuosas (alcance de todo el dispositivo, recolección de campos personales, borrado total, exportación abierta, exclusiones del registro quitadas, sin cifrado, sin segundo factor, root y versión antigua aceptados, datos abiertos sin política, revocación solo tras el borrado, sin confirmación ni plazo, cualquier rol o ninguno para la baja, respuesta con detalle, eventos con campos de menos y alta sin aviso) incumplan el criterio del caso. | Propuesto, sintético, no ejecutado. Es un modelo de comportamiento, no un MDM ni un contenedor. Ninguna prueba borra, inscribe ni modifica un dispositivo real. |

Casos que siguen en parte manuales contra un entorno real (modo «Parcial»): la identidad real de la aplicación y de la persona (V01 y V07), lo que recolecta de verdad el agente (V02), el borrado, el cifrado y la gestión de claves reales (V03 y V06), el bloqueo real del sistema operativo (V04), la detección real de root y la lectura de la versión (V08), la entrega de la política (V09), la revocación real de tokens (V10), la confirmación real del dispositivo (V11), la autenticación de las personas administradoras (V12), el texto y la validez del aviso (V15) y el registro y la respuesta reales (V05, V13 y V14). No se ejecutó nada contra un entorno real.

```bash
python3 -m pytest pruebas/test_politica.py -v   # offline
python3 -m pytest pruebas/test_byod_simulado.py -v   # offline, simulador en 127.0.0.1
```

## Operación y escenarios de fallo

- Dispositivo perdido o persona dada de baja: se revoca el acceso de inmediato y se ordena el borrado selectivo; mientras no se confirme, la orden sigue pendiente y se escala pasado el plazo.
- Persona que rechaza el aviso o la aplicación: no hay acceso a datos laborales desde ese dispositivo.
- Aplicación comprometida: revocar y rotar la clave del contenedor; los datos que queden en el dispositivo se vuelven ilegibles.
- Broker no disponible: el contenedor no abre datos sin la política vigente (falla cerrada).
- Dispositivo apagado o sin red: el borrado no llega (SP 800-124 Rev. 2 lo describe como poco fiable por sí solo); por eso el acceso se revoca aparte y los datos van cifrados.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0; NIST SP 800-124 Rev. 2 con el PDF que enlaza su página de csrc.nist.gov, alojado en nvlpubs.nist.gov (host no registrado en `sources.json`; ver «Qué respalda cada cita y qué falta»); OWASP MASVS y MASWE con el texto de sus páginas. No se leyó NIST SP 1800-22 (BYOD) más que su resumen. OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** el plazo de 3 días para escalar un borrado, la versión 14 y los ocho campos del evento son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó contra un entorno real; el simulador es un modelo y no toca ningún dispositivo. El «borrado» del simulador es una lista de nombres.
- **Alcance del control:** la empresa controla la aplicación, no el dispositivo; sobre un dispositivo con root o malware el contenedor puede no sostener su aislamiento, y la detección local se evade (MASWE-0051). SP 800-124 Rev. 2 (5.1.3.3) recuerda que en BYOD no se sabe cómo se originó el dispositivo.
- **Borrado selectivo y marco legal:** SP 800-124 Rev. 2 (4.3.12) advierte que borrar datos que no son de la empresa puede causar problemas legales; el patrón lo evita con el borrado de empresa, pero no evalúa el aviso ni las obligaciones de privacidad de cada jurisdicción.
- **Dependencia de otros dominios:** la identidad real, el segundo factor y la autenticación de las personas administradoras (dominio 04) y el respaldo de los datos laborales para la recuperación (dominio 13) no se modelan aquí. Los flujos F05 y F07 solo registran la dependencia.
- **OSA:** ver «Estándares y fundamentos técnicos».
- **Las citas no tuvieron revisión independiente.**

## Adopción

1. Definir las aplicaciones autorizadas, la postura mínima y las clases de datos que se pueden exportar.
2. Redactar el aviso de privacidad (qué se recolecta, qué ve y qué puede hacer la empresa) y acordarlo con quien represente a las personas usuarias.
3. Integrar el segundo factor con el proveedor de identidad y definir qué roles ordenan un borrado.
4. Cifrar el contenedor con una clave que la empresa pueda revocar.
5. Probar la baja en un laboratorio: revocación inmediata, borrado selectivo y escalado del borrado sin confirmar.
6. Definir la respuesta al origen y los ocho campos del evento, sin credenciales ni tokens.
7. Ejecutar los casos de `Validacion.md` en un laboratorio autorizado y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): AC-19, AC-19(5), AC-2(3), AC-20, AC-20(1), AC-4, AC-6, AU-12, AU-3, CM-6, IA-2(2), MP-6, PT-2, PT-5 y SI-11. Texto y guía contrastados con el catálogo OSCAL 5.2.0 (copia local) el 2026-12-23; la página de csrc.nist.gov no se leyó.
- [NIST SP 800-124 Rev. 2](https://csrc.nist.gov/pubs/sp/800/124/r2/final): Guidelines for Managing the Security of Mobile Devices in the Enterprise (mayo de 2023). La página de csrc.nist.gov se leyó (resumen); el texto de las secciones 3.1.7, 3.1.11, 3.2.2, 3.2.3, 4.2.1 a 4.2.3, 4.2.7, 4.3.3, 4.3.7, 4.3.12, 4.3.13, 5.1.3.3 y 5.3.3 se leyó en el PDF que enlaza, alojado en nvlpubs.nist.gov (host no registrado).
- [NIST SP 1800-22](https://csrc.nist.gov/pubs/sp/1800/22/final): Mobile Device Security: Bring Your Own Device (BYOD), septiembre de 2023. Solo se leyó la página de resumen de csrc.nist.gov; el texto no se leyó y no se cita en ninguna cláusula.
- [OWASP MASVS](https://mas.owasp.org/MASVS/controls/MASVS-PRIVACY-1/): MASVS-PRIVACY-1 y MASVS-STORAGE-1 (texto de la página, leído el 2026-12-23); [MASWE-0051](https://mas.owasp.org/MASWE/MASVS-RESILIENCE/MASWE-0051/) (Root/Jailbreak Detection Not Implemented). La página de MASVS-STORAGE-2 no entregó texto.
- [OSA SP-003 Privacy Mobile Device](../../../../osa/patterns/sp-003.md) ([original](https://www.opensecurityarchitecture.org/patterns/sp-003/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)), [SP-015 Secure Remote Working](../../../../osa/patterns/sp-015.md), [SP-024 iPhone](../../../../osa/patterns/sp-024.md) y [SP-050 Mobile Security Architecture](../../../../osa/patterns/sp-050.md): no hay una tarjeta de OSA sobre contenedores administrados para BYOD; estas cuatro listan amenazas con controles NIST, sin cláusulas. Correspondencia: SP-003 T-PM-002 (recolección excesiva de datos personales) y T-PM-006 (monitoreo excesivo del MDM a las personas empleadas) con «Recolección de datos personales mínima» (V02) y «Aviso de privacidad aceptado antes del alta» (V15); SP-003 T-PM-007 (residuo de datos personales tras un borrado incompleto) y T-PM-010 (exfiltración por aplicaciones no gestionadas) con «Borrado selectivo de datos laborales» (V03) y «Restricción de exportación» (V04); SP-015 T-RW-004 (exfiltración por dispositivos personales; AC-04, AC-19, SI-04, MP-02) y T-RW-008 (dispositivos personales no conformes o con jailbreak) con V04, «Alcance solo de la aplicación» (V01) y «Postura mínima del dispositivo personal» (V08); SP-024 T-IP-004 (fuga de datos corporativos hacia aplicaciones personales) con V04 y T-IP-005 (impedir el borrado remoto apagando o blindando el dispositivo) con «Revocación del acceso independiente del borrado» (V10) y «Confirmación del borrado» (V11); SP-050 T-MS-012 (exposición de un dispositivo perdido con datos locales; SC-28, SC-12, AC-07, MP-06) con «Datos del contenedor cifrados con clave gestionada» (V06). Sin correspondencia con V05, V07, V09, V12, V13 y V14.
- Los demás valores (plazo de escalado, versión mínima, campos del evento) son criterio de ingeniería o hipótesis de laboratorio sin cláusula numérica citada (ver «Qué respalda cada cita y qué falta»).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
