# SP-042 · Gestión de riesgos de terceros

**Estado OSA:** Activo · **Título original:** Third Party Risk Management

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-042-third-party-risk-management.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-042/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-03 · Cadena de suministro y terceros](../../capacidades/CA-03/README.md) — Clasificación y evaluación de riesgo

## Descripción y guía de implementación (original en inglés)

Architecture pattern for managing security risk from third party vendors, service providers, and supply chain dependencies. Covers vendor security assessment (SOC 2 Type II, ISO 27001, penetration testing), risk tiering and classification, due diligence workflows, contract security requirements, continuous monitoring, fourth party (sub-processor) risk, incident notification obligations, exit planning, and cyber insurance verification. Addresses the structural challenge that most organisations now depend on hundreds of third parties, each representing an uncontrolled extension of the attack surface.

### description

Third party risk management (TPRM) is the discipline of identifying, assessing, monitoring, and mitigating security risks introduced by vendors, service providers, cloud platforms, software suppliers, and other external parties that have access to an organisation's data, systems, or networks.

The modern enterprise is a network of dependencies. A typical financial services organisation manages 500-1,000 third party relationships, of which 50-100 have access to sensitive data or critical systems. Each third party extends the organisation's attack surface beyond its direct control. The 2020 SolarWinds compromise, the 2023 MOVEit exploitation, and the 2024 CrowdStrike incident demonstrated that third party risk is not theoretical — it is the primary vector for systemic compromise.

