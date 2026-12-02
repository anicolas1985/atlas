# Gobernanza de IA y IA responsable

[Capacidad](../../README.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un esquema de proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de gobierno que involucra **Caso de uso de IA**, **Evaluación de riesgo y aprobación** y **Equipo de datos y desarrollo**. El control se ubica en la puerta de aprobación, antes de desplegar, y en el monitoreo posterior. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. Current / Target / GAP corporativos no establecidos.

Adaptación del patrón SP-045 de Open Security Architecture (CC BY-SA 4.0). Los textos del diagrama de referencia se conservan con traducción al español.

## Arquitectura y puntos de validación

El diagrama es Mermaid nativo y se renderiza en GitHub. Muestra las etapas, los controles relacionados (cada uno enlaza a sus parámetros en este repositorio) y los patrones relacionados (enlazan al catálogo interno). Es una vista esquemática y no reproduce la disposición del original de OSA.

<!-- atlas:diagrama -->
```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph S1["1 · Clasificar y evaluar riesgo"]
  direction TB
  sp1[" "]:::sep
  c1_1["Evaluación de riesgos"]:::ctl
  c1_2["Evaluación de impacto en privacidad"]:::ctl
  c1_3["Análisis de criticidad"]:::ctl
  sp1 ~~~ c1_1 ~~~ c1_2 ~~~ c1_3
 end
 subgraph S2["2 · Gobernar datos de entrenamiento"]
  direction TB
  sp2[" "]:::sep
  c2_1["Validación de entradas"]:::ctl
  c2_2["Consentimiento"]:::ctl
  c2_3["Minimización de PII en pruebas y entrenamiento"]:::ctl
  c2_4["Ciclo de vida del desarrollo de sistemas"]:::ctl
  sp2 ~~~ c2_1 ~~~ c2_2 ~~~ c2_3 ~~~ c2_4
 end
 subgraph S3["3 · Desarrollar y validar"]
  direction TB
  sp3[" "]:::sep
  c3_1["Pruebas y evaluación del desarrollador"]:::ctl
  c3_2["Principios de ingeniería de seguridad y privacidad"]:::ctl
  c3_3["Configuración base"]:::ctl
  c3_4["Gestión de configuración del desarrollador"]:::ctl
  sp3 ~~~ c3_1 ~~~ c3_2 ~~~ c3_3 ~~~ c3_4
 end
 subgraph S4["4 · Desplegar y aprobar"]
  direction TB
  sp4[" "]:::sep
  c4_1["Control de cambios de configuración"]:::ctl
  c4_2["Análisis de impacto"]:::ctl
  c4_3["Respuesta al riesgo"]:::ctl
  sp4 ~~~ c4_1 ~~~ c4_2 ~~~ c4_3
 end
 subgraph S5["5 · Monitorear y revisar"]
  direction TB
  sp5[" "]:::sep
  c5_1["Monitoreo continuo"]:::ctl
  c5_2["Monitoreo del sistema"]:::ctl
  c5_3["Evaluación de controles"]:::ctl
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
 click c1_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c1_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c1_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c2_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c3_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c3_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c4_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c4_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c4_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c5_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c5_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click c5_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
```

_Cada columna es una etapa y cada recuadro un control; la flecha marca la secuencia; después de la última etapa se vuelve a la primera («mejorar»). Los recuadros son enlaces al documento donde se define o se prueba el control._

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#1f2937", "primaryBorderColor": "#007EA7", "lineColor": "#64748b", "edgeLabelBackground": "#ffffff", "clusterBkg": "#f8fafc", "clusterBorder": "#94a3b8", "titleColor": "#1f2937", "fontSize": "14px"}, "flowchart": {"nodeSpacing": 12, "rankSpacing": 14, "padding": 20}}}%%
flowchart LR
 subgraph G1["Dominios de gobierno"]
  direction TB
  gsp1[" "]:::sep
  g1_1["Datos de entrenamiento · brecha ISO 20-30 %"]:::amen
  g1_2["Ciclo de vida del modelo · brecha ISO 40-60 %"]:::amen
  g1_3["Transparencia · brecha ISO 20 %"]:::amen
  g1_4["Supervisión humana · brecha ISO 40 %"]:::amen
  gsp1 ~~~ g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Transparencia y supervisión"]
  direction TB
  gsp2[" "]:::sep
  g2_1["Aviso de privacidad"]:::fund
  g2_2["Separación de funciones"]:::fund
  g2_3["Acceso con privilegio mínimo"]:::fund
  g2_4["Registro de eventos"]:::fund
  g2_5["Revisión de registros de auditoría"]:::fund
  gsp2 ~~~ g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 subgraph G3["Patrones relacionados (clic para ver en el repositorio)"]
  direction TB
  gsp3[" "]:::sep
  g3_1["Integración segura de IA"]:::fund
  g3_2["Seguridad de datos"]:::fund
  g3_3["Ciclo de desarrollo seguro"]:::fund
  g3_4["Gestión de riesgo de terceros"]:::fund
  g3_5["Métricas de seguridad"]:::fund
  g3_6["DevOps seguro"]:::fund
  gsp3 ~~~ g3_1 ~~~ g3_2 ~~~ g3_3 ~~~ g3_4 ~~~ g3_5 ~~~ g3_6
 end
 G1 ~~~ G2 ~~~ G3
 classDef amen fill:#fff4e5,stroke:#f59e0b,color:#7a3e05
 classDef fund fill:#f1f5f9,stroke:#64748b,color:#334155
 classDef sep fill:none,stroke:none,color:none
 click g2_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click g2_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click g2_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click g2_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click g2_5 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Abrir en el repositorio" _blank
 click g3_1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Abrir en el repositorio" _blank
 click g3_2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Abrir en el repositorio" _blank
 click g3_3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Abrir en el repositorio" _blank
 click g3_4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Abrir en el repositorio" _blank
 click g3_5 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Abrir en el repositorio" _blank
 click g3_6 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Abrir en el repositorio" _blank
```

<details>
<summary>Los mismos enlaces como tabla (por si el visor no admite clics en el diagrama)</summary>

| Etapa | Control | Dónde se define o se prueba |
|---|---|---|
| 1 · Clasificar y evaluar riesgo | Evaluación de riesgos | [Baseline.md](Baseline.md) |
|  | Evaluación de impacto en privacidad | [Baseline.md](Baseline.md) |
|  | Análisis de criticidad | [Baseline.md](Baseline.md) |
| 2 · Gobernar datos de entrenamiento | Validación de entradas | [Baseline.md](Baseline.md) |
|  | Consentimiento | [Baseline.md](Baseline.md) |
|  | Minimización de PII en pruebas y entrenamiento | [Baseline.md](Baseline.md) |
|  | Ciclo de vida del desarrollo de sistemas | [Baseline.md](Baseline.md) |
| 3 · Desarrollar y validar | Pruebas y evaluación del desarrollador | [Baseline.md](Baseline.md) |
|  | Principios de ingeniería de seguridad y privacidad | [Baseline.md](Baseline.md) |
|  | Configuración base | [Baseline.md](Baseline.md) |
|  | Gestión de configuración del desarrollador | [Baseline.md](Baseline.md) |
| 4 · Desplegar y aprobar | Control de cambios de configuración | [Baseline.md](Baseline.md) |
|  | Análisis de impacto | [Baseline.md](Baseline.md) |
|  | Respuesta al riesgo | [Baseline.md](Baseline.md) |
| 5 · Monitorear y revisar | Monitoreo continuo | [Baseline.md](Baseline.md) |
|  | Monitoreo del sistema | [Baseline.md](Baseline.md) |
|  | Evaluación de controles | [Baseline.md](Baseline.md) |

**Dominios de gobierno:** Datos de entrenamiento · brecha ISO 20-30 % · Ciclo de vida del modelo · brecha ISO 40-60 % · Transparencia · brecha ISO 20 % · Supervisión humana · brecha ISO 40 %

**Transparencia y supervisión:** [Aviso de privacidad](Baseline.md) · [Separación de funciones](Baseline.md) · [Acceso con privilegio mínimo](Baseline.md) · [Registro de eventos](Baseline.md) · [Revisión de registros de auditoría](Baseline.md)

**Patrones relacionados (clic para ver en el repositorio):** [Integración segura de IA](../../../Patrones.md) · [Seguridad de datos](../../../Patrones.md) · [Ciclo de desarrollo seguro](../../../Patrones.md) · [Gestión de riesgo de terceros](../../../Patrones.md) · [Métricas de seguridad](../../../Patrones.md) · [DevOps seguro](../../../Patrones.md)

</details>
<!-- /atlas:diagrama -->

Los límites son funcionales; si dos componentes comparten proceso o dominio de confianza, el despliegue debe explicitarlo.

## Flujos y detalles de datos

| Flujo | Origen / destino | Interfaz | Campos | Punto de validación |
|---|---|---|---|---|
| F01 | Caso de uso → Evaluación de riesgo | Registro de caso de uso | system_id, use_case, risk_tier | Evaluación de riesgo clasifica y evalúa impacto antes de desplegar |
| F02 | Evaluación → Desarrollo y datos | Expediente de aprobación | system_id, approval_gate, data_provenance | Puerta de aprobación verifica procedencia, consentimiento y pruebas |
| F03 | Producción → Monitoreo | Métricas y eventos de modelo | system_id, drift_score, fairness_metric | Monitoreo dispara revisión humana ante deriva o degradación |

Clasificación real por campo a establecer por el dueño. No copiar datos personales, datos de entrenamiento o evidencia completa al registro.

## Riesgos y amenazas

- Sesgo en datos de entrenamiento que produce salidas discriminatorias.
- Decisiones opacas en contextos regulados.
- Envenenamiento de datos de entrenamiento.
- Supervisión humana insuficiente en decisiones de alto impacto.
- Despliegue sin evaluación de impacto ni puerta de aprobación.
- Deriva de concepto que degrada exactitud y equidad.
- Tratamiento ilícito de datos personales.
- Incumplimiento regulatorio y daño social no evaluado.

## Controles y referencias

Patrones relacionados: SP-027 (Secure AI Integration), SP-013 (Data Security), SP-012 (Secure SDLC), SP-042 (Third Party Risk), SP-043 (Security Metrics), SP-028 (Secure DevOps).

Referencias: ISO/IEC 42001:2023, EU AI Act (Reglamento 2024/1689), NIST AI RMF (100-1), OECD AI Principles, NIST SP 800-218A, UK AI Safety Institute, IEEE 7010-2020. Correspondencia temática, no equivalencia ni cumplimiento certificado.

Fuente de la adaptación: [OSA SP-045](https://www.opensecurityarchitecture.org/patterns/sp-045/), licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Adopción

Adoptar contextualmente. No constituye aprobación ni obligación; cada adopción debe registrar alcance, responsable, evidencia y excepciones.

[Capacidad](../../README.md) · [Validación](Validacion.md) · [Baseline](Baseline.md)
