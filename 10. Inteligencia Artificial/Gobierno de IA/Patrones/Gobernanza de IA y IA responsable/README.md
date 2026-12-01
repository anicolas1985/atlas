# Gobernanza de IA y IA responsable

[Capacidad](../../README.md) · [Configuración y baseline](Baseline.md) · [Validación](Validacion.md) · [Modelo de flujos](contrato.json)

> Patrón de referencia propuesto, no validado ni adoptado como arquitectura corporativa. Todos los identificadores, valores, fechas y datos son sintéticos. Los contratos son ilustrativos; no equivalen a un esquema de proveedor.

## Aplicabilidad y decisiones de diseño

Escenario de gobierno que involucra **Caso de uso de IA**, **Evaluación de riesgo y aprobación** y **Equipo de datos y desarrollo**. El control se ubica en la puerta de aprobación, antes de desplegar, y en el monitoreo posterior. Si el escenario no presenta estos límites, adaptar el patrón sin transferir confianza implícita. Current / Target / GAP corporativos no establecidos.

Adaptación del patrón SP-045 de Open Security Architecture (CC BY-SA 4.0). Los textos del diagrama de referencia se conservan con traducción al español.

## Arquitectura y puntos de validación

El diagrama es Mermaid nativo: se renderiza en GitHub sin archivos adicionales. Es una vista esquemática y no reproduce la disposición del original de OSA.

```mermaid
flowchart TB
 TOP["AI GOVERNANCE AND RESPONSIBLE AI — MANAGEMENT SYSTEM"]:::bar
 subgraph ROW["Diagrama"]
  direction LR
  subgraph C1["AI GOVERNANCE LIFECYCLE"]
   direction TB
   S1["1 · Classify &amp; Risk Assess<br/>AI system risk tier (EU AI Act)<br/>Impact assessment: rights, society, environment<br/>RA-03 · RA-08 · RA-09"]:::stage
   S2["2 · Govern Training Data<br/>Provenance, quality, bias assessment<br/>Consent, PII minimisation, labelling QA<br/>SI-10 · PT-04 · PM-25 · SA-03"]:::stage
   S3["3 · Develop &amp; Validate<br/>Bias testing, fairness metrics, robustness<br/>Explainability, version control, baselines<br/>SA-11 · SA-08 · CM-02 · SA-10"]:::stage
   S4["4 · Deploy &amp; Approve<br/>Approval gate, conformity assessment, docs<br/>CM-03 · CM-04 · RA-07"]:::stage
   S5["5 · Monitor &amp; Review<br/>Drift detection, fairness metrics, AIMS audit<br/>CA-07 · SI-04 · CA-02"]:::stage
   S1 --> S2 --> S3 --> S4 --> S5
   S5 -. "IMPROVE" .-> S1
  end
  subgraph C2["GOVERNANCE DOMAINS"]
   direction TB
   ISO["ISO/IEC 42001:2023 AI MANAGEMENT SYSTEM<br/>37 clauses · NIST 800-53 baseline = 53% coverage"]:::iso
   subgraph G1["fila 1"]
    direction LR
    TD["TRAINING DATA<br/>Provenance · Quality · Bias · Labelling · Consent<br/>ISO gap: 20-30%"]:::dom
    ML["MODEL LIFECYCLE<br/>Develop · Validate · Deploy · Version · Retire · Baseline<br/>ISO gap: 40-60%"]:::dom
   end
   subgraph G2["fila 2"]
    direction LR
    TR["TRANSPARENCY<br/>Explainability · Disclosure · Contestability · Audit trails<br/>ISO gap: 20%"]:::dom
    HO["HUMAN OVERSIGHT<br/>Autonomy spectrum · Override · Escalation · Review<br/>ISO gap: 40%"]:::dom
   end
   subgraph G3["fila 3"]
    direction LR
    IA["IMPACT ASSESSMENT<br/>Rights · Society · Environment · Conformity · EU AI Act"]:::dom
    AM["AI MONITORING<br/>Concept drift · Fairness metrics · Accuracy · Anomaly detection"]:::dom
   end
   PD["PRIVACY &amp; DATA PROTECTION<br/>Lawful basis · Purpose limitation · PII minimisation · Consent"]:::dom
   ISO ~~~ G1 ~~~ G2 ~~~ G3 ~~~ PD
  end
  subgraph C3["KEY THREATS"]
   direction TB
   T1["T-AIG-001 · Training data bias<br/>Discriminatory outputs across protected groups"]:::crit
   T2["T-AIG-002 · Opaque AI decisions<br/>No explainability in regulated contexts"]:::crit
   T3["T-AIG-003 · Training data poisoning<br/>Corrupted model behaviour at scale"]:::crit
   T4["T-AIG-009 · Insufficient human oversight<br/>High-risk autonomous decisions unchecked"]:::crit
   T5["T-AIG-004 · Uncontrolled deployment<br/>No impact assessment or approval gate"]:::mod
   T6["T-AIG-005 · Concept drift<br/>Degrading accuracy and fairness over time"]:::mod
   T7["T-AIG-006 · Unlawful data processing<br/>Training on PII without consent or basis"]:::mod
   T8["T-AIG-011 · Regulatory non-compliance<br/>EU AI Act or equivalent legislation breach"]:::low
   T9["T-AIG-012 · Unassessed societal harm<br/>AI deployed without impact assessment"]:::low
   T1 ~~~ T2 ~~~ T3 ~~~ T4 ~~~ T5 ~~~ T6 ~~~ T7 ~~~ T8 ~~~ T9
  end
  C1 ~~~ C2 ~~~ C3
 end
 CTL["PM-09 · PM-28 · PM-32 | PL-02 · PM-14 | AC-05 · AC-06 · PS-06 | AT-02 · AT-03 | AU-02 · AU-12"]:::ctl
 REL["RELATED PATTERNS &amp; KEY REFERENCES<br/>SP-027 Secure AI Integration · SP-013 Data Security · SP-012 Secure SDLC · SP-042 Third Party Risk · SP-043 Security Metrics · SP-028 Secure DevOps"]:::rel
 REF["ISO/IEC 42001:2023 · EU AI Act (2024/1689) · NIST AI RMF (100-1) · OECD AI Principles · NIST SP 800-218A · UK AI Safety Institute · IEEE 7010-2020"]:::ref
 TOP ~~~ CTL
 CTL ~~~ ROW
 ROW ~~~ REL
 REL ~~~ REF

 classDef bar fill:#00171F,stroke:#00171F,color:#ffffff,font-weight:bold
 classDef ctl fill:#e0f2fe,stroke:#007EA7,color:#003459
 classDef stage fill:#003459,stroke:#003459,color:#ffffff
 classDef iso fill:#003459,stroke:#003459,color:#00A8E8
 classDef dom fill:#ffffff,stroke:#00A8E8,color:#003459
 classDef crit fill:#fde8e8,stroke:#00A8E8,color:#7a1010
 classDef mod fill:#fff7e6,stroke:#f59e0b,color:#7a3e05
 classDef low fill:#ecfdf5,stroke:#22c55e,color:#14532d
 classDef rel fill:#ffffff,stroke:#00A8E8,color:#003459
 classDef ref fill:#e0f2fe,stroke:#007EA7,color:#003459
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
