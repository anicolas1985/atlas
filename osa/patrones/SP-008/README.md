# SP-008 · Servidor web público

**Estado OSA:** Publicado · **Título original:** Public Web Server Pattern

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-008-public-web-server.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-008/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-07 · Aplicaciones y APIs](../../capacidades/CA-07/README.md) — WAF

## Descripción y guía de implementación (original en inglés)

Security architecture for internet-facing web applications, covering network segmentation, input validation, session management, TLS configuration, DDoS protection, and secure deployment lifecycle for systems directly exposed to untrusted traffic.

### description

Public web servers are the most exposed component in any organisation's infrastructure. Sitting directly on the internet, they accept connections from any source, parse untrusted input, and frequently interact with backend databases, identity providers, and internal services. Every vulnerability in a public web server is a vulnerability the entire world can reach. This pattern defines the security architecture required to deploy and operate internet-facing web applications with an acceptable risk posture.

The attack surface of a public web server is broad and continuously evolving. It includes the web server software itself (Apache, Nginx, IIS), the application framework and runtime, the application code, client-side components (JavaScript, WebAssembly), session management mechanisms, authentication flows, API endpoints, file upload handlers, and any integration points with backend systems. Each layer presents distinct vulnerability classes: server misconfiguration, injection flaws, broken authentication, cross-site scripting, insecure deserialisation, and security misconfigurations are perennial entries in the OWASP Top 10.

Network architecture is the first line of defence. Public web servers must be deployed in a DMZ or equivalent network segment, isolated from internal networks by firewalls with restrictive rulesets. The web server should never have direct access to database servers or internal systems; instead, application-tier servers in a separate segment broker requests. Reverse proxies and web application firewalls (WAFs) provide an additional inspection layer before traffic reaches the application. Content delivery networks (CDNs) with DDoS mitigation absorb volumetric attacks before they reach origin infrastructure.

Secure development and deployment practices are equally critical. Code must be developed using secure coding standards, undergo static and dynamic analysis, and pass through controlled change management before reaching production. Runtime protections -- Content Security Policy headers, HTTP Strict Transport Security, secure cookie attributes, rate limiting, and input validation -- provide defence in depth when code-level controls are imperfect. TLS configuration must enforce modern cipher suites and certificate management must be automated to prevent expiry-related outages.

Operational security completes the picture. Continuous vulnerability scanning, log aggregation with anomaly detection, incident response playbooks specific to web application compromise, and tested backup and recovery procedures ensure that the organisation can detect, respond to, and recover from attacks against its most exposed assets.

