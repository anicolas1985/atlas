# SP-036 · Respuesta a incidentes

**Estado OSA:** Activo · **Título original:** Incident Response

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-036-incident-response.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-036/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-12 · Respuesta a incidentes y continuidad](../../capacidades/CA-12/README.md) — Plan IR y biblioteca de playbooks

## Descripción y guía de implementación (original en inglés)

End-to-end incident response pattern covering preparation, detection, triage, containment, eradication, recovery, and post-incident review. Addresses organisational structure, playbook design, communication protocols, regulatory notification, forensic evidence handling, and continuous improvement. Maps 33 NIST 800-53 controls across the full incident lifecycle with emphasis on financial services regulatory obligations.

### description

Incident Response is the organised approach to managing the aftermath of a security breach or attack. Its purpose is to limit damage, reduce recovery time and cost, and learn from every event to strengthen defences. Despite being universally acknowledged as essential, incident response remains one of the weakest capabilities in most organisations -- not because the theory is complex, but because effective response requires preparation, practice, and organisational muscle memory that cannot be improvised during a crisis.

The incident response lifecycle has seven phases. Preparation builds the capability before incidents occur: team structure, playbooks, communication plans, tools, relationships with legal and law enforcement, and regular exercises. Detection and Analysis identifies potential incidents through monitoring, alerts, user reports, and external notification, then determines scope, severity, and initial classification. Triage prioritises the response based on business impact, regulatory obligations, and available resources. Containment limits the blast radius through network isolation, credential revocation, and system quarantine -- balancing speed of containment against evidence preservation. Eradication removes the root cause: malware, backdoors, compromised credentials, and the vulnerability that enabled initial access. Recovery restores systems to normal operation with enhanced monitoring to detect any recurrence. Post-Incident Review analyses the full incident timeline, identifies what worked and what failed, and produces concrete improvements to detection, response, and prevention.

Two aspects distinguish mature incident response from immature. First, the recognition that incident response is a team sport: it requires coordination across security operations, IT operations, legal, communications, executive leadership, and often external parties including regulators, law enforcement, and incident response retainers. The incident commander role -- a single accountable person who coordinates all workstreams -- is critical. Second, the understanding that you cannot design your incident response process during an incident. Every decision that can be made in advance -- escalation criteria, communication templates, containment procedures, regulatory notification triggers -- must be documented and tested before the crisis hits.

For regulated entities, incident response carries specific obligations. Financial services firms must notify regulators within defined timeframes (often within hours of detection). Data breaches require notification under GDPR, DORA, and equivalent regulations. Critical national infrastructure operators have additional reporting obligations to NCSC and sector regulators. This pattern addresses these obligations as architectural requirements, not afterthoughts.

