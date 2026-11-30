# SP-002 · Módulo servidor

**Estado OSA:** Publicado · **Título original:** Server Module

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-002-server-module.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-002/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-09 · Cloud y plataformas](../../capacidades/CA-09/README.md) — Hardening de servidores

## Descripción y guía de implementación (original en inglés)

Reusable security module defining the standard control baseline for server systems including physical, virtual, and cloud-hosted instances. Referenced as a building block by other OSA patterns wherever a server component appears in the architecture.

### description

The Server Module is the companion to the Client Module (SP-001) and represents the other fundamental building block in the OSA pattern library. It encapsulates the security controls that should be applied to any server system -- whether physical hardware in a data centre, a virtual machine on a hypervisor, or a cloud-hosted instance. Other OSA patterns reference this module wherever a server component appears, ensuring a consistent and comprehensive security baseline across web servers, application servers, database servers, and infrastructure services.

Servers are high-value targets because they concentrate data, processing capability, and administrative access. A compromised server typically grants an attacker access to multiple users' data, lateral movement pathways into the broader network, and persistence mechanisms that survive endpoint remediation. The controls in this module address server-specific risks across access control, audit and accountability, configuration management, physical and environmental protection, system integrity, incident response, and cryptographic services.

With 90 controls spanning 15 NIST 800-53 control families, the Server Module is the most control-dense module in the OSA library. Compared to the Client Module, it adds the entire Physical and Environmental Protection (PE) family -- 12 controls covering physical access, power, cooling, fire suppression, and environmental monitoring. This reflects the reality that servers, unlike mobile endpoints, typically reside in controlled physical environments where environmental controls are as important as logical ones. The module also includes AU-06 (Audit Monitoring, Analysis, and Reporting), SC-02 (Application Partitioning), SC-10 (Network Disconnect), and SI-10 (Information Accuracy, Completeness, Validity, and Authenticity) -- controls that are more relevant to multi-user, always-on server systems than to client endpoints.

As a module rather than a standalone pattern, the Server Module is designed for composition. It defines what controls apply to the server itself, but does not prescribe network architecture, perimeter defences, or client-side protections. Patterns like SP-008 (Public Web Server), SP-011 (Cloud Computing), SP-023 (Industrial Control Systems), and SP-026 (PCI Full Environment) reference this module to inherit its baseline, then add pattern-specific controls for their particular deployment context. This modular approach means that when the Server Module is strengthened, every referencing pattern inherits the improvement.

Practitioners should focus on three foundational pillars when implementing this module: hardened baseline configuration (CM-02, CM-06, CM-07) to minimise the attack surface; comprehensive audit logging and monitoring (AU-02, AU-03, AU-06, SI-04) to detect and investigate compromise; and physical and environmental protection (PE-02 through PE-16) to ensure that the physical infrastructure supporting the server is resilient against environmental and physical access threats.

