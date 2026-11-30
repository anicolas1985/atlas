# SP-044 · Ciclo de vida de identidades SaaS

**Estado OSA:** Activo · **Título original:** SaaS Identity Lifecycle Management

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-044-saas-identity-lifecycle.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-044/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-04 · Identidad y accesos](../../capacidades/CA-04/README.md) — Provisión SaaS y SCIM

## Descripción y guía de implementación (original en inglés)

A security architecture pattern for managing the full identity lifecycle across SaaS applications -- from provisioning and role assignment through access reviews and deprovisioning. Addresses privilege creep, contractor access governance, orphaned accounts, and cross-application identity synchronisation in organisations with significant SaaS estates.

### description

Most organisations today operate dozens or hundreds of SaaS applications, each with its own identity store, role model, and access management interface. The identity lifecycle -- joining, moving between roles, and leaving -- creates a sprawl of accounts, entitlements, and credentials that no single administrator can track manually.

The consequences are predictable: orphaned accounts persist for months after employees leave, contractors retain access long after engagements end, role changes accumulate entitlements without removing old ones (privilege creep), and shadow SaaS applications are adopted outside central governance. Each of these conditions represents an exploitable attack surface.

This pattern addresses the full identity lifecycle in SaaS-heavy environments. It covers automated provisioning from authoritative HR sources, role-based entitlement mapping, periodic access reviews with manager attestation, contractor and temporary access governance, and systematic deprovisioning. It complements SP-032 (Modern Authentication) which handles how users prove their identity, and SP-037 (Privileged User Management) which handles elevated credentials. SP-044 handles the question that comes before both: who should have access to what, when, and for how long.

The pattern assumes a centralised identity provider (IdP) federated to SaaS applications via SAML or OIDC, with SCIM or equivalent provisioning connectors. Organisations without centralised IdP should implement SP-032 first.

