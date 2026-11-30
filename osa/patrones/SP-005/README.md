# SP-005 · Consumo interno de servicios SOA

**Estado OSA:** Publicado · **Título original:** SOA Internal Service Usage Pattern

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-005-soa-internal-service-usage.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-005/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-07 · Aplicaciones y APIs](../../capacidades/CA-07/README.md) — SOA y microservicios

## Descripción y guía de implementación (original en inglés)

Security architecture for internal service-to-service communication in SOA and microservices environments. Covers mutual authentication, transport security, authorisation enforcement, input validation, and denial-of-service protection within the enterprise service bus or service mesh.

### description

Internal service-to-service communication is the backbone of any service-oriented architecture. Unlike external-facing APIs where the trust boundary is obvious, internal services often operate under an implicit assumption of trust that is dangerously misplaced. A compromised internal service, a rogue developer, or a lateral-moving attacker can exploit weak internal controls to access sensitive data, escalate privileges, or disrupt composite service chains. This pattern establishes the security architecture for service communication within the enterprise perimeter.

The pattern assumes a distributed enterprise service bus (ESB) or modern service mesh model, where security enforcement is embedded in each service component rather than centralised at a single gateway. Each service authenticates its peers using X.509 certificates issued by an internal CA, establishing mutual TLS at the transport layer. Transaction-level authentication is handled through SAML tokens (or modern equivalents like JWT/OAuth2), providing identity context that flows through composite service chains. Every transaction is authorised independently -- there is no inherited trust from a prior hop in the chain.

Access control is granular and service-specific. Each service enforces its own authorisation decisions based on the authenticated caller identity, applying least privilege principles so that a service only exposes the minimum operations its consumers need. Information flow enforcement prevents sensitive data from leaking across trust boundaries within the architecture -- for example, a reporting service should not be able to invoke a payment service directly if the data flow policy does not permit it. Unsuccessful authentication attempts are tracked and throttled to prevent brute-force attacks against service endpoints.

Transmission integrity and confidentiality are enforced at the wire level. All inter-service communication is encrypted and integrity-protected, ensuring that even internal network traffic cannot be intercepted or modified by an attacker who has gained access to the network segment. Session authenticity controls prevent session hijacking or replay attacks between services.

Input validation is the final defence layer. Every service must validate all inputs regardless of whether the caller is another internal service. Composite services that chain multiple operations are particularly vulnerable to injection attacks, XML external entity (XXE) attacks, and deserialization exploits that propagate through the service chain if any single service fails to validate its inputs.

### keyControlAreas

    [
      "Access Control and Authorisation (AC-01, AC-03, AC-04, AC-06): Access control policy (AC-01) must define the authorisation model for internal service-to-service communication. Access enforcement (AC-03) ensures each service validates the caller's identity and permissions before processing a request -- no implicit trust based on network location. Information flow enforcement (AC-04) restricts which services can communicate with each other, preventing unauthorised data flows across internal boundaries. Least privilege (AC-06) mandates that each service consumer is granted only the specific operations and data scopes it requires. In a service mesh, implement these controls through AuthorizationPolicy resources; in traditional ESB architectures, use policy enforcement points at each service endpoint.",
      "Authentication and Brute-Force Protection (IA-01, IA-02, IA-07, AC-07): Service authentication is the foundation of internal SOA security. Identification and authentication policy (IA-01) must cover machine-to-machine authentication, not just human users. User identification and authentication (IA-02) extends to service accounts and workload identities, where each service presents verifiable credentials (X.509 certificates, JWTs, SPIFFE IDs). Cryptographic module authentication (IA-07) ensures that the TLS implementation and token validation use approved cryptographic modules. Failed authentication attempts (AC-07) must be logged and rate-limited to prevent brute-force attacks against service credentials, with automated lockout or circuit-breaking after threshold violations.",
      "Transport Security (SC-08, SC-09, SC-23): All inter-service communication must be protected for both integrity (SC-08) and confidentiality (SC-09). Mutual TLS is the standard implementation: both the calling and responding service present certificates, establishing encrypted and integrity-protected channels. This prevents eavesdropping and man-in-the-middle attacks even from privileged network positions. Session authenticity (SC-23) ensures that service sessions cannot be hijacked or replayed -- implement through short-lived tokens, nonce-based session binding, and certificate pinning where appropriate. In Kubernetes environments, service meshes like Istio provide automatic mTLS; in traditional environments, configure TLS at the ESB or application server layer.",
      "Denial of Service Protection (SC-05): Internal services are vulnerable to denial of service from other internal services, whether through misconfiguration, runaway processes, or deliberate attack. Implement rate limiting, circuit breakers, and bulkhead patterns to prevent one service from overwhelming another. Set resource quotas and connection limits per service consumer. Monitor service response times and error rates to detect degradation before it cascades through composite service chains. In microservices architectures, tools like Envoy proxy, Hystrix, or resilience4j provide these capabilities at the service mesh or application level.",
      "Audit and Input Validation (AU-02, SI-10): Every service invocation must generate an audit record (AU-02) including caller identity, operation requested, timestamp, and outcome. For composite services, correlation IDs should trace a transaction across all participating services to enable end-to-end forensic analysis. Input validation (SI-10) is non-negotiable even for internal services. Validate data type, length, range, and format at every service boundary. Reject malformed requests rather than attempting to sanitise them. This prevents injection attacks, XXE, and deserialisation exploits from propagating through service chains where a single unvalidated input can compromise multiple downstream services."
    ]

