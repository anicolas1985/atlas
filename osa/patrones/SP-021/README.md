# SP-021 · Colaboración en tiempo real

**Estado OSA:** Publicado · **Título original:** Realtime Collaboration Pattern

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-021-realtime-collaboration.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-021/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-02 · Seguridad humana y organizacional](../../capacidades/CA-02/README.md) — Controles de plataformas colaborativas

## Descripción y guía de implementación (original en inglés)

Security architecture for real-time collaboration platforms including video conferencing, screen sharing, instant messaging, and shared document editing. Addresses authentication, data protection, audit trails, and the unique risks of allowing external participants into collaborative sessions.

### description

Real-time collaboration has become a foundational capability for modern organisations. Platforms such as Microsoft Teams, Zoom, Cisco Webex, Slack, and Google Workspace enable video conferencing, voice calls, screen sharing, instant messaging, and simultaneous document editing across organisational boundaries. The security challenge is substantial: these tools create persistent, high-bandwidth channels between internal systems and external participants, often carrying the organisation's most sensitive working documents and strategic discussions.

This pattern addresses the security architecture for real-time collaboration environments where internal and external users share documents, co-author content, and communicate synchronously. Unlike email, which is store-and-forward with well-understood security models, real-time collaboration introduces live data streams, shared persistent storage, presence information, and session recordings -- each with distinct security requirements. The attack surface is wide: from the collaboration platform itself, through the network transport, to the unmanaged endpoints of external participants.

A central concern is the tension between usability and security. Collaboration tools succeed only when they are frictionless enough for adoption. Overly restrictive controls drive users to shadow IT alternatives -- personal messaging apps, consumer file-sharing services, unapproved video tools -- which are far harder to secure and audit. The architecture must therefore provide security that is largely invisible to legitimate users while maintaining strong authentication, encrypted transport, content protection, and comprehensive audit trails.

User lifecycle management is critical. Collaboration spaces accumulate participants over time, and stale accounts with access to sensitive shared folders are a persistent risk. The pattern requires automated provisioning tied to identity governance, with regular access reviews and prompt de-provisioning when engagements end. External guest accounts require particular attention: they should be time-bounded, limited in scope, and subject to stronger authentication requirements than internal users.

The pattern also addresses the data residency and retention dimensions of collaboration. Shared documents, chat histories, meeting recordings, and whiteboard content all constitute business records that may be subject to regulatory retention requirements, e-discovery obligations, or data sovereignty constraints. Organisations must define clear policies for what is recorded, where it is stored, how long it is retained, and who can access historical collaboration data.

### keyControlAreas

    [
      "Account Management and Access Governance (AC-02, IA-04): Every collaboration participant -- internal employee, external partner, or guest -- must have a uniquely identifiable account tied to a verified identity. Account provisioning should be linked to business justification such as a project, contract, or partnership agreement. External accounts must be time-bounded with automatic expiry unless explicitly renewed. Regular access reviews should verify that all active accounts still have a legitimate business need. Orphaned accounts from completed projects or departed partners are a common source of unauthorised access to sensitive shared content. Automated lifecycle management through identity governance platforms reduces the risk of stale accounts accumulating in collaboration spaces.",
      "Remote Access and External System Controls (AC-17, AC-20, CA-03): Real-time collaboration inherently involves remote access from diverse endpoints, many of which the organisation does not manage. The architecture must define acceptable connection methods, enforce encrypted transport (TLS 1.2+ minimum), and establish policies for external information system usage. System interconnection agreements (CA-03) should govern how collaboration platforms integrate with partner organisations' infrastructure. Where external participants connect from unmanaged devices, the architecture should consider browser-based access modes that limit data download, copy/paste restrictions for sensitive content, and watermarking of displayed documents to deter screen capture.",
      "Authentication and Identity Verification (IA-02, IA-04): Strong authentication is essential given the sensitivity of real-time collaboration content. Internal users should authenticate via the organisation's identity provider with multi-factor authentication enforced. External participants present a harder challenge -- the organisation cannot mandate their authentication infrastructure. Options include federated identity (SAML/OIDC with trusted partner IdPs), one-time passcodes via email or SMS, or hardware tokens for high-security engagements such as M&A due diligence or board communications. Meeting and session access should use unique join codes with waiting rooms or lobby controls that require host approval before participants can enter. Anonymous or dial-in-only access should be restricted to the minimum necessary.",
      "Audit Trail and Monitoring (AU-02, AU-06, AU-09): Comprehensive audit logging must capture who accessed which collaboration spaces, when, what content was viewed or modified, and what was downloaded or shared externally. Audit events should include session join/leave times, screen sharing initiation, file upload/download, permission changes, and recording start/stop. Logs must be protected from tampering (AU-09) -- collaboration platform administrators should not be able to modify or delete audit records. Regular monitoring and analysis (AU-06) should identify anomalous patterns: unusual access times, bulk downloads, external sharing to unexpected domains, or repeated failed authentication attempts. These logs also serve compliance and e-discovery requirements.",
      "Configuration and Change Management (CM-03, CP-09): Collaboration platform configurations -- tenant settings, sharing policies, guest access policies, retention rules, and integration permissions -- must be managed through formal change control. Uncontrolled configuration changes can silently weaken security: enabling anonymous access, extending external sharing permissions, or disabling audit logging. Backup procedures (CP-09) must cover collaboration content including shared documents, chat histories, and meeting recordings. Many organisations discover too late that their backup strategy does not cover cloud collaboration data, leaving them exposed to accidental deletion, ransomware affecting sync clients, or vendor service disruptions.",
      "Vulnerability and Risk Management (RA-03, RA-05, CA-02): Collaboration platforms represent a significant attack surface that requires ongoing vulnerability management. Regular vulnerability scanning (RA-05) should cover the platform infrastructure, integration points, and custom extensions or bots. Security assessments (CA-02) should evaluate the platform's security configuration against vendor best practices and industry benchmarks. Risk assessments (RA-03) should specifically address the data flows in collaboration scenarios: what is the impact if an external participant's compromised endpoint exfiltrates meeting recordings or shared documents? What is the risk of a supply chain attack through a collaboration platform plugin or integration?",
      "Incident Handling and Security Awareness (IR-04, IR-07, AT-02, AT-03, SI-11): Users must understand the security risks specific to real-time collaboration: sharing screens that expose sensitive applications, joining calls from public locations where conversations can be overheard, accepting meeting invitations that are actually phishing attacks, or uploading malicious files to shared workspaces. Security awareness training (AT-02, AT-03) should include collaboration-specific scenarios. Incident handling procedures (IR-04) must cover collaboration-specific incidents: unauthorised recording of meetings, data leakage through external sharing, compromised guest accounts, and platform-level security incidents. Error handling (SI-11) should ensure that collaboration platforms do not expose sensitive system information in error messages."
    ]

