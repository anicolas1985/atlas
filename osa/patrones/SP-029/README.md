# SP-029 · Arquitectura Zero Trust

**Estado OSA:** Activo · **Título original:** Zero Trust Architecture

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-029-zero-trust-architecture.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-029/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-06 · Redes e infraestructura](../../capacidades/CA-06/README.md) — Plataforma ZTNA y motor de políticas

## Descripción y guía de implementación (original en inglés)

Enterprise security architecture pattern that eliminates implicit trust, enforcing continuous verification of every user, device, and workload before granting access to any resource. Maps 51 NIST 800-53 controls to the five zero trust pillars: identity, device, network, application, and data.

### description

In a zero trust architecture, a policy decision point judges every access request on identity, device posture, context and risk, and policy enforcement points carry out its decision. OSA's SP-029 pattern lays out these components across the five zero trust pillars, with 51 NIST SP 800-53 controls, following NIST SP 800-207.



Zero Trust Architecture (ZTA) is a security model that assumes no user, device, or network segment is inherently trustworthy. Every access request is evaluated against identity, device posture, context, and risk signals before a policy decision is made. This pattern defines the architectural components, control mappings, and trust evaluation flows required to implement zero trust at enterprise scale.



Traditional perimeter-based security -- firewalls at the edge, trusted internal networks, VPN tunnels for remote access -- fails when attackers breach the perimeter or when insiders act maliciously. Once inside the trusted zone, lateral movement is trivial. Zero trust eliminates this architectural weakness by treating every access request as if it originates from an untrusted network.



The architecture centres on three core components: a Policy Decision Point (PDP) that evaluates access requests against policy, a Policy Enforcement Point (PEP) that gates access to every resource, and a Trust Engine that continuously computes trust scores from identity, device, behaviour, and threat intelligence signals. These components work together to enforce the principle of least privilege dynamically, adapting access decisions in real-time as context changes.



Four maturity levels provide a pragmatic adoption path: Enhanced Identity (MFA everywhere, SSO consolidation), Microsegmented Network (east-west controls, software-defined perimeters), Context-Aware Access (continuous authentication, risk-adaptive policies), and Full Zero Trust (automated enforcement, real-time trust scoring, self-healing responses). Most organisations are between levels one and two today.