### keyControlAreas

    [
      "Incident Response Programme and Preparation (IR-01, IR-02, IR-08, PL-02, PM-14): Preparation is the foundation that determines everything else. IR-01 establishes incident response policy: scope (what constitutes a security incident), authority (who can authorise containment actions including system shutdown), roles and responsibilities, and integration with the wider risk management framework. IR-02 mandates incident response training for all team members: role-specific training for incident handlers, tabletop exercises for leadership, and awareness training for the broader organisation on reporting obligations. IR-08 defines the incident response plan: a living document that covers team structure, escalation procedures, classification criteria, containment strategies for common scenarios, communication templates, and contact details for all stakeholders including out-of-hours contacts. PL-02 documents the incident response architecture in the security plan: how IR integrates with monitoring (SP-031), how it interfaces with business continuity (SP-034), and how it aligns with regulatory expectations. PM-14 ensures the programme is tested regularly: quarterly tabletop exercises, annual full-scale simulations, and after-action reviews that drive improvement. Preparation also means pre-positioning: retainer agreements with external incident response firms, pre-approved legal counsel, relationships with law enforcement contacts, and pre-staged forensic tools and clean media.",
      "Detection, Classification, and Triage (IR-04, IR-05, SI-04, AU-06, CA-07): Detection is the transition from monitoring to response. IR-04 handles initial incident identification from multiple sources: SIEM alerts, EDR detections, user reports (phishing, suspicious behaviour), external notification (threat intelligence, law enforcement tip-off, customer complaint), and proactive threat hunting. IR-05 provides continuous incident monitoring: tracking the developing picture as new indicators emerge and the scope becomes clearer. SI-04 feeds real-time system monitoring data to the triage process: what systems are affected, what data may be compromised, what the adversary appears to be doing now. AU-06 analyses audit records to establish the incident timeline: when did initial compromise occur, what actions has the adversary taken, what data has been accessed or exfiltrated. CA-07 provides continuous monitoring context: is this an isolated event or part of a broader campaign? Classification uses a severity model: Critical (active data exfiltration from crown jewel systems, destructive attack in progress), High (confirmed compromise with lateral movement, regulatory notification likely required), Medium (confirmed compromise contained to single system, no sensitive data access confirmed), Low (attempted or unsuccessful attack, policy violation). Triage determines response priority and resource allocation based on classification.",
      "Containment Strategies (IR-04, SC-07, AC-02, AC-04, SI-04): Containment is the most time-critical phase. IR-04 executes containment actions through predefined strategies for common incident types. SC-07 enables network-level containment: isolating compromised segments through firewall rules, VLAN changes, or SDN policy, while preserving network connectivity for forensic data collection. AC-02 provides identity-level containment: disabling compromised accounts, forcing password resets, revoking active sessions across all systems, and temporarily elevating monitoring on related accounts. AC-04 controls information flow to prevent ongoing data exfiltration: blocking outbound connections to known C2 infrastructure, restricting data movement from compromised segments, and enabling enhanced DLP monitoring. SI-04 provides ongoing monitoring during containment to confirm effectiveness: is the adversary attempting to pivot to other systems, are new indicators appearing, is the containment holding. Containment must balance three competing priorities: speed (contain before the adversary achieves their objective), evidence preservation (capture volatile data before it is lost), and business continuity (minimise disruption to operations). Short-term containment stops the immediate bleeding; long-term containment maintains the quarantine while eradication is planned and executed.",
      "Evidence Handling and Forensic Investigation (AU-09, IR-04, AU-02, AU-03, SI-04): Evidence handling must be forensically sound from the first moment. AU-09 protects audit information from tampering: ensuring that log data, memory captures, and disk images are cryptographically hashed and stored on write-protected media. Chain of custody must be maintained from collection through analysis to potential legal proceedings. IR-04 includes forensic investigation as a core incident handling function: determining initial access vector, mapping adversary movement through the environment, identifying all compromised systems and accounts, and assessing data exposure. AU-02 ensures the right events were logged in the first place: authentication events, process execution, network connections, file access, and configuration changes on affected systems. AU-03 validates that audit record content is sufficient for investigation: timestamps, user identifiers, source addresses, actions performed, and outcomes. SI-04 provides additional forensic data from system monitoring: endpoint telemetry, network flow data, and DNS query logs. Memory forensics must be performed before containment actions that would destroy volatile evidence (rebooting, reimaging). Disk forensics uses verified images, never the original media. All forensic findings feed into the incident timeline that drives eradication and recovery decisions.",
      "Communication and Stakeholder Management (IR-06, IR-07, PM-14, PL-04): Communication during an incident is as critical as technical response. IR-06 defines incident reporting: internal escalation (who needs to know, when, and what), regulatory notification (trigger criteria, timeframes, required content), law enforcement notification (when to involve police, NCA, or FBI), and customer/member notification (when personal data or service integrity is affected). IR-07 provides incident response assistance: the incident commander coordinates all communication through a single point to prevent conflicting messages. PM-14 ensures communication procedures are tested during exercises: can you reach the CEO at 2am, does the regulatory notification template work, do you know the NCSC reporting portal login. PL-04 defines rules of behaviour during incidents: what can be said externally, who is authorised to speak to media or regulators, and how to handle speculation. Communication cadence must be defined: hourly situation reports during active incidents, daily summaries during extended containment, and formal closure notifications. For regulated entities, specific notification obligations apply: GDPR requires notification to the ICO within 72 hours of becoming aware of a personal data breach; DORA mandates initial notification to competent authorities without undue delay; FCA expects notification of material operational incidents. Pre-drafted notification templates with fill-in-the-blank fields dramatically reduce time-to-notify under pressure.",
      "Eradication and Recovery (IR-04, CP-10, SI-07, CM-02, RA-05): Eradication removes the adversary completely. IR-04 at the eradication phase includes: removing malware and backdoors from all affected systems, closing the vulnerability that enabled initial access, revoking and reissuing all potentially compromised credentials (not just confirmed ones), and validating that no persistence mechanisms remain. CP-10 governs system recovery and reconstitution: rebuilding affected systems from known-good images rather than attempting to clean compromised systems, restoring data from verified backups, and validating system integrity before returning to production. SI-07 verifies software and firmware integrity on recovered systems: ensuring that operating systems, applications, and configurations match known-good baselines. CM-02 re-establishes baseline configurations: any configuration drift discovered during the incident must be corrected during recovery. RA-05 scans recovered systems for residual vulnerabilities before they return to production. Recovery must be coordinated: if the adversary detects eradication in progress before it is complete, they may accelerate their objectives or destroy evidence. Simultaneous eradication across all affected systems is preferred over sequential cleanup that gives the adversary time to react.",
      "Post-Incident Review and Continuous Improvement (IR-04, IR-06, CA-02, PM-14, AT-03): Every incident is a learning opportunity. IR-04 mandates post-incident analysis: a blameless review conducted within two weeks of incident closure that examines the full timeline, identifies what detection rules fired and which missed, evaluates containment and eradication effectiveness, and assesses communication and coordination. IR-06 produces the formal incident report: executive summary, detailed timeline, root cause analysis, impact assessment, and remediation actions with owners and deadlines. CA-02 assesses controls that failed or were absent: every gap becomes a tracked remediation item. PM-14 integrates lessons learned into the testing programme: new scenarios for tabletop exercises, updated detection rules, revised playbooks. AT-03 provides targeted training where the review identified skill gaps. The post-incident review must produce concrete outputs: new or updated detection rules (deployed within days, not months), revised playbooks, updated communication templates, infrastructure changes to prevent recurrence, and metrics updates (time-to-detect, time-to-contain, time-to-recover). Organisations that treat post-incident review as a compliance exercise rather than a genuine improvement mechanism repeat the same failures.",
      "Incident Response Team Structure and Readiness (IR-02, PS-01, PS-07, AT-03, PM-14): The incident response team is the human capability that makes everything else work. IR-02 provides training across multiple tiers: Tier 1 analysts handle initial triage and routine incidents, Tier 2 analysts conduct deeper investigation and coordinate containment, Tier 3 specialists handle advanced forensics, malware analysis, and threat hunting. PS-01 defines personnel security policies for IR team members: they require enhanced vetting given their access to sensitive forensic data and their role in high-stakes decisions. PS-07 manages external personnel: retainer incident response firms, forensic specialists, and legal counsel who augment internal capability during major incidents. AT-03 provides role-based training: incident commanders need leadership and communication skills, technical analysts need forensic tools proficiency, and business liaisons need regulatory knowledge. PM-14 ensures readiness through regular exercises and metrics: mean-time-to-acknowledge, mean-time-to-triage, and mean-time-to-contain measured across real incidents and exercises. On-call rotations, escalation procedures, and war room logistics must be maintained and tested. The incident commander role is paramount: a single person with authority to make decisions, allocate resources, and coordinate across all workstreams, who is trained in crisis management and can operate effectively under sustained pressure."
    ]

