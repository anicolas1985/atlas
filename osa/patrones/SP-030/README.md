# SP-030 · Seguridad de APIs

**Estado OSA:** Activo · **Título original:** API Security

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-030-api-security.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-030/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-07 · Aplicaciones y APIs](../../capacidades/CA-07/README.md) — API Gateway y gestión de tráfico

## Descripción y guía de implementación (original en inglés)

Security pattern for APIs across their lifecycle. Maps 47 NIST 800-53 controls to authentication, authorisation, input validation, rate limiting, transport security, API inventory and monitoring, and traces them to the OWASP API Security Top 10.

### description

An API security architecture puts four layers around every call: a gateway that authenticates the caller, an authorisation check on each object, input validation and monitoring for abuse. OSA's SP-030 pattern draws the layers in one diagram, with the 47 NIST SP 800-53 controls they need, traced to the OWASP API Security Top 10.

Context

Microservices, mobile apps, SaaS integrations, partners and IoT devices all talk through APIs, so for most organisations the API layer is the largest exposed surface. A web application firewall built for rendered pages sees only part of it. APIs expose data and business logic directly, and most serious attacks go after authentication, object-level authorisation, data exposure, rate limits and abuse of business functions.

Summary

Every call passes four layers. The API gateway authenticates the caller, applies rate limits and checks the request against its schema. The authorisation layer decides whether this caller may act on this object. The validation layer checks every input before business logic sees it. The monitoring layer looks for credential abuse, unusual usage and data leaving in bulk. Around the call sits the lifecycle: schema-first design, testing in the pipeline, an inventory of published APIs, and retirement of old versions.

The pattern covers the whole lifecycle and applies to REST, GraphQL, gRPC, WebSocket and event-driven APIs. The ArchiMate view covers less: one inbound call from a consumer outside the organisation to a service inside it. The 32 controls on that path are the architecture; the other 15 come from the organisation around it.

Key principles

Validate at three points. Input is checked at the web application firewall, at the gateway and in the service (SI-10 three times). Teams often build one and stop. Only the service-side check knows the business rules.

The identity provider is a rate limiter too. The DDoS service absorbs floods of traffic (SC-05, SC-06) and the gateway applies per-client rate limits (SC-07). The identity provider throttles authentication: it slows down and then locks out repeated failed attempts (AC-07), which stops credential stuffing and password spraying before any token is issued. Short token lifetimes and session termination (AC-12) limit how long a token that does get through stays useful.

The API inventory is a security control. An API missing from the inventory (CM-08) is not behind the gateway, not tested and not monitored. The same inventory tells you which third-party APIs you depend on when a supplier is compromised.