### assumptions

The organisation has selected or will select a collaboration platform that supports enterprise security controls including SSO, MFA, audit logging, and granular sharing policies. Shared information will include confidential business documents, and therefore both the communication channel and storage must be encrypted at rest and in transit. External participants will connect from endpoints that the organisation does not manage, and the architecture must account for this. Identity governance processes exist or will be established to manage the lifecycle of both internal and external collaboration accounts. Network bandwidth and reliability are sufficient to support real-time audio, video, and document collaboration without degradation that drives users to unmanaged alternatives.

### typicalChallenges

The primary challenge is balancing security with the frictionless experience that drives adoption. Overly restrictive controls -- requiring hardware tokens for every external guest, blocking all file sharing, or disabling screen sharing -- push users to consumer alternatives (WhatsApp, personal Dropbox, unapproved Zoom accounts) that offer zero security visibility. Guest account lifecycle management is persistently difficult: collaboration spaces accumulate external participants over months or years, and without automated review and expiry, stale accounts with access to sensitive content proliferate. Data loss prevention is complicated by the real-time nature of the tools -- once a screen is shared or a document displayed in a meeting, the content has effectively been transmitted to all participants' endpoints regardless of download restrictions. Platform sprawl is another challenge: organisations often run multiple overlapping collaboration tools (Teams for internal, Zoom for external, Slack for development teams) creating inconsistent security policies and audit gaps. Regulatory compliance adds complexity when collaboration involves participants across jurisdictions with different data sovereignty requirements, and meeting recordings or chat logs become subject to retention and e-discovery obligations.

### indications

Use this pattern when internal and external partners must collaborate synchronously on shared documents, conduct video or voice conferences, share screens for presentations or demonstrations, or communicate via persistent chat channels. Applicable when the collaboration involves confidential or commercially sensitive information that requires encryption, access control, and audit trails. Appropriate for organisations adopting cloud-based collaboration suites (Microsoft 365, Google Workspace, Slack, Zoom) and needing a security architecture to govern their use. Also applicable when regulatory or contractual obligations require demonstrable controls over collaborative data sharing with external parties.

### contraIndications

This pattern is not appropriate for ad-hoc, one-time file transfers where the Secure Ad-Hoc File Exchange pattern (SP-019) is more suitable. Not applicable where all collaboration is purely internal with no external participant requirement and the organisation already has adequate internal communication controls. The pattern assumes the ability to distribute authentication credentials or tokens to external participants; where this is not feasible (very large public audiences, anonymous participants), a different model such as webinar or broadcast architecture is more appropriate. Not suitable for air-gapped or highly classified environments where real-time collaboration with external parties is prohibited by policy.