### assumptions

The organisation has security monitoring capability that can detect incidents (see SP-031). An incident response team exists or can be assembled from available personnel. Legal counsel is available who understands cyber incident obligations including regulatory notification. Management has pre-authorised containment actions including system isolation and account suspension. Communication channels exist that do not depend on potentially compromised infrastructure (out-of-band communication). Forensic tools and clean media are available or can be obtained quickly. Relationships with law enforcement and regulators are established before they are needed.

### typicalChallenges

The most common failure is lack of preparation: organisations that have not tested their incident response plan discover its gaps during a real incident, when the cost of discovery is highest. Incident classification is subjective and politically charged: nobody wants to declare a Critical incident with its mandatory notifications and executive involvement. Containment decisions involve difficult trade-offs: isolating a compromised production system stops the adversary but also stops the business. Evidence preservation conflicts with rapid containment: the fastest way to stop an attack (reimaging the system) destroys the forensic evidence needed to understand it. Communication breaks down under pressure: stakeholders receive conflicting information, regulatory notifications are delayed because nobody is sure of the trigger criteria, and media enquiries are handled ad hoc. Skilled incident responders are scarce and expensive: retainer agreements provide surge capability but response time SLAs may not meet the urgency of a fast-moving incident. Post-incident reviews are deprioritised as teams return to normal operations, losing the learning opportunity. Shadow IT and undocumented systems create blind spots: you cannot respond to an incident on a system you do not know exists. Cloud environments add complexity: incident response in AWS/Azure/GCP requires different tools, different access models, and different forensic approaches than on-premises.

### indications