### assumptions

Service authentication uses X.509 certificates issued by an internal certificate authority, establishing trust through a managed PKI infrastructure. Transaction-level authentication uses SAML tokens or modern equivalents (JWT, OAuth2). Every transaction is authorised independently at each service boundary -- no inherited trust from prior hops. The enterprise service bus or service mesh is implemented in a distributed manner, with security enforcement embedded in each component that contributes to service delivery rather than centralised at a single chokepoint.

### typicalChallenges

End-to-end quality of service management for composite services is a major challenge. While SLAs can be defined and monitored for individual services, the dynamic nature of service composition makes end-to-end QoS difficult to guarantee or even measure. Performance overhead from per-transaction authorisation is significant and tends to drive architects toward coarser-grained service interfaces, creating tension between security granularity and performance requirements. Certificate lifecycle management at scale -- provisioning, rotation, and revocation of X.509 certificates across hundreds or thousands of service instances -- requires robust PKI automation. Maintaining consistent security policies across heterogeneous service implementations (different languages, frameworks, and platforms) is operationally demanding. Debugging authentication and authorisation failures in complex service chains is difficult without proper distributed tracing and correlation ID infrastructure.

### indications

Apply this pattern whenever internal services communicate within an enterprise environment, particularly when services handle sensitive data, execute financial transactions, or operate across different internal trust domains. It is essential when composite services chain multiple operations where a security failure at any point in the chain could compromise the entire transaction. Use it when the internal network cannot be assumed to be trusted -- which, following zero trust principles, should be the default assumption. It is particularly important in environments where multiple development teams independently build and deploy services, as the implicit trust between teams may not reflect actual security posture.

### contraIndications

This pattern may be over-engineered for very small, monolithic applications where all components run in the same process and share the same trust context. If all services are owned, developed, and operated by a single small team within a single security domain, and there is no regulatory requirement for inter-service authentication, a lighter-weight approach may be appropriate. However, even in these cases, consider applying the pattern as the architecture grows -- retrofitting mutual authentication and per-service authorisation is significantly harder than building it in from the start.

### threatResistance

This pattern addresses lateral movement by an attacker who has compromised one internal service and attempts to pivot to others -- mutual authentication and per-service authorisation prevent inherited trust exploitation. It mitigates eavesdropping on internal network traffic through mandatory transport encryption. It resists service impersonation through certificate-based mutual authentication. It prevents privilege escalation through independent per-transaction authorisation with least privilege enforcement. Input validation at each service boundary prevents injection and deserialisation attacks from propagating through composite service chains. Rate limiting and circuit breakers resist denial of service attacks between internal services. Comprehensive audit logging enables detection of anomalous service-to-service communication patterns that indicate compromise.

## Amenazas y controles

### T-IS-001 · Lateral Movement via Compromised Internal Service



Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md)

### T-IS-002 · Internal Network Eavesdropping



Controles: [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md), [SC-09 · Transmission Confidentiality](../../controles/SC/SC-09/README.md), [IA-07 · Cryptographic Module Authentication](../../controles/IA/IA-07/README.md)

### T-IS-003 · Service Impersonation