### keyControlAreas

    [
      "API Authentication and Identity Management (IA-02, IA-04, IA-05, IA-08, IA-09): Every call is authenticated, with OAuth 2.0 tokens, signed API keys or mutual TLS, never basic authentication over plain HTTP. IA-02 covers the organisation's own users and IA-08 external ones: partners, third-party developers and public consumers. IA-04 runs the lifecycle of client IDs and API keys, from issue to revocation. IA-05 sets how authenticators are handled: signing keys rotated, keys long enough, secrets kept in a secrets manager rather than in code or config. IA-09 authenticates services to each other with mutual TLS, workload identity (SPIFFE) or signed tokens, instead of trusting the network. In practice: access tokens of about 15 minutes, rotating refresh tokens, and key rotation that does not need downtime.",
      "API Authorisation and Access Control (AC-03, AC-04, AC-06, AC-07, AC-10, AC-12): Authorisation is checked per endpoint, per object, per field and per operation. AC-03 enforces it from scopes, roles or attributes, and the check that matters most is per object: may this caller read this record, not just this endpoint (OWASP API1). AC-04 stops data crossing trust boundaries or reaching a caller who should not see it. AC-06 keeps token scopes to what the operation needs. AC-07 locks out repeated failed logins, which stops credential stuffing. AC-10 limits concurrent sessions per identity. AC-12 ends sessions: short-lived access tokens, refresh tokens that rotate, and revocation that reaches every enforcement point within seconds.",
      "API Gateway and Boundary Protection (SC-07, AC-17, AC-20, AC-21): All traffic passes the gateway; no consumer talks to a backend service directly. SC-07 makes the gateway the boundary: it terminates TLS, validates tokens, applies rate limits, checks the schema and forwards only requests that pass. AC-17 covers remote and administrative access to the API platform itself. AC-20 governs the external APIs the organisation calls: each is listed, risk-assessed and watched for outages, incidents and breaking changes. AC-21 ties what an endpoint returns to data classification: public endpoints return public data, partner endpoints stay within the contract, internal endpoints serve authenticated internal services.",
      "Input Validation and Injection Prevention (SI-10, SI-03, SI-11, SI-15): SI-10 validates every input (path, query, headers and body) against the API schema before business logic runs, using allow-lists rather than block-lists. That stops SQL, NoSQL and command injection, XML external entities and server-side request forgery. SI-03 scans uploads and catches encoded or disguised payloads. SI-11 returns standard error codes without stack traces, schema details or internal paths. SI-15 filters output so a response carries only the fields the consumer needs (OWASP API3).",
      "Transport Security and Cryptography (SC-08, SC-13, SC-23, SC-28): SC-08 requires TLS 1.2 or later on every API call, internal ones included, with no fallback to HTTP; in a service mesh, mutual TLS adds service identity. SC-13 sets the cryptography: asymmetric token signing (RS256 or ES256, not a shared HS256 secret), API keys of at least 256 bits, and JWE where the payload itself is sensitive. SC-23 binds tokens to the client and checks signature, expiry and audience on every request. SC-28 protects data at rest: encrypted logs that hold request bodies, API keys stored as hashes, encrypted caches and queues.",
      "API Inventory and Lifecycle Management (CM-02, CM-03, CM-07, CM-08): CM-08 keeps an inventory of every API: endpoint, version, owner, consumers, authentication method, data classification and status. Undocumented APIs and old versions still running are what it is there to find. CM-02 sets the baseline for every deployment: gateway policies, security headers (CORS, HSTS), TLS versions and default rate limits. CM-03 controls change: schema changes are versioned and contract-tested in CI/CD, and breaking changes come with notice and a migration period. CM-07 removes what is not needed: unused HTTP methods, debug endpoints, GraphQL introspection in production, and retired versions on a published date.",
      "API Monitoring and Anomaly Detection (AU-02, AU-03, AU-06, AU-12, CA-07, SI-04): Monitoring covers security events and abuse of business functions. AU-02 lists what is logged: authentication attempts, authorisation decisions, rate-limit hits, validation failures and access to sensitive data. AU-03 sets the record: time, source, identity, endpoint, method, status, size and a correlation ID. AU-12 logs at the gateway and in each service so a request can be traced end to end. AU-06 reviews the records for credential stuffing, sequential ID enumeration, bulk scraping through pagination and unusual transactions. SI-04 watches traffic as it happens for jumps in volume, new locations or clients, and responses larger than usual. CA-07 tracks the security state of the API estate over time.",
      "API Security Testing and Assessment (CA-02, RA-03, RA-05, SA-08, SA-11): RA-03 threat-models each API at design time: trust boundaries, data flows, authentication points and abuse cases. SA-08 builds the answers into the design: security constraints in the schema, authorisation that fails closed, validation at gateway and service. SA-11 has developers test it: unit tests for authorisation logic, contract tests for the schema, integration tests across the stack. RA-05 scans deployed APIs in the pipeline for injection, authentication bypass and data exposure. CA-02 adds periodic assessment: penetration tests against the OWASP API Top 10, fuzzing, and attempts to bypass authorisation."
    ]

### assumptions

The organisation builds or consumes APIs. An API gateway or reverse proxy exists or can be deployed. Teams design APIs schema-first (OpenAPI, GraphQL SDL, protobuf). OAuth 2.0 or a similar token service is available. Every consumer can be identified, including on public APIs, where an API key is the minimum for rate limiting and abuse tracking. A CI/CD pipeline runs automated tests. Logging can take the full API traffic volume.

### typicalChallenges