TPRM programmes fail for predictable reasons. Assessment is treated as a point-in-time checkbox during procurement rather than continuous monitoring. Questionnaire-based assessments (SIG, CAIQ, VSA) measure policy documentation rather than operational security. Risk tiering is based on contract value rather than data sensitivity and system criticality. Fourth party risk (your vendor's vendors) is invisible. Exit planning is deferred until the relationship is already in crisis.

This pattern defines a risk-proportionate TPRM architecture that addresses these failures. It covers the full vendor lifecycle from initial classification through due diligence, onboarding, continuous monitoring, incident response, and exit. The architecture is designed to be proportionate — a Tier 1 critical vendor with access to customer PII requires SOC 2 Type II, penetration test results, and cyber insurance verification; a Tier 4 office supplies vendor requires a basic questionnaire. Applying the same process to every vendor is how TPRM programmes collapse under their own weight.

The pattern maps to NIST 800-53 supply chain risk management (SR family), system and services acquisition (SA family), and planning controls, with additional mappings to assessment and authorisation controls that govern the ongoing assurance process.

### keyControlAreas

    [
      "Third Party Classification and Risk Tiering (RA-03, PM-09, SR-02): Classify all third parties by data sensitivity (PII, financial, health, IP), system criticality (business-critical, important, standard), access type (network, data, physical, none), and substitutability (single source, limited market, commodity). Assign risk tiers: Tier 1 (critical — access to sensitive data or critical systems, hard to replace), Tier 2 (significant — access to internal systems or moderate data), Tier 3 (standard — limited access, easily replaceable), Tier 4 (minimal — no data access, commodity services). Each tier maps to a proportionate assessment depth and monitoring frequency. Maintain a complete third party inventory with owner, tier, contract expiry, and last assessment date.",
      "Due Diligence and Security Assessment (SA-04, SA-09, SR-05, SR-06): Tier 1 requires: SOC 2 Type II report (or ISO 27001 certificate with statement of applicability), annual penetration test results (application and infrastructure), evidence of vulnerability management programme, incident response plan, business continuity/disaster recovery test results, cyber insurance certificate of currency, and completed security questionnaire (SIG Lite or CAIQ). Tier 2 requires: SOC 2 Type II or ISO 27001 certificate, penetration test summary, and security questionnaire. Tier 3 requires: Self-attestation questionnaire and evidence of basic security controls. Tier 4 requires: Confirmation of standard terms only. Assess before onboarding and at intervals proportionate to tier (Tier 1 annually, Tier 2 every 18 months, Tier 3 every 2 years).",
      "Contract Security Requirements (SA-04, SA-09, PS-07): Embed security obligations in all vendor contracts proportionate to tier. Minimum clauses: data processing agreement (if personal data), security incident notification timeline (72 hours maximum for Tier 1, aligned with GDPR Article 33), right to audit (Tier 1 and 2), data return/destruction on termination, sub-processor notification and approval requirements, compliance with specified standards (SOC 2, ISO 27001, PCI DSS as applicable), insurance minimums, and liability allocation for security breaches. Use a standard security schedule that attaches to the commercial agreement rather than negotiating security terms ad-hoc per vendor.",
      "Continuous Monitoring and Reassessment (CA-07, RA-05, SR-06): Point-in-time assessment is necessary but insufficient. Implement continuous monitoring proportionate to tier: Tier 1 — real-time security rating monitoring (BitSight, SecurityScorecard, RiskRecon), SOC 2 Type II report refresh annually, automated alerts on rating changes, quarterly review meetings. Tier 2 — security rating monitoring, annual attestation refresh. Tier 3 — biennial questionnaire refresh. Monitor for: public breach disclosures, significant rating drops, regulatory actions, financial distress indicators, leadership changes in security function. Trigger reassessment when monitoring signals degrade below threshold.",
      "Fourth Party and Sub-Processor Risk (SR-03, SR-05, SA-09): Your vendor's vendors are your risk. Require Tier 1 vendors to disclose material sub-processors and notify before changes. Assess concentration risk — multiple critical vendors depending on the same cloud provider or infrastructure service creates correlated failure risk. Map critical fourth party dependencies: cloud hosting provider, identity provider, CDN, payment processor, key management service. Require contractual flow-down of security obligations to sub-processors. For SaaS vendors, assess whether they maintain SOC 2 coverage over their own sub-processor management.",
      "Incident Response and Notification (IR-06, IR-08, SA-09): Define incident notification requirements per tier. Tier 1: notification within 24 hours of confirmed incident affecting your data or services, with root cause analysis within 72 hours and remediation plan within 7 days. Tier 2: notification within 48 hours, RCA within 5 business days. Maintain pre-agreed incident communication channels and contacts (not just a generic support email). Include your third party incident playbook in your own IR plan — who to contact, escalation path, communication to your customers, regulatory notification obligations. Test third party incident scenarios in tabletop exercises.",
      "Access Management and Data Controls (AC-03, AC-06, SC-08, SC-28): Third party access to your systems must follow least privilege. Dedicated accounts (never shared credentials), MFA required, just-in-time access for maintenance windows, VPN or zero trust network access for remote connections. Segregate third party network access from internal employee access. Monitor and log all third party access with alerts on anomalous patterns. For data sharing: encrypt in transit (TLS 1.2+) and at rest, use dedicated secure transfer mechanisms (not email), apply data loss prevention controls, and maintain data flow inventories showing what data goes where.",
      "Cyber Insurance Verification (PM-09, SA-04): Require Tier 1 and Tier 2 vendors to maintain cyber insurance with coverage proportionate to the relationship risk. Verify: policy type (cyber liability, errors and omissions, professional indemnity), coverage limits (minimum aligned to potential exposure), policy currency (certificate of insurance annually), coverage scope (data breach response, business interruption, regulatory defence, third party liability). Note that cyber insurance is not a control — it is a risk transfer mechanism. It does not prevent incidents but ensures the vendor can fund response and remediation. A vendor without cyber insurance who suffers a major breach may not survive to fulfil their remediation obligations.",
      "Exit Planning and Data Return (CP-02, SA-04, SA-09): Plan exit before you need it. For Tier 1 vendors: document data return/destruction procedures, establish maximum data return timeline (30 days), verify data destruction certification, maintain alternative vendor shortlist, document migration runbook including data format and API compatibility. Test data portability before it becomes critical — extract a sample dataset and verify it imports to an alternative platform. For SaaS dependencies: ensure data export in standard formats (CSV, JSON, API), not proprietary. Contract should specify that the vendor will provide reasonable transition assistance at standard rates for a defined period after termination.",
      "TPRM Programme Governance (PM-09, PM-14, PL-02): Assign TPRM programme ownership — typically procurement or vendor management with security providing assessment and monitoring. Maintain TPRM policy defining tier criteria, assessment requirements per tier, exception process, and escalation path. Report TPRM metrics to leadership: total vendors by tier, percentage assessed within policy, overdue assessments, average vendor security rating trend, open remediation items, vendors with expired certifications. Conduct annual programme review including: tier classification accuracy, assessment process efficiency, monitoring effectiveness, and lessons from any third party incidents."
    ]

### assumptions

The organisation uses external vendors, cloud services, and third party software. A procurement or vendor management function exists. The organisation has data classification and system criticality definitions. Regulatory requirements mandate supply chain risk management (financial services, healthcare, government, critical infrastructure).

### typicalChallenges

Assessment fatigue — Tier 1 due diligence on every vendor regardless of risk. Questionnaire theatre — vendors provide policy documents that do not reflect operational reality. Point-in-time assessment treated as continuous assurance. Fourth party risk invisible because vendors will not disclose their sub-processors. Exit planning deferred because it implies the relationship will fail. TPRM team understaffed relative to vendor population (500+ vendors, 2-person team). Vendors resisting right-to-audit clauses. SOC 2 Type I presented as equivalent to Type II. Cyber insurance verification not part of standard onboarding. Shadow IT creating unmanaged third party relationships.

### indications

Any organisation using cloud services, SaaS platforms, or outsourced IT services. Regulated industries with explicit supply chain risk requirements (financial services under DORA/PRA SS2/21, healthcare under HIPAA, government under FISMA). Organisations processing personal data under GDPR (data processor obligations). Organisations that have experienced a third party security incident. Any entity whose customers ask for SOC 2 Type II reports or completed security questionnaires.

### contraIndications

Organisations with no external vendor dependencies (extremely rare). Very small teams where all services are built and operated internally with no cloud or SaaS usage.

### threatResistance

Addresses supply chain compromise by requiring security assessment before vendor onboarding and continuous monitoring during the relationship. Reduces fourth party concentration risk through sub-processor disclosure and dependency mapping. Ensures incident response capability through contractual notification obligations and tested playbooks. Provides financial resilience through cyber insurance verification. Enables clean exit through pre-planned data return and migration procedures.

## Amenazas y controles

### T-42-001 · Supply chain compromise — Attacker compromises a trusted vendor to gain access to the target organisation's systems, data, or network via the established trust relationship (SolarWinds, MOVEit, Kaseya model)



Controles: [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md), [SR-05 · Acquisition Strategies, Tools, and Methods](../../controles/SR/SR-05/README.md), [SR-06 · Supplier Assessments and Reviews](../../controles/SR/SR-06/README.md), [SA-09 · External System Services](../../controles/SA/SA-09/README.md)

### T-42-002 · Data breach via third party — Vendor with access to sensitive data suffers a breach, exposing the organisation's customer PII, financial data, or intellectual property through the vendor's compromised systems



Controles: [SA-09 · External System Services](../../controles/SA/SA-09/README.md), [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md), [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md)

### T-42-003 · Fourth party concentration failure — Multiple critical vendors depend on the same underlying infrastructure provider, creating correlated failure risk that is invisible at the direct vendor assessment level



Controles: [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md), [SR-05 · Acquisition Strategies, Tools, and Methods](../../controles/SR/SR-05/README.md), [CP-02 · Contingency Plan](../../controles/CP/CP-02/README.md)

### T-42-004 · Vendor insolvency or exit — Critical vendor ceases operations, enters administration, or terminates the relationship, leaving the organisation unable to access its own data or maintain business-critical services



Controles: [CP-02 · Contingency Plan](../../controles/CP/CP-02/README.md), [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md), [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md)

### T-42-005 · Questionnaire theatre — Vendor provides security assessment responses that describe policy intent rather than operational reality, creating false assurance that conceals material security weaknesses



Controles: [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [SR-06 · Supplier Assessments and Reviews](../../controles/SR/SR-06/README.md)

### T-42-006 · Shadow vendor relationships — Business units procure SaaS and cloud services outside the TPRM process, creating unassessed third party relationships with unknown data access and security posture



Controles: [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md), [SR-02 · Supply Chain Risk Management Plan](../../controles/SR/SR-02/README.md), [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md)

### T-42-007 · Delayed incident notification — Vendor suffers a security incident affecting the organisation's data but delays notification beyond regulatory timelines, preventing timely response and mandatory breach reporting



Controles: [IR-06 · Incident Reporting](../../controles/IR/IR-06/README.md), [IR-08 · Incident Response Plan](../../controles/IR/IR-08/README.md), [SA-09 · External System Services](../../controles/SA/SA-09/README.md)

### T-42-008 · Excessive third party access — Vendor maintains persistent privileged access beyond what is required for service delivery, expanding the attack surface and enabling lateral movement if the vendor is compromised



Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md)

### T-42-009 · Sub-processor change without notification — Vendor changes a material sub-processor (hosting provider, data processor) without notifying the organisation, introducing unassessed fourth party risk



Controles: [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md), [SR-05 · Acquisition Strategies, Tools, and Methods](../../controles/SR/SR-05/README.md), [SA-09 · External System Services](../../controles/SA/SA-09/README.md)

### T-42-010 · Data lock-in and portability failure — Vendor stores data in proprietary formats with no viable export mechanism, making exit impossible without data loss and creating permanent vendor dependency



Controles: [CP-02 · Contingency Plan](../../controles/CP/CP-02/README.md), [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md), [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md)

### T-42-011 · Regulatory non-compliance via vendor — Vendor fails to maintain required certifications or compliance standards (SOC 2, ISO 27001, PCI DSS), creating inherited non-compliance for the organisation



Controles: [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [SR-06 · Supplier Assessments and Reviews](../../controles/SR/SR-06/README.md), [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md)

### T-42-012 · Uninsured vendor liability — Vendor without adequate cyber insurance suffers a major incident but lacks financial capacity to fund breach response, notification, remediation, or compensatory damages



Controles: [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md), [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md), [SR-05 · Acquisition Strategies, Tools, and Methods](../../controles/SR/SR-05/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [SR-02 · Supply Chain Risk Management Plan](../../controles/SR/SR-02/README.md) | critical |  |
| [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md) | critical |  |
| [SR-05 · Acquisition Strategies, Tools, and Methods](../../controles/SR/SR-05/README.md) | critical |  |
| [SR-06 · Supplier Assessments and Reviews](../../controles/SR/SR-06/README.md) | critical |  |
| [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md) | critical |  |
| [SA-09 · External System Services](../../controles/SA/SA-09/README.md) | critical |  |
| [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md) | important |  |
| [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md) | important |  |
| [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md) | important |  |
| [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md) | important |  |
| [CP-02 · Contingency Plan](../../controles/CP/CP-02/README.md) | important |  |
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | important |  |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | important |  |
| [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md) | important |  |
| [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md) | important |  |
| [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md) | important |  |
| [IR-06 · Incident Reporting](../../controles/IR/IR-06/README.md) | important |  |
| [IR-08 · Incident Response Plan](../../controles/IR/IR-08/README.md) | important |  |
| [PS-07 · External Personnel Security](../../controles/PS/PS-07/README.md) | important |  |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | important |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | standard |  |
| [PL-02 · System Security and Privacy Plans](../../controles/PL/PL-02/README.md) | standard |  |
| [SR-04 · Provenance](../../controles/SR/SR-04/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Financial Services (DORA/PRA Compliance)

- Classify all ICT third party service providers per DORA Article 28 criticality criteria
- Register of information for all ICT services maintained and reported to supervisory authority
- Concentration risk analysis: identify critical functions supported by single cloud provider
- Exit strategies for critical ICT services tested annually, including data portability verification
- Subcontracting chain monitored: cloud provider changes trigger reassessment under PRA SS2/21

### Healthcare (HIPAA Business Associates)

- All vendors accessing PHI classified as business associates with executed BAAs
- SOC 2 Type II required for all Tier 1 business associates (EHR, claims processing, cloud hosting)
- Annual penetration test results reviewed for vendors processing PHI
- Breach notification clause: 24-hour notification for any PHI exposure, aligned with HIPAA Breach Notification Rule
- Data return verification on termination: certified destruction of all PHI within 30 days

### Enterprise SaaS Procurement

- Security assessment integrated into procurement workflow — no PO issued without completed TPRM checklist for tier
- Automated security rating monitoring for all Tier 1 and 2 vendors via SecurityScorecard/BitSight
- Standard security schedule appended to all vendor contracts, pre-approved by legal and security
- Quarterly review of Tier 1 vendors: security rating trend, open findings, certification currency
- Shadow SaaS discovery via CASB and expense report analysis — 40% of SaaS relationships found outside procurement

### Critical Infrastructure Operator

- OT vendor access managed through jump hosts with session recording and time-limited credentials
- Hardware and firmware supply chain verification for SCADA components and PLCs
- Vendor remote access via dedicated VPN with separate network segment — no lateral movement to corporate
- Cyber insurance minimum £10M for all Tier 1 vendors supporting operational technology
- Annual tabletop exercise simulating vendor compromise affecting safety-critical systems

### Developing Areas

- Continuous third-party monitoring is displacing point-in-time assessment as the primary assurance mechanism, but the methodology is immature. External security rating services (BitSight, SecurityScorecard) provide observable signals but measure only internet-facing posture -- they cannot assess internal controls, incident response capability, or data handling practices. The gap between what continuous monitoring can see (exposed services, certificate hygiene, DNS configuration) and what matters (access controls, encryption, backup integrity) means ratings are directional indicators, not definitive risk measures.
- Nth-party (sub-contractor) risk visibility is the most significant blind spot in TPRM programmes. DORA and PRA SS2/21 mandate sub-processor visibility for critical ICT services, but practical enforcement is limited. Most Tier 1 vendors resist disclosing their full sub-processor chain, and the concentration risk from multiple critical vendors depending on the same cloud provider (AWS, Azure, GCP) or infrastructure service remains difficult to map and nearly impossible to mitigate without architectural diversity that increases cost and complexity.
- AI-assisted vendor risk assessment is emerging as a response to the scale problem -- hundreds of vendors requiring assessment with limited analyst capacity. LLM-powered tools can parse SOC 2 reports, extract control findings, compare against organisational requirements, and generate risk summaries, reducing initial assessment time by an estimated 60-70%. However, the accuracy of automated assessment is unvalidated at scale, and the risk of hallucinated compliance findings in AI-generated assessments creates a new category of assessment error.
- Software supply chain transparency through vendor-provided SBOMs is a regulatory requirement in progress (EU Cyber Resilience Act, US Executive Order 14028) but practical adoption is minimal. Fewer than 10% of commercial software vendors provide machine-readable SBOMs with their products, and those that do often deliver incomplete or inaccurate bills of materials. The tooling to consume, validate, and act on vendor SBOMs -- matching components to known vulnerabilities, detecting licence conflicts, verifying provenance -- is available but not integrated into standard TPRM workflows.
- Concentration risk measurement is gaining regulatory attention but lacks standardised methodology. Regulators want to know what happens if a major cloud provider or critical SaaS platform suffers a prolonged outage, but measuring concentration requires mapping dependency chains across hundreds of vendors, identifying single points of failure, and modelling correlated failure scenarios. No commercial TPRM platform provides automated concentration risk analysis, leaving organisations to build ad-hoc dependency maps that are outdated within months.

## Patrones relacionados

- [SP-034 · Ciberresiliencia](../SP-034/README.md) · 
- [SP-036 · Respuesta a incidentes](../SP-036/README.md) · 
- [SP-029 · Arquitectura Zero Trust](../SP-029/README.md) · 
- [SP-028 · Pipeline DevOps seguro](../SP-028/README.md) · 

## Referencias originales

- [NIST SP 800-161r1 — Cybersecurity Supply Chain Risk Management Practices](https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final) — Comprehensive C-SCRM guidance integrating supply chain risk into enterprise risk management.
- [DORA — Digital Operational Resilience Act (EU Regulation 2022/2554)](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32022R2554) — EU regulation mandating ICT third party risk management for financial entities. Articles 28-30 cover third party risk, Article 31 covers the oversight framework.
- [PRA SS2/21 — Outsourcing and Third Party Risk Management](https://www.bankofengland.co.uk/prudential-regulation/publication/2021/march/outsourcing-and-third-party-risk-management-ss) — UK PRA supervisory statement for banks, insurers, and PRA-designated investment firms on outsourcing and third party arrangements.
- [ISO 27036 — Information Security for Supplier Relationships](https://www.iso.org/standard/82905.html) — Four-part standard covering supplier relationship security: overview, requirements, ICT supply chain, and cloud services.
- [SIG (Standardized Information Gathering) Questionnaire](https://sharedassessments.org/sig/) — Industry-standard vendor security questionnaire maintained by Shared Assessments. SIG Core (full) and SIG Lite (abbreviated) versions.
- [CAIQ (Consensus Assessments Initiative Questionnaire) v4](https://cloudsecurityalliance.org/artifacts/cloud-controls-matrix-v4) — Cloud Security Alliance questionnaire for cloud service provider assessment. Maps to CCM v4 controls.
- [SOC 2 Type II — Trust Services Criteria](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2) — AICPA attestation report covering security, availability, processing integrity, confidentiality, and privacy over a period of operation (typically 12 months).
- [NIST CSF 2.0 — Supply Chain Risk Management Category (GV.SC)](https://www.nist.gov/cyberframework) — CSF 2.0 elevates supply chain risk management to a dedicated category under Govern, with 10 subcategories.
- [BitSight / SecurityScorecard — Security Rating Services](https://www.bitsight.com/) — External security rating platforms providing continuous monitoring of third party security posture based on observable internet-facing signals.
- [UK NCSC Supply Chain Security Guidance](https://www.ncsc.gov.uk/collection/supply-chain-security) — UK National Cyber Security Centre guidance on assessing and managing supply chain risk, including 12 principles for supply chain security.

## Extensión interna ATLAS

- [Dominio devsecops-y-git](../../../devsecops-y-git/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-042/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
