# SP-001 · Módulo cliente

**Estado OSA:** Publicado · **Título original:** Client Module

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-001-client-module.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-001/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-05 · Dispositivos y endpoints](../../capacidades/CA-05/README.md) — Gestión unificada MDM/UEM

## Descripción y guía de implementación (original en inglés)

Reusable security module defining the standard control baseline for client endpoints including desktops, laptops, and workstations. Referenced as a building block by other OSA patterns wherever a client device appears in the architecture.

### description

The Client Module is a foundational building block in the OSA pattern library. Rather than being a standalone security architecture, it encapsulates the security controls that should be applied to any client endpoint -- desktops, laptops, workstations, and similar user-facing devices. Other OSA patterns reference this module wherever a client device appears in their architecture, ensuring consistent security baselines across different deployment scenarios.

Client endpoints are among the most attacked surfaces in any organisation. They are where users interact with data, authenticate to services, browse the web, open email attachments, and connect removable media. Every major breach category -- phishing, ransomware, credential theft, insider threat, data exfiltration -- either originates at or passes through the client endpoint. The controls in this module address that reality across multiple dimensions: access control, system hardening, malware protection, audit logging, cryptographic services, vulnerability management, and incident response readiness.

The module covers 80 controls spanning 16 NIST 800-53 control families. Access control (AC) provides the authentication and session management foundation. Configuration management (CM) ensures endpoints are built from hardened baselines with least-functionality principles. System and information integrity (SI) addresses malware protection, patch management, and software integrity verification. Audit and accountability (AU) ensures that endpoint activity is logged, timestamped, and protected for forensic and compliance purposes.

As a module rather than a pattern, the Client Module is designed for composition. It does not prescribe network architecture, perimeter controls, or server-side protections -- those are handled by the patterns that reference it. This separation of concerns allows architects to reason about client security independently while ensuring that every pattern incorporating client endpoints inherits a proven, comprehensive control set. When the Client Module is updated, all referencing patterns benefit automatically.

Practitioners implementing this module should pay particular attention to the interplay between endpoint hardening (CM-02, CM-06, CM-07), malware protection (SI-03), and vulnerability management (RA-05, SI-02). These three areas form the core defensive triad for client endpoints. Without all three operating effectively, the endpoint becomes a reliable entry point for adversaries.