Legacy APIs are hard to retrofit: basic authentication, no input validation, responses that return too much. Teams publish APIs outside governance, and nobody knows they exist. Deeply nested GraphQL queries take a service down unless depth and cost are limited. Rate limits are hard to set: too coarse blocks heavy legitimate users, too fine is costly to run. API keys spread across consumers make rotation and revocation painful without central key management. East-west traffic between microservices is expensive to monitor in full. When the specification drifts from the implementation, tests pass against an API that no longer exists. Partner contracts limit which controls can be imposed. Old versions stay alive because consumers do not migrate.

### indications

Use this pattern wherever the organisation publishes or consumes APIs. It matters most for public APIs used by third-party developers, mobile apps on REST or GraphQL, microservices with heavy service-to-service traffic, open banking and PSD2, partner integrations, and IoT fleets.

### contraIndications

It is overhead for an internal monolith that exposes no APIs, and of little use where integration is file-based only (SFTP, batch). A prototype can defer most of it, but not authentication and input validation.

### threatResistance

The pattern answers the OWASP API Security Top 10 (2023) and four threats outside it: injection, interception, supply chain compromise and platform vulnerabilities. Object-level authorisation is checked in the service, not only at the gateway (AC-03, AC-06). Tokens are short-lived, bound to the client and revocable (IA-05, SC-23, AC-12). Input is validated against the schema at three points (SI-10), and output is filtered to the fields the consumer needs (SI-15). Rate limits work at the network and at the identity provider (SC-05, AC-10). The table below gives each threat, how it is classified and which controls counter it. Open a threat for its scenario.

## Amenazas y controles

### T-API-001 · Broken authentication and credential stuffing

An attacker replays leaked username and password pairs, or guesses API keys, against the login or token endpoint until one works. APIs make this easy: they answer success and failure in machine-readable form and rarely show a CAPTCHA. The attack lands at the identity provider before any business logic runs.