### keyControlAreas

    [
      "Automated Provisioning and Onboarding (AC-02, IA-04, IA-12, PS-07): The foundation of identity lifecycle management is automated provisioning from an authoritative source -- typically the HR information system (HRIS) or equivalent. When a new employee, contractor, or partner is created in the HR system, the identity governance platform should automatically create accounts in the identity provider and downstream SaaS applications based on role templates. AC-02 (Account Management) is critical here, requiring defined account types, assignment of account managers, and establishment of conditions for group and role membership. IA-04 (Identifier Management) ensures unique identifiers are assigned and managed across the lifecycle. IA-12 (Identity Proofing) establishes that identity verification occurs before access is granted, particularly important for remote onboarding where in-person verification is impractical. PS-07 (External Personnel Security) requires that security requirements for contractors and external personnel are established before access is provisioned, including background screening and contractual obligations.",
      "Role-Based Entitlement Mapping (AC-03, AC-05, AC-06, AC-16, AC-24): Translating business roles (job titles, departments, cost centres) into application-level permissions is where most identity programmes struggle. The pattern requires a role catalogue that maps each business role to a set of SaaS application entitlements. AC-03 (Access Enforcement) ensures that access decisions are based on defined policy, not ad-hoc requests. AC-05 (Separation of Duties) prevents toxic role combinations -- an accounts payable clerk should not also have supplier master data access. AC-06 (Least Privilege) constrains each role to the minimum entitlements required. AC-16 (Security and Privacy Attributes) enables attribute-based access control (ABAC) where entitlements depend on dynamic attributes like department, location, project assignment, or clearance level rather than static role membership alone. AC-24 (Access Control Decisions) supports policy decision points that evaluate multiple attributes in real time.",
      "Contractor and Temporary Access Governance (IA-08, PS-07, AC-02, AT-02): Contractors, consultants, and temporary workers represent the highest-risk identity population because their access is time-bounded but often not time-limited in practice. IA-08 (Identification and Authentication for Non-Organisational Users) establishes authentication requirements for external users that match or exceed those for employees. PS-07 (External Personnel Security) requires contractual agreements covering security responsibilities, access limitations, and termination obligations. AC-02 mandates that temporary and emergency accounts have automatic expiry dates -- contractor accounts should be created with a defined end date that requires active renewal rather than persisting until someone remembers to remove them. AT-02 (Literacy Training and Awareness) should include contractor-specific security awareness covering the organisation's acceptable use policies and data handling requirements.",
      "Access Reviews and Recertification (CA-02, CA-07, AU-06): Periodic access reviews are the primary control against privilege creep. CA-02 (Control Assessments) requires regular evaluation of whether access grants remain appropriate. AC-02 requires review of accounts for compliance with account management requirements at a defined frequency. CA-07 (Continuous Monitoring) enables ongoing access monitoring rather than point-in-time reviews alone. The pattern recommends quarterly manager attestation for standard users and monthly review for privileged or sensitive-data access. Reviews should surface changes since the last review period -- new entitlements added, role changes, and cross-application access aggregation that may not be visible in any single application's access report. AU-06 (Audit Record Review, Analysis, and Reporting) supports investigation of access anomalies flagged during reviews.",
      "Deprovisioning and Offboarding (PS-04, PS-05): Deprovisioning is the most time-critical phase of the identity lifecycle. PS-04 (Personnel Termination) requires that access is revoked promptly upon termination, including retrieval of credentials and disabling all system access. PS-05 (Personnel Transfer) requires review and modification of access when personnel change roles, ensuring old entitlements are removed, not just new ones added. The pattern mandates automated deprovisioning triggered by HR system status changes, with a target of all SaaS access revoked within 1 hour of termination for involuntary departures and 24 hours for voluntary departures. SCIM deprovisioning should disable accounts (not delete them, to preserve audit trails) across all connected SaaS applications simultaneously. Manual deprovisioning checklists are required for SaaS applications without SCIM connectors.",
      "SaaS Application Inventory and Governance (CM-08, SA-09, PL-04): You cannot govern identity lifecycle for applications you do not know about. CM-08 (System Component Inventory) requires maintaining a current inventory of all SaaS applications with their identity integration status (SCIM-connected, SAML-federated, standalone). SA-09 (External System Services) requires that security requirements are established for each SaaS provider, including identity integration capabilities, data residency, and incident notification obligations. Shadow SaaS discovery -- identifying applications adopted outside central procurement -- should be part of continuous monitoring. PL-04 (Rules of Behaviour) establishes acceptable use policies that require all SaaS adoption to go through the identity governance process.",
      "Audit Trail and Compliance (AU-02, AU-03, AU-12, PM-14): Every identity lifecycle event must be logged for compliance and forensic purposes. AU-02 (Event Logging) requires logging of account creation, modification, enabling, disabling, and removal events across all SaaS applications. AU-03 (Content of Audit Records) specifies that logs include who made the change, what changed, when, and why (approval reference). AU-12 (Audit Record Generation) ensures consistent log generation across the SaaS estate. PM-14 (Testing, Training, and Monitoring) requires periodic testing of identity lifecycle controls. These audit trails serve multiple compliance requirements simultaneously -- SOX access reviews, GDPR right-to-erasure verification, and SOC 2 CC6.1/CC6.2 access provisioning evidence."
    ]

### assumptions

The organisation uses a centralised identity provider (IdP) for SSO across its SaaS estate. An HR information system (HRIS) or equivalent serves as the authoritative source for employee and contractor identity data. SaaS applications support SAML/OIDC for authentication and ideally SCIM for provisioning. The organisation has a defined role model or is willing to create one. Management is willing to participate in periodic access reviews.

### typicalChallenges

SaaS applications with no SCIM support require manual provisioning workarounds. Role explosion as the number of unique permission combinations grows with SaaS count. Contractor onboarding often bypasses HR systems, requiring separate authoritative sources. Access reviews suffer from 'rubber stamping' where managers approve all access without genuine review. Shadow SaaS adoption undermines centralised governance. Mergers and acquisitions introduce conflicting identity models that take months to reconcile.

### indications

Organisation has more than 20 SaaS applications. Audit findings related to orphaned or excessive access. Contractor population exceeds 10% of total workforce. Previous security incidents involving former employee access. Regulatory requirements for access certification (SOX, PCI DSS, DORA). Help desk ticket volume for access provisioning and deprovisioning is high.

### contraIndications

Small organisations with fewer than 10 SaaS applications may find manual lifecycle management sufficient. Organisations with purely on-premises infrastructure should consider SP-010 (Identity Management) instead. If the organisation has not yet implemented centralised authentication (SP-032), that should come first.

### threatResistance