### keyControlAreas

    [
      "Access Control and Session Management (AC-03, AC-06, AC-07, AC-11, AC-12): Access enforcement and least privilege are the first line of defence on any client endpoint. AC-03 ensures that the operating system and applications enforce authorised access based on policy. AC-06 restricts users and processes to the minimum privileges necessary, preventing lateral movement and privilege escalation after initial compromise. AC-07 locks accounts or introduces delays after repeated failed login attempts, defending against brute-force and credential-stuffing attacks. AC-11 and AC-12 handle session lock and termination, ensuring that unattended workstations do not become open doors. Implementation typically involves Group Policy or MDM-enforced screen lock timeouts, idle session termination, and role-based access control at the OS level.",
      "Configuration Management and Hardening (CM-02, CM-06, CM-07, CM-08): These controls define the security posture of the endpoint before it ever connects to the network. CM-02 establishes a baseline configuration -- a gold image or configuration-as-code template that every client is built from. CM-06 enforces specific security settings: disabled unnecessary services, restricted registry keys, hardened browser configurations, and enforced security policies. CM-07 applies least functionality by removing or disabling software, ports, protocols, and services that are not required for the user's role. CM-08 maintains an accurate inventory of all endpoint hardware and software components, which is essential for vulnerability management and licence compliance. Without strong configuration management, every other control operates on an uncertain foundation.",
      "Malware Protection and Software Integrity (SI-03, SI-07, SI-06, SA-06, SA-07): Malware protection on the client endpoint must be multi-layered. SI-03 mandates anti-malware capabilities with automatic signature updates, real-time scanning, and behavioural detection. SI-07 verifies the integrity of software and firmware, detecting unauthorised modifications that could indicate rootkit installation or supply chain compromise. SI-06 provides runtime verification that security functions are operating correctly. SA-06 and SA-07 control software installation, restricting what users can install and ensuring that only authorised, licensed software runs on endpoints. Modern implementations combine traditional AV with EDR (endpoint detection and response), application whitelisting, and code signing verification.",
      "Audit Logging and Accountability (AU-02, AU-03, AU-08, AU-09, AU-11): Comprehensive audit logging on client endpoints is essential for incident investigation, compliance evidence, and threat detection. AU-02 defines which events are auditable -- logon/logoff, privilege use, file access, process execution, configuration changes, and security-relevant application events. AU-03 specifies the content of each audit record: timestamp, source, event type, user identity, outcome, and affected object. AU-08 ensures accurate timestamps synchronized via NTP, critical for correlating events across distributed systems. AU-09 protects audit logs from tampering or deletion by local users or malware. AU-11 defines retention periods aligned with organisational and regulatory requirements. Logs should be forwarded to a central SIEM in near-real-time to survive endpoint compromise.",
      "Vulnerability and Patch Management (RA-05, SI-02, SI-05): Client endpoints accumulate vulnerabilities rapidly through operating system flaws, browser vulnerabilities, application bugs, and driver issues. RA-05 requires regular vulnerability scanning to identify missing patches and misconfigurations. SI-02 mandates timely flaw remediation -- patching operating systems, browsers, productivity suites, and third-party applications within defined SLAs based on severity. SI-05 ensures that security alerts and advisories from vendors and CERTs are monitored and acted upon. The combination of scanning, patching, and advisory monitoring creates a continuous vulnerability management cycle. Organisations should target 24-48 hours for critical patches and 14 days for high-severity patches on client endpoints.",
      "Cryptographic Services (SC-12, SC-13, IA-07): Client endpoints handle sensitive data in transit and at rest, requiring robust cryptographic capabilities. SC-12 covers cryptographic key establishment and management, including certificate lifecycle management for TLS, S/MIME, and disk encryption keys. SC-13 mandates the use of approved cryptographic algorithms and implementations -- this means TLS 1.2+ for network communications, AES-256 for disk encryption, and FIPS-validated or equivalent cryptographic modules where required. IA-07 ensures that cryptographic modules themselves authenticate correctly. Practical implementation includes full-disk encryption (BitLocker, FileVault), certificate-based authentication, and hardware TPM integration for key storage.",
      "Incident Response Readiness (IR-04, IR-05, IR-06, IR-07): Every client endpoint is a potential incident source, and the module must support rapid detection, containment, and investigation. IR-04 covers incident handling procedures specific to endpoint events: malware detection, unauthorised access attempts, data loss indicators, and anomalous behaviour. IR-05 provides continuous incident monitoring through EDR telemetry and SIEM integration. IR-06 defines how endpoint incidents are reported and escalated. IR-07 ensures that incident response assistance is available -- whether through internal SOC, managed detection and response (MDR), or vendor support channels. Endpoints should be capable of remote isolation for containment without requiring physical access."
    ]

### assumptions

The organisation maintains a centralised endpoint management capability (MDM, SCCM, Intune, or equivalent) that can enforce configuration baselines and deploy patches. Network connectivity exists for log forwarding, signature updates, and remote management. Users operate with standard (non-administrative) privileges by default. The organisation has defined data classification policies that inform endpoint encryption and data handling controls. Hardware supports modern security features including TPM, Secure Boot, and virtualisation-based security where applicable.

### typicalChallenges

Endpoint diversity is the primary challenge: organisations typically support multiple OS versions, hardware generations, and form factors, making uniform baseline enforcement difficult. BYOD and hybrid work models blur the boundary between corporate and personal devices, complicating control enforcement. Users with legitimate needs for elevated privileges (developers, power users) resist least-functionality restrictions. Legacy applications may require insecure configurations or older runtime environments that conflict with hardening standards. Patch deployment across distributed, intermittently-connected endpoints introduces delays that leave vulnerability windows open. Audit log volumes from endpoints can overwhelm storage and SIEM capacity without careful event selection and filtering. Balancing security controls with user productivity and system performance is a constant tension -- overly aggressive malware scanning or restrictive application whitelisting can impair daily work.