Controles: [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md), [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md), [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md), [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md), [IA-08 · Identification and Authentication (Non-organizational Users)](../../controles/IA/IA-08/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-API-002 · Broken object level authorization (BOLA/IDOR)

An authenticated caller changes an object ID in the request, say /accounts/1043 to /accounts/1044, and gets another customer's record. The token is valid, so the gateway passes the call; only the service knows who owns the object. It is the most common serious API flaw (OWASP API1).

Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-API-003 · Injection attacks via API parameters

A caller puts SQL, NoSQL, shell or template syntax into a parameter, header or JSON field, and the service hands it to an interpreter. Schema validation at the gateway catches wrong types, not a well-formed string carrying a payload, so the service has to validate as well.

Controles: [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md), [SI-11 · Error Handling](../../controles/SI/SI-11/README.md)

### T-API-004 · Excessive data exposure in API responses

The service returns whole database objects and relies on the client to show only some fields. Anyone reading the raw response sees internal IDs, other users' personal data or security attributes. The caller may see the object, just not every field of it, which is what separates this from object-level authorisation failure.

Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [SI-15 · Information Output Filtering](../../controles/SI/SI-15/README.md)

### T-API-005 · Rate limiting bypass and API abuse

A caller gets round per-key or per-IP limits by rotating keys, spreading requests over many addresses or opening many valid sessions, then scrapes data or abuses a function such as a voucher or price check. Each request is legitimate; the abuse is in the volume and the pattern.

Controles: [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md), [AC-10 · Concurrent Session Control](../../controles/AC/AC-10/README.md), [AC-12 · Session Termination](../../controles/AC/AC-12/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md), [SC-06 · Resource Availability](../../controles/SC/SC-06/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-API-006 · Mass assignment and parameter tampering

The service binds the request body straight onto an internal object, so a caller who adds a field such as isAdmin or price changes something the API never meant to expose. The caller acts on their own object, but on fields they should not be able to write.

Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md)

### T-API-007 · Server-side request forgery via API input

An API that fetches a URL supplied by the caller, to import an image or call a webhook, is pointed at an internal address such as a cloud metadata endpoint or an admin console. The request leaves from inside the network, so perimeter controls never see it. The ArchiMate view does not name this threat yet.

Controles: [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md), [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md)

### T-API-008 · Third-party API supply chain compromise

A third-party API the organisation calls, or a library used to build the API, is compromised and starts returning malicious data or leaking what it is sent. The organisation's own controls still work; it is the trust placed in the supplier that fails.

Controles: [AC-20 · Use of External Systems](../../controles/AC/AC-20/README.md), [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [IA-09 · Service Identification and Authentication](../../controles/IA/IA-09/README.md), [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [SR-02 · Supply Chain Risk Management Plan](../../controles/SR/SR-02/README.md), [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md)

### T-API-009 · Man-in-the-middle on API traffic

Someone on the network path, on public Wi-Fi, in a compromised proxy or between internal services, reads or changes API traffic, bearer tokens included. Without TLS a stolen token is as good as a password; without mutual authentication one service cannot tell another from an impostor.

Controles: [IA-09 · Service Identification and Authentication](../../controles/IA/IA-09/README.md), [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md), [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md), [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md)

### T-API-010 · Shadow API and zombie API exposure

Teams publish APIs outside the gateway, or old versions keep running after the new one ships. Nobody tests, monitors or patches them, and attackers find them by enumerating hostnames, paths and version numbers.

Controles: [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md), [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md)

### T-API-011 · Token theft and replay attacks

An attacker takes an access or refresh token from browser storage, a log, a mobile app or a network trace, and replays it as the user until it expires. The token is genuine, so authentication succeeds.

Controles: [AC-12 · Session Termination](../../controles/AC/AC-12/README.md), [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md), [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-API-012 · API denial of service via resource exhaustion

A caller sends requests that are cheap to send and expensive to answer: deeply nested GraphQL queries, huge page sizes, large uploads. The service or its database runs out of CPU, memory or connections. Unlike rate-limit abuse, a handful of requests can be enough.

Controles: [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md), [AC-10 · Concurrent Session Control](../../controles/AC/AC-10/README.md), [AC-12 · Session Termination](../../controles/AC/AC-12/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md), [SC-06 · Resource Availability](../../controles/SC/SC-06/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md)

### T-API-013 · Exploit hardware or platform vulnerabilities

An attacker exploits a known flaw in the platform under the API: the gateway product, the container runtime, the operating system or firmware. Application controls do not help once the layer beneath them is taken. This threat comes from the Cyber Security Coalition's model.

Controles: [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | critical | inbound |
| [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md) | critical | inbound |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | critical | inbound |
| [AC-07 · Unsuccessful Logon Attempts](../../controles/AC/AC-07/README.md) | critical | inbound |
| [AC-10 · Concurrent Session Control](../../controles/AC/AC-10/README.md) | standard | inbound |
| [AC-12 · Session Termination](../../controles/AC/AC-12/README.md) | important | inbound |
| [AC-17 · Remote Access](../../controles/AC/AC-17/README.md) | important | organisational |
| [AC-20 · Use of External Systems](../../controles/AC/AC-20/README.md) | important | inbound |
| [AC-21 · Information Sharing](../../controles/AC/AC-21/README.md) | important | organisational |
| [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md) | standard | organisational |
| [AT-03 · Role-based Training](../../controles/AT/AT-03/README.md) | standard | organisational |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | critical | inbound |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | important | organisational |
| [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md) | important | organisational |
| [AU-12 · Audit Record Generation](../../controles/AU/AU-12/README.md) | important | organisational |
| [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md) | important | organisational |
| [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md) | critical | inbound |
| [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md) | important | inbound |
| [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md) | important | inbound |
| [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md) | important | inbound |
| [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md) | critical | inbound |
| [IA-02 · Identification and Authentication (Organizational Users)](../../controles/IA/IA-02/README.md) | critical | inbound |
| [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md) | important | inbound |
| [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md) | critical | inbound |
| [IA-08 · Identification and Authentication (Non-organizational Users)](../../controles/IA/IA-08/README.md) | important | inbound |
| [IA-09 · Service Identification and Authentication](../../controles/IA/IA-09/README.md) | critical | inbound |
| [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md) | important | organisational |
| [IR-05 · Incident Monitoring](../../controles/IR/IR-05/README.md) | important | organisational |
| [PL-08 · Security and Privacy Architectures](../../controles/PL/PL-08/README.md) | important | organisational |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | important | organisational |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | important | inbound |
| [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md) | important | organisational |
| [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md) | important | inbound |
| [SC-05 · Denial-of-service Protection](../../controles/SC/SC-05/README.md) | important | inbound |
| [SC-06 · Resource Availability](../../controles/SC/SC-06/README.md) | standard | inbound |
| [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md) | critical | inbound |
| [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md) | critical | inbound |
| [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md) | important | inbound |
| [SC-23 · Session Authenticity](../../controles/SC/SC-23/README.md) | important | inbound |
| [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md) | standard | organisational |
| [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md) | standard | inbound |
| [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md) | critical | inbound |
| [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md) | critical | inbound |
| [SI-11 · Error Handling](../../controles/SI/SI-11/README.md) | important | inbound |
| [SI-15 · Information Output Filtering](../../controles/SI/SI-15/README.md) | important | organisational |
| [SR-02 · Supply Chain Risk Management Plan](../../controles/SR/SR-02/README.md) | standard | inbound |
| [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md) | standard | inbound |

## Ejemplos de implementación (original en inglés)

### Public REST API

- OAuth 2.0 authorization code flow with PKCE for user-facing APIs, client credentials for server-to-server
- API gateway enforcing rate limits (1000 req/min per API key), schema validation against OpenAPI spec, and geographic IP filtering
- JWT access tokens with 15-minute expiry, RS256 signing, and audience claim validation on every request
- Structured error responses with correlation IDs, no stack traces or internal details in production

### Internal Microservices

- Service mesh (Istio/Linkerd) with mTLS between all services and SPIFFE identity for service authentication
- gRPC with protobuf schema validation, automatic payload size limits, and deadline propagation
- Internal API gateway for east-west traffic with circuit breakers, retry budgets, and distributed tracing
- Service-to-service authorization via short-lived JWTs issued by internal identity provider

### Partner API Integration

- Dedicated partner API gateway with per-partner rate limits, IP allowlisting, and webhook signature validation
- Contractual data boundaries enforced at the API layer: partner tokens scoped to specific resources and operations
- Third-party API dependencies monitored for availability, latency degradation, and security advisories
- API versioning with 12-month deprecation windows and automated consumer migration notifications

### GraphQL API

- Query depth limiting (max 10 levels), query complexity scoring with cost-based rate limiting
- Field-level authorization: different user roles see different fields on the same type
- Persisted queries in production eliminating arbitrary query execution, introspection disabled
- Automatic query complexity analysis in CI/CD preventing deployment of expensive resolver patterns

### Developing Areas

- GraphQL security tooling lags behind REST. WAF rules, gateway policies and scanners were built for REST; GraphQL adds nested queries, alias batching and field-suggestion enumeration that generic tools miss. Field-level authorisation and cost-based rate limiting still need custom work.
- Business-logic abuse such as coupon stacking, inventory hoarding and price scraping looks like legitimate use at the protocol level. Catching it needs behavioural baselines and business context, which gateway and WAF products are only starting to provide.
- Machine-to-machine credentials do not scale by hand. With hundreds of services, each needing its own keys, certificates and tokens, manual rotation breaks down. Workload identity (SPIFFE/SPIRE) and identity federation solve it, at a real infrastructure cost.
- Automated API discovery from traffic, code repositories and cloud configuration can find undocumented and forgotten APIs, but its accuracy varies, and keeping the inventory current is still mostly manual.
- Runtime protection inside or beside the service sees what the gateway cannot: object-level authorisation failures and data exposure that depend on the application's data model. The cost is added latency on high-volume APIs.

## Patrones relacionados

- [SP-002 · Módulo servidor](../SP-002/README.md) · SP-002 hardens the servers the API runs on. SP-030 starts at the API and assumes that baseline.
- [SP-004 · Publicación y localización SOA](../SP-004/README.md) · SP-004 secures the registry where services are published and found. SP-030 secures the calls made to them, and uses that registry as its API inventory (CM-08).
- [SP-005 · Consumo interno de servicios SOA](../SP-005/README.md) · SP-005 covers calls between internal services. SP-030 covers APIs offered to consumers, and its ArchiMate view draws the call from outside.
- [SP-008 · Servidor web público](../SP-008/README.md) · SP-008 secures a web server that serves pages to browsers. SP-030 secures data and logic served to programs; behind a shared web application firewall it adds the gateway and service checks.
- [SP-011 · Computación cloud](../SP-011/README.md) · SP-011 sets shared responsibility and provider controls for cloud services. SP-030 applies inside it, wherever the API is hosted.
- [SP-016 · Módulo DMZ](../SP-016/README.md) · SP-016 designs the DMZ. SP-030 places its DDoS protection, web application firewall and gateway in it (NORA-2 in the ArchiMate view).
- [SP-028 · Pipeline DevOps seguro](../SP-028/README.md) · SP-028 secures the pipeline that builds and ships APIs. SP-030 relies on it for developer testing (SA-11) and dependency integrity, and starts at deployment.
- [SP-029 · Arquitectura Zero Trust](../SP-029/README.md) · SP-029 sets the zero-trust model for users, devices and workloads. SP-030 applies it to API traffic, including mutual authentication between services (IA-09, SC-23).

## Referencias originales

- [OWASP API Security Top 10 (2023)](https://owasp.org/API-Security/) — The standard list of API risks, including broken object-level authorisation, broken authentication and unrestricted resource consumption.
- [NIST SP 800-204: Security Strategies for Microservices-based Application Systems](https://csrc.nist.gov/publications/detail/sp/800-204/final) — NIST guidance for microservices: API gateways, service mesh and service-to-service authentication.
- [NIST SP 800-204A: Building Secure Microservices-based Applications Using Service-Mesh Architecture](https://csrc.nist.gov/publications/detail/sp/800-204a/final) — Service mesh in detail: mutual TLS, service identity and traffic monitoring.
- [NIST SP 800-53 Rev 5: Security and Privacy Controls](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final) — The control catalogue this pattern maps to.
- [RFC 6749: The OAuth 2.0 Authorization Framework](https://datatracker.ietf.org/doc/html/rfc6749) — The OAuth 2.0 specification. Read with RFC 7636 (PKCE), RFC 7519 (JWT) and RFC 8725 (JWT best current practice).
- [OpenAPI Specification 3.1](https://spec.openapis.org/oas/v3.1.0) — The usual format for describing REST APIs; a schema in it drives validation, tests and documentation.
- [OWASP Web Security Testing Guide: API Testing](https://wstg.owasp.org/latest/4-Web_Application_Security_Testing/12-API_Testing/) — How to test APIs: reconnaissance, object- and function-level authorisation, data exposure and GraphQL.
- [Google API Design Guide](https://cloud.google.com/apis/design) — Google's API design rules, including authentication, errors and versioning.
- [Security Patterns: API Services Security Pattern](https://securitypatterns.io/docs/06-api-services-security-pattern/) — Cited by the Cyber Security Coalition pattern document behind the ArchiMate view.
- [OWASP API Security Project](https://owasp.org/www-project-api-security/) — Project page for the OWASP API Security Top 10; the threat table maps to its 2023 edition.
- [OWASP Cheat Sheet: Network Segmentation](https://cheatsheetseries.owasp.org/cheatsheets/Network_Segmentation_Cheat_Sheet.html) — Background for the External, DMZ and Back Office zoning the ArchiMate view assumes.
- [OWASP Cheat Sheet: OAuth 2.0](https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html) — Token handling behind the identity provider and internal token in the ArchiMate view.

## Extensión interna ATLAS

- [Dominio apis-e-integraciones](../../../apis-e-integraciones/README.md)
- [Dominio aplicaciones-y-productos](../../../aplicaciones-y-productos/README.md)
- [Dominio devsecops-y-git](../../../devsecops-y-git/README.md)
- [Dominio secretos-y-variables](../../../secretos-y-variables/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-030/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