### threatResistance

This pattern addresses data leakage through unmanaged external participant endpoints, which remains a residual risk that can be mitigated but not eliminated. It defends against unauthorised access to collaboration spaces through strong authentication, account lifecycle management, and session controls. The pattern mitigates man-in-the-middle attacks on collaboration streams through mandatory end-to-end or transport encryption. It addresses malicious file upload through content scanning of files shared in collaboration spaces. Unauthorised recording or screen capture is partially mitigated through platform controls and watermarking, though it cannot be fully prevented on unmanaged endpoints. The pattern defends against account takeover through MFA and anomalous access detection. It addresses the risk of shadow IT collaboration tools by providing a secure, usable sanctioned alternative. Compliance risks from uncontrolled data retention or missing audit trails are mitigated through logging, retention policies, and regular security assessments.

## Amenazas y controles

### T-RC-001 · Data Leakage via Unmanaged External Endpoints



Controles: [AC-20 · Use of External Systems](../../controles/AC/AC-20/README.md), [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

### T-RC-002 · Unauthorised Access to Collaboration Spaces



Controles: [AC-02 · Account Management](../../controles/AC/AC-02/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md)

### T-RC-003 · Malicious File Upload to Shared Workspaces



Controles: [SI-11 · Error Handling](../../controles/SI/SI-11/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md)

### T-RC-004 · Session Hijacking or Meeting Bombing



Controles: [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [AC-17 · Remote Access](../../controles/AC/AC-17/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

### T-RC-005 · Stale Guest Accounts with Persistent Access



Controles: [AC-02 · Account Management](../../controles/AC/AC-02/README.md), [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md), [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md)

### T-RC-006 · Man-in-the-Middle on Collaboration Streams



Controles: [AC-17 · Remote Access](../../controles/AC/AC-17/README.md), [CA-03 · Information Exchange](../../controles/CA/CA-03/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md)

### T-RC-007 · Shadow IT Collaboration Tool Usage



Controles: [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md), [AT-03 · Role-based Training](../../controles/AT/AT-03/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md)

### T-RC-008 · Uncontrolled Meeting Recording and Transcription



Controles: [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md), [CP-09 · System Backup](../../controles/CP/CP-09/README.md)

### T-RC-009 · Privilege Escalation in Collaboration Platform



Controles: [AC-02 · Account Management](../../controles/AC/AC-02/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md)

### T-RC-010 · Compliance Failure from Missing Audit Trails



Controles: [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md), [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md), [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-02 · Account Management](../../controles/AC/AC-02/README.md) | critical |  |
| [AC-17 · Remote Access](../../controles/AC/AC-17/README.md) | critical |  |
| [AC-20 · Use of External Systems](../../controles/AC/AC-20/README.md) | important |  |
| [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md) | standard |  |
| [AT-03 · Role-based Training](../../controles/AT/AT-03/README.md) | standard |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | important |  |
| [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md) | important |  |
| [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md) | standard |  |
| [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md) | standard |  |
| [CA-03 · Information Exchange](../../controles/CA/CA-03/README.md) | important |  |
| [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md) | standard |  |
| [CP-09 · System Backup](../../controles/CP/CP-09/README.md) | standard |  |
| [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md) | critical |  |
| [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md) | important |  |
| [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md) | important |  |
| [IR-07 · Incident Response Assistance](../../controles/IR/IR-07/README.md) | standard |  |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | important |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | standard |  |
| [SI-11 · Error Handling](../../controles/SI/SI-11/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Enterprise collaboration platforms

- Microsoft Teams with Azure AD Conditional Access, sensitivity labels, and DLP policies
- Cisco Webex with end-to-end encryption, FedRAMP authorisation for government use
- Zoom with waiting rooms, passcodes, authenticated-user-only meetings, and E2EE
- Google Workspace with context-aware access, Drive sharing restrictions, and Vault for retention

### Document collaboration security

- Microsoft 365 co-authoring with sensitivity labels preventing external sharing of classified documents
- Box with watermarking, download restrictions, and granular folder-level access for external collaborators
- Confluence Cloud with space-level permissions, IP allowlisting, and audit logs for regulated content
- SharePoint Online with conditional access policies limiting unmanaged device access to browser-only

### Messaging and chat security

- Slack Enterprise Grid with Enterprise Key Management (EKM) for customer-managed encryption keys
- Microsoft Teams with information barriers preventing communication between conflicted business units
- Signal or Wire for high-security messaging where end-to-end encryption is a hard requirement
- Mattermost self-hosted deployment for organisations requiring full data sovereignty

### Meeting and video security

- Zoom Meetings with end-to-end encryption enabled for sensitive board or M&A discussions
- Microsoft Teams Live Events with attendee-only mode for large broadcast presentations
- Cisco Webex with lobby controls, co-host permissions, and meeting lock after all participants join
- Recording management with automatic transcription, retention policies, and access-controlled playback

### Developing Areas

- End-to-end encryption in enterprise collaboration platforms is advancing but remains incomplete. Microsoft Teams enabled E2EE for 1:1 calls but not group calls or channels as of early 2026, and enabling E2EE disables features like recording, live captions, and compliance archiving that enterprises depend on. The fundamental tension between E2EE and enterprise requirements for DLP, eDiscovery, and compliance recording has no clean technical resolution, and platform vendors are navigating this trade-off differently with no industry consensus emerging.
- AI meeting assistants and copilots that join calls to take notes, summarise discussions, and generate action items create a significant and largely unaddressed data exposure risk. These tools process real-time audio and video streams through cloud-based AI models, potentially exposing confidential discussions to third-party providers. Guest participants may not be aware that an AI assistant is processing the meeting, raising consent and regulatory questions under GDPR and similar frameworks. Enterprise governance policies for AI meeting assistants are still forming.
- DLP for messaging platforms lags behind DLP for email and file sharing by several years. The real-time, informal nature of chat messages -- combined with rich media, reactions, threads, and integrations with bots and apps -- makes content classification and policy enforcement significantly harder than for structured email. Emerging approaches use ML-based content classification to detect sensitive data in chat streams, but false positive rates remain high enough to be disruptive in fast-moving collaborative conversations.
- Ephemeral messaging compliance is creating regulatory tension. Features like disappearing messages and auto-delete timers in platforms like Signal, WhatsApp, and even Teams are popular with users but may violate records retention requirements in regulated industries. Financial services regulators including the SEC and FCA have imposed significant fines for off-channel communications on ephemeral messaging platforms, yet prohibiting these tools entirely pushes usage further into shadow IT where it is completely invisible.
- Guest access governance across collaboration platforms is operationally immature at most organisations. The average enterprise accumulates thousands of external guest accounts across Teams, Slack, and other platforms, with no automated lifecycle management or cross-platform visibility. Emerging identity governance solutions are beginning to offer unified guest access reviews, but the lack of standardised federation protocols across competing platforms means that revoking a departing partner's access requires manual action on each platform separately.

## Patrones relacionados

- [SP-001 · Módulo cliente](../SP-001/README.md) · 
- [SP-002 · Módulo servidor](../SP-002/README.md) · 
- [SP-013 · Seguridad de datos](../SP-013/README.md) · 
- [SP-019 · Intercambio seguro de archivos](../SP-019/README.md) · 
- [SP-020 · TLS para transporte de correo](../SP-020/README.md) · 
- [SP-022 · Seguridad del directorio](../SP-022/README.md) · 
- [SP-025 · Monitoreo y detección avanzada](../SP-025/README.md) · 

## Referencias originales

- [NIST SP 800-46 Rev 2: Guide to Enterprise Telework, Remote Access, and BYOD Security](https://csrc.nist.gov/publications/detail/sp/800-46/rev-2/final) — NIST guidance on securing remote access technologies including collaboration tools, VPN, and remote desktop. Covers policy, architecture, and endpoint security for telework scenarios.
- [CISA Guidance on Securing Video Conferencing](https://www.cisa.gov/news-events/alerts/2020/04/02/fbi-releases-guidance-defending-against-vtc-hijacking-and-zoom-bombing) — CISA and FBI guidance on securing video teleconferencing against hijacking (Zoom-bombing), unauthorised access, and eavesdropping. Includes practical configuration recommendations.
- [Microsoft: Security and Compliance in Microsoft Teams](https://learn.microsoft.com/en-us/microsoftteams/security-compliance-overview) — Microsoft's overview of security and compliance in Teams: two-factor authentication and single sign-on, encryption, Conditional Access, sensitivity labels, data loss prevention and retention, and how Teams relies on SharePoint and Exchange.
- [CIS Benchmark for Microsoft Teams](https://www.cisecurity.org/benchmark/microsoft_365) — Center for Internet Security benchmark providing prescriptive security configuration guidance for Microsoft 365 including Teams, SharePoint, and Exchange Online.
- [ENISA Secure Use of Online Collaboration Tools](https://www.enisa.europa.eu/news/enisa-news/tips-for-selecting-and-using-online-communication-tools) — European guidance on selecting and securely configuring online collaboration tools, with emphasis on data protection, encryption, and privacy considerations under GDPR.
- [OWASP Testing Guide - Web Application Security](https://owasp.org/www-project-web-security-testing-guide/) — Relevant for browser-based collaboration platforms. Covers authentication testing, session management, input validation, and other web application security concerns applicable to collaboration tools.

## Extensión interna ATLAS

Sin correspondencia de dominio derivada del modelo L2.

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-021/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