SaaS Identity Lifecycle Management addresses the full spectrum of access accumulation and orphaned identity threats. Orphaned accounts after employee departure are eliminated through automated deprovisioning triggered by HR system events, closing the window of opportunity that attackers exploit for persistent access. Privilege creep from role changes is systematically detected through periodic access reviews that surface accumulated entitlements, preventing the gradual accumulation of unnecessary access that insiders or compromised accounts can leverage. Contractor access that persists beyond engagement end dates is controlled through mandatory expiry dates and sponsor attestation, addressing one of the most common audit findings in regulated industries. Shadow SaaS provisioning is contained through application inventory and acceptable use policies, reducing the attack surface of ungoverned identity stores. The pattern's emphasis on audit trails and compliance evidence provides the forensic foundation needed for incident response and regulatory reporting.

## Amenazas y controles

### T-SIL-001 · Orphaned accounts persisting after employee departure enabling unauthorised access



Controles: [PS-04 · Personnel Termination](../../controles/PS/PS-04/README.md), [AC-02 · Account Management](../../controles/AC/AC-02/README.md), [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md)

### T-SIL-002 · Privilege creep from role changes accumulating unnecessary entitlements over time



Controles: [PS-05 · Personnel Transfer](../../controles/PS/PS-05/README.md), [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md)

### T-SIL-003 · Contractor access persisting beyond engagement end date



Controles: [PS-07 · External Personnel Security](../../controles/PS/PS-07/README.md), [AC-02 · Account Management](../../controles/AC/AC-02/README.md), [IA-08 · Identification and Authentication (Non-organizational Users)](../../controles/IA/IA-08/README.md)

### T-SIL-004 · Shadow SaaS adoption creating ungoverned identity stores outside central control