Controles: [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [IA-07 · Cryptographic Module Authentication](../../controles/IA/IA-07/README.md), [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md)

### T-IS-004 · Privilege Escalation via Inherited Trust



Controles: [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md)

### T-IS-005 · Injection Attack Propagation Through Service Chain



Controles: [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md)

### T-IS-006 · Denial of Service Between Internal Services



Controles: [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md)

### T-IS-007 · Session Hijacking or Replay Attack



Controles: [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [IA-07 · Cryptographic Module Authentication](../../controles/IA/IA-07/README.md)

### T-IS-008 · Brute-Force Attack on Service Credentials



Controles: [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

### T-IS-009 · Unauthorised Data Flow Across Internal Boundaries



Controles: [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

### T-IS-010 · Undetected Anomalous Service Communication



Controles: [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-01 · Policy and Procedures](../../controles/AC/AC-01/README.md) | important |  |
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | critical |  |
| [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md) | critical |  |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | important |  |
| [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md) | standard |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | important |  |
| [IA-01 · Policy and Procedures](../../controles/IA/IA-01/README.md) | important |  |
| [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md) | critical |  |
| [IA-07 · Cryptographic Module Authentication](../../controles/IA/IA-07/README.md) | important |  |
| [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md) | important |  |
| [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md) | critical |  |
| [SC-09 · Transmission Confidentiality](../../controles/SC/SC-09/README.md) | critical |  |
| [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md) | important |  |
| [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md) | important |  |

## Ejemplos de implementación (original en inglés)

### Service mesh implementations

- Istio with automatic mTLS, AuthorizationPolicy, and Envoy sidecar proxy for per-service enforcement
- Linkerd with automatic mTLS and per-route authorisation policies
- HashiCorp Consul Connect with intention-based service-to-service authorisation and mTLS
- AWS App Mesh with Envoy-based traffic management and IAM-integrated service authentication

### Enterprise service bus platforms

- MuleSoft Anypoint with API policies, client ID enforcement, and OAuth2 token validation
- IBM Integration Bus (formerly WebSphere Message Broker) with WS-Security and certificate-based authentication
- Red Hat Fuse (Apache Camel) with CXF WS-Security and Keycloak integration

### Modern microservices security

- SPIFFE/SPIRE for workload identity in Kubernetes with automatic certificate rotation
- Open Policy Agent (OPA) for fine-grained, policy-as-code authorisation at service boundaries
- Netflix Zuul/Spring Cloud Gateway with per-service rate limiting and circuit breaking

### Token and certificate management

- Vault PKI secrets engine for automated X.509 certificate issuance and rotation
- cert-manager in Kubernetes for automated TLS certificate lifecycle management
- Keycloak or Auth0 for centralised JWT/OAuth2 token issuance with per-service audience scoping

### Developing Areas

- Zero-trust service-to-service authentication is the stated goal for most organisations but practical implementation lags significantly behind aspiration. Moving from implicit network-based trust to cryptographic workload identity for every internal service requires re-architecting authentication for hundreds or thousands of microservices simultaneously. Most organisations are at best partially deployed, with mTLS enforced in Kubernetes namespaces but legacy services still relying on network segmentation and IP-based allow lists.
- Workload identity standards, particularly SPIFFE (Secure Production Identity Framework for Everyone) and its reference implementation SPIRE, are gaining traction as the interoperable foundation for service-to-service authentication. However, adoption outside cloud-native environments is limited: SPIFFE ID issuance for legacy applications on VMs, mainframes, or proprietary middleware requires custom integration that the specification does not address. The gap between SPIFFE's elegant model and the reality of heterogeneous enterprise estates remains wide.
- Lateral movement detection in microservices architectures is an emerging discipline with immature tooling. Traditional network-based IDS cannot distinguish legitimate east-west traffic from attacker lateral movement when hundreds of services communicate over the same ports and protocols. Behavioural baselines that model normal service communication graphs and alert on deviations are being developed by vendors like Lacework and Wiz, but false positive rates remain high in dynamic environments where service deployments change daily.
- East-west traffic encryption maturity varies dramatically across the industry. While Kubernetes service meshes can automate mTLS, the broader enterprise -- including VM-to-VM communication, database connections, message queue traffic, and legacy protocol integrations -- often transmits sensitive data unencrypted on internal networks. Encrypting all internal traffic is technically feasible but operationally challenging due to certificate management overhead, performance impact on high-throughput systems, and the difficulty of retrofitting encryption into protocols that were never designed for it.

## Patrones relacionados

- [SP-002 · Módulo servidor](../SP-002/README.md) · 
- [SP-004 · Publicación y localización SOA](../SP-004/README.md) · 
- [SP-008 · Servidor web público](../SP-008/README.md) · 
- [SP-011 · Computación cloud](../SP-011/README.md) · 
- [SP-016 · Módulo DMZ](../SP-016/README.md) · 
- [SP-025 · Monitoreo y detección avanzada](../SP-025/README.md) · 

## Referencias originales

- [NIST SP 800-95: Guide to Secure Web Services](https://csrc.nist.gov/publications/detail/sp/800-95/final) — NIST guidance covering SOA security architecture including message-level security, transport security, and service composition risks.
- [NIST SP 800-204: Security Strategies for Microservices-based Application Systems](https://csrc.nist.gov/publications/detail/sp/800-204/final) — Modern NIST guidance on microservices security including service mesh architectures, API gateways, and zero trust approaches to internal service communication.
- [NIST SP 800-207: Zero Trust Architecture](https://csrc.nist.gov/publications/detail/sp/800-207/final) — Foundational guidance on zero trust principles directly applicable to internal service-to-service authentication and authorisation.
- [OWASP API Security Top 10](https://owasp.org/API-Security/) — Critical API security risks including broken authentication, broken authorisation, and injection -- all directly relevant to internal service endpoints.
- [SPIFFE: Secure Production Identity Framework for Everyone](https://spiffe.io/) — Open standard for workload identity that provides cryptographic service identity (SPIFFE ID) and automated certificate management (SPIRE) for zero-trust service-to-service authentication.
- [Istio Security Documentation](https://istio.io/latest/docs/concepts/security/) — Reference architecture for service mesh security including automatic mTLS, peer authentication, and request authorisation policies.

## Extensión interna ATLAS

- [Dominio apis-e-integraciones](../../../apis-e-integraciones/README.md)
- [Dominio aplicaciones-y-productos](../../../aplicaciones-y-productos/README.md)
- [Dominio devsecops-y-git](../../../devsecops-y-git/README.md)
- [Dominio secretos-y-variables](../../../secretos-y-variables/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-005/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
