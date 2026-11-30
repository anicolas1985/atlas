# SP-016 · Módulo DMZ

**Estado OSA:** Publicado · **Título original:** DMZ Module

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-016-dmz-module.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-016/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-06 · Redes e infraestructura](../../capacidades/CA-06/README.md) — DMZ y aislamiento

## Descripción y guía de implementación (original en inglés)

Security architecture for designing and operating a demilitarized zone (DMZ) network segment. Covers multi-tier firewall topologies, bastion host hardening, traffic inspection, DNS security, intrusion detection, audit logging, and the controlled exposure of services to untrusted networks.

### description

The DMZ (Demilitarized Zone) is the foundational network security architecture pattern for any organisation that exposes services to untrusted networks. It creates a controlled buffer zone between the trusted internal network and the hostile internet, ensuring that no direct communication path exists between external attackers and internal systems. Every inbound connection terminates in the DMZ, where it is inspected, validated, and proxied before any interaction with internal resources occurs.

The classic DMZ architecture uses a multi-tier firewall topology. An external firewall faces the internet and permits only specific, tightly scoped traffic into the DMZ segment. An internal firewall separates the DMZ from the trusted network and enforces even more restrictive rules -- typically allowing only specific application-layer connections initiated by DMZ services toward defined internal targets. The critical design principle is that there must be absolutely no direct traffic path from the internet to the internal network. All traffic must be broken, inspected, and re-originated at the DMZ tier.

Within the DMZ, bastion hosts serve as hardened intermediary systems. These include web application frontends (reverse proxies, load balancers), mail relay servers, DNS resolvers, VPN concentrators, and content inspection services (antivirus scanning, web application firewalls). Each bastion host runs a minimal, hardened operating system configuration with only the services strictly required for its function. Attack surface reduction through least functionality is paramount -- every unnecessary service, port, protocol, and software package increases the risk of compromise.

Modern DMZ architectures must also account for encrypted traffic inspection. As TLS adoption has become near-universal, the ability to inspect traffic content for malicious payloads requires TLS termination or interception at the DMZ boundary. This introduces its own security considerations around certificate management, key protection, and the privacy implications of decrypting user traffic. Organisations must balance the security benefit of content inspection against regulatory and privacy constraints.

Comprehensive audit logging and monitoring are essential for DMZ operations. The DMZ is the most attacked segment of any network, and the ability to detect, investigate, and respond to incidents depends entirely on the quality and completeness of audit data. Every connection, every authentication attempt, every firewall rule hit, and every IDS/IPS alert must be logged, timestamped, and forwarded to a secure, centralised logging infrastructure that resides outside the DMZ itself.

