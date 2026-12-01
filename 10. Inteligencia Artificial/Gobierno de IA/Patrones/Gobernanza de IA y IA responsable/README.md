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
flowchart LR
  E1["1 · Clasificar y evaluar riesgo<br/>3 controles"]:::etapa
  E2["2 · Gobernar datos de entrenamiento<br/>4 controles"]:::etapa
  E3["3 · Desarrollar y validar<br/>4 controles"]:::etapa
  E4["4 · Desplegar y aprobar<br/>3 controles"]:::etapa
  E5["5 · Monitorear y revisar<br/>3 controles"]:::etapa
  E1 --> E2 --> E3 --> E4 --> E5
  E5 -. "mejorar" .-> E1
  classDef etapa fill:#e0f2fe,stroke:#007EA7,color:#003459,stroke-width:1.5px
```

_Leyenda: la flecha continua marca la secuencia entre etapas; la punteada, «mejorar» (mejora continua)._

**Controles y dónde se definen o se prueban** (enlaces relativos, válidos en cualquier vista):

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