### keyControlAreas

    [
      "Access Control and Privilege Management (AC-03, AC-05, AC-06, AC-07, AC-10): Server access control is fundamentally about restricting who can do what on a system that serves many users and processes. AC-03 enforces access decisions based on security policy, typically through OS-level permissions, application-level authorisation, and database access controls. AC-05 enforces separation of duties so that no single administrator can provision accounts, modify configurations, and suppress audit logs. AC-06 implements least privilege for both human administrators and service accounts -- the principle that a web server process should not run as root, a monitoring agent should not have write access to application data, and a database administrator should not have OS-level root. AC-07 defends against brute-force attacks on server authentication interfaces, which are frequently targeted by automated scanners. AC-10 limits concurrent sessions to prevent session-based resource exhaustion and detect credential sharing.",
      "Audit Logging, Monitoring, and Analysis (AU-02, AU-03, AU-06, AU-08, AU-09, AU-11): Servers generate the richest and most security-relevant audit data in any architecture. AU-02 defines the events that must be logged: authentication attempts, privilege use, file and database access, configuration changes, process execution, and network connections. AU-03 specifies record content including timestamp, user identity, event type, resource accessed, and outcome. AU-06 is critical for servers -- it requires active monitoring, analysis, and reporting of audit logs rather than passive collection. This means SIEM integration, correlation rules, anomaly detection, and alerting on suspicious patterns such as unusual administrative access times, mass data access, or privilege escalation sequences. AU-08 ensures NTP-synchronised timestamps for cross-system correlation. AU-09 protects logs from tampering, and AU-11 defines retention aligned with compliance requirements. Servers should forward logs in near-real-time to a separate, protected log management infrastructure.",
      "Configuration Management and Server Hardening (CM-02, CM-06, CM-07, CM-08): Server hardening is the single most impactful security investment for this module. CM-02 establishes a hardened baseline configuration -- built from CIS Benchmarks, vendor security guides, or organisational standards -- that every server is deployed from. Configuration-as-code approaches (Ansible, Puppet, Chef, Terraform) make baselines repeatable, auditable, and drift-detectable. CM-06 enforces specific settings: disabled unnecessary services, restricted network listeners, hardened kernel parameters, secure default file permissions, and removal of default credentials. CM-07 applies least functionality aggressively: a web server should not have a compiler installed, a database server should not run an FTP daemon, and no server should expose management interfaces to untrusted networks. CM-08 maintains inventory of all server components including OS version, installed software, firmware versions, and network interfaces, which is essential for vulnerability management at scale.",
      "Physical and Environmental Protection (PE-02, PE-03, PE-05, PE-06, PE-09 through PE-16): This control area distinguishes the Server Module from the Client Module. Servers typically reside in data centres, server rooms, or colocation facilities where physical security is paramount. PE-02 and PE-03 control who can physically access server infrastructure through access authorisation lists, badge systems, biometric controls, and mantrap entries. PE-05 prevents unauthorised viewing of server console displays. PE-06 provides physical access monitoring through CCTV, access logs, and alarm systems. The environmental controls (PE-09 through PE-16) protect against power failures (redundant feeds, UPS, generators), fire (detection, suppression with clean agents), water damage (raised floors, leak detection), temperature and humidity excursions (precision cooling, monitoring, alerting), and controlled equipment delivery and removal (PE-16) to prevent unauthorised hardware installation or theft. For cloud-hosted servers, these controls are inherited from the cloud provider but should be validated through SOC 2 reports or equivalent attestations.",
      "Vulnerability Management and Patch Lifecycle (RA-05, SI-02, SI-05, SI-07): Server vulnerability management requires a disciplined, risk-prioritised approach. RA-05 mandates regular vulnerability scanning -- both authenticated scans that inspect installed packages and configurations, and network-level scans that identify exposed services and known vulnerabilities. SI-02 requires timely flaw remediation with patching SLAs calibrated to severity and exposure: internet-facing servers demand faster patching cycles than internal infrastructure. SI-05 ensures that vendor advisories, CVE notifications, and CERT alerts are monitored and triaged. SI-07 verifies software and firmware integrity, detecting unauthorised modifications that could indicate rootkit installation, backdoor deployment, or supply chain compromise. Server patching is more complex than endpoint patching due to availability requirements -- change windows, rolling updates, blue-green deployments, and rollback procedures must be planned. Organisations should maintain a patching cadence of 72 hours for critical vulnerabilities on internet-facing servers and 14 days for internal systems.",
      "Cryptographic Services and Secure Communications (SC-12, SC-13, SC-02, SC-10): Servers handle sensitive data at scale, requiring robust cryptographic infrastructure. SC-12 covers key management for TLS certificates, database encryption keys, API authentication tokens, and inter-service communication secrets. Automated certificate lifecycle management (ACME/Let's Encrypt, HashiCorp Vault, enterprise PKI) is essential to prevent certificate expiry outages and to enable short-lived certificates. SC-13 mandates approved algorithms: TLS 1.2+ with strong cipher suites, AES-256 for data at rest, and deprecation of legacy protocols (SSLv3, TLS 1.0/1.1, RC4, 3DES). SC-02 requires application partitioning -- separating user-facing functionality from administrative interfaces and security functions so that compromise of one component does not expose the others. SC-10 enforces network disconnect after defined inactivity periods, preventing stale connections from becoming attack vectors.",
      "Incident Response and Recovery (IR-04, IR-05, IR-06, CP-09, CP-10): Server incident response must support rapid detection, containment, forensic preservation, and recovery. IR-04 defines server-specific incident handling: isolating compromised servers without disrupting dependent services, preserving volatile memory and disk state for forensics, and coordinating with network security to block attacker C2 channels. IR-05 provides continuous monitoring through host-based IDS, file integrity monitoring, and SIEM correlation. IR-06 defines escalation and reporting procedures for server compromises, which typically have higher impact than endpoint incidents. CP-09 covers server backup with attention to backup integrity verification, encryption of backup media, and air-gapped or immutable backup copies to resist ransomware. CP-10 addresses recovery and reconstitution -- the ability to rebuild a compromised server from known-good baselines and restore data from verified backups within defined recovery time objectives."
    ]