### keyControlAreas

    [
      "Information Flow and Access Control (AC-04, AC-06, AC-07, AC-12): These controls define what traffic can traverse the DMZ and how sessions are managed. Information flow enforcement (AC-04) is the most critical control for this pattern -- it governs the firewall rulesets that determine which traffic is permitted between network zones. Rules must be default-deny, permitting only explicitly authorised flows. Least privilege (AC-06) applies to both administrative access to DMZ systems and to the services exposed through them -- each system should run with minimum required permissions. Unsuccessful login attempts (AC-07) must trigger lockout and alerting on all DMZ-facing authentication services to resist brute-force attacks. Session termination (AC-12) ensures idle sessions are closed to prevent session hijacking and resource exhaustion. Implementation guidance: maintain a documented network flow matrix, review firewall rules quarterly, and automate rule validation against the approved flow policy.",
      "Comprehensive Audit and Logging (AU-02, AU-03, AU-04, AU-05, AU-06, AU-07, AU-08, AU-09, AU-10, AU-11): The DMZ generates the highest volume and most security-critical audit data in the network. Auditable events (AU-02) must include all connection attempts (successful and failed), authentication events, firewall rule matches, IDS/IPS alerts, and administrative actions. Content of audit records (AU-03) must capture source/destination addresses, ports, protocols, timestamps, user identifiers, and action taken. Audit storage capacity (AU-04) must be sized for the high volume of DMZ traffic -- capacity exhaustion that stops logging is a critical vulnerability. Response to audit processing failures (AU-05) must ensure that logging failures generate immediate alerts and that systems fail securely rather than continuing to operate without audit. Audit monitoring and analysis (AU-06) and report generation (AU-07) enable real-time and forensic investigation of DMZ security events. Timestamps (AU-08) must be synchronised via NTP to enable correlation across systems. Protection of audit information (AU-09) requires that logs be forwarded to a secured collection point outside the DMZ where they cannot be tampered with by an attacker who compromises a DMZ host. Non-repudiation (AU-10) and audit record retention (AU-11) support forensic investigation and regulatory compliance.",
      "System Hardening and Vulnerability Management (CM-07, RA-05, SI-07): DMZ systems are the most exposed in the network and must be hardened aggressively. Least functionality (CM-07) mandates that each DMZ host runs only the software and services strictly required for its function -- no development tools, no unnecessary network services, no default accounts, no sample applications. Vulnerability scanning (RA-05) must be performed frequently against DMZ systems (weekly or continuous), as they are the first targets for exploit attempts. Newly disclosed vulnerabilities in DMZ-facing services require expedited patching, often within hours rather than the standard patch cycle. Software and information integrity (SI-07) ensures that DMZ systems can detect unauthorised modifications to executables, configuration files, and critical data -- file integrity monitoring is essential on all DMZ hosts.",
      "Malicious Content and Intrusion Detection (SI-03, SI-04, SI-08, SI-06): The DMZ is where malicious content entering the network should be detected and blocked. Malicious code protection (SI-03) requires antivirus and anti-malware scanning on all DMZ services that handle file transfers, email, or web content. Information system monitoring (SI-04) includes network-based intrusion detection/prevention systems (IDS/IPS) deployed at strategic points: between the internet and the DMZ, and between the DMZ and the internal network. This layered placement enables detection of both external attack attempts and lateral movement from compromised DMZ hosts. Spam protection (SI-08) is implemented on DMZ mail relay services. Security functionality verification (SI-06) provides ongoing assurance that security controls on DMZ systems are operating as intended -- automated health checks should verify firewall states, IDS signatures, and antivirus definitions regularly.",
      "DNS Security (SC-20, SC-21, SC-22): DNS is a critical service in the DMZ and a frequent attack target. Authoritative DNS services (SC-20) exposed in the DMZ must be hardened, rate-limited, and protected against zone transfer attacks, DNS amplification, and cache poisoning. Recursive resolvers (SC-21) used by DMZ hosts for outbound resolution must validate responses (DNSSEC) and be isolated from authoritative services. Architecture and provisioning for DNS (SC-22) requires split-horizon DNS where external-facing and internal DNS namespaces are separated, preventing information disclosure about internal network topology. DNS logs should feed into the SIEM for detection of DNS tunnelling and command-and-control communication.",
      "Network Resilience and Session Security (SC-05, SC-10, SC-23, CA-03): The DMZ must withstand denial-of-service attacks and maintain session integrity. DoS protection (SC-05) requires rate limiting, SYN flood protection, and ideally upstream DDoS mitigation services for internet-facing services. Network disconnect (SC-10) ensures sessions that exceed time limits or exhibit anomalous behaviour are terminated. Session authenticity (SC-23) protects against session hijacking and replay attacks on DMZ-hosted web applications and VPN services. Information system connections (CA-03) documents and authorises all connections between the DMZ and other network segments, ensuring every flow is known, approved, and monitored.",
      "Security Assessment and Remediation (CA-04, CA-05, SI-05): DMZ security posture must be continuously assessed and improved. Security certification (CA-04) provides formal evaluation of DMZ architecture and configuration against security requirements before deployment and after significant changes. Plan of action and milestones (CA-05) tracks identified weaknesses and remediation timelines -- DMZ findings should receive accelerated remediation priority. Security alerts and advisories (SI-05) ensure the operations team receives and acts on vendor security advisories, CERT notifications, and threat intelligence relevant to DMZ technologies. Organisations should subscribe to advisory feeds for every technology deployed in the DMZ."
    ]

### assumptions

The organisation operates a network environment that connects to one or more untrusted networks, typically the internet. A multi-tier firewall architecture is available or planned, with physically or logically separate firewall instances for the external and internal DMZ boundaries. Encryption should be used for sensitive traffic; it may be necessary to break the session at the gateway (bastion host) to inspect traffic depending on content monitoring requirements. Skilled firewall administrators and security engineers are available to implement and maintain the hardened configuration. The organisation has or will establish a centralised logging and monitoring capability to consume DMZ audit data. Network segmentation principles are understood and supported by the network infrastructure.

