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
flowchart TB
 subgraph S1["Etapa 1 · Clasificar y evaluar riesgo"]
  direction TB
  E1["1 · Clasificar y evaluar riesgo"]
  E1 --> c1_1["Evaluación de riesgos"]
  E1 --> c1_2["Evaluación de impacto en privacidad"]
  E1 --> c1_3["Análisis de criticidad"]
 end
 subgraph S2["Etapa 2 · Gobernar datos de entrenamiento"]
  direction TB
  E2["2 · Gobernar datos de entrenamiento"]
  E2 --> c2_1["Validación de entradas"]
  E2 --> c2_2["Consentimiento"]
  E2 --> c2_3["Minimización de PII en pruebas y entrenamiento"]
  E2 --> c2_4["Ciclo de vida del desarrollo de sistemas"]
 end
 subgraph S3["Etapa 3 · Desarrollar y validar"]
  direction TB
  E3["3 · Desarrollar y validar"]
  E3 --> c3_1["Pruebas y evaluación del desarrollador"]
  E3 --> c3_2["Principios de ingeniería de seguridad y privacidad"]
  E3 --> c3_3["Configuración base"]
  E3 --> c3_4["Gestión de configuración del desarrollador"]
 end
 subgraph S4["Etapa 4 · Desplegar y aprobar"]
  direction TB
  E4["4 · Desplegar y aprobar"]
  E4 --> c4_1["Control de cambios de configuración"]
  E4 --> c4_2["Análisis de impacto"]
  E4 --> c4_3["Respuesta al riesgo"]
 end
 subgraph S5["Etapa 5 · Monitorear y revisar"]
  direction TB
  E5["5 · Monitorear y revisar"]
  E5 --> c5_1["Monitoreo continuo"]
  E5 --> c5_2["Monitoreo del sistema"]
  E5 --> c5_3["Evaluación de controles"]
 end
 E1 --> E2 --> E3 --> E4 --> E5
 E5 -. "mejorar" .-> E1
 subgraph G1["Dominios de gobierno"]
  direction LR
  g1_1["Datos de entrenamiento · brecha ISO 20-30 %"]
  g1_2["Ciclo de vida del modelo · brecha ISO 40-60 %"]
  g1_3["Transparencia · brecha ISO 20 %"]
  g1_4["Supervisión humana · brecha ISO 40 %"]
  g1_1 ~~~ g1_2 ~~~ g1_3 ~~~ g1_4
 end
 subgraph G2["Transparencia y supervisión"]
  direction LR
  g2_1["Aviso de privacidad"]
  g2_2["Separación de funciones"]
  g2_3["Acceso con privilegio mínimo"]
  g2_4["Registro de eventos"]
  g2_5["Revisión de registros de auditoría"]
  g2_1 ~~~ g2_2 ~~~ g2_3 ~~~ g2_4 ~~~ g2_5
 end
 subgraph G3["Patrones relacionados (clic para ver en el repositorio)"]
  direction LR
  g3_1["Integración segura de IA"]
  g3_2["Seguridad de datos"]
  g3_3["Ciclo de desarrollo seguro"]
  g3_4["Gestión de riesgo de terceros"]
  g3_5["Métricas de seguridad"]
  g3_6["DevOps seguro"]
  g3_1 ~~~ g3_2 ~~~ g3_3 ~~~ g3_4 ~~~ g3_5 ~~~ g3_6
 end
 E5 ~~~ G1 ~~~ G2 ~~~ G3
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