### keyControlAreas

    [
      "Identity Verification and Continuous Authentication (IA-02, IA-04, IA-05, IA-08, IA-12): Identity is the foundation of zero trust -- the new perimeter. IA-02 mandates multi-factor authentication for all users accessing any resource, eliminating single-factor password-only access that enables credential stuffing and phishing attacks. IA-04 manages identifier lifecycle including provisioning, de-provisioning, and preventing reuse of stale identities. IA-05 governs authenticator management: credential strength, rotation, and protection against compromise. IA-08 extends identity verification to non-organisational users -- contractors, partners, federated identities -- ensuring external access decisions are made with the same rigour as internal ones. IA-12 provides identity proofing, establishing that the person behind the credential is who they claim to be. Implementation requires consolidating identity providers, deploying phishing-resistant MFA (FIDO2/WebAuthn), and implementing continuous session re-evaluation rather than authenticate-once-trust-forever.",
      "Access Control and Least Privilege Enforcement (AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-17, AC-20): Access control in zero trust is dynamic, context-aware, and enforced at every resource boundary. AC-02 manages accounts across their lifecycle with automated provisioning and just-in-time access. AC-03 enforces access based on policy -- not network location -- using attributes including identity, device posture, time, geolocation, and risk score. AC-04 controls information flow between security domains, preventing data movement that violates policy even when the user has legitimate access to both endpoints. AC-05 separates duties to prevent single-actor compromise of critical workflows. AC-06 enforces least privilege: users and services receive only the minimum access required for the current task, with privileges revoked immediately when no longer needed. AC-07 limits failed access attempts, feeding signals to the trust engine. AC-17 governs remote access -- in zero trust, all access is treated as remote, eliminating the privileged-internal-network assumption. AC-20 controls access from external systems and BYOD devices.",
      "Network Segmentation and Microsegmentation (SC-07, SC-32, AC-04, SC-08, SC-39): Network controls in zero trust shift from perimeter firewalls to fine-grained microsegmentation. SC-07 enforces boundary protection at every trust boundary -- not just the network edge but between every workload, service, and data store. SC-32 creates system partitions that isolate components by function, sensitivity, and trust level. AC-04 controls information flow at the network layer, enforcing east-west traffic policies that prevent lateral movement even after a workload is compromised. SC-08 mandates encryption of all data in transit -- zero trust assumes the network is hostile, so TLS/mTLS is required for all communications including internal traffic. SC-39 provides process isolation, ensuring that compromised processes cannot access resources belonging to other trust domains. Implementation typically uses software-defined networking, service mesh (mTLS between services), and identity-aware proxies that replace traditional VPN concentrators.",
      "Continuous Monitoring, Analytics, and Trust Scoring (SI-04, AU-02, AU-03, AU-06, AU-12, CA-07): Zero trust requires continuous visibility into all access patterns, device behaviour, and network flows. SI-04 provides real-time monitoring of systems for anomalous behaviour that may indicate compromise -- unusual access patterns, impossible travel, privilege escalation attempts. AU-02 defines auditable events: every access decision, policy evaluation, authentication event, and trust score change must be logged. AU-03 specifies record content: who, what, when, where, from which device, with what trust score, and what decision was made. AU-06 analyses audit records to detect patterns that indicate advanced persistent threats, credential compromise, or insider threat. AU-12 generates audit records at policy decision and enforcement points. CA-07 provides continuous monitoring that feeds the trust engine, enabling real-time policy adaptation. The trust engine aggregates signals from identity providers, EDR, SIEM, threat intelligence, and device management to compute dynamic trust scores that drive access decisions.",
      "Device Trust and Endpoint Posture (CM-02, CM-06, CM-08, SI-07, CM-03): Device posture is a critical input to every access decision. CM-02 establishes baseline configurations that define a healthy endpoint: patched OS, active EDR, encrypted disk, no jailbreak/root. CM-06 enforces security configuration settings and validates them continuously -- not just at enrollment but at every access request. CM-08 maintains a real-time inventory of all devices, their ownership, compliance status, and last-seen posture. SI-07 verifies software and firmware integrity, detecting tampering that could indicate rootkit installation or supply chain compromise. CM-03 controls configuration changes, ensuring that devices that drift from baseline have their trust score reduced and access restricted until remediation. Unmanaged and non-compliant devices receive limited or no access -- they can reach a remediation portal but nothing else.",
      "Data Protection and Classification (SC-13, SC-28, MP-02, AC-21, SI-12): Data is what zero trust ultimately protects. SC-13 mandates approved cryptographic mechanisms for protecting data at rest and in transit -- in a zero trust model, encryption is non-negotiable because no network segment is trusted. SC-28 protects data at rest with encryption keyed to the data classification and access policy. MP-02 restricts access to digital media containing sensitive data. AC-21 enables controlled information sharing between authorised parties while enforcing classification-based policy -- users can share within policy but the system prevents sharing that violates data governance rules. SI-12 governs information management and retention, ensuring data lifecycle controls are enforced regardless of where data resides. Implementation requires data classification (at minimum: public, internal, confidential, restricted), encryption everywhere, and DLP integration at policy enforcement points.",
      "Policy Decision and Enforcement Architecture (AC-01, PL-02, PM-14, CA-02, SA-08): The policy engine is the brain of zero trust. AC-01 defines access control policy that governs all decisions -- this policy must be machine-readable, version-controlled, and continuously audited. PL-02 establishes the security architecture plan including trust boundaries, PDP/PEP placement, and integration patterns. PM-14 implements a continuous monitoring programme that tests and validates policy effectiveness. CA-02 provides security assessments of the zero trust architecture itself, ensuring that policy decisions are correct and enforcement points cannot be bypassed. SA-08 mandates security engineering principles in the design of PDP/PEP components: fail-closed design, separation of policy from enforcement, and resilience against single points of failure. The PDP evaluates each request against identity, device, context, and data sensitivity to produce an allow/deny/step-up decision. The PEP enforces that decision as close to the resource as possible.",
      "Incident Response and Automated Containment (IR-04, IR-05, IR-06, IR-08, SC-07): Zero trust transforms incident response from manual containment to automated, policy-driven isolation. IR-04 handles incidents by automatically adjusting trust scores and access policies -- a compromised credential triggers immediate session revocation and re-authentication across all active sessions. IR-05 provides continuous incident monitoring through the trust engine, which correlates anomalous signals across identity, network, and endpoint telemetry. IR-06 automates incident reporting to SOC analysts with full context: the access decision chain, trust score history, and correlated events. IR-08 defines incident response plans specific to zero trust failure modes: PDP compromise, PEP bypass, trust engine poisoning, and identity provider breach. SC-07 enables dynamic boundary reconfiguration during incidents -- microsegmentation policies can be tightened in real-time to contain blast radius without manual firewall rule changes."
    ]