### typicalChallenges

Skilled firewall administrators are essential to ensure that firewall rules do not contain errors that create security holes -- rule complexity grows over time and accumulated legacy rules are a common source of vulnerabilities. Skilled security and server engineers are needed to implement and maintain hardened builds for gateway and bastion host systems. Remodelling an existing flat or poorly segmented environment into a proper DMZ architecture is significantly more difficult than building from scratch. The recommended approach for remodelling is: first, isolate in the DMZ those services with an intermediate role (web frontends, antivirus servers, content inspection servers, SSL VPN portals, captive portals); second, plan traffic rules on the firewall layer to route only a very restricted set of services, especially concerning traffic from the DMZ to the internal network and from the internet to the DMZ, ensuring absolutely no direct traffic from the internal network to the internet; third, optionally add intrusion prevention systems at two strategic points -- in front of server networks for defence in depth and data isolation, and between the internal network and DMZ to contain propagation of worms and fast-spreading zero-day attacks. Managing encrypted traffic inspection at scale introduces certificate management complexity and privacy considerations. Cloud and hybrid architectures complicate traditional DMZ models, requiring adaptation of the pattern to virtual network constructs, cloud-native firewalls, and zero-trust network access approaches.

### indications

Any organisation with a secure computing environment that connects to untrusted networks. Organisations hosting internet-facing services (web applications, email, VPN, APIs). Environments requiring regulatory compliance that mandates network segmentation (PCI DSS, SWIFT CSP). Organisations with multiple security zones requiring controlled traffic flow between trust levels. Any environment where internal systems must be protected from direct exposure to internet-sourced threats.

### contraIndications

Single-user environments such as home users without server infrastructure. Very small organisations that consume only cloud-hosted SaaS services and have no on-premises servers or internet-facing infrastructure. Environments that have fully adopted zero-trust network access models where traditional perimeter-based DMZ concepts are replaced by identity-based micro-segmentation -- though even in these cases, the underlying principles of traffic inspection and zone separation remain relevant.

### threatResistance

Denial-of-service attacks targeting internet-facing services, including volumetric DDoS, application-layer floods, and protocol exploitation. Network-based attacks including port scanning, service enumeration, and exploitation of vulnerabilities in exposed services. Web application attacks such as SQL injection, cross-site scripting, and remote code execution targeting DMZ-hosted applications. Lateral movement from compromised DMZ hosts into the internal network. DNS-based attacks including cache poisoning, DNS tunnelling for command-and-control, and DNS amplification attacks. Malware delivery through web traffic, email attachments, or file transfer services hosted in the DMZ. Session hijacking and man-in-the-middle attacks against DMZ-hosted services. Brute-force and credential-stuffing attacks against authentication services exposed through the DMZ. Unauthorised network access through misconfigured firewall rules or undocumented network flows.

## Amenazas y controles

### T-DZ-001 · Denial of Service (Volumetric and Application-Layer)