Controles: [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [SA-09 · External System Services](../../controles/SA/SA-09/README.md), [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md)

### T-SIL-005 · Over-provisioned accounts from template-based onboarding granting excessive access



Controles: [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md)

### T-SIL-006 · Delayed deprovisioning creating exploitable window between termination and access revocation



Controles: [PS-04 · Personnel Termination](../../controles/PS/PS-04/README.md), [AC-02 · Account Management](../../controles/AC/AC-02/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md)

### T-SIL-007 · Identity attribute desynchronisation across SaaS applications causing access policy drift



Controles: [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md), [AC-16 · Security and Privacy Attributes](../../controles/AC/AC-16/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md)

### T-SIL-008 · Insider threat exploiting accumulated unnecessary access from multiple role changes



Controles: [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md)

### T-SIL-009 · Account takeover of dormant but active SaaS accounts with weak or unchanged credentials



Controles: [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [AC-02 · Account Management](../../controles/AC/AC-02/README.md)

### T-SIL-010 · Compliance violation from unrecertified access in regulated environments



Controles: [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md)

### T-SIL-011 · Cross-tenant data exposure from misconfigured identity federation in multi-tenant SaaS



Controles: [SA-09 · External System Services](../../controles/SA/SA-09/README.md), [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md)

### T-SIL-012 · Approval workflow bypass via emergency provisioning without subsequent review



Controles: [PM-10 · Authorization Process](../../controles/PM/PM-10/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [AC-02 · Account Management](../../controles/AC/AC-02/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-01 · Policy and Procedures](../../controles/AC/AC-01/README.md) | standard |  |
| [AC-02 · Account Management](../../controles/AC/AC-02/README.md) | critical |  |
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | critical |  |
| [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md) | important |  |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | critical |  |
| [AC-16 · Security and Privacy Attributes](../../controles/AC/AC-16/README.md) | important |  |
| [AC-17 · Remote Access](../../controles/AC/AC-17/README.md) | standard |  |
| [AC-21 · Information Sharing](../../controles/AC/AC-21/README.md) | standard |  |
| [AC-24 · Access Control Decisions](../../controles/AC/AC-24/README.md) | important |  |
| [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md) | standard |  |
| [AT-03 · Role-based Training](../../controles/AT/AT-03/README.md) | standard |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | critical |  |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | important |  |
| [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md) | important |  |
| [AU-12 · Audit Record Generation](../../controles/AU/AU-12/README.md) | important |  |
| [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md) | critical |  |
| [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md) | important |  |
| [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md) | standard |  |
| [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md) | important |  |
| [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md) | critical |  |
| [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md) | critical |  |
| [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md) | important |  |
| [IA-08 · Identification and Authentication (Non-organizational Users)](../../controles/IA/IA-08/README.md) | critical |  |
| [IA-09 · Service Identification and Authentication](../../controles/IA/IA-09/README.md) | standard |  |
| [IA-12 · Identity Proofing](../../controles/IA/IA-12/README.md) | important |  |
| [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md) | standard |  |
| [PM-10 · Authorization Process](../../controles/PM/PM-10/README.md) | standard |  |
| [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md) | standard |  |
| [PS-04 · Personnel Termination](../../controles/PS/PS-04/README.md) | critical |  |
| [PS-05 · Personnel Transfer](../../controles/PS/PS-05/README.md) | critical |  |
| [PS-07 · External Personnel Security](../../controles/PS/PS-07/README.md) | critical |  |
| [SA-09 · External System Services](../../controles/SA/SA-09/README.md) | important |  |

## Ejemplos de implementación (original en inglés)

### Automated Joiner Flow

- New employee created in Workday -> Azure AD account provisioned within 15 minutes -> role-based group membership assigned -> SCIM pushes accounts to Salesforce, ServiceNow, Slack, Jira within 1 hour of start date
- Contractor record created in vendor management system with defined engagement end date -> sponsor-approved access template applied -> accounts created with automatic expiry matching contract end date
- Graduate intake: 30 new joiners provisioned simultaneously using cohort-based role template, with department-specific entitlements activated on first day via scheduled provisioning

### Access Review Cycle

- Quarterly manager attestation via SailPoint or Saviynt: manager reviews all direct reports' SaaS entitlements, must actively confirm or revoke each entitlement within 14-day review window
- Continuous access monitoring flags anomalies: user in Finance department has Jira admin role from previous Engineering rotation — surfaced in next review cycle for manager decision
- Annual privileged access recertification: all users with admin-level access in any SaaS application reviewed by CISO office, not just line manager

### Deprovisioning

- Involuntary termination: HR status change triggers immediate disable across IdP and all SCIM-connected SaaS applications (target: <1 hour). Manual checklist for non-SCIM applications completed by end of business day
- Voluntary departure: 2-week notice triggers access review — sensitive data access removed immediately, standard access maintained until last day, all accounts disabled on termination date
- Role change (mover): employee transfers from Engineering to Product — old Engineering entitlements (GitHub org membership, AWS console, CI/CD pipeline access) removed within 48 hours, new Product entitlements provisioned same day

### Shadow SaaS Discovery

- CASB integration identifies 15 unapproved SaaS applications with corporate email sign-ups — each assessed for risk, high-risk apps blocked, medium-risk apps onboarded to identity governance, low-risk apps documented
- OAuth consent audit: review all third-party applications with OAuth grants to corporate identity — revoke unused or excessive grants, enforce admin consent policy for new grants
- Expense report analysis: SaaS subscription charges on corporate cards cross-referenced with approved application inventory to identify ungoverned subscriptions

### Developing Areas

- SaaS sprawl discovery automation is improving but coverage gaps remain significant. CASBs detect traffic-based SaaS usage, SSO logs reveal federated application access, and expense report analysis finds paid subscriptions, but free-tier SaaS applications accessed from personal devices on personal networks remain invisible to all three methods. Estimates suggest 30-40% of SaaS applications in use at a typical enterprise are unknown to IT, and the proliferation of AI-powered tools adopted by individual employees is accelerating the shadow SaaS problem.
- SCIM provisioning adoption across SaaS vendors is uneven and inconsistently implemented. Major platforms (Salesforce, ServiceNow, Google Workspace, Microsoft 365) support SCIM well, but mid-market and vertical SaaS applications frequently offer partial SCIM implementations -- supporting user creation but not group management, or supporting disable but not attribute updates. The result is that organisations with 100+ SaaS applications typically achieve SCIM coverage for 40-60% of their estate, with the remainder requiring manual provisioning workarounds or custom API integrations.
- Offboarding completeness verification -- confirming that all SaaS access has actually been revoked after an employee departure -- lacks reliable automated tooling. SCIM deprovisioning confirms the API call succeeded but does not verify that the user cannot still access the application through cached sessions, API tokens, or OAuth grants created outside the IdP. Emerging identity governance platforms are building post-deprovisioning verification scans, but the absence of a standard API for querying active sessions across SaaS applications means verification remains incomplete.
- SaaS-to-SaaS integration visibility is a growing blind spot in identity governance. When a user grants Zapier access to their Salesforce and Slack accounts via OAuth, or connects a project management tool to a code repository, these SaaS-to-SaaS integrations create trust relationships that bypass centralised identity governance. The OAuth grants persist even after the user's access is revoked from the originating application, creating orphaned integration pathways. Mapping and governing these inter-application connections is an emerging capability that most identity governance platforms do not yet address.
- SaaS Security Posture Management (SSPM) is an emerging market category that extends identity lifecycle management to include configuration monitoring, permission analysis, and compliance verification across SaaS estates. SSPM platforms (Adaptive Shield, Obsidian Security, Valence) provide visibility into SaaS misconfiguration, excessive permissions, and data sharing that identity governance platforms miss. However, the market is fragmented, API coverage varies by SaaS vendor, and integration with existing IGA platforms is still maturing.

## Patrones relacionados

- [SP-010 · Gestión de identidades](../SP-010/README.md) · 
- [SP-029 · Arquitectura Zero Trust](../SP-029/README.md) · 
- [SP-032 · Autenticación moderna](../SP-032/README.md) · 
- [SP-033 · Autenticación con passkeys](../SP-033/README.md) · 
- [SP-037 · Gestión de usuarios privilegiados](../SP-037/README.md) · 
- [SP-042 · Gestión de riesgos de terceros](../SP-042/README.md) · 

## Referencias originales

- [NIST SP 800-63-4 Digital Identity Guidelines](https://pages.nist.gov/800-63-4/) — The authoritative framework for digital identity including identity proofing, authentication, and lifecycle management. Revision 4 (2024) adds significant guidance on identity lifecycle events and federation assurance levels.
- [SCIM (System for Cross-domain Identity Management) Protocol](https://www.simplecloud.info/) — The standard protocol for automating user provisioning and deprovisioning across SaaS applications. SCIM 2.0 (RFC 7643/7644) defines schemas for Users and Groups with create, read, update, and delete operations.
- [ISO/IEC 24760 — IT Security — A Framework for Identity Management](https://www.iso.org/standard/77582.html) — International standard establishing the framework for identity management including lifecycle states, identity information, and governance requirements.
- [CIS Controls v8.1.2, Control 5: Account Management](https://www.cisecurity.org/controls/account-management) — Control 5 (Account Management) has six safeguards. They cover a register of every account, a unique password on every asset, deactivating accounts after 45 days without use, separate accounts for administration, a service account register and a central directory for all accounts. Revoking access when people leave or change role is safeguard 6.2, under Control 6 on managing access rights.
- [DORA Article 9 — ICT Security Policies](https://www.digital-operational-resilience-act.com/Article_9.html) — DORA requires financial entities to implement policies governing the lifecycle of ICT user accounts, including provisioning, modification, and timely deactivation.
- [SailPoint Identity Security Platform](https://www.sailpoint.com/) — Market-leading identity governance platform providing automated provisioning, access reviews, role mining, and lifecycle management across SaaS and on-premises applications.
- [Gartner: Identity Governance and Administration (IGA)](https://www.gartner.com/reviews/market/identity-governance-administration) — Gartner's IGA market category covers the tools and processes for managing digital identities and access across the enterprise, including SaaS identity lifecycle.
- [SOC 2 CC6.1/CC6.2 — Logical and Physical Access Controls](https://www.aicpa.org/resources/landing/system-and-organization-controls-soc-suite-of-services) — SOC 2 Trust Services Criteria CC6.1 and CC6.2 require organisations to implement logical access controls including provisioning, modification, and removal of access.

## Extensión interna ATLAS

- [Dominio autorizacion-y-accesos](../../../autorizacion-y-accesos/README.md)
- [Dominio criptografia-y-certificados](../../../criptografia-y-certificados/README.md)
- [Dominio fraude-digital](../../../fraude-digital/README.md)
- [Dominio identidad-y-autenticacion](../../../identidad-y-autenticacion/README.md)
- [Dominio secretos-y-variables](../../../secretos-y-variables/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-044/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