### assumptions

The organisation operates a managed server infrastructure with centralised configuration management, patch deployment, and monitoring capabilities. Servers are deployed in environments with appropriate physical and environmental controls (data centres, server rooms, or cloud providers with equivalent attestations). Administrative access to servers is controlled through privileged access management, with individual accountability for all administrative actions. Network segmentation exists to separate server tiers (web, application, database) and restrict lateral movement. The organisation has defined service level objectives for availability that inform patching windows and recovery time targets. For cloud-hosted servers, the shared responsibility model is understood and documented.

### typicalChallenges

Server sprawl and configuration drift are persistent challenges: as the server estate grows through organic provisioning, maintaining consistent baselines becomes increasingly difficult without configuration-as-code and automated compliance scanning. Legacy servers running end-of-life operating systems or applications resist hardening and patching, creating risk pockets that compensating controls must address. Patching production servers requires careful change management to balance security urgency with availability requirements -- downtime windows are shrinking while patch volumes increase. Privileged access management is complex when multiple teams (infrastructure, application, database, security) require different levels of administrative access to the same server. Audit log volumes from servers can be enormous, and without proper tuning, critical security events are buried in noise. Physical and environmental controls in colocation or shared facilities may not meet organisational standards, requiring contractual enforcement and audit verification. Virtualisation and containerisation introduce new attack surfaces (hypervisor escape, container breakout) that traditional server controls may not fully address.

### indications

This module should be referenced by any OSA pattern that includes a server component in its architecture. It applies to physical servers, virtual machines, cloud instances (IaaS), and any system that provides services to other components rather than directly to end users. It is the standard server baseline for patterns including web server deployments, application platforms, database tiers, directory services, file servers, mail servers, and infrastructure services such as DNS, NTP, and DHCP.

### contraIndications

This module is not designed for client endpoints (see SP-001 Client Module), mobile devices, or network infrastructure devices (routers, switches, firewalls) which have distinct management models and control requirements. Container orchestration platforms (Kubernetes) and serverless/function-as-a-service deployments require adapted control sets where many traditional server controls are abstracted by the platform. Embedded systems and IoT devices with constrained operating environments cannot implement the full server control baseline. For PaaS and SaaS deployments where the server layer is fully managed by the provider, the physical and environmental controls and many OS-level controls are inherited rather than directly implemented.

### threatResistance

The Server Module addresses the full range of server-targeted threats. Remote exploitation of unpatched vulnerabilities is mitigated by RA-05 scanning, SI-02 patching, and CM-07 attack surface reduction. Privilege escalation and lateral movement are constrained by AC-06 least privilege, AC-05 separation of duties, and SC-02 application partitioning. Unauthorised administrative access is prevented by AC-03 access enforcement, AC-07 brute-force protection, and IA-02 strong authentication. Data exfiltration is detected by AU-06 log analysis, SI-04 monitoring, and IR-05 incident monitoring. Physical compromise and hardware theft are addressed by PE-02/PE-03 physical access controls and SC-12/SC-13 encryption of data at rest. Environmental threats (power failure, fire, flood, overheating) are mitigated by PE-09 through PE-15. Ransomware and destructive attacks are countered by CP-09 backup with integrity verification and CP-10 recovery procedures. Configuration drift and unauthorised changes are detected by CM-03/CM-04 change control and CA-07 continuous monitoring. Supply chain and integrity attacks are identified by SI-07 software integrity verification.

## Amenazas y controles

### T-SM-001 · Remote Exploitation of Unpatched Server Vulnerabilities



Controles: [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md), [SI-05 · Security Alerts, Advisories, and Directives](../../controles/SI/SI-05/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md)

### T-SM-002 · Privilege Escalation and Lateral Movement



