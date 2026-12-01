# Gobernanza de IA y IA responsable

[Capacidad](../../README.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un esquema de proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de gobierno que involucra **Caso de uso de IA**, **Evaluación de riesgo y aprobación** y **Equipo de datos y desarrollo**. El control se ubica en la puerta de aprobación, antes de desplegar, y en el monitoreo posterior. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. Current / Target / GAP corporativos no establecidos.

Adaptación del patrón SP-045 de Open Security Architecture (CC BY-SA 4.0). Los textos del diagrama de referencia se conservan con traducción al español.

## Arquitectura y puntos de validación

El diagrama es Mermaid nativo y se renderiza en GitHub. Muestra las etapas, los controles relacionados (cada uno enlaza a sus parámetros en este repositorio) y los patrones relacionados (enlazan al catálogo interno). Es una vista esquemática y no reproduce la disposición del original de OSA.

```mermaid
flowchart TB
 subgraph S1["Etapa 1 · Clasificar y evaluar riesgo"]
  direction TB
  E1["1 · Clasificar y evaluar riesgo"]
  E1 --> a1["Evaluación de riesgos"]
  E1 --> a2["Evaluación de impacto en privacidad"]
  E1 --> a3["Análisis de criticidad"]
 end
 subgraph S2["Etapa 2 · Gobernar datos de entrenamiento"]
  direction TB
  E2["2 · Gobernar datos de entrenamiento"]
  E2 --> b1["Validación de entradas"]
  E2 --> b2["Consentimiento"]
  E2 --> b3["Minimización de PII en pruebas y entrenamiento"]
  E2 --> b4["Ciclo de vida del desarrollo de sistemas"]
 end
 subgraph S3["Etapa 3 · Desarrollar y validar"]
  direction TB
  E3["3 · Desarrollar y validar"]
  E3 --> c1["Pruebas y evaluación del desarrollador"]
  E3 --> c2["Principios de ingeniería de seguridad y privacidad"]
  E3 --> c3["Configuración base"]
  E3 --> c4["Gestión de configuración del desarrollador"]
 end
 subgraph S4["Etapa 4 · Desplegar y aprobar"]
  direction TB
  E4["4 · Desplegar y aprobar"]
  E4 --> d1["Control de cambios de configuración"]
  E4 --> d2["Análisis de impacto"]
  E4 --> d3["Respuesta al riesgo"]
 end
 subgraph S5["Etapa 5 · Monitorear y revisar"]
  direction TB
  E5["5 · Monitorear y revisar"]
  E5 --> e1["Monitoreo continuo"]
  E5 --> e2["Monitoreo del sistema"]
  E5 --> e3["Evaluación de controles"]
 end
 E1 --> E2 --> E3 --> E4 --> E5
 E5 -. "mejorar" .-> E1
 subgraph DOM["Dominios de gobierno"]
  direction TB
  D1["Datos de entrenamiento · brecha ISO 20-30 %"]
  D2["Ciclo de vida del modelo · brecha ISO 40-60 %"]
  D3["Transparencia · brecha ISO 20 %"]
  D4["Supervisión humana · brecha ISO 40 %"]
 end
 subgraph TRANS["Transparencia y supervisión"]
  direction LR
  t1["Aviso de privacidad"]
  t2["Separación de funciones"]
  t3["Acceso con privilegio mínimo"]
  t4["Registro de eventos"]
  t5["Revisión de registros de auditoría"]
  t1 ~~~ t2 ~~~ t3 ~~~ t4 ~~~ t5
 end
 subgraph REL["Patrones relacionados (clic para ver en el repositorio)"]
  direction LR
  p1["Integración segura de IA"]
  p2["Seguridad de datos"]
  p3["Ciclo de desarrollo seguro"]
  p4["Gestión de riesgo de terceros"]
  p5["Métricas de seguridad"]
  p6["DevOps seguro"]
  p1 ~~~ p2 ~~~ p3 ~~~ p4 ~~~ p5 ~~~ p6
 end
 E5 ~~~ DOM
 DOM ~~~ TRANS
 TRANS ~~~ REL
 click a1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click a2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click a3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click b1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click b2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click b3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click b4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click c1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click c2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click c3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click c4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click d1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click d2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click d3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click e1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click e2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click e3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click t1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click t2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click t3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click t4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click t5 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Gobierno%20de%20IA/Patrones/Gobernanza%20de%20IA%20y%20IA%20responsable/Baseline.md" "Ver parámetros de control en el repositorio" _blank
 click p1 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Ver catálogo de patrones en el repositorio" _blank
 click p2 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Ver catálogo de patrones en el repositorio" _blank
 click p3 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Ver catálogo de patrones en el repositorio" _blank
 click p4 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Ver catálogo de patrones en el repositorio" _blank
 click p5 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Ver catálogo de patrones en el repositorio" _blank
 click p6 "https://github.com/anicolas1985/atlas/blob/SAE-En-Construccion/10.%20Inteligencia%20Artificial/Patrones.md" "Ver catálogo de patrones en el repositorio" _blank
```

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