### indications

This module should be referenced by any OSA pattern that includes a client endpoint device in its architecture. It applies to corporate desktops and laptops, developer workstations, kiosk systems, shared terminals, and any user-facing computing device that processes, stores, or transmits organisational data. It is particularly relevant when building patterns for remote access, cloud computing, wireless connectivity, and any scenario where endpoints connect to organisational services.

### contraIndications

This module is not designed for mobile devices (phones, tablets) which have fundamentally different OS architectures, management models, and threat profiles -- see the Mobile Device patterns instead. It does not cover server-class systems (see SP-002 Server Module) or network infrastructure devices. IoT and embedded devices with constrained operating systems require purpose-built control sets rather than this general-purpose client module. Thin clients and virtual desktop infrastructure (VDI) endpoints may require a subset of these controls, with server-side controls handling the remainder.

### threatResistance

The Client Module addresses the full spectrum of endpoint threats. Malware infection through phishing, drive-by downloads, and removable media is countered by SI-03 malware protection, CM-07 least functionality, and SA-06/SA-07 software restrictions. Credential theft and brute-force attacks are mitigated by AC-07 lockout, IA-02 strong authentication, and SC-13 cryptographic protections. Unauthorised data access is prevented by AC-03 access enforcement and AC-06 least privilege. Data loss through theft or loss of physical devices is addressed by SC-12/SC-13 disk encryption. Insider threats are detected through AU-02/AU-03 audit logging and SI-04 monitoring. Exploitation of unpatched vulnerabilities is reduced by RA-05 scanning and SI-02 patch management. Session hijacking and unattended access are prevented by AC-11 session lock and AC-12 session termination. Supply chain and software integrity attacks are detected by SI-07 integrity verification.

## Amenazas y controles

### T-CM-001 · Malware Infection via Phishing or Drive-By Download



Controles: [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md), [SA-06 · Software Usage Restrictions](../../controles/SA/SA-06/README.md), [SA-07 · User-installed Software](../../controles/SA/SA-07/README.md), [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md)

### T-CM-002 · Credential Theft and Brute-Force Authentication Attack



Controles: [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [AC-11 · Device Lock](../../controles/AC/AC-11/README.md), [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md)

### T-CM-003 · Exploitation of Unpatched Software Vulnerabilities



Controles: [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md), [SI-05 · Security Alerts, Advisories, and Directives](../../controles/SI/SI-05/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md)

### T-CM-004 · Unauthorised Data Access and Privilege Escalation



Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md), [CM-05 · Access Restrictions for Change](../../controles/CM/CM-05/README.md)

### T-CM-005 · Data Loss from Device Theft or Physical Compromise



Controles: [SC-12 · Cryptographic Key Establishment and Management](../../controles/SC/SC-12/README.md), [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md), [MP-02 · Media Access](../../controles/MP/MP-02/README.md), [SC-04 · Information in Shared System Resources](../../controles/SC/SC-04/README.md)

### T-CM-006 · Insider Threat and Unauthorised Activity



Controles: [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md)

### T-CM-007 · Configuration Drift and Baseline Deviation



Controles: [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md), [CM-04 · Impact Analyses](../../controles/CM/CM-04/README.md), [CM-06 · Configuration Settings](../../controles/CM/CM-06/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md)

### T-CM-008 · Session Hijacking and Unattended Workstation Abuse



Controles: [AC-11 · Device Lock](../../controles/AC/AC-11/README.md), [AC-12 · Session Termination](../../controles/AC/AC-12/README.md), [SC-11 · Trusted Path](../../controles/SC/SC-11/README.md), [AU-10 · Non-repudiation](../../controles/AU/AU-10/README.md)

### T-CM-009 · Supply Chain Compromise and Software Integrity Tampering



Controles: [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md), [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md), [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md), [SI-06 · Security and Privacy Function Verification](../../controles/SI/SI-06/README.md)

### T-CM-010 · Audit Log Tampering and Evidence Destruction