### keyControlAreas

    [
      "Access Control and Session Management (AC-01, AC-03, AC-07, AC-09, AC-10, AC-11, AC-12): The access control family is central to public web server security because every user interaction involves an authentication and authorisation decision. AC-03 (Access Enforcement) ensures the application enforces role-based or attribute-based access on every request, not just at login. AC-07 (Unsuccessful Login Attempts) implements account lockout or progressive delays to resist credential brute-forcing -- critical for internet-facing login pages. AC-10 (Concurrent Session Control) and AC-12 (Session Termination) prevent session hijacking attacks by limiting active sessions and enforcing idle timeouts. AC-11 (Session Lock) protects unattended authenticated sessions. AC-09 (Previous Logon Notification) gives users visibility into potentially compromised accounts. Implementation should include secure session token generation (cryptographically random, sufficient entropy), HTTPOnly and Secure cookie flags, SameSite attributes to mitigate CSRF, and server-side session storage rather than trusting client-side state.",
      "Configuration Management and Hardening (CM-02, CM-03, CM-05, CM-07): Web servers ship with default configurations designed for developer convenience, not production security. CM-02 (Baseline Configuration) requires establishing a hardened baseline: disable unnecessary modules, remove default pages, restrict HTTP methods to those required, configure secure headers (X-Content-Type-Options, X-Frame-Options, Content-Security-Policy, Strict-Transport-Security), and disable directory listing. CM-07 (Least Functionality) enforces removal of all services, ports, and features not required for the application to function. CM-03 (Configuration Change Control) ensures that every change to the server or application configuration passes through a controlled review and approval process. CM-05 (Access Restrictions For Change) limits who can deploy code or modify configurations, preventing insider threats and reducing the blast radius of compromised credentials.",
      "Audit and Monitoring (AU-03, AU-07): Internet-facing systems generate high volumes of traffic, making effective log management essential for detecting attacks. AU-03 (Content Of Audit Records) specifies that web server and application logs must capture sufficient detail for forensic analysis: source IP, timestamp, HTTP method and URI, response code, user agent, authenticated user identity, and request payload hashes for sensitive transactions. AU-07 (Audit Reduction And Report Generation) addresses the practical challenge of finding attack signals in massive log volumes. Implement centralized log aggregation (SIEM), automated alerting on anomalous patterns (unusual error rates, geographic anomalies, SQL injection signatures in URLs), and regular manual review of security-relevant events. WAF logs, CDN logs, and application-level audit trails should all feed into the same analysis pipeline.",
      "Continuity and Disaster Recovery (CP-02, CP-03, CP-06, CP-07, CP-09, CP-10): Public web servers are often business-critical, and their unavailability directly impacts revenue, reputation, and customer trust. CP-02 (Contingency Plan) must include web-specific scenarios: DDoS sustained beyond CDN capacity, web application compromise requiring emergency takedown, certificate expiry, and DNS hijacking. CP-09 (Information System Backup) must cover not just data but application configuration, TLS certificates, WAF rulesets, and DNS records. CP-06 and CP-07 (Alternate Storage and Processing Sites) enable geographic redundancy to survive regional outages. CP-10 (Recovery And Reconstitution) defines how to rebuild a compromised web server from known-good baselines rather than attempting to clean a potentially backdoored system. Regular DR testing (CP-03) validates these procedures work under pressure.",
      "Secure Development and Engineering (SA-03, SA-08, SA-10): The security of a public web server ultimately depends on the quality of the code it runs. SA-08 (Security Engineering Principles) mandates that secure design principles -- least privilege, defence in depth, fail-secure defaults, separation of duties -- are applied throughout the application architecture. SA-03 (Life Cycle Support) ensures that security is embedded in every phase of the SDLC: threat modelling in design, secure coding standards in development, SAST/DAST in testing, and security review before deployment. SA-10 (Developer Configuration Management) controls the integrity of the development and build pipeline -- compromised build systems can inject backdoors that bypass all other controls. Implement signed commits, reproducible builds, and separation between development, staging, and production environments.",
      "Vulnerability and Risk Management (RA-03, RA-05, CA-02, CA-04): Public web servers require continuous security assessment because the threat landscape evolves faster than patch cycles. RA-05 (Vulnerability Scanning) must include automated web application scanning (DAST tools like OWASP ZAP or Burp Suite), infrastructure vulnerability scanning, and dependency checking for known-vulnerable libraries (SCA). RA-03 (Risk Assessment) should be performed before deploying new features or making significant architectural changes. CA-02 (Security Assessments) mandates periodic penetration testing by qualified assessors -- annual at minimum, with additional testing after major releases. Bug bounty programs extend assessment coverage to the global security research community.",
      "Communications Security and Cryptography (SC-05, SC-08, SC-09, SC-11, SC-20): All communications between clients and the public web server must be encrypted in transit. SC-08 (Transmission Integrity) and SC-09 (Transmission Confidentiality) require TLS 1.2 or 1.3 with strong cipher suites, automated certificate management, and HSTS headers with preloading. SC-05 (Denial Of Service Protection) addresses the ever-present DDoS threat through rate limiting, CDN-based scrubbing, anycast DNS, and application-level throttling. SC-20 (Secure Name/Address Resolution) protects against DNS-based attacks through DNSSEC, CAA records, and monitoring for unauthorized certificate issuance via Certificate Transparency logs. SC-11 (Trusted Path) ensures that authenticated sessions cannot be intercepted or replayed through man-in-the-middle attacks."
    ]

### assumptions

The web application uses standard HTTP/HTTPS protocols and is accessed primarily through web browsers or programmatic API clients. A DMZ or equivalent network segmentation architecture is in place, separating internet-facing systems from internal networks. The organisation has a secure development lifecycle with code review and testing capabilities. TLS certificate management infrastructure exists. The application does not handle state exclusively on the client side -- server-side session management is available.

### typicalChallenges

