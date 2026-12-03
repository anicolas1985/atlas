# Evaluación basada en resultados observables

[Capacidad](../../README.md) · [Ingeniería de la capacidad](../../Ingenier%C3%ADa.md) · [Baseline original](Baseline.md) · [Contrato de flujos](contrato.json) · [Configuración](config.yaml) · [Pruebas](Validacion.md) · [Scripts de pruebas](pruebas/)

> Patrón propuesto, ejemplo sintético, sin configuración corporativa ni ejecución de pruebas. Patrón propuesto, ejemplo sintético, sin ejecución de pruebas. El nivel de madurez de una capacidad se asigna con evidencia de diseño, implantación y resultado operativo, y lo que no se demuestra se declara no demostrado.

## Ficha del patrón

| Campo | Valor |
|---|---|
| Estado | Propuesto, ejemplo sintético; no aplicado ni probado |
| Autoridad | `advisory` (no vinculante) |
| Versión | 0.1 (borrador) |
| Última revisión | 2026-12-02, propuesta generada sin revisión humana |
| Dueño técnico | Por asignar |
| Revisores | Pendientes |
| Alcance | Rúbrica versionada, evaluador independiente, evidencias por capa, muestra declarada y brechas registradas |
| Fuera de alcance | Mejoras técnicas específicas de cada capacidad |

## Aplicabilidad

**Úsalo cuando:** las evaluaciones de madurez se basan en lo que se dice que se hace, no en evidencia de que realmente se hace.

**No lo uses (o adáptalo) cuando:** no existe una capacidad ni registros que evaluar.

## El recorrido de una petición

<!-- atlas:diagrama -->
**El problema.** El dueño de una capacidad afirma que la gestión de vulnerabilidades está en nivel cuatro y presenta un diagrama de proceso. Nadie verifica si se corrige algo. Cuando una auditoría externa pide muestras, no hay evidencia de que el proceso opere.