Controles: [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md), [SC-10 · Network Disconnect](../../controles/SC/SC-10/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-DZ-002 · Exploitation of Internet-Facing Service Vulnerabilities



Controles: [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md), [SI-06 · Security and Privacy Function Verification](../../controles/SI/SI-06/README.md)

### T-DZ-003 · Lateral Movement from Compromised DMZ Host



Controles: [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md)

### T-DZ-004 · Malware Delivery via Web or Email Through DMZ



Controles: [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [SI-08 · Spam Protection](../../controles/SI/SI-08/README.md)

### T-DZ-005 · DNS Cache Poisoning and DNS Tunnelling



Controles: [SC-20 · Secure Name/Address Resolution Service (Authoritative Source)](../../controles/SC/SC-20/README.md), [SC-21 · Secure Name/Address Resolution Service (Recursive or Caching Resolver)](../../controles/SC/SC-21/README.md), [SC-22 · Architecture and Provisioning for Name/Address Resolution Service](../../controles/SC/SC-22/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md)

### T-DZ-006 · Brute-Force and Credential Stuffing Attacks



Controles: [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md), [AC-12 · Session Termination](../../controles/AC/AC-12/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md)

### T-DZ-007 · Firewall Rule Misconfiguration Allowing Bypass



Controles: [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [CA-04 · Security Certification](../../controles/CA/CA-04/README.md), [CA-05 · Plan of Action and Milestones](../../controles/CA/CA-05/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md)

### T-DZ-008 · Session Hijacking on DMZ-Hosted Services



Controles: [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md), [SC-10 · Network Disconnect](../../controles/SC/SC-10/README.md), [AC-12 · Session Termination](../../controles/AC/AC-12/README.md)

### T-DZ-009 · Audit Log Tampering by Compromised DMZ Host



Controles: [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md), [AU-05 · Response to Audit Logging Process Failures](../../controles/AU/AU-05/README.md), [AU-04 · Audit Log Storage Capacity](../../controles/AU/AU-04/README.md)

### T-DZ-010 · Zero-Day Exploitation of Unpatched DMZ Services



Controles: [SI-05 · Security Alerts, Advisories, and Directives](../../controles/SI/SI-05/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md) | critical |  |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | important |  |
| [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md) | standard |  |
| [AC-12 · Session Termination](../../controles/AC/AC-12/README.md) | standard |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | critical |  |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | important |  |
| [AU-04 · Audit Log Storage Capacity](../../controles/AU/AU-04/README.md) | standard |  |
| [AU-05 · Response to Audit Logging Process Failures](../../controles/AU/AU-05/README.md) | important |  |
| [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md) | critical |  |
| [AU-07 · Audit Record Reduction and Report Generation](../../controles/AU/AU-07/README.md) | standard |  |
| [AU-08 · Time Stamps](../../controles/AU/AU-08/README.md) | important |  |
| [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md) | important |  |
| [AU-10 · Non-repudiation](../../controles/AU/AU-10/README.md) | standard |  |
| [AU-11 · Audit Record Retention](../../controles/AU/AU-11/README.md) | standard |  |
| [CA-03 · Information Exchange](../../controles/CA/CA-03/README.md) | important |  |
| [CA-04 · Security Certification](../../controles/CA/CA-04/README.md) | standard |  |
| [CA-05 · Plan of Action and Milestones](../../controles/CA/CA-05/README.md) | standard |  |
| [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md) | critical |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | critical |  |
| [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md) | important |  |
| [SC-10 · Network Disconnect](../../controles/SC/SC-10/README.md) | standard |  |
| [SC-20 · Secure Name/Address Resolution Service (Authoritative Source)](../../controles/SC/SC-20/README.md) | important |  |
| [SC-21 · Secure Name/Address Resolution Service (Recursive or Caching Resolver)](../../controles/SC/SC-21/README.md) | standard |  |
| [SC-22 · Architecture and Provisioning for Name/Address Resolution Service](../../controles/SC/SC-22/README.md) | important |  |
| [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md) | standard |  |
| [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md) | important |  |
| [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md) | critical |  |
| [SI-05 · Security Alerts, Advisories, and Directives](../../controles/SI/SI-05/README.md) | important |  |
| [SI-06 · Security and Privacy Function Verification](../../controles/SI/SI-06/README.md) | standard |  |
| [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md) | important |  |
| [SI-08 · Spam Protection](../../controles/SI/SI-08/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Firewall and network segmentation

- Palo Alto Networks Next-Generation Firewalls with App-ID for DMZ zone enforcement
- Fortinet FortiGate firewalls with virtual domains (VDOMs) for DMZ segmentation
- Cisco Firepower / ASA for multi-zone DMZ architecture
- AWS VPC with public/private subnets, NACLs, and security groups as cloud DMZ equivalent

### Intrusion detection and prevention

- Suricata open-source IDS/IPS deployed at DMZ boundary points
- Snort signature-based detection for DMZ traffic analysis
- CrowdStrike Falcon for DMZ host-based detection and response
- Palo Alto Cortex XDR for integrated DMZ network and endpoint detection

### Reverse proxy and web application firewall

- F5 BIG-IP ASM / NGINX App Protect for web application firewalling in DMZ
- Cloudflare WAF and DDoS protection as external DMZ layer
- ModSecurity with OWASP Core Rule Set on Apache/NGINX reverse proxies
- AWS WAF / Azure Front Door WAF for cloud-hosted DMZ services

### DNS security

- BIND with DNSSEC validation for authoritative and recursive DMZ DNS
- Infoblox DNS security with threat intelligence integration
- Cisco Umbrella for DNS-layer security and C2 detection
- PowerDNS with response policy zones for malicious domain blocking

### Developing Areas

- The relevance of traditional DMZ architecture in cloud-first organisations is being actively debated. As workloads move to cloud providers where the perimeter is the identity layer rather than a network boundary, the classic two-firewall DMZ with bastion hosts is becoming an on-premises artefact. Cloud equivalents (public subnets with ALBs, API gateways, cloud WAFs) serve the same function but use fundamentally different implementation patterns. Organisations operating hybrid estates must maintain both traditional and cloud DMZ architectures with different tooling, skills, and operational processes -- a duplication that increases complexity and cost.
- API gateways are emerging as the modern equivalent of DMZ bastion hosts, providing the inspection, authentication, and rate-limiting functions that reverse proxies and WAFs traditionally performed. However, API gateways operate at Layer 7 with richer protocol understanding (GraphQL, gRPC, WebSocket) and deeper integration with identity providers and developer platforms. The transition from network-centric DMZ thinking to API-centric boundary protection requires architectural mindset shifts that many network security teams have not yet made, and the skills required to configure API gateway security policies differ significantly from traditional firewall administration.
- Micro-segmentation is challenging the zone-based model that DMZs represent. Rather than routing all traffic through defined network zones separated by firewalls, micro-segmentation applies per-workload policies that follow the application regardless of network location. In this model, the DMZ concept dissolves into granular identity-based policies applied at every workload. The practical reality is that most organisations are years away from comprehensive micro-segmentation and continue to rely on zone-based architectures, but the architectural direction suggests that the DMZ as a distinct network segment may eventually be superseded by distributed enforcement points.
- East-west inspection scaling is an emerging challenge as organisations recognise that the majority of malicious traffic in modern breaches moves laterally within the network rather than crossing the traditional DMZ boundary. Deploying IDS/IPS and content inspection at the volume and speed required for internal traffic between application tiers, databases, and management systems demands purpose-built hardware or distributed software sensors that most DMZ architectures were never designed to accommodate. Vendors are responding with distributed inspection platforms, but the cost and performance implications of inspecting all internal traffic remain significant constraints.

## Patrones relacionados

- [SP-017 · Zona de red segura](../SP-017/README.md) · 
- [SP-013 · Seguridad de datos](../SP-013/README.md) · 
- [SP-025 · Monitoreo y detección avanzada](../SP-025/README.md) · 

## Referencias originales

- [NIST SP 800-41 Rev 1: Guidelines on Firewalls and Firewall Policy](https://csrc.nist.gov/publications/detail/sp/800-41/rev-1/final) — NIST guidance on firewall types, architectures, and policy management. Covers DMZ design principles, firewall placement, and ruleset management.
- [NIST SP 800-123: Guide to General Server Security](https://csrc.nist.gov/publications/detail/sp/800-123/final) — Guidance on hardening servers including bastion hosts in DMZ environments. Covers OS hardening, service minimisation, and security maintenance.
- [CIS Benchmarks for Firewalls and Network Devices](https://www.cisecurity.org/cis-benchmarks) — Detailed hardening benchmarks for Palo Alto, Cisco, Fortinet, and other firewall platforms commonly used in DMZ architectures.
- [NIST SP 800-81 Rev 3: Secure Domain Name System (DNS) Deployment Guide](https://csrc.nist.gov/pubs/sp/800/81/r3/final) — Comprehensive guidance on DNS security including DNSSEC, encrypted and protective DNS, and keeping external name servers in a DMZ separate from internal ones -- directly applicable to DMZ DNS services. Rev 3 was published in March 2026.
- [PCI DSS v4.0.1 Requirement 1: Network Security Controls](https://www.pcisecuritystandards.org/document_library/) — PCI DSS requirements for network segmentation and DMZ controls protecting cardholder data environments. Mandates DMZ for internet-facing payment services.
- [SANS Institute: Designing and Building a DMZ](https://www.sans.org/white-papers/) — Practical SANS guidance on DMZ architecture design including multi-homed firewalls, screened subnet configurations, and common DMZ design patterns.

## Extensión interna ATLAS

- [Dominio redes-y-comunicaciones](../../../redes-y-comunicaciones/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-016/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