Controles: [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md), [AU-04 · Audit Log Storage Capacity](../../controles/AU/AU-04/README.md), [AU-05 · Response to Audit Logging Process Failures](../../controles/AU/AU-05/README.md), [AU-11 · Audit Record Retention](../../controles/AU/AU-11/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | critical |  |
| [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md) | standard |  |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | critical |  |
| [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md) | important |  |
| [AC-08 · System Use Notification](../../controles/AC/AC-08/README.md) | standard |  |
| [AC-11 · Device Lock](../../controles/AC/AC-11/README.md) | important |  |
| [AC-12 · Session Termination](../../controles/AC/AC-12/README.md) | important |  |
| [AC-19 · Access Control for Mobile Devices](../../controles/AC/AC-19/README.md) | standard |  |
| [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md) | standard |  |
| [AT-03 · Role-based Training](../../controles/AT/AT-03/README.md) | standard |  |
| [AT-04 · Training Records](../../controles/AT/AT-04/README.md) | standard |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | critical |  |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | important |  |
| [AU-04 · Audit Log Storage Capacity](../../controles/AU/AU-04/README.md) | standard |  |
| [AU-05 · Response to Audit Logging Process Failures](../../controles/AU/AU-05/README.md) | standard |  |
| [AU-08 · Time Stamps](../../controles/AU/AU-08/README.md) | important |  |
| [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md) | important |  |
| [AU-10 · Non-repudiation](../../controles/AU/AU-10/README.md) | standard |  |
| [AU-11 · Audit Record Retention](../../controles/AU/AU-11/README.md) | standard |  |
| [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md) | standard |  |
| [CA-04 · Security Certification](../../controles/CA/CA-04/README.md) | standard |  |
| [CA-06 · Authorization](../../controles/CA/CA-06/README.md) | standard |  |
| [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md) | important |  |
| [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md) | critical |  |
| [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md) | important |  |
| [CM-04 · Impact Analyses](../../controles/CM/CM-04/README.md) | important |  |
| [CM-05 · Access Restrictions for Change](../../controles/CM/CM-05/README.md) | important |  |
| [CM-06 · Configuration Settings](../../controles/CM/CM-06/README.md) | important |  |
| [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md) | critical |  |
| [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md) | important |  |
| [CP-03 · Contingency Training](../../controles/CP/CP-03/README.md) | standard |  |
| [CP-04 · Contingency Plan Testing](../../controles/CP/CP-04/README.md) | standard |  |
| [CP-05 · Contingency Plan Update](../../controles/CP/CP-05/README.md) | standard |  |
| [CP-09 · System Backup](../../controles/CP/CP-09/README.md) | important |  |
| [CP-10 · System Recovery and Reconstitution](../../controles/CP/CP-10/README.md) | standard |  |
| [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md) | important |  |
| [IA-06 · Authentication Feedback](../../controles/IA/IA-06/README.md) | standard |  |
| [IA-07 · Cryptographic Module Authentication](../../controles/IA/IA-07/README.md) | standard |  |
| [IR-02 · Incident Response Training](../../controles/IR/IR-02/README.md) | standard |  |
| [IR-03 · Incident Response Testing](../../controles/IR/IR-03/README.md) | standard |  |
| [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md) | important |  |
| [IR-05 · Incident Monitoring](../../controles/IR/IR-05/README.md) | important |  |
| [IR-06 · Incident Reporting](../../controles/IR/IR-06/README.md) | standard |  |
| [IR-07 · Incident Response Assistance](../../controles/IR/IR-07/README.md) | standard |  |
| [MA-02 · Controlled Maintenance](../../controles/MA/MA-02/README.md) | standard |  |
| [MA-03 · Maintenance Tools](../../controles/MA/MA-03/README.md) | standard |  |
| [MA-04 · Nonlocal Maintenance](../../controles/MA/MA-04/README.md) | standard |  |
| [MA-05 · Maintenance Personnel](../../controles/MA/MA-05/README.md) | standard |  |
| [MA-06 · Timely Maintenance](../../controles/MA/MA-06/README.md) | standard |  |
| [MP-02 · Media Access](../../controles/MP/MP-02/README.md) | standard |  |
| [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md) | standard |  |
| [PS-06 · Access Agreements](../../controles/PS/PS-06/README.md) | standard |  |
| [RA-02 · Security Categorization](../../controles/RA/RA-02/README.md) | standard |  |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | important |  |
| [RA-04 · Risk Assessment Update](../../controles/RA/RA-04/README.md) | standard |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | important |  |
| [SA-02 · Allocation of Resources](../../controles/SA/SA-02/README.md) | standard |  |
| [SA-03 · System Development Life Cycle](../../controles/SA/SA-03/README.md) | standard |  |
| [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md) | standard |  |
| [SA-05 · System Documentation](../../controles/SA/SA-05/README.md) | standard |  |
| [SA-06 · Software Usage Restrictions](../../controles/SA/SA-06/README.md) | important |  |
| [SA-07 · User-installed Software](../../controles/SA/SA-07/README.md) | important |  |
| [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md) | standard |  |
| [SC-03 · Security Function Isolation](../../controles/SC/SC-03/README.md) | standard |  |
| [SC-04 · Information in Shared System Resources](../../controles/SC/SC-04/README.md) | standard |  |
| [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md) | standard |  |
| [SC-06 · Resource Availability](../../controles/SC/SC-06/README.md) | standard |  |
| [SC-11 · Trusted Path](../../controles/SC/SC-11/README.md) | standard |  |
| [SC-12 · Cryptographic Key Establishment and Management](../../controles/SC/SC-12/README.md) | important |  |
| [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md) | important |  |
| [SC-14 · Public Access Protections](../../controles/SC/SC-14/README.md) | standard |  |
| [SC-15 · Collaborative Computing Devices and Applications](../../controles/SC/SC-15/README.md) | standard |  |
| [SC-18 · Mobile Code](../../controles/SC/SC-18/README.md) | standard |  |
| [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md) | important |  |
| [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md) | important |  |
| [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md) | important |  |
| [SI-05 · Security Alerts, Advisories, and Directives](../../controles/SI/SI-05/README.md) | standard |  |
| [SI-06 · Security and Privacy Function Verification](../../controles/SI/SI-06/README.md) | standard |  |
| [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md) | important |  |
| [SI-11 · Error Handling](../../controles/SI/SI-11/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Enterprise endpoint platforms

- Microsoft Endpoint Manager (Intune) enforcing Windows security baselines and compliance policies
- CrowdStrike Falcon EDR for endpoint detection, response, and threat hunting
- VMware Workspace ONE for unified endpoint management across OS types
- Jamf Pro for macOS endpoint security configuration and compliance

### Hardening and configuration standards

- CIS Benchmarks for Windows 10/11 Enterprise providing detailed hardening settings
- DISA STIGs (Security Technical Implementation Guides) for DoD endpoint compliance
- Microsoft Security Compliance Toolkit for Group Policy baseline deployment
- macOS Security Compliance Project (mSCP) for Apple endpoint hardening

### Endpoint protection and monitoring

- Microsoft Defender for Endpoint combining AV, EDR, and vulnerability management
- SentinelOne Singularity for autonomous endpoint protection with rollback capability
- Carbon Black Cloud for application control and endpoint behavioural monitoring
- Splunk Universal Forwarder for comprehensive endpoint log collection to SIEM

### Vulnerability management

- Tenable Nessus for endpoint vulnerability scanning and compliance auditing
- Qualys VMDR for continuous endpoint vulnerability detection and remediation tracking
- WSUS or SCCM for Microsoft patch deployment across enterprise endpoints
- Ivanti Patch Management for third-party application patching on endpoints

### Developing Areas

- EDR evasion techniques are evolving faster than signature-based detection can adapt. Adversaries routinely use living-off-the-land binaries (LOLBins), reflective DLL injection, and direct syscalls to bypass endpoint agents, with new evasion frameworks appearing on underground markets monthly. Behavioural AI models and kernel-level telemetry are emerging as countermeasures, but the arms race between evasion and detection shows no signs of stabilising.
- BYOD policy enforcement on unmanaged devices remains an unsolved architectural problem. Containerisation and app-level management (Intune App Protection, Android Enterprise) provide partial isolation, but the underlying device posture -- jailbreak status, OS patch level, presence of malware -- is only partially observable on devices the organisation does not own. Privacy-preserving device attestation APIs from Apple and Google are improving but remain inconsistent across platforms and OS versions.
- Browser isolation technology is maturing as a defence against web-based threats but adoption remains below 5% of enterprises. Remote browser isolation (RBI) executes web content in disposable cloud containers, streaming only safe visual output to the endpoint, effectively eliminating drive-by downloads and browser exploit chains. However, performance overhead, rendering fidelity issues, and integration with SaaS applications that rely on local browser capabilities are limiting deployment beyond high-risk user populations.
- Endpoint attestation using hardware root of trust (TPM 2.0, Apple Secure Enclave) is becoming a prerequisite for zero-trust device compliance but the ecosystem is immature. While Windows 11 mandates TPM 2.0 and macOS leverages the Secure Enclave for boot integrity, the tooling to consume attestation signals across heterogeneous fleets and integrate them into conditional access decisions is fragmented across vendors with no interoperable standard.
- Post-quantum TLS deployment to endpoints is an emerging concern as NIST finalised its first post-quantum cryptographic standards (ML-KEM, ML-DSA) in 2024. Browser vendors are beginning hybrid key exchange trials (X25519Kyber768), but enterprise endpoint TLS stacks, VPN clients, and certificate infrastructure are years away from supporting post-quantum algorithms at scale. Organisations face a harvest-now-decrypt-later threat for data transmitted today over endpoints using classical cryptography.

## Patrones relacionados

- [SP-002 · Módulo servidor](../SP-002/README.md) · 
- [SP-006 · Red inalámbrica privada](../SP-006/README.md) · 
- [SP-007 · Hotspot inalámbrico público](../SP-007/README.md) · 
- [SP-008 · Servidor web público](../SP-008/README.md) · 
- [SP-011 · Computación cloud](../SP-011/README.md) · 
- [SP-014 · Concientización y formación](../SP-014/README.md) · 
- [SP-016 · Módulo DMZ](../SP-016/README.md) · 
- [SP-024 · Patrón iPhone](../SP-024/README.md) · 
- [SP-025 · Monitoreo y detección avanzada](../SP-025/README.md) · 

## Referencias originales

- [CIS Benchmarks for Desktop Operating Systems](https://www.cisecurity.org/cis-benchmarks) — Industry-standard hardening guides for Windows, macOS, and Linux desktop systems. Provides specific configuration settings mapped to security controls.
- [NIST SP 800-123: Guide to General Server Security](https://csrc.nist.gov/publications/detail/sp/800-123/final) — While server-focused, sections on OS hardening, patch management, and access control apply equally to client endpoints. Foundational NIST guidance.
- [NIST SP 800-70: National Checklist Program for IT Products](https://csrc.nist.gov/pubs/sp/800/70/r5/final) — Repository of security configuration checklists for operating systems and applications. Essential reference for implementing CM-02 baseline configurations.
- [Microsoft Security Baselines](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/windows-security-baselines) — Microsoft-recommended security configuration baselines for Windows endpoints including VBS, Credential Guard, and application control policies.
- [MITRE ATT&CK - Endpoint Techniques](https://attack.mitre.org/matrices/enterprise/) — Comprehensive catalogue of adversary techniques targeting endpoints. Essential for understanding what threats the Client Module controls must resist.
- [NIST SP 800-46 Rev 2: Guide to Enterprise Telework, Remote Access, and BYOD Security](https://csrc.nist.gov/publications/detail/sp/800-46/rev-2/final) — Guidance on securing client endpoints in remote access and BYOD scenarios, covering VPN, endpoint compliance checking, and data protection.

## Extensión interna ATLAS

- [Dominio fraude-digital](../../../fraude-digital/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-001/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