### assumptions

The organisation has consolidated identity providers to a manageable number (ideally one primary IdP with federation). Network infrastructure supports software-defined segmentation (not solely hardware-based ACLs). Endpoint management capability exists for corporate devices (MDM/UEM). Applications support modern authentication protocols (OAuth 2.0, OIDC, SAML). The organisation has defined data classification policies. Security operations capability exists to monitor and respond to trust engine signals. Executive sponsorship exists for the cultural shift from trusted-network to verify-everything.

### typicalChallenges

Legacy applications that require network-level trust and cannot support modern authentication protocols are the primary blocker -- they require application proxies or gateway translation layers. The cultural shift from 'inside the firewall means trusted' to 'verify everything' faces resistance from users accustomed to frictionless internal access. VPN replacement is politically difficult when remote access 'just works' for users. Microsegmentation at scale generates enormous policy complexity -- without automation, rule sets become unmanageable. Device diversity (corporate, BYOD, contractor, IoT) makes uniform posture enforcement impractical; tiered access models add design complexity. Trust engine tuning requires balancing security (low trust thresholds) against usability (constant re-authentication prompts). Cost of deployment is front-loaded while benefits accrue gradually, making business case justification difficult. Multi-cloud and hybrid environments complicate consistent policy enforcement across trust boundaries.

### indications

This pattern applies to any enterprise that has moved beyond the assumption that internal networks are safe. It is particularly relevant for organisations with significant remote or hybrid workforces, cloud-first or multi-cloud strategies, high-value data requiring granular access control, regulatory requirements for continuous monitoring and least privilege, a history of lateral movement in security incidents, merger or acquisition activity creating heterogeneous network environments, or contractor and third-party access that extends beyond the traditional perimeter.

### contraIndications

This pattern may be premature for organisations that lack basic security hygiene: if you do not have centralised identity management, asset inventory, or patch management, zero trust adds complexity without a foundation to build on. Air-gapped environments with strict physical access controls may derive limited benefit from the network-assumes-hostile model. Very small organisations (under 50 users) with simple network topologies may find the architectural overhead disproportionate to the risk reduction. Operational technology (OT) and industrial control systems often cannot support continuous authentication and may require purpose-built patterns (see SP-023).

### threatResistance