**La idea.** El dueño presenta su afirmación con evidencias. Un evaluador independiente distingue entre diseño, implantación y resultado operativo, usa una rúbrica versionada y una muestra declarada, y lo que no se pueda demostrar se registra como brecha y no como cumplido.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Afirmar"]
  direction TB
  sp1[" "]:::sep
  c1_1["Evidencia no presentada = no demostrado"]:::ctl
  sp1 ~~~ c1_1
 end
 subgraph S2["2 · Verificar"]
  direction TB
  sp2[" "]:::sep
  c2_1["Muestra declarada"]:::ctl
  sp2 ~~~ c2_1
 end
 subgraph S3["3 · Calificar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Rúbrica versionada"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v03" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v02" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v01" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v04" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia. Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Riesgos cubiertos"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Solo hay un diagrama y se declara cumplimiento"]:::amen
  g1_2["Muestra elegida para favorecer"]:::amen
  g1_3["Se cambia la rúbrica para obtener un mejor resultado"]:::amen
  g1_4["El mismo equipo se califica a sí mismo"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto)"]
  direction TB
  gsp2[" "]:::sep
  g2_1["NIST SP 800-53 Rev.5 · CA-2"]:::fund
  g2_2["NIST SP 800-53 Rev.5 · PM-6"]:::fund
  g2_3["NIST SP 800-53 Rev.5 · CA-5"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3
 end
 G1 ~~~ G2
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v03" "Abrir en el repositorio" _blank
 click g1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v02" "Abrir en el repositorio" _blank
 click g1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g1_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/Validacion.md#v01" "Abrir en el repositorio" _blank
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/01.%20Gobierno%20y%20Riesgo/Madurez%20de%20Capacidades/Patrones/Evaluaci%C3%B3n%20basada%20en%20resultados%20observables/README.md#est%C3%A1ndares-y-fundamentos-t%C3%A9cnicos" "Abrir en el repositorio" _blank
```

- **1 · Afirmar** — _¿Qué se dice que se hace?_<br>Si falla: declaraciones sin base.
- **2 · Verificar** — _¿Hay evidencia de operación?_<br>Si falla: solo diagramas.
- **3 · Calificar** — _¿Con qué rúbrica?_<br>Si falla: resultados no comparables.
- **4 · Registrar** — _¿Qué brecha queda?_<br>Si falla: brechas sin dueño.

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Afirmar | Evidencia no presentada = no demostrado | [Validacion.md#v03](Validacion.md#v03) |
| 2 · Verificar | Muestra declarada | [Validacion.md#v02](Validacion.md#v02) |
| 3 · Calificar | Rúbrica versionada | [Validacion.md#v01](Validacion.md#v01) |
| 4 · Registrar | Datos excluidos del registro | [Validacion.md#v04](Validacion.md#v04) |

**Riesgos cubiertos:** [Solo hay un diagrama y se declara cumplimiento](Validacion.md#v03) · [Muestra elegida para favorecer](Validacion.md#v02) · [Se cambia la rúbrica para obtener un mejor resultado](Validacion.md#v01) · [El mismo equipo se califica a sí mismo](Validacion.md#v01)

**Fundamentos (NIST contrastado con OSCAL 5.2.0; OWASP con su texto):** [NIST SP 800-53 Rev.5 · CA-2](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · PM-6](README.md#estándares-y-fundamentos-técnicos) · [NIST SP 800-53 Rev.5 · CA-5](README.md#estándares-y-fundamentos-técnicos)

</details>
<!-- /atlas:diagrama -->

## Arquitectura

El mismo recorrido por zonas. Lo que llega del origen no es confiable hasta que el punto de decisión lo valida.

<!-- atlas:arquitectura -->
**1. El recorrido**

El dueño presenta evidencias (F01) y el evaluador califica y registra brechas (F02).

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph ORI["Dueño<br/>&nbsp;"]
  A["👤 Dueño de capacidad<br/>afirma y aporta evidencia"]
 end
 subgraph DEC["Evaluador<br/>&nbsp;"]
  B["🛡️ Evaluador independiente<br/>rúbrica, muestra, evidencias"]
 end
 subgraph DST["Registro de brechas<br/>&nbsp;"]
  C[("⚙️ Registro de brechas<br/>brechas con dueño")]
 end
 A -->|"F01 · autoevaluación"| B
 B -->|"F02 · calificación"| C
 B -->|"F03 · resultado"| A
 style ORI fill:#fdecec,stroke:#dc2626,stroke-width:1.5px,color:#1f2937
 style DEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style DST fill:#ecfdf5,stroke:#22c55e,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#2563eb,stroke-width:1.6px
 linkStyle 1 stroke:#2563eb,stroke-width:1.6px
 linkStyle 2 stroke:#2563eb,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño de capacidad → Evaluador independiente | Cuestionario y evidencias protegidas | capability_id, claim, evidence_ref, period | 🔒 interno | El evaluador distingue diseño, implantación y resultado operativo. |
| F02 | Evaluador independiente → Registro de brechas | Ficha de madurez | assessment_id, level, gap_ref | 🔒 interno | El revisor confirma la evidencia y la rúbrica versionada. |
| F03 | Evaluador independiente → Dueño de capacidad | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |

**2. Qué queda registrado**

Cada decisión deja un evento correlacionado (F04), sin credenciales ni datos sensibles.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph DEC["Evaluador<br/>&nbsp;"]
  B["🛡️ Evaluador independiente<br/>rúbrica, muestra, evidencias"]
 end
 subgraph OPS["Evidencia<br/>&nbsp;"]
  L[("🗄️ Registro protegido")]
 end
 B -.->|"F04 · decisión y correlación"| L
 style DEC fill:#e0f2fe,stroke:#007EA7,stroke-width:1.5px,color:#1f2937
 style OPS fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#1f2937
 linkStyle 0 stroke:#d97706,stroke-width:1.6px
```

**Qué viaja en estos flujos**

| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F04 | Evaluador independiente → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |

_Zonas: 🟥 Zona no confiable · 🟦 Identidad · 🟩 Aplicación · ⬜ Observabilidad. Flechas: línea continua = flujo de la petición · línea punteada naranja = telemetría; 🔒 = el flujo transporta algo confidencial. Los códigos F01–F10 se detallan en «Detalle de interfaces y datos»._
<!-- /atlas:arquitectura -->

## Secuencia de extremo a extremo

```mermaid
sequenceDiagram
 participant A as Dueño de capacidad
 participant B as Evaluador independiente
 participant C as Registro de brechas
 participant L as Registro protegido
 A->>B: F01 cuestionario y evidencias protegidas
 B->>B: Distinguir diseño, implantación y resultado operativo
 alt Autorizado
 B->>C: F02 ficha de madurez
 C-->>B: Confirmación verificable
 B-->>A: F03 resultado
 else Rechazado
 B-->>A: F03 rechazo genérico
 end
 B->>L: F04 decisión y correlación
```

## Modelo de amenazas y trazabilidad

Análisis STRIDE por flujo, de ingeniería (no es una cita normativa). Cada fila une la amenaza con su mitigación, los parámetros que la sostienen y el caso que la prueba; las filas sin caso son brechas visibles. Las referencias se validan al generar.

<!-- atlas:stride -->
| Flujo | STRIDE | Amenaza | Mitigación | Parámetros | Caso | Estado de la prueba |
|---|---|---|---|---|---|---|
| F01 | R · Repudio | Solo hay un diagrama y se declara cumplimiento | Evidencia de operación obligatoria | Evidencia no presentada = no demostrado | [V03](Validacion.md#v03) | guía manual, no ejecutado |
| F01 | T · Manipulación | Muestra elegida para favorecer | Muestra declarada | Muestra declarada | [V02](Validacion.md#v02) | guía manual, no ejecutado |
| F02 | T · Manipulación | Se cambia la rúbrica para obtener un mejor resultado | Rúbrica versionada | Rúbrica versionada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F02 | E · Elevación de privilegios | El mismo equipo se califica a sí mismo | Evaluador independiente | Rúbrica versionada | [V01](Validacion.md#v01) | guía manual, no ejecutado |
| F03 | I · Divulgación de información | La respuesta revela por qué falló la validación | Mensaje genérico al origen; motivo detallado solo en el registro | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | R · Repudio | No se puede demostrar qué decisión se tomó y por qué | Evento correlacionado por decisión | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
| F04 | I · Divulgación de información | El registro guarda credenciales o tokens | Excluir credenciales y tokens | Datos excluidos del registro | [V04](Validacion.md#v04) | guía manual, no ejecutado |
<!-- /atlas:stride -->

## Detalle de interfaces y datos

Tabla completa de flujos (generada desde `arquitectura.json`):

<!-- atlas:interfaces -->
| Flujo | De → a | Interfaz | Qué viaja (payload) | Clasificación | Cómo se valida |
|---|---|---|---|---|---|
| F01 | Dueño de capacidad → Evaluador independiente | Cuestionario y evidencias protegidas | capability_id, claim, evidence_ref, period | 🔒 interno | El evaluador distingue diseño, implantación y resultado operativo. |
| F02 | Evaluador independiente → Registro de brechas | Ficha de madurez | assessment_id, level, gap_ref | 🔒 interno | El revisor confirma la evidencia y la rúbrica versionada. |
| F03 | Evaluador independiente → Dueño de capacidad | Respuesta por canal autenticado | correlation_id, decisión, reason_code | 🔒 interno | El origen verifica la correlación y no reintenta una acción no autorizada. |
| F04 | Evaluador independiente → Registro protegido | Canal de auditoría aprobado | correlation_id, timestamp, actor_ref, decisión, versión de política | 🔒 interno | El registro valida identidad, integridad y minimización. |
<!-- /atlas:interfaces -->

Ejemplo sintético (valores ficticios):

```json
{"capability_id": "CAP-01", "claim": "nivel 3", "evidence_ref": "EV-01", "period": "2030-Q1", "assessment_id": "AS-01", "level": 2, "gap_ref": "GAP-01"}
```

## Baseline y configuración

La configuración de laboratorio está en [config.yaml](config.yaml). Los valores numéricos son hipótesis de laboratorio, no política corporativa.

### Parametría fundamentada según marcos

<!-- atlas:parametros -->
| Parámetro | Valor propuesto | Componente | Fundamento (marco · cláusula) | Carácter | Revisión | Prueba |
|---|---|---|---|---|---|---|
| Rúbrica versionada | `versionada` | Evaluador independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: Control Assessments; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · PM-6: Measures of Performance | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V01 |
| Muestra declarada | `declarada` | Evaluador independiente | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: Control Assessments | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V02 |
| Evidencia no presentada = no demostrado | `no demostrado` | Registro de brechas | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-2: Control Assessments; [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · CA-5: Plan of Action and Milestones | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V03 |
| Datos excluidos del registro | `credenciales y tokens` | Registro protegido | [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) · AU-3: contenido de los registros de auditoría | sugerido | cláusula contrastada con la fuente (el valor sigue siendo criterio) | V04 |
<!-- /atlas:parametros -->

### Riesgos asociados a la parametría

Cada valor tiene un costo en los dos sentidos: demasiado laxo abre una amenaza; demasiado estricto rompe el servicio o empuja a los equipos a saltarse el control. Las columnas de riesgo son razonamiento de ingeniería, no citas normativas.

<!-- atlas:riesgos -->
| Parámetro | Valor del laboratorio | Regla o rango recomendado | Si es demasiado laxo | Si es demasiado estricto | Prueba |
|---|---|---|---|---|---|
| Rúbrica versionada | `versionada` | la rúbrica tiene versión, y toda evaluación indica con cuál se hizo | Resultados que no se pueden comparar en el tiempo. | Cambiar la rúbrica a menudo rompe las comparaciones. | V01 |
| Muestra declarada | `declarada` | la evaluación declara qué muestra y qué período revisó | Una muestra sesgada oculta los problemas. | Muestras grandes aumentan el costo de la evaluación. | V02 |
| Evidencia no presentada = no demostrado | `no demostrado` | lo que no tiene evidencia se califica como no demostrado, no como cumplido | Se infla la madurez con afirmaciones. | Ser estricto puede desmotivar; se compensa con plazos para aportar evidencia. | V03 |
| Datos excluidos del registro | `credenciales y tokens` | el registro lleva identificadores, decisión y motivo; nunca credenciales, tokens ni contenido sensible | El registro se convierte en otra fuente de secretos. | Menos detalle para investigar; se compensa con referencias a la evidencia. | V04 |
<!-- /atlas:riesgos -->

### Ingeniería: componentes, artefactos y pruebas

<!-- atlas:ingenieria -->
| Componente | Artefactos de ingeniería | Se verifica con |
|---|---|---|
| Evaluador independiente | [Parámetros del componente](config.yaml) | [Rúbrica versionada](Validacion.md#v01)<br>[Muestra declarada](Validacion.md#v02) |
| Registro de brechas | [Parámetros del componente](config.yaml) | [Evidencia no presentada = no demostrado](Validacion.md#v03) |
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

- Evidencia sensible: se revisa en su sitio, sin copiar.
- Desacuerdo con el dueño: segunda revisión.
- Capacidad nueva: se califica solo diseño.

## Riesgo residual y límites

- **Marcos:** NIST SP 800-53 se contrastó con OSCAL 5.2.0 y OWASP API 2023 con su texto; OWASP API Security no aplica a este patrón, que no es una API.
- **Valores:** son hipótesis de laboratorio; los fija el dueño según el riesgo y los requisitos aplicables.
- **Ejecución:** ninguna prueba se ejecutó.

## Adopción

1. Versionar la rúbrica.
2. Designar evaluadores independientes.
3. Definir plantillas de evidencia.
4. Ejecutar los casos de `Validacion.md` y guardar la evidencia.

## Estándares y fundamentos técnicos

- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-2: Control Assessments. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): PM-6: Measures of Performance. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- [NIST SP 800-53 Rev.5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): CA-5: Plan of Action and Milestones. Existencia y tema contrastados con el catálogo OSCAL 5.2.0.
- Los demás valores son criterio de ingeniería sin cláusula citada (ver «Fundamento» en la parametría).

Mapeos orientativos; no equivalencia normativa. Los enlaces a sitios externos no se verificaron desde el entorno de redacción. Current/Target/GAP corporativos no establecidos.