The most persistent challenge is keeping pace with the evolving threat landscape. New vulnerability classes emerge regularly, and the time between public disclosure and active exploitation continues to shrink -- often measured in hours rather than days. Legacy web applications carry accumulated technical debt: outdated frameworks, deprecated TLS configurations, inline scripts that prevent effective Content Security Policy deployment, and authentication mechanisms that predate modern standards. Balancing security controls with user experience is a constant tension: aggressive rate limiting blocks legitimate users, overly strict CSP breaks functionality, and MFA adds friction to conversion funnels. Third-party components (JavaScript libraries, CDN-hosted resources, analytics tags) extend the attack surface beyond the organisation's direct control and introduce supply chain risks. Misconfiguration remains a leading cause of web server compromise -- default settings, exposed admin interfaces, verbose error messages leaking stack traces, and forgotten test endpoints are discovered by automated scanners within minutes of deployment. DDoS attacks can be volumetric (overwhelming bandwidth), protocol-based (exhausting connection state), or application-layer (targeting expensive operations), each requiring different mitigation strategies.

### indications

Any organisation deploying web applications or APIs that are accessible from the public internet. This includes customer-facing portals, e-commerce platforms, SaaS applications, public APIs, content management systems, marketing websites handling form submissions, and any web-based service that processes user input. The pattern is essential when the application handles authentication credentials, personal data, financial transactions, or any information subject to regulatory protection. Even static websites benefit from the infrastructure hardening aspects of this pattern if they share hosting with dynamic applications.

### contraIndications

Purely internal web applications that are not exposed to the internet and are protected by VPN or zero-trust network access may not require the full scope of this pattern, though many controls remain relevant. Applications that serve only static content with no user input, no authentication, and no backend integration have a significantly reduced attack surface and may apply a subset of these controls. This pattern should not be used as a substitute for the Cloud Computing pattern (SP-011) when the web application is deployed on cloud infrastructure -- both patterns should be applied in combination.

### threatResistance

This pattern addresses the full spectrum of web application threats. Injection attacks (SQL injection, command injection, LDAP injection, XSS) are mitigated through input validation, parameterised queries, output encoding, and WAF rules. Authentication and session attacks (credential brute-forcing, session hijacking, session fixation, CSRF) are addressed by access control and session management controls. Server-side request forgery (SSRF) and insecure direct object references are constrained by network segmentation and access enforcement. Denial of service attacks are absorbed by CDN and rate limiting infrastructure. Cryptographic failures (expired certificates, weak ciphers, missing HSTS) are prevented by communications security controls. Supply chain attacks against third-party dependencies are mitigated through software composition analysis and integrity verification. Configuration drift and exposed admin interfaces are caught by continuous vulnerability scanning and baseline monitoring. Data exfiltration following compromise is limited by network segmentation, audit logging, and incident response capabilities.

## Amenazas y controles

### T-WS-001 · SQL Injection and Command Injection



Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md), [SA-10 · Developer Configuration Management](../../controles/SA/SA-10/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md)

### T-WS-002 · Cross-Site Scripting (XSS) and Content Injection



Controles: [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md)

### T-WS-003 · Distributed Denial of Service (DDoS)



Controles: [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md), [CP-02 · Contingency Plan](../../controles/CP/CP-02/README.md), [CP-07 · Alternate Processing Site](../../controles/CP/CP-07/README.md), [CP-10 · System Recovery and Reconstitution](../../controles/CP/CP-10/README.md)

### T-WS-004 · Credential Brute-Force and Stuffing Attacks



Controles: [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md), [AC-10 · Concurrent Session Control](../../controles/AC/AC-10/README.md), [IA-01 · Policy and Procedures](../../controles/IA/IA-01/README.md), [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md)

### T-WS-005 · Session Hijacking and Fixation



Controles: [AC-11 · Device Lock](../../controles/AC/AC-11/README.md), [AC-12 · Session Termination](../../controles/AC/AC-12/README.md), [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md), [SC-09 · Transmission Confidentiality](../../controles/SC/SC-09/README.md)

### T-WS-006 · Server Misconfiguration and Information Disclosure



Controles: [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md)

### T-WS-007 · Supply Chain Compromise (Third-Party Dependencies)



Controles: [SA-10 · Developer Configuration Management](../../controles/SA/SA-10/README.md), [SA-03 · System Development Life Cycle](../../controles/SA/SA-03/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md)

### T-WS-008 · Cryptographic Failures (Weak TLS, Expired Certificates)



Controles: [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md), [SC-09 · Transmission Confidentiality](../../controles/SC/SC-09/README.md), [SC-11 · Trusted Path](../../controles/SC/SC-11/README.md), [SC-20 · Secure Name/Address Resolution Service (Authoritative Source)](../../controles/SC/SC-20/README.md)

### T-WS-009 · Unauthorised Access to Administrative Interfaces



Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [CM-05 · Access Restrictions for Change](../../controles/CM/CM-05/README.md), [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md), [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md)