Zero Trust Architecture addresses the full spectrum of post-perimeter threats. Lateral movement after initial compromise is contained by microsegmentation and per-resource authentication (SC-07, SC-32, AC-03). Credential theft and replay attacks are mitigated by continuous authentication, short-lived tokens, and phishing-resistant MFA (IA-02, IA-05, SC-08). Insider threats are detected through behavioural analytics and anomaly detection in the trust engine (SI-04, AU-06). Privilege escalation is prevented by dynamic least privilege and just-in-time access (AC-06, AC-02). Man-in-the-middle attacks on internal networks are eliminated by mandatory mTLS for all communications (SC-08). Compromised endpoints are contained by continuous posture assessment that revokes access when devices drift from baseline (CM-02, CM-06). Data exfiltration through trusted channels is prevented by information flow enforcement and DLP at policy enforcement points (AC-04, AC-21). Session hijacking is mitigated by continuous session validation and context-aware re-authentication (AC-12, IA-02). API abuse is controlled by per-request authorisation at the PEP layer (AC-03, AC-04). Trust boundary bypass attempts are detected by monitoring PDP/PEP integrity and policy consistency checks (CA-07, SI-07).

## Amenazas y controles

### T-ZTA-001 · Lateral movement after perimeter breach



Controles: [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SC-32 · System Partitioning](../../controles/SC/SC-32/README.md), [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md)

### T-ZTA-002 · Credential theft and replay attacks



Controles: [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md), [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md), [AC-12 · Session Termination](../../controles/AC/AC-12/README.md)

### T-ZTA-003 · Insider threat and compromised trusted user



Controles: [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md), [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md)

### T-ZTA-004 · Privilege escalation via over-provisioned access