This pattern applies to every organisation that operates information systems -- incident response capability is not optional. It is particularly critical for: regulated financial services firms with notification obligations to FCA, PRA, BoE, or equivalent regulators, organisations subject to GDPR or equivalent data protection regulations, critical national infrastructure operators with NCSC reporting obligations, organisations that process payment card data (PCI DSS requirement 12.10), healthcare organisations subject to breach notification requirements, any organisation that has experienced an incident and recognised the need for structured response capability, and organisations with cyber insurance that requires demonstrated incident response capability.

### contraIndications

There are no contraindications for incident response capability -- every organisation needs it. The scale and formality of the capability varies: a five-person startup needs a documented plan and tested communication procedure, not a 24/7 SOC. Very small organisations should consider managed detection and response (MDR) services that include incident response capability rather than building in-house. Organisations that outsource all IT to managed service providers still need their own incident response plan -- the MSP handles technical response, but the organisation retains responsibility for business decisions, regulatory notification, and stakeholder communication.

### threatResistance

Incident Response does not prevent threats -- it limits their impact when prevention fails. Effective incident response transforms potential catastrophes into manageable events. Ransomware impact is limited by rapid containment that prevents encryption from spreading, combined with recovery from immutable backups (IR-04, SC-07, CP-10). Data breach impact is limited by early detection that reduces the volume of exposed data, combined with rapid notification that meets regulatory obligations and preserves customer trust (IR-04, IR-06, AU-06). Business email compromise impact is limited by trained staff who report suspicious activity and rapid response that claws back fraudulent transactions (IR-04, AT-02, IR-07). Supply chain compromise impact is limited by forensic investigation that determines the scope of exposure and coordinated eradication across all affected systems (IR-04, SI-07, SR-10). Insider threat impact is limited by monitoring that detects anomalous behaviour and response procedures that preserve evidence for disciplinary or legal proceedings (AU-06, IR-04, PS-04). The key metric is dwell time: the gap between initial compromise and detection. Industry average dwell time remains measured in weeks to months. Organisations with mature incident response capability measure it in hours to days, dramatically reducing the impact of every incident type.

## Amenazas y controles

### T-IR-001 · Ransomware deployment requiring immediate containment and recovery



