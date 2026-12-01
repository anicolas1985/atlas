# Gobernanza de IA y IA responsable

[Capacidad](../../README.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un esquema de proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de gobierno que involucra **Caso de uso de IA**, **Evaluación de riesgo y aprobación** y **Equipo de datos y desarrollo**. El control se ubica en la puerta de aprobación, antes de desplegar, y en el monitoreo posterior. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. Current / Target / GAP corporativos no establecidos.

Adaptación del patrón SP-045 de Open Security Architecture (CC BY-SA 4.0). Los textos del diagrama de referencia se conservan con traducción al español.

## Arquitectura y puntos de validación

![Gobernanza de IA y IA responsable](diagrama.svg)

Vista esquemática del flujo:

El diagrama de referencia es `diagrama.svg`, generado desde `fuente/sp045_spec.json` con `fuente/render.py`. El bloque Mermaid es una vista esquemática de flujo y no reproduce la disposición del original.

```mermaid
flowchart TB
 subgraph Ciclo["Ciclo de gobierno"]
  direction LR
  S1["1 · Clasificar y evaluar riesgo"] --> S2["2 · Gobernar datos de entrenamiento"]
  S2 --> S3["3 · Desarrollar y validar"]
  S3 --> S4["4 · Desplegar y aprobar"]
  S4 --> S5["5 · Monitorear y revisar"]
  S5 -. "mejorar" .-> S1
 end
 subgraph Dominios["Dominios de gobierno"]
  direction LR
  D1["Procedencia y calidad de datos"]
  D2["Ciclo de vida del modelo"]
  D3["Transparencia y supervisión humana"]
  D4["Evaluación de impacto y monitoreo"]
 end
 S1 -.- D4
 S2 -.- D1
 S3 -.- D2
 S4 -.- D3
 S5 -.- D4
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