Controles: [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [AC-02 · Account Management](../../controles/AC/AC-02/README.md), [CM-05 · Access Restrictions for Change](../../controles/CM/CM-05/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

### T-ZTA-005 · Man-in-the-middle on internal network



Controles: [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md), [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md), [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md), [IA-08 · Identification and Authentication (Non-organizational Users)](../../controles/IA/IA-08/README.md)

### T-ZTA-006 · Compromised endpoint accessing sensitive resources



Controles: [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [CM-06 · Configuration Settings](../../controles/CM/CM-06/README.md), [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md), [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md)

### T-ZTA-007 · Session hijacking and token theft



Controles: [AC-12 · Session Termination](../../controles/AC/AC-12/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-ZTA-008 · Data exfiltration through authorised channels



Controles: [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [AC-21 · Information Sharing](../../controles/AC/AC-21/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md)

### T-ZTA-009 · Trust engine poisoning via manipulated signals



Controles: [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md), [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md)

### T-ZTA-010 · Policy enforcement point bypass



Controles: [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md), [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-ZTA-011 · Identity provider compromise



Controles: [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md), [IA-12 · Identity Proofing](../../controles/IA/IA-12/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md)

### T-ZTA-012 · Shadow IT circumventing zero trust controls



Controles: [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [AC-20 · Use of External Systems](../../controles/AC/AC-20/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-01 · Policy and Procedures](../../controles/AC/AC-01/README.md) | critical |  |
| [AC-02 · Account Management](../../controles/AC/AC-02/README.md) | critical |  |
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | critical |  |
| [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md) | critical |  |
| [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md) | important |  |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | critical |  |
| [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md) | standard |  |
| [AC-12 · Session Termination](../../controles/AC/AC-12/README.md) | important |  |
| [AC-17 · Remote Access](../../controles/AC/AC-17/README.md) | important |  |
| [AC-20 · Use of External Systems](../../controles/AC/AC-20/README.md) | important |  |
| [AC-21 · Information Sharing](../../controles/AC/AC-21/README.md) | important |  |
| [AT-01 · Policy and Procedures](../../controles/AT/AT-01/README.md) | standard |  |
| [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md) | standard |  |
| [AT-03 · Role-based Training](../../controles/AT/AT-03/README.md) | standard |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | critical |  |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | important |  |
| [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md) | critical |  |
| [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md) | important |  |
| [AU-12 · Audit Record Generation](../../controles/AU/AU-12/README.md) | important |  |
| [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md) | important |  |
| [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md) | critical |  |
| [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md) | important |  |
| [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md) | standard |  |
| [CM-05 · Access Restrictions for Change](../../controles/CM/CM-05/README.md) | important |  |
| [CM-06 · Configuration Settings](../../controles/CM/CM-06/README.md) | important |  |
| [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md) | important |  |
| [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md) | critical |  |
| [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md) | important |  |
| [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md) | critical |  |
| [IA-08 · Identification and Authentication (Non-organizational Users)](../../controles/IA/IA-08/README.md) | important |  |
| [IA-12 · Identity Proofing](../../controles/IA/IA-12/README.md) | important |  |
| [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md) | important |  |
| [IR-05 · Incident Monitoring](../../controles/IR/IR-05/README.md) | important |  |
| [IR-06 · Incident Reporting](../../controles/IR/IR-06/README.md) | standard |  |
| [IR-08 · Incident Response Plan](../../controles/IR/IR-08/README.md) | standard |  |
| [MP-02 · Media Access](../../controles/MP/MP-02/README.md) | standard |  |
| [PL-02 · System Security and Privacy Plans](../../controles/PL/PL-02/README.md) | important |  |
| [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md) | important |  |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | important |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | important |  |
| [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md) | important |  |
| [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md) | critical |  |
| [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md) | critical |  |
| [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md) | important |  |
| [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md) | important |  |
| [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md) | important |  |
| [SC-32 · System Partitioning](../../controles/SC/SC-32/README.md) | critical |  |
| [SC-39 · Process Isolation](../../controles/SC/SC-39/README.md) | standard |  |
| [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md) | critical |  |
| [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md) | important |  |
| [SI-12 · Information Management and Retention](../../controles/SI/SI-12/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Enhanced Identity (Level 1)

- Deploy MFA for all user access to SaaS applications and internal portals
- Consolidate identity providers to single OIDC/SAML IdP with conditional access policies
- Replace password-only VPN with certificate-based or FIDO2 authentication
- Implement automated account lifecycle: joiner-mover-leaver provisioning via HR integration

### Microsegmented Network (Level 2)

- Deploy service mesh with mTLS between all microservices in Kubernetes clusters
- Replace flat internal network with software-defined segments per application tier
- Implement identity-aware proxy (BeyondCorp model) replacing traditional VPN
- Enforce east-west traffic policies: database servers accept connections only from authorised application servers

### Context-Aware Access (Level 3)

- Risk-adaptive authentication: step-up to biometric when accessing financial data from new device
- Device posture gates: block access to source code repositories from unmanaged or non-compliant endpoints
- Geolocation and impossible travel detection: flag and challenge access from anomalous locations
- Just-in-time privileged access: admin credentials issued for 4-hour windows with mandatory re-approval

### Full Zero Trust (Level 4)

- Real-time trust scoring: continuous computation from identity, device, network, and threat intelligence signals
- Automated containment: compromised credential triggers immediate session revocation across all PEPs within seconds
- Policy-as-code: all access policies version-controlled, peer-reviewed, and deployed through CI/CD pipeline
- Self-healing responses: trust engine automatically isolates compromised segments and triggers remediation workflows

### Developing Areas

- Zero trust maturity measurement frameworks are still being standardised. CISA's Zero Trust Maturity Model (ZTMM) v2.0 provides the most widely referenced assessment framework, but organisations report difficulty mapping their hybrid architectures to CISA's five-pillar model, particularly when legacy systems span multiple maturity levels simultaneously. Competing frameworks from Forrester, Gartner, and vendor-specific models create confusion, and no industry-accepted certification or audit standard for zero trust exists -- organisations cannot yet demonstrate zero trust compliance to regulators or customers through a standardised assessment.
- Legacy system integration with zero trust architectures is the primary practical barrier to adoption. Applications that rely on network-level trust (IP-based access control, internal-only APIs without authentication, legacy protocols like SMB and RPC) cannot participate in identity-centric access decisions without intermediary proxies or gateway translation layers. Organisations with large estates of 15-20 year old applications face multi-year migration programmes, and the interim state -- partial zero trust with legacy exceptions -- creates architectural complexity and potential bypass paths that are difficult to secure.
- Zero trust for OT/ICS environments presents fundamental compatibility challenges. Industrial control systems often use protocols (Modbus, DNP3, OPC Classic) that do not support authentication or encryption, run on embedded systems that cannot execute modern identity verification, and have real-time latency requirements that continuous authentication may violate. Purpose-built approaches that apply zero trust principles at the zone boundary level while accepting traditional trust models within OT zones are emerging, but no consensus architecture exists for ZT-OT integration.
- Continuous authentication UX friction remains the most common user complaint in zero trust deployments. Step-up authentication prompts triggered by risk signals -- new device, unusual location, sensitive resource access -- interrupt workflow and generate help desk tickets. Organisations report that aggressive trust scoring leads to user workarounds (disabling VPN, using unmanaged devices) that undermine the security model. Adaptive authentication that balances security signals against user productivity without creating fatigue is an active area of platform development with no proven optimal approach.
- Policy engine interoperability across multi-vendor zero trust deployments is a significant gap. Most enterprises use identity providers, network segmentation, endpoint management, and cloud access security from different vendors, each with proprietary policy languages and enforcement mechanisms. The lack of a universal policy interchange format means that organisations cannot define a single zero trust policy and have it enforced consistently across their entire estate. Standards efforts including NIST's work on policy description languages are underway but years from broad adoption.

## Patrones relacionados

- [SP-001 · Módulo cliente](../SP-001/README.md) · 
- [SP-002 · Módulo servidor](../SP-002/README.md) · 
- [SP-010 · Gestión de identidades](../SP-010/README.md) · 
- [SP-011 · Computación cloud](../SP-011/README.md) · 
- [SP-016 · Módulo DMZ](../SP-016/README.md) · 
- [SP-025 · Monitoreo y detección avanzada](../SP-025/README.md) · 
- [SP-027 · Uso seguro de LLM](../SP-027/README.md) · 
- [SP-028 · Pipeline DevOps seguro](../SP-028/README.md) · 

## Referencias originales

- [NIST SP 800-207: Zero Trust Architecture](https://csrc.nist.gov/publications/detail/sp/800-207/final) — The foundational reference for zero trust architecture. Defines core components (PDP, PEP, trust engine), deployment models, and migration approaches. Essential reading for any ZTA implementation.
- [CISA Zero Trust Maturity Model v2.0](https://www.cisa.gov/zero-trust-maturity-model) — Provides a practical maturity model across five pillars (identity, devices, networks, applications, data) with progression levels from traditional to optimal. Useful for assessing current state and planning roadmap.
- [NIST SP 800-53 Rev 5: Security and Privacy Controls](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final) — The control catalogue referenced throughout this pattern. Rev 5 adds privacy controls and aligns with zero trust principles.
- [DoD Zero Trust Reference Architecture v2.0](https://dodcio.defense.gov/Portals/0/Documents/Library/ZTRAv2.0.pdf) — Department of Defense zero trust reference architecture. Provides detailed component architecture and data flows for high-assurance environments.
- [Google BeyondCorp: A New Approach to Enterprise Security](https://research.google/pubs/pub43231/) — Google's seminal paper on eliminating the privileged corporate network. Describes the practical implementation that proved zero trust works at scale.
- [NIST SP 1800-35: Implementing a Zero Trust Architecture](https://www.nccoe.nist.gov/projects/implementing-zero-trust-architecture) — NIST National Cybersecurity Center of Excellence practice guide with reference implementations from multiple vendors.
- [Forrester: Zero Trust eXtended (ZTX) Framework](https://www.forrester.com/report/the-zero-trust-extended-ztx-ecosystem/RES137210) — Forrester originated the term 'Zero Trust' in 2010. The ZTX framework extends the model beyond network to include data, workloads, and automation.
- [UK NCSC: Zero Trust Architecture Design Principles](https://www.ncsc.gov.uk/collection/zero-trust-architecture) — The UK National Cyber Security Centre's practical guidance on zero trust design principles, with a focus on pragmatic adoption rather than vendor-driven approaches.

## Extensión interna ATLAS

- [Dominio redes-y-comunicaciones](../../../redes-y-comunicaciones/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-029/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