### T-WS-010 · Data Exfiltration Following Application Compromise



Controles: [AU-07 · Audit Record Reduction and Report Generation](../../controles/AU/AU-07/README.md), [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [CP-09 · System Backup](../../controles/CP/CP-09/README.md), [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-01 · Policy and Procedures](../../controles/AC/AC-01/README.md) | standard |  |
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | critical |  |
| [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md) | critical |  |
| [AC-09 · Previous Logon Notification](../../controles/AC/AC-09/README.md) | standard |  |
| [AC-10 · Concurrent Session Control](../../controles/AC/AC-10/README.md) | important |  |
| [AC-11 · Device Lock](../../controles/AC/AC-11/README.md) | standard |  |
| [AC-12 · Session Termination](../../controles/AC/AC-12/README.md) | important |  |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | important |  |
| [AU-07 · Audit Record Reduction and Report Generation](../../controles/AU/AU-07/README.md) | important |  |
| [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md) | important |  |
| [CA-04 · Security Certification](../../controles/CA/CA-04/README.md) | standard |  |
| [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md) | critical |  |
| [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md) | important |  |
| [CM-05 · Access Restrictions for Change](../../controles/CM/CM-05/README.md) | important |  |
| [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md) | critical |  |
| [CP-02 · Contingency Plan](../../controles/CP/CP-02/README.md) | important |  |
| [CP-03 · Contingency Training](../../controles/CP/CP-03/README.md) | standard |  |
| [CP-06 · Alternate Storage Site](../../controles/CP/CP-06/README.md) | standard |  |
| [CP-07 · Alternate Processing Site](../../controles/CP/CP-07/README.md) | standard |  |
| [CP-09 · System Backup](../../controles/CP/CP-09/README.md) | important |  |
| [CP-10 · System Recovery and Reconstitution](../../controles/CP/CP-10/README.md) | important |  |
| [IA-01 · Policy and Procedures](../../controles/IA/IA-01/README.md) | standard |  |
| [IR-02 · Incident Response Training](../../controles/IR/IR-02/README.md) | standard |  |
| [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md) | important |  |
| [MA-02 · Controlled Maintenance](../../controles/MA/MA-02/README.md) | standard |  |
| [MA-04 · Nonlocal Maintenance](../../controles/MA/MA-04/README.md) | standard |  |
| [MA-06 · Timely Maintenance](../../controles/MA/MA-06/README.md) | standard |  |
| [PL-02 · System Security and Privacy Plans](../../controles/PL/PL-02/README.md) | standard |  |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | important |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | critical |  |
| [SA-03 · System Development Life Cycle](../../controles/SA/SA-03/README.md) | important |  |
| [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md) | important |  |
| [SA-10 · Developer Configuration Management](../../controles/SA/SA-10/README.md) | important |  |
| [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md) | critical |  |
| [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md) | important |  |
| [SC-09 · Transmission Confidentiality](../../controles/SC/SC-09/README.md) | important |  |
| [SC-11 · Trusted Path](../../controles/SC/SC-11/README.md) | standard |  |
| [SC-20 · Secure Name/Address Resolution Service (Authoritative Source)](../../controles/SC/SC-20/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Network architecture

- AWS CloudFront with WAF rules fronting ALB with target groups in private subnets
- Cloudflare CDN with rate limiting and bot management protecting origin servers
- Akamai Kona Site Defender providing DDoS mitigation and WAF for e-commerce platforms
- Reverse proxy (Nginx/HAProxy) in DMZ with TLS termination and request filtering

### Application security tools

- OWASP ZAP and Burp Suite for dynamic application security testing (DAST)
- Snyk, Dependabot, or Trivy for software composition analysis of dependencies
- ModSecurity or AWS WAF with OWASP Core Rule Set for request inspection
- SonarQube or Semgrep for static analysis integrated into CI/CD pipelines

### Configuration and hardening

- CIS Benchmarks for Apache HTTP Server, Nginx, and IIS hardening
- Mozilla SSL Configuration Generator for TLS cipher suite selection
- Security headers implementation (CSP, HSTS, X-Frame-Options) via helmet.js or equivalent
- Infrastructure-as-code templates (Terraform, CloudFormation) encoding hardened baselines

### Monitoring and incident response

- ELK stack or Splunk ingesting web server logs, WAF logs, and CDN logs for correlation
- Datadog or New Relic APM with security anomaly detection on response times and error rates
- PagerDuty runbooks for web application compromise, DDoS, and certificate expiry scenarios
- HackerOne or Bugcrowd bug bounty programs extending vulnerability assessment coverage

### Developing Areas

- HTTP/3 (QUIC) is being adopted rapidly by major browsers and CDNs, but security monitoring tooling has not kept pace. QUIC's UDP-based transport and built-in encryption make traditional network-based inspection (IDS/IPS, packet capture) largely ineffective, as the protocol encrypts not just payload but most header metadata. Organisations that rely on network-level inspection for threat detection must re-architect their monitoring to use endpoint or application-layer telemetry, a transition that most have not yet begun.
- Advanced bot management has become a critical capability for public web servers, but the distinction between legitimate automated traffic and malicious bots is increasingly difficult to make. Sophisticated bots use residential proxy networks, browser fingerprint spoofing, and AI-generated behavioural patterns that defeat traditional CAPTCHAs and rate limiting. The bot management market (Akamai, Cloudflare, DataDome) is evolving rapidly, but false positive rates that block legitimate users remain a significant challenge for high-traffic consumer-facing sites.
- Client-side web supply chain attacks (Magecart-style) represent a growing threat that server-side security controls cannot fully address. Attackers compromise third-party JavaScript libraries, tag managers, or CDN-hosted resources to inject card skimmers, credential harvesters, or cryptominers directly into the user's browser. Subresource Integrity (SRI) and Content Security Policy (CSP) provide partial protection, but the dynamic nature of modern web applications -- with dozens of third-party scripts loaded on each page -- makes comprehensive client-side supply chain security an unsolved problem.
- Edge computing is pushing application logic closer to users through CDN-hosted functions (Cloudflare Workers, AWS Lambda@Edge, Vercel Edge Functions), fundamentally changing the web server security model. Security controls that assumed a centralised origin server must now account for code executing across hundreds of edge nodes with different runtime environments, limited observability, and novel attack surfaces including edge-specific injection vectors and function isolation failures. Security tooling for edge compute is nascent and primarily vendor-specific.

## Patrones relacionados

- [SP-017 · Zona de red segura](../SP-017/README.md) · 
- [SP-011 · Computación cloud](../SP-011/README.md) · 
- [SP-014 · Concientización y formación](../SP-014/README.md) · 
- [SP-016 · Módulo DMZ](../SP-016/README.md) · 

## Referencias originales

- [NIST SP 800-44 Rev 2: Guidelines on Securing Public Web Servers](https://csrc.nist.gov/publications/detail/sp/800-44/version-2/final) — The foundational NIST guide specifically addressing public web server security. Covers server planning, deployment, hardening, content management, authentication, and ongoing administration.
- [OWASP Application Security Verification Standard (ASVS) v4.0](https://owasp.org/www-project-application-security-verification-standard/) — Comprehensive security requirements framework for web applications organised by verification level. Covers authentication, session management, access control, validation, cryptography, and API security.
- [OWASP Top 10 Web Application Security Risks](https://owasp.org/www-project-top-ten/) — Industry-standard awareness document ranking the most critical web application security risks. Essential reference for prioritising development and testing efforts.
- [CIS Benchmarks for Web Servers (Apache, Nginx, IIS)](https://www.cisecurity.org/cis-benchmarks) — Consensus-based hardening guides with specific configuration recommendations for major web server platforms. Provides measurable baselines for CM-02 compliance.
- [Mozilla Web Security Guidelines](https://infosec.mozilla.org/guidelines/web_security) — Practical, developer-oriented guidance on security headers, TLS configuration, content security policy, and cookie security from Mozilla's information security team.
- [NIST SP 800-95: Guide to Secure Web Services](https://csrc.nist.gov/publications/detail/sp/800-95/final) — Addresses security considerations for web services including SOAP and REST APIs, covering authentication, authorisation, confidentiality, and integrity for service-oriented architectures.
- [Cloudflare DDoS Threat Report](https://radar.cloudflare.com/reports/ddos) — Quarterly analysis of DDoS attack trends, volumes, and vectors. Useful for calibrating SC-05 controls and understanding the current threat landscape for internet-facing infrastructure.

## Extensión interna ATLAS

- [Dominio apis-e-integraciones](../../../apis-e-integraciones/README.md)
- [Dominio aplicaciones-y-productos](../../../aplicaciones-y-productos/README.md)
- [Dominio devsecops-y-git](../../../devsecops-y-git/README.md)
- [Dominio secretos-y-variables](../../../secretos-y-variables/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-008/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