Controles: [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [CP-10 · System Recovery and Reconstitution](../../controles/CP/CP-10/README.md), [IR-08 · Incident Response Plan](../../controles/IR/IR-08/README.md)

### T-IR-002 · Data breach requiring regulatory notification within defined timeframes



Controles: [IR-06 · Incident Reporting](../../controles/IR/IR-06/README.md), [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md), [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md)

### T-IR-003 · Business email compromise with fraudulent financial transactions



Controles: [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [IR-07 · Incident Response Assistance](../../controles/IR/IR-07/README.md), [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md)

### T-IR-004 · Advanced persistent threat with extended dwell time



Controles: [IR-05 · Incident Monitoring](../../controles/IR/IR-05/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md)

### T-IR-005 · DDoS attack disrupting critical services



Controles: [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [IR-08 · Incident Response Plan](../../controles/IR/IR-08/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [CP-08 · Telecommunications Services](../../controles/CP/CP-08/README.md)

### T-IR-006 · Insider threat requiring evidence preservation for legal proceedings



Controles: [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md), [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [PS-04 · Personnel Termination](../../controles/PS/PS-04/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md)

### T-IR-007 · Supply chain compromise affecting trusted software



Controles: [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md), [SR-10 · Inspection of Systems or Components](../../controles/SR/SR-10/README.md), [IR-06 · Incident Reporting](../../controles/IR/IR-06/README.md)

### T-IR-008 · Incident response failure due to untested or outdated plans



Controles: [IR-02 · Incident Response Training](../../controles/IR/IR-02/README.md), [IR-03 · Incident Response Testing](../../controles/IR/IR-03/README.md), [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md), [IR-08 · Incident Response Plan](../../controles/IR/IR-08/README.md)

### T-IR-009 · Evidence destruction through premature containment actions



Controles: [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md), [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [IR-02 · Incident Response Training](../../controles/IR/IR-02/README.md), [AT-03 · Role-based Training](../../controles/AT/AT-03/README.md)

### T-IR-010 · Communication failure during crisis causing regulatory or reputational harm



Controles: [IR-06 · Incident Reporting](../../controles/IR/IR-06/README.md), [IR-07 · Incident Response Assistance](../../controles/IR/IR-07/README.md), [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md), [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md)

### T-IR-011 · Repeat compromise due to incomplete eradication



Controles: [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md)

### T-IR-012 · Cloud-specific incident requiring different tools and access models



Controles: [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [IR-08 · Incident Response Plan](../../controles/IR/IR-08/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [SA-09 · External System Services](../../controles/SA/SA-09/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-02 · Account Management](../../controles/AC/AC-02/README.md) | important |  |
| [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md) | important |  |
| [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md) | important |  |
| [AT-03 · Role-based Training](../../controles/AT/AT-03/README.md) | critical |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | important |  |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | important |  |
| [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md) | critical |  |
| [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md) | critical |  |
| [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md) | important |  |
| [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md) | important |  |
| [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md) | important |  |
| [CP-08 · Telecommunications Services](../../controles/CP/CP-08/README.md) | standard |  |
| [CP-10 · System Recovery and Reconstitution](../../controles/CP/CP-10/README.md) | important |  |
| [IR-01 · Policy and Procedures](../../controles/IR/IR-01/README.md) | critical |  |
| [IR-02 · Incident Response Training](../../controles/IR/IR-02/README.md) | critical |  |
| [IR-03 · Incident Response Testing](../../controles/IR/IR-03/README.md) | critical |  |
| [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md) | critical |  |
| [IR-05 · Incident Monitoring](../../controles/IR/IR-05/README.md) | critical |  |
| [IR-06 · Incident Reporting](../../controles/IR/IR-06/README.md) | critical |  |
| [IR-07 · Incident Response Assistance](../../controles/IR/IR-07/README.md) | important |  |
| [IR-08 · Incident Response Plan](../../controles/IR/IR-08/README.md) | critical |  |
| [PL-02 · System Security and Privacy Plans](../../controles/PL/PL-02/README.md) | standard |  |
| [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md) | important |  |
| [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md) | critical |  |
| [PS-01 · Policy and Procedures](../../controles/PS/PS-01/README.md) | standard |  |
| [PS-04 · Personnel Termination](../../controles/PS/PS-04/README.md) | standard |  |
| [PS-07 · External Personnel Security](../../controles/PS/PS-07/README.md) | important |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | important |  |
| [SA-09 · External System Services](../../controles/SA/SA-09/README.md) | standard |  |
| [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md) | important |  |
| [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md) | critical |  |
| [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md) | important |  |
| [SR-10 · Inspection of Systems or Components](../../controles/SR/SR-10/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Preparation

- Develop and maintain incident response playbooks for top 5 scenarios: ransomware, BEC, data breach, DDoS, insider threat
- Establish retainer agreement with external IR firm (24-hour response SLA) and pre-approve legal counsel for cyber incidents
- Build out-of-band communication capability: pre-configured Signal group for IR team, printed contact cards, satellite phone for DR
- Pre-draft regulatory notification templates: FCA material incident, ICO breach notification, NCSC incident report with fill-in fields

### Detection and Triage

- SOC analyst receives high-severity alert: EDR detects credential dumping tool (Mimikatz) on domain controller at 02:17
- Tier 2 analyst validates alert, confirms not false positive, classifies as High severity, activates incident response process
- Incident commander assembled within 30 minutes, initial situation report distributed to IR team and CISO
- First 60 minutes: scope assessment identifies 3 compromised systems, 1 compromised admin account, lateral movement confirmed

### Containment and Eradication

- Network isolation: compromised servers moved to quarantine VLAN via automated EDR action within 15 minutes of confirmation
- Identity containment: compromised admin account disabled, all Kerberos tickets invalidated, KRBTGT password reset twice
- Evidence preservation: memory dumps captured from all 3 compromised systems before reimaging, disk images created and hashed
- Eradication: all 3 systems rebuilt from gold images, compromised credentials rotated, initial access vulnerability (unpatched VPN) patched

### Recovery and Post-Incident

- Rebuilt systems returned to production with enhanced monitoring: additional EDR telemetry, 24-hour manual review of all alerts
- Regulatory notification: FCA material incident notification filed within 4 hours of confirmed compromise, NCSC notified same day
- Post-incident review completed within 10 days: 14 findings, 8 detection improvements, 3 process changes, 2 architecture changes
- Lessons deployed: new sigma rules for credential dumping techniques, VPN patching escalated to 24-hour SLA, tabletop exercise scheduled

### Developing Areas

- Ransomware negotiation and payment decisions remain ethically and legally unsettled. Law enforcement agencies discourage payment but acknowledge that some organisations face existential threat without decryption keys. The emergence of ransomware negotiation firms, cryptocurrency tracing services, and OFAC sanctions screening for ransomware payments has created a de facto commercial ecosystem around an activity that many jurisdictions are considering criminalising. Incident response plans must address payment decisions explicitly rather than deferring them to crisis mode.
- Cross-border incident response legal coordination is increasingly complex as regulatory notification timelines proliferate. An organisation operating across EU, UK, US, and APAC jurisdictions may face simultaneous notification obligations to 5-10 regulators with different timelines (72 hours GDPR, 24 hours DORA, 4 hours FCA material incident), different content requirements, and different legal privilege implications. No harmonised notification framework exists, and legal coordination during an active incident consumes resources that should be focused on containment.
- IR automation and orchestration through SOAR platforms is maturing but unevenly adopted. Approximately 40% of large enterprises have deployed SOAR, but most use it for alert enrichment and ticket creation rather than automated containment actions. The gap between SOAR's potential (automated isolation, credential revocation, forensic collection) and actual deployment (manual playbooks with some enrichment) reflects legitimate concerns about automated actions causing business disruption without human judgement.
- Incident response for cloud-native environments requires fundamentally different tooling and skills. Traditional forensic techniques (disk imaging, memory capture) do not translate directly to serverless functions, ephemeral containers, and managed services where the underlying infrastructure is inaccessible. Cloud-native IR relies on API-based log collection, cloud trail analysis, and provider-specific forensic capabilities that most IR teams are still learning.
- Supply chain incident coordination -- responding to compromises that affect multiple organisations through a shared vendor (SolarWinds, MOVEit, CrowdStrike model) -- lacks established playbooks. The coordination problem involves information sharing between affected organisations, managing vendor communication, aligning disclosure timelines, and avoiding competitive disadvantage. ISACs provide some coordination infrastructure, but the speed and scale of modern supply chain incidents consistently outpace available coordination mechanisms.

## Patrones relacionados

- [SP-025 · Monitoreo y detección avanzada](../SP-025/README.md) · 
- [SP-029 · Arquitectura Zero Trust](../SP-029/README.md) · 
- [SP-031 · Monitoreo y respuesta de seguridad](../SP-031/README.md) · 
- [SP-034 · Ciberresiliencia](../SP-034/README.md) · 
- [SP-035 · Pruebas ofensivas de seguridad](../SP-035/README.md) · 

## Referencias originales

- [NIST SP 800-61 Rev 3: Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final) — NIST's incident response guide. Rev 3 (April 2025) replaced the Computer Security Incident Handling Guide, whose phases the lifecycle in this pattern builds on. It sets incident response recommendations against the six CSF 2.0 Functions and maps those earlier phases to them.
- [SANS Incident Handler's Handbook](https://www.sans.org/white-papers/33901/) — Practical, hands-on guide to incident handling including preparation, identification, containment, eradication, recovery, and lessons learned.
- [NIST SP 800-53 Rev 5: Security and Privacy Controls](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final) — The control catalogue referenced throughout this pattern. Incident Response (IR) family is primary, supported by Audit and Accountability (AU) and System and Information Integrity (SI).
- [CISA: Federal Incident Notification Guidelines](https://www.cisa.gov/incident-notification-guidelines) — US federal incident notification requirements and guidelines. Useful reference for understanding notification obligations and classification criteria.
- [UK NCSC: Incident Management Guidance](https://www.ncsc.gov.uk/collection/incident-management) — The UK National Cyber Security Centre's guidance on incident management covering preparation, response, and recovery with practical worksheets.
- [FIRST CSIRT Services Framework v2.1](https://www.first.org/standards/frameworks/csirts/csirt_services_framework_v2.1) — Framework for defining incident response team services and maturity. Useful for structuring the IR function and measuring capability.
- [EU GDPR: Articles 33-34 (Breach Notification)](https://gdpr-info.eu/art-33-gdpr/) — GDPR breach notification requirements: 72-hour notification to supervisory authority, notification to data subjects when high risk. Defines the legal baseline for breach notification in the EU/UK.
- [IOSCO: Cyber Resilience for Financial Market Infrastructures](https://www.iosco.org/library/pubdocs/pdf/IOSCOPD528.pdf) — IOSCO guidance on cyber resilience for exchanges, clearing houses, and other financial market infrastructure. Defines incident response expectations for the financial sector.

## Extensión interna ATLAS

- [Dominio contencion-y-recuperacion](../../../contencion-y-recuperacion/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-036/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