Controles: [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md), [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [SC-02 · Separation of System and User Functionality](../../controles/SC/SC-02/README.md)

### T-SM-003 · Unauthorised Administrative Access



Controles: [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [AC-10 · Concurrent Session Control](../../controles/AC/AC-10/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md)

### T-SM-004 · Data Exfiltration from Server-Hosted Repositories



Controles: [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [IR-05 · Incident Monitoring](../../controles/IR/IR-05/README.md), [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md)

### T-SM-005 · Ransomware and Destructive Malware Attack



Controles: [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md), [CP-09 · System Backup](../../controles/CP/CP-09/README.md), [CP-10 · System Recovery and Reconstitution](../../controles/CP/CP-10/README.md), [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md)

### T-SM-006 · Physical Compromise and Hardware Theft



Controles: [PE-02 · Physical Access Authorizations](../../controles/PE/PE-02/README.md), [PE-03 · Physical Access Control](../../controles/PE/PE-03/README.md), [PE-06 · Monitoring Physical Access](../../controles/PE/PE-06/README.md), [SC-12 · Cryptographic Key Establishment and Management](../../controles/SC/SC-12/README.md), [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md)

### T-SM-007 · Environmental Failure (Power, Cooling, Fire, Water)



Controles: [PE-09 · Power Equipment and Cabling](../../controles/PE/PE-09/README.md), [PE-10 · Emergency Shutoff](../../controles/PE/PE-10/README.md), [PE-11 · Emergency Power](../../controles/PE/PE-11/README.md), [PE-13 · Fire Protection](../../controles/PE/PE-13/README.md), [PE-14 · Environmental Controls](../../controles/PE/PE-14/README.md), [PE-15 · Water Damage Protection](../../controles/PE/PE-15/README.md)

### T-SM-008 · Configuration Drift and Unauthorised System Changes



Controles: [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md), [CM-04 · Impact Analyses](../../controles/CM/CM-04/README.md), [CM-06 · Configuration Settings](../../controles/CM/CM-06/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md)

### T-SM-009 · Supply Chain Compromise and Software Integrity Tampering



Controles: [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md), [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md), [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md), [SI-06 · Security and Privacy Function Verification](../../controles/SI/SI-06/README.md)

### T-SM-010 · Audit Log Evasion and Forensic Evidence Destruction



Controles: [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md), [AU-05 · Response to Audit Logging Process Failures](../../controles/AU/AU-05/README.md), [AU-11 · Audit Record Retention](../../controles/AU/AU-11/README.md), [AU-10 · Non-repudiation](../../controles/AU/AU-10/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | critical |  |
| [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md) | important |  |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | critical |  |
| [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md) | important |  |
| [AC-08 · System Use Notification](../../controles/AC/AC-08/README.md) | standard |  |
| [AC-09 · Previous Logon Notification](../../controles/AC/AC-09/README.md) | standard |  |
| [AC-10 · Concurrent Session Control](../../controles/AC/AC-10/README.md) | standard |  |
| [AC-12 · Session Termination](../../controles/AC/AC-12/README.md) | important |  |
| [AT-03 · Role-based Training](../../controles/AT/AT-03/README.md) | standard |  |
| [AT-04 · Training Records](../../controles/AT/AT-04/README.md) | standard |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | critical |  |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | important |  |
| [AU-04 · Audit Log Storage Capacity](../../controles/AU/AU-04/README.md) | standard |  |
| [AU-05 · Response to Audit Logging Process Failures](../../controles/AU/AU-05/README.md) | important |  |
| [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md) | critical |  |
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
| [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md) | important |  |
| [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md) | important |  |
| [CP-03 · Contingency Training](../../controles/CP/CP-03/README.md) | standard |  |
| [CP-04 · Contingency Plan Testing](../../controles/CP/CP-04/README.md) | standard |  |
| [CP-05 · Contingency Plan Update](../../controles/CP/CP-05/README.md) | standard |  |
| [CP-09 · System Backup](../../controles/CP/CP-09/README.md) | important |  |
| [CP-10 · System Recovery and Reconstitution](../../controles/CP/CP-10/README.md) | important |  |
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
| [MA-04 · Nonlocal Maintenance](../../controles/MA/MA-04/README.md) | important |  |
| [MA-05 · Maintenance Personnel](../../controles/MA/MA-05/README.md) | standard |  |
| [MA-06 · Timely Maintenance](../../controles/MA/MA-06/README.md) | standard |  |
| [MP-02 · Media Access](../../controles/MP/MP-02/README.md) | standard |  |
| [PE-02 · Physical Access Authorizations](../../controles/PE/PE-02/README.md) | important |  |
| [PE-03 · Physical Access Control](../../controles/PE/PE-03/README.md) | important |  |
| [PE-05 · Access Control for Output Devices](../../controles/PE/PE-05/README.md) | standard |  |
| [PE-06 · Monitoring Physical Access](../../controles/PE/PE-06/README.md) | important |  |
| [PE-09 · Power Equipment and Cabling](../../controles/PE/PE-09/README.md) | standard |  |
| [PE-10 · Emergency Shutoff](../../controles/PE/PE-10/README.md) | standard |  |
| [PE-11 · Emergency Power](../../controles/PE/PE-11/README.md) | important |  |
| [PE-12 · Emergency Lighting](../../controles/PE/PE-12/README.md) | standard |  |
| [PE-13 · Fire Protection](../../controles/PE/PE-13/README.md) | important |  |
| [PE-14 · Environmental Controls](../../controles/PE/PE-14/README.md) | important |  |
| [PE-15 · Water Damage Protection](../../controles/PE/PE-15/README.md) | standard |  |
| [PE-16 · Delivery and Removal](../../controles/PE/PE-16/README.md) | standard |  |
| [RA-02 · Security Categorization](../../controles/RA/RA-02/README.md) | standard |  |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | important |  |
| [RA-04 · Risk Assessment Update](../../controles/RA/RA-04/README.md) | standard |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | important |  |
| [SA-02 · Allocation of Resources](../../controles/SA/SA-02/README.md) | standard |  |
| [SA-03 · System Development Life Cycle](../../controles/SA/SA-03/README.md) | standard |  |
| [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md) | standard |  |
| [SA-05 · System Documentation](../../controles/SA/SA-05/README.md) | standard |  |
| [SA-06 · Software Usage Restrictions](../../controles/SA/SA-06/README.md) | important |  |
| [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md) | standard |  |
| [SC-02 · Separation of System and User Functionality](../../controles/SC/SC-02/README.md) | important |  |
| [SC-03 · Security Function Isolation](../../controles/SC/SC-03/README.md) | standard |  |
| [SC-04 · Information in Shared System Resources](../../controles/SC/SC-04/README.md) | standard |  |
| [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md) | important |  |
| [SC-06 · Resource Availability](../../controles/SC/SC-06/README.md) | standard |  |
| [SC-10 · Network Disconnect](../../controles/SC/SC-10/README.md) | standard |  |
| [SC-12 · Cryptographic Key Establishment and Management](../../controles/SC/SC-12/README.md) | important |  |
| [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md) | important |  |
| [SC-14 · Public Access Protections](../../controles/SC/SC-14/README.md) | standard |  |
| [SC-18 · Mobile Code](../../controles/SC/SC-18/README.md) | standard |  |
| [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md) | important |  |
| [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md) | important |  |
| [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md) | important |  |
| [SI-05 · Security Alerts, Advisories, and Directives](../../controles/SI/SI-05/README.md) | standard |  |
| [SI-06 · Security and Privacy Function Verification](../../controles/SI/SI-06/README.md) | standard |  |
| [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md) | important |  |
| [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md) | standard |  |
| [SI-11 · Error Handling](../../controles/SI/SI-11/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Server hardening and configuration

- CIS Benchmarks for Windows Server, Red Hat Enterprise Linux, Ubuntu Server, and other server OS platforms
- DISA STIGs for server operating systems and common server applications (Apache, IIS, SQL Server, Oracle)
- Ansible Lockdown and DevSec Hardening Framework for automated server baseline enforcement
- HashiCorp Packer and Terraform for building and deploying hardened server images as code

### Server monitoring and protection

- CrowdStrike Falcon for server EDR with workload protection across physical, virtual, and cloud
- OSSEC/Wazuh for host-based intrusion detection, file integrity monitoring, and log analysis
- Qualys Cloud Agent for continuous server vulnerability assessment and compliance monitoring
- Datadog Infrastructure Monitoring for server performance, availability, and security event correlation

### Physical and environmental controls

- Schneider Electric EcoStruxure for data centre environmental monitoring (power, cooling, humidity)
- HID Global access control systems for server room badge and biometric authentication
- Equinix IBX and similar colocation facilities providing SOC 2 attested physical security
- AWS/Azure/GCP data centre physical security inherited through shared responsibility model

### Backup and recovery

- Veeam Backup and Replication for server-level backup with immutable repository support
- Commvault for enterprise server backup with ransomware detection and air-gapped copies
- AWS Backup or Azure Backup for cloud-native server snapshot and recovery
- Zerto or VMware Site Recovery for server disaster recovery and automated failover

### Developing Areas

- Serverless and container security models are fundamentally challenging the traditional server hardening paradigm. When workloads run as ephemeral containers with sub-second lifetimes or as serverless functions with no visible OS, the entire CM family of controls (baseline configuration, hardening, least functionality) must be reimagined. Container-specific security tools (Aqua, Sysdig, Falco) and serverless security frameworks are emerging but the control mapping to NIST 800-53 is still being formalised by the community.
- Confidential computing technologies -- Intel TDX, AMD SEV-SNP, and ARM CCA -- are moving from research prototypes toward production readiness, promising to protect data in use by encrypting memory at the hardware level. This addresses the long-standing gap where data is vulnerable during processing even when encrypted at rest and in transit. However, performance overhead of 5-15%, limited toolchain support, and the complexity of remote attestation workflows mean that adoption is concentrated in cloud provider managed offerings rather than general enterprise deployment.
- Hardware root of trust and measured boot adoption is accelerating but remains inconsistent across server fleets. Technologies like Intel Boot Guard, AMD Platform Secure Boot, and TPM-based measured boot can provide cryptographic assurance that server firmware and OS have not been tampered with, directly addressing supply chain threats. The challenge is operationalising attestation at scale: collecting, validating, and acting on measurements from thousands of heterogeneous servers requires tooling that most organisations have not yet deployed.
- Immutable infrastructure -- where servers are never patched in place but replaced entirely with freshly built, pre-hardened images -- is becoming the preferred model for cloud-native deployments, eliminating configuration drift by design. However, the transition from mutable to immutable infrastructure requires mature CI/CD pipelines, comprehensive image scanning, and rapid rebuild capabilities that many organisations lack. Hybrid estates where some workloads are immutable and others are traditionally patched create operational complexity and inconsistent security posture.

## Patrones relacionados

- [SP-001 · Módulo cliente](../SP-001/README.md) · 
- [SP-008 · Servidor web público](../SP-008/README.md) · 
- [SP-011 · Computación cloud](../SP-011/README.md) · 
- [SP-013 · Seguridad de datos](../SP-013/README.md) · 
- [SP-016 · Módulo DMZ](../SP-016/README.md) · 
- [SP-018 · Sistema de gestión de seguridad de información](../SP-018/README.md) · 
- [SP-023 · Sistemas de control industrial](../SP-023/README.md) · 
- [SP-025 · Monitoreo y detección avanzada](../SP-025/README.md) · 
- [SP-026 · Entorno PCI completo](../SP-026/README.md) · 

## Referencias originales

- [NIST SP 800-123: Guide to General Server Security](https://csrc.nist.gov/publications/detail/sp/800-123/final) — The primary NIST guidance on server security covering OS hardening, patch management, access control, logging, and network configuration. Essential baseline reference for this module.
- [CIS Benchmarks for Server Operating Systems](https://www.cisecurity.org/cis-benchmarks) — Industry-standard hardening guides for Windows Server, RHEL, Ubuntu, SUSE, and other server platforms. Provides specific configuration settings mapped to security controls with audit procedures.
- [NIST SP 800-128: Guide for Security-Focused Configuration Management of Information Systems](https://csrc.nist.gov/publications/detail/sp/800-128/final) — Detailed guidance on implementing configuration management controls (CM family) for information systems including servers. Covers baseline development, change control, and monitoring.
- [NIST SP 800-53A: Assessing Security and Privacy Controls](https://csrc.nist.gov/publications/detail/sp/800-53a/rev-5/final) — Assessment procedures for all NIST 800-53 controls. Essential for validating that server module controls are implemented correctly and operating effectively.
- [MITRE ATT&CK - Linux and Windows Server Techniques](https://attack.mitre.org/matrices/enterprise/) — Comprehensive catalogue of adversary techniques targeting server operating systems. Maps to specific server attack patterns that the module's controls must resist.
- [NIST SP 800-82 Rev 3: Guide to OT Security](https://csrc.nist.gov/pubs/sp/800/82/r3/final) — Relevant for server modules deployed in industrial and operational technology environments where availability and safety requirements constrain traditional IT security controls.
- [Uptime Institute Tier Standards for Data Centres](https://uptimeinstitute.com/tiers) — Defines the physical infrastructure tiers (I-IV) for data centre resilience. Directly relevant to the PE family controls covering power, cooling, and environmental protection for server infrastructure.

## Extensión interna ATLAS

- [Dominio cloud-e-infraestructura](../../../cloud-e-infraestructura/README.md)
- [Dominio contenedores-y-kubernetes](../../../contenedores-y-kubernetes/README.md)
- [Dominio devsecops-y-git](../../../devsecops-y-git/README.md)
- [Dominio secretos-y-variables](../../../secretos-y-variables/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-002/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
