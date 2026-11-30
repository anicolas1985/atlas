# SP-047 · Frameworks seguros para agentes de IA

**Estado OSA:** Activo · **Título original:** Secure Agentic AI Frameworks

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-047-secure-agentic-ai-frameworks.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-047/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-10 · IA y agentes](../../capacidades/CA-10/README.md) — Autoridad mínima de herramientas
- [CA-10 · IA y agentes](../../capacidades/CA-10/README.md) — Aprobación humana
- [CA-10 · IA y agentes](../../capacidades/CA-10/README.md) — Contención del impacto de agentes
- [CA-10 · IA y agentes](../../capacidades/CA-10/README.md) — Seguridad de orquestación agéntica

## Descripción y guía de implementación (original en inglés)

Enterprise security architecture for adopting agentic AI frameworks (LangChain, CrewAI, AutoGen, LangGraph, and similar orchestration platforms) safely at scale. Covers agent execution isolation, tool registry governance, guardrails architecture, RAG pipeline security, multi-agent communication trust, cost and resource governance, agent lifecycle management, and incident response for autonomous agent failures. Addresses the OWASP Top 10 for Agentic Applications for 2026. Complements SP-027 (operational agent security) and SP-045 (AI governance) by providing the infrastructure and programme-level controls for running agentic AI as a managed enterprise capability.

### description

An agentic AI security framework sets the controls that keep autonomous agents within their limits when they call tools and act on their own. OSA's SP-047 is an open one: 35 NIST SP 800-53 controls in eight areas, from agent isolation to incident response, that address the OWASP Top 10 for Agentic Applications.



Context


Agentic AI is the step change from AI that answers questions to AI that takes actions. An agentic system plans workflows, calls tools, makes decisions, and keeps going until the objective is met -- without waiting for human input at each step. The frameworks enabling this (LangChain, CrewAI, AutoGen, and others) have moved from prototypes to enterprise adoption in under two years.

The security challenge is fundamentally different from securing a web application. An agent is an autonomous decision-maker that can reach enterprise tools, databases, and APIs. The attack surface is not the agent itself -- it is everything the agent can touch. A single over-privileged tool connection can expose the entire organisation.


Summary


This pattern fills the gap between SP-027 (individual agent security) and SP-045 (AI governance). It provides the enterprise infrastructure and programme to run agentic AI safely at scale -- answering the question: what are the baseline security requirements?

Eight control areas: (1) where agents run and how they are isolated, (2) which tools agents may use and how those are governed, (3) what guardrails prevent agents from causing harm, (4) how data flows through agent pipelines, (5) how agents communicate in multi-agent systems, (6) how costs and autonomous decision-making are bounded, (7) how agents are tested and approved for production, and (8) how agent failures are detected and contained.

Three governance principles cut across all eight areas. First, business owners -- not developers -- must decide what agents may do independently and what requires human approval; without this, agents default to full autonomy. Second, agents behave differently on every run, so security validation cannot rely on pass/fail tests alone -- it requires ongoing monitoring. Third, ungoverned agent deployments are the new shadow IT: when teams run agents outside the managed platform, they bypass every control this pattern establishes.

### keyControlAreas

    [
      "Agent Execution Isolation and Environment Hardening (SC-07, CM-07, SC-39, AC-06): The most fundamental security decision is where agents run and what they can reach. SC-07 (Boundary Protection) is the anchor: every agent execution environment must be a defined security zone with explicit ingress and egress rules. Agents should run in ephemeral containers with read-only root filesystems, no persistent storage beyond what is explicitly provisioned, and network policies that whitelist only the specific endpoints the agent needs. CM-07 (Least Functionality) requires stripping the agent runtime to the minimum required capabilities: no shell access unless the agent's function requires it, no outbound internet unless specific URLs are whitelisted, no access to the container orchestration API. SC-39 (Process Isolation) ensures each agent session runs in its own process space -- one compromised agent session must not be able to access the memory, filesystem, or network connections of another. AC-06 (Least Privilege) applies at every layer: the container runs as a non-root user, the service account has minimal IAM permissions, API tokens are scoped to specific operations and expire after the session. For high-risk agent deployments, consider gVisor or Firecracker-level isolation rather than standard container boundaries. The execution environment must be reproducible and auditable: infrastructure-as-code definitions, immutable images, and cryptographic verification of the runtime stack.",
      "Tool Registry and Plugin Governance (CM-08, CM-03, SA-04, SA-11, AC-03): Agentic AI frameworks are built on tools -- functions that agents invoke to interact with the world. LangChain tools, CrewAI tools, AutoGen functions, and custom MCP (Model Context Protocol) servers are the enterprise's new API surface, and they require the same governance rigour as any other integration. CM-08 (System Component Inventory) requires a centralised tool registry: every tool available to any agent must be catalogued with its name, description, owner, risk rating, data classification, approved use cases, and the set of agents authorised to invoke it. CM-03 (Configuration Change Control) governs tool lifecycle: new tools go through a security review before being added to the registry; tool updates are tested in staging before promotion to production; deprecated tools are disabled on a defined timeline. SA-04 (Acquisition Process) applies to third-party tools and MCP servers: evaluate the security posture of tool providers, review source code for community tools, and assess what data the tool processes and where. SA-11 (Developer Security Testing) requires that every custom tool undergoes security testing: input validation, authorisation checks, error handling, and injection resistance. AC-03 (Access Enforcement) ensures tools enforce their own access controls and do not rely solely on the agent's claimed permissions. The OWASP ASI02 (Tool Misuse and Exploitation) risk is addressed by combining tool-level access controls with agent-level authorisation -- the agent must be authorised to use the tool, and the tool must independently verify the request is valid.",
      "Guardrails Architecture (SI-10, AC-04, CM-02, SC-07): Guardrails are the technical enforcement layer that prevents agents from causing harm, distinct from the policy layer (SP-045) that defines what harm means. SI-10 (Information Input Validation) applies to both agent inputs and outputs: every message entering an agent must be screened for prompt injection, jailbreak attempts, and adversarial payloads; every action an agent proposes must be validated against a policy before execution. AC-04 (Information Flow Enforcement) prevents data from flowing where it should not: PII must not be sent to external APIs, confidential documents must not be summarised in logs, credentials must not appear in agent responses. CM-02 (Baseline Configuration) defines the guardrail ruleset: what topics the agent may discuss, what actions it may take, what data classifications it may process, what output formats are permitted, and what escalation paths exist when the agent encounters a boundary. SC-07 (Boundary Protection) enforces the guardrails at the infrastructure level: network policies prevent the agent from reaching disallowed endpoints even if the guardrail software is bypassed. Implement guardrails at multiple layers -- input filtering, output filtering, action approval, and infrastructure enforcement -- because no single layer is sufficient. NVIDIA NeMo Guardrails, Guardrails AI, and custom policy engines can provide the application-layer enforcement, but these must be complemented by infrastructure controls that the agent cannot circumvent. The OWASP ASI01 (Agent Goal Hijack) risk, and guardrail bypass through indirect channels (T-AAF-011), require that guardrails are tested adversarially: red team the guardrails to verify they resist sophisticated bypass attempts, not just obvious ones.",
      "RAG Pipeline and Data Store Security (SC-28, AC-04, SI-10, CM-08): Retrieval-Augmented Generation (RAG) is the dominant architecture for grounding agents in enterprise data: documents are chunked, embedded into vectors, stored in a vector database, and retrieved at query time to provide context for the agent's responses. Every step in this pipeline is an attack surface. SC-28 (Protection of Information at Rest) requires encryption of vector stores, document stores, and embedding caches. The vector database is not just a cache -- it is a structured representation of enterprise knowledge and must be protected accordingly. AC-04 (Information Flow Enforcement) controls what data enters the RAG pipeline: documents must be classified before ingestion, and retrieval must be filtered by the querying agent's authorisation level -- an agent assisting a junior analyst must not retrieve board-level strategy documents even if they exist in the same vector store. SI-10 (Information Input Validation) addresses RAG poisoning: an attacker who can inject or modify documents in the source corpus can influence agent behaviour at scale. Validate document provenance, implement integrity checks on the ingestion pipeline, and monitor for unexpected changes to the document corpus. CM-08 (System Component Inventory) requires a data source registry: every document collection, database, API, and knowledge base feeding into RAG pipelines must be catalogued with its data classification, owner, and refresh cadence. Embedding models are themselves a supply chain dependency -- an embedding model that produces subtly biased vectors can influence retrieval without any visible change to the source documents.",
      "Multi-Agent Communication and Trust (AC-04, AC-05, IA-04, AU-03): Multi-agent systems -- where a planner agent delegates tasks to specialist agents, or a team of agents collaborates on a complex workflow -- introduce trust boundaries that single-agent architectures do not have. AC-04 (Information Flow Enforcement) governs what data agents can share: a code-generation agent should not have access to the context of a financial-analysis agent operating in the same framework instance. AC-05 (Separation of Duties) ensures that the agent proposing an action is not the same agent approving it -- in CrewAI's terminology, the agent that writes code should not be the agent that approves the pull request. IA-04 (Identifier Management) requires that every agent in a multi-agent system has a distinct identity that persists across interactions and can be correlated in audit trails -- anonymous agents in a swarm cannot be held accountable. AU-03 (Content of Audit Records) must capture the full delegation chain: which agent initiated the workflow, which sub-agents were spawned, what context was passed between them, and what each agent's contribution was to the final output.\n\nDelegation chain security requires specific controls: sub-agents must inherit at most the permissions of their parent orchestrator -- never exceeding them. Privilege cannot accumulate as tasks move through the agent pipeline: an orchestrator with read-only file access cannot spawn a sub-agent with write access. Delegation events must be logged with the orchestrator identity, sub-agent identity, and the context passed between them, enabling forensic reconstruction of how permissions flowed. For separation of duties in multi-agent pipelines, the agent that proposes an action should never be the agent that approves it -- this is the agentic equivalent of four-eyes approval, enforced at the identity and context level. Individual LLM-layer identity controls (API key scoping per agent, token rotation) are addressed in SP-027; this pattern addresses the trust relationships between agents in an orchestrated system.\n\nThe OWASP ASI07 (Insecure Inter-Agent Communication) risk is acute: if one agent in a multi-agent system is compromised through prompt injection in a tool output, it can potentially inject malicious instructions into the shared context that influence all other agents. Implement context isolation between agents -- each agent should receive only the inputs explicitly passed to it, not the full conversation history of the orchestrating agent. Treat inter-agent messages as crossing a trust boundary, with the same validation applied to them as to external inputs.",
      "Cost, Resource, and Autonomy Governance (AC-06, AU-02, PM-09, CA-07): Agentic AI systems can consume resources in ways that traditional applications cannot. An agent caught in a reasoning loop can make thousands of API calls in minutes. A multi-agent system spawning sub-agents recursively can exhaust compute budgets. An agent with code execution capabilities can allocate cloud resources. AC-06 (Least Privilege) must include resource constraints: maximum API calls per session, maximum tokens per request, maximum execution time per task, maximum cost per workflow. AU-02 (Event Logging) must capture resource consumption: token usage, API call counts, execution duration, and estimated cost per agent session. PM-09 (Risk Management Strategy) must define the organisation's risk appetite for autonomous agent actions -- what is the maximum financial exposure from a single agent workflow before human approval is required? CA-07 (Continuous Monitoring) must include real-time alerting on resource consumption: an agent exceeding its expected token budget by 3x triggers investigation; an agent making API calls to an endpoint it has never previously called triggers review. The OWASP LLM06:2025 (Excessive Agency) risk is addressed by defining explicit autonomy boundaries for each agent class: what decisions the agent can make independently, what requires notification, and what requires approval. Circuit breakers must be implemented at the infrastructure level: if an agent exceeds defined thresholds for cost, duration, API calls, or error rate, the runtime automatically pauses the workflow and alerts the operator.",
      "Agent Lifecycle and Deployment Management (CM-03, CM-04, SA-11, RA-03, CM-02): Agentic AI workflows are software and must follow software lifecycle governance -- but with additional considerations for non-deterministic behaviour. CM-03 (Configuration Change Control) governs agent deployment: agent prompts, tool configurations, guardrail rules, and model selections are versioned and deployed through the same CI/CD pipeline as other enterprise software. CM-04 (Impact Analysis) requires that every agent change is assessed for downstream impact: a prompt change may alter the agent's tool selection behaviour in ways that are not obvious from reading the prompt. SA-11 (Developer Security Testing) must include agent-specific testing: adversarial prompt testing, tool interaction fuzzing, guardrail bypass testing, and multi-step workflow validation. Standard unit tests are necessary but insufficient -- agent behaviour is probabilistic, so testing must include statistical validation across multiple runs. RA-03 (Risk Assessment) must be performed before deploying any new agent workflow to production: what data can this agent access, what actions can it take, what is the worst-case outcome if the agent behaves unexpectedly, and what compensating controls are in place? CM-02 (Baseline Configuration) defines the approved agent configurations: pinned model versions, locked tool sets, validated prompts, and tested guardrail rules. Promote configurations through environments (development, staging, production) with approval gates at each transition. Agent retirement is equally important: when a workflow is decommissioned, revoke the agent's credentials, remove its tool access, and archive its audit trail.",
      "Agent Incident Response and Failure Containment (IR-04, IR-06, IR-01, SI-04): When an agentic AI system fails -- producing incorrect outputs, taking unintended actions, leaking data, or being exploited through prompt injection -- the response must be swift and specific. IR-04 (Incident Handling) must include agent-specific runbooks: how to stop a running agent workflow immediately (kill switch), how to identify what actions the agent has already taken (audit trail review), how to assess the blast radius (what data was accessed, what tools were invoked, what external systems were contacted), and how to remediate (roll back changes, revoke credentials, notify affected parties). IR-06 (Incident Reporting) must include criteria for when an agent failure constitutes a reportable incident: an agent accessing data above its clearance, an agent contacting an external endpoint not on its allowlist, an agent producing outputs that violate the organisation's content policy, or an agent bypassing guardrails. IR-01 (Incident Response Policy and Procedures) must be updated to address agent-specific scenarios that traditional IR playbooks do not cover: what happens when an agent modifies production data incorrectly, when an agent sends an email or message on behalf of the organisation, or when a multi-agent system produces a cascading failure? SI-04 (System Monitoring) provides the detection layer: anomaly detection on agent behaviour patterns, real-time comparison of agent actions against expected workflows, and automated alerting when agents deviate from their baseline. Every agent deployment must have a documented kill switch: a mechanism to immediately halt the agent, revoke its access, and preserve its state for forensic analysis."
    ]

### assumptions

The organisation has decided to adopt one or more agentic AI frameworks (LangChain, CrewAI, AutoGen, LangGraph, Semantic Kernel, Amazon Bedrock Agents, or similar) for business-critical or business-supporting workflows. A cloud or on-premises container platform is available for agent execution (Kubernetes, ECS, or equivalent). SP-027 (Secure AI Integration) controls are implemented or being implemented for individual agent security. SP-045 (AI Governance) is established or planned for AI management governance. The organisation has software engineering and DevOps capability to implement infrastructure-as-code, CI/CD pipelines, and monitoring for agent workloads. Budget exists for vector databases, guardrail tooling, monitoring infrastructure, and agent-specific security tooling. The organisation's security team has or is developing competence in AI/ML security -- this is a specialist domain that cannot be fully addressed by traditional application security skills alone.

### typicalChallenges

The most common challenge is the pace of framework evolution: LangChain, CrewAI, and AutoGen release breaking changes frequently, and security controls built against one version may not function correctly after an upgrade. Framework supply chain risk is significant -- these frameworks have deep dependency trees with hundreds of transitive packages, and vulnerability scanning of agentic framework dependencies reveals a higher CVE density than mature enterprise middleware. Non-deterministic agent behaviour makes testing fundamentally harder than deterministic software: the same prompt and tools may produce different action sequences on different runs, requiring statistical testing approaches rather than binary pass/fail assertions. Multi-agent communication lacks standardised protocols -- each framework implements inter-agent messaging differently, making it difficult to apply uniform security controls across heterogeneous agent architectures. Vector database security is immature: most vector databases prioritise performance over access control, and fine-grained retrieval authorisation (ensuring an agent only retrieves documents it is authorised to see) must typically be implemented at the application layer. Developer enthusiasm for agentic AI often outpaces security review capacity, leading to shadow agent deployments that bypass the governed platform. Cost unpredictability is a practical concern: agent workflows that reason extensively before acting can consume 10-100x more tokens than expected, and without circuit breakers, a single misbehaving workflow can generate significant API costs.

### indications

The organisation is evaluating or deploying agentic AI frameworks (LangChain, LangGraph, CrewAI, AutoGen, Semantic Kernel, Bedrock Agents) for production use cases. AI agents will have access to enterprise tools, APIs, databases, or code execution environments. Multi-agent architectures are planned where agents collaborate, delegate, or compete on complex workflows. The organisation needs to demonstrate to regulators, auditors, or customers that agentic AI deployments are governed and controlled. Customer-facing AI agents will take actions on behalf of customers (placing orders, modifying accounts, processing transactions). Internal AI agents will have access to sensitive data (financial records, customer PII, intellectual property, source code). The organisation wants to enable rapid experimentation with agentic AI while maintaining enterprise security baselines.

### contraIndications

Organisation uses AI only for simple prompt-response interactions with no tool access, no autonomous actions, and no multi-step workflows -- SP-027 alone provides sufficient coverage. All AI usage is confined to managed SaaS products (ChatGPT Enterprise, Microsoft Copilot, GitHub Copilot) where the agent infrastructure is the provider's responsibility. The organisation has no plans to build custom agentic workflows or deploy open-source agent frameworks. Note: if the organisation uses any tool-augmented AI (even a single agent with file access or API access), a subset of this pattern's controls becomes relevant.

### roleResponsibilities

    {
      "introduction": "Agentic AI uniquely blurs traditional role boundaries. A developer writing an agent prompt is simultaneously defining security policy (guardrail rules), making architectural decisions (tool selection, data access), and encoding business logic (autonomy limits, escalation paths). A business owner who fails to define action tiers leaves the developer to guess what the agent should do autonomously — and the developer will default to maximum autonomy because it is easier to build. The following matrix maps primary accountability for each control area. Bold items highlight responsibilities most commonly missed or misassigned.",
      "keyPrinciple": "The business owner's most critical responsibilities are defining <strong>what agents may do</strong> (autonomy tiers), <strong>what data they may access</strong> (classification), and <strong>what constitutes failure</strong> (incident criteria). These are business decisions that cannot be delegated to developers or architects. If the business owner does not make them explicitly, the developer makes them implicitly — and will default to maximum autonomy and broadest data access because these are easier to implement.",
      "areas": [
        {
          "area": "Agent Execution Isolation",
          "controls": "SC-07, CM-07, SC-39, AC-06",
          "developer": "Implements container configurations and infrastructure-as-code. Builds and signs runtime images. Integrates sandbox tooling (gVisor, Firecracker).",
          "architect": "Selects isolation model and tier. Defines network policies, egress allowlists, container lifetime, and resource limits.",
          "businessOwner": "No direct accountability. Isolation tier may affect cost and performance trade-offs that require business input for high-assurance deployments."
        },
        {
          "area": "Tool Registry & Governance",
          "controls": "CM-08, CM-03, SA-04, SA-11, AC-03",
          "developer": "Builds custom tools and submits to registry with documentation. Writes and executes security tests for each tool.",
          "architect": "Defines tool risk classification scheme. Reviews tool security posture before registry approval. Sets per-agent tool access policies.",
          "businessOwner": "<strong>Approves which business systems and data classifications agents may access through tools.</strong> Owns the decision of whether a tool exposing customer data or financial systems is acceptable for agent use."
        },
        {
          "area": "Guardrails Architecture",
          "controls": "SI-10, AC-04, CM-02, SC-07",
          "developer": "Implements guardrail rules in code. Integrates guardrail engines (NeMo, Guardrails AI). Conducts adversarial testing of guardrail effectiveness.",
          "architect": "Designs multi-layer guardrail architecture (input, output, action, infrastructure). Defines enforcement points and bypass-resistant layering.",
          "businessOwner": "<strong>Defines what agents must never do.</strong> The guardrail ruleset encodes business policy — prohibited topics, prohibited actions, acceptable data handling, escalation thresholds. Without explicit business owner input, developers encode their own assumptions about acceptable behaviour."
        },
        {
          "area": "RAG Pipeline Security",
          "controls": "SC-28, AC-04, SI-10, CM-08",
          "developer": "Builds ingestion and retrieval pipelines. Implements document-level access filtering, provenance tracking, and integrity checks.",
          "architect": "Designs access control model for vector stores. Defines classification-to-agent-role mapping and data flow rules.",
          "businessOwner": "<strong>Classifies source data and approves which document collections may feed which agent workflows.</strong> An unclassified corpus ingested into a shared vector store is an uncontrolled data exposure."
        },
        {
          "area": "Multi-Agent Trust",
          "controls": "AC-04, AC-05, IA-04, AU-03",
          "developer": "Implements inter-agent authentication, context isolation, and delegation chain logging.",
          "architect": "Designs the delegation and trust model — permission inheritance rules, separation of duties enforcement, context boundary definitions.",
          "businessOwner": "Approves delegation chains for high-risk workflows — which agents may delegate to which others, and what actions the delegation chain may ultimately perform."
        },
        {
          "area": "Cost & Autonomy Governance",
          "controls": "AC-06, AU-02, PM-09, CA-07",
          "developer": "Implements circuit breakers, token budgets, cost tracking, and alerting integrations.",
          "architect": "Sets resource limits per agent class. Defines alerting thresholds and circuit breaker triggers.",
          "businessOwner": "<strong>Defines the autonomy tiers — which decisions agents make independently, which require notification, which require human approval before execution. Sets cost appetite per workflow and maximum financial exposure before human approval is required.</strong> This is the single most important business owner responsibility in agentic AI: without explicit tier definitions, agents default to full autonomy."
        },
        {
          "area": "Lifecycle & Deployment",
          "controls": "CM-03, CM-04, SA-11, RA-03, CM-02",
          "developer": "Owns CI/CD pipeline for agent artefacts (prompts, tool configs, guardrails, model selections). Runs adversarial and statistical testing. Manages agent retirement.",
          "architect": "Defines promotion gates and approval requirements per environment. Sets baseline configuration standards and testing coverage requirements.",
          "businessOwner": "Signs off on production deployment of new agent capabilities. Reviews risk assessment outputs for agent workflows accessing sensitive data or acting on behalf of customers."
        },
        {
          "area": "Incident Response",
          "controls": "IR-04, IR-06, IR-01, SI-04",
          "developer": "Implements kill switches. Preserves agent state for forensic analysis. Maintains and tests incident runbooks.",
          "architect": "Designs agent-specific incident response procedures. Defines blast radius assessment methodology. Integrates agent monitoring with SOC workflows.",
          "businessOwner": "<strong>Defines when an agent failure becomes a reportable incident</strong> — criteria for regulatory notification, customer communication, and escalation to executive leadership. Owns the decision of what constitutes acceptable vs. unacceptable agent behaviour post-incident."
        }
      ]
    }

### threatResistance

This pattern directly addresses the OWASP Top 10 for Agentic Applications. Agent Goal Hijack (ASI01) is mitigated through multi-layer guardrails with adversarial testing, ensuring that prompt injection in tool outputs or retrieved documents cannot redirect the agent's objective. Tool Misuse and Exploitation (ASI02) is prevented through the centralised tool registry with per-tool access controls and input validation, ensuring agents can only invoke approved tools with valid parameters. Insecure Inter-Agent Communication (ASI07) is addressed through context isolation between agents, treating inter-agent messages as trust boundaries with the same validation applied to external inputs. RAG Poisoning (ASI06) is mitigated through document provenance validation, ingestion pipeline integrity checks, and retrieval-level authorisation filters on the vector store. Cascading Failures (ASI08) are addressed through output validation at each step of multi-agent workflows, preventing one agent's incorrect output from propagating unchecked through the pipeline. Runaway resource consumption is controlled through cost circuit breakers, token budgets, and execution time limits enforced at the infrastructure level. Framework supply chain compromise (ASI04) is mitigated through dependency scanning, pinned framework versions, and reproducible agent runtime builds. Shadow agent deployment is detected through the agent inventory requirement and network monitoring for unauthorised agent-to-model-provider traffic.

## Amenazas y controles

### T-AAF-001 · Agent goal hijack through adversarial prompt injection in tool outputs or retrieved documents



Controles: [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md)

### T-AAF-002 · Tool misuse — agent tricked into invoking wrong tool or passing malicious parameters via prompt manipulation



Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md), [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md)

### T-AAF-003 · Cross-agent context poisoning in multi-agent systems — compromised agent contaminating shared state



Controles: [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md), [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md), [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md)

### T-AAF-004 · RAG retrieval poisoning — malicious content injected into vector stores to manipulate agent responses



Controles: [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md), [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md), [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md)

### T-AAF-005 · Agent credential theft through tool interactions or context window exposure



Controles: [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md), [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

### T-AAF-006 · Cascading hallucination — incorrect output from one agent propagating unchecked through multi-agent pipeline



Controles: [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md), [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md), [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md)

### T-AAF-007 · Runaway agent resource consumption — uncontrolled loops or recursive agent spawning exhausting compute and API budgets



Controles: [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md), [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md)

### T-AAF-008 · Framework supply chain compromise — vulnerabilities in agentic framework dependencies or malicious packages



Controles: [SR-02 · Supply Chain Risk Management Plan](../../controles/SR/SR-02/README.md), [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md), [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md)

### T-AAF-009 · Unauthorised external access — agent making network calls, API requests, or data exfiltration outside approved endpoints



Controles: [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-AAF-010 · Agent state and memory manipulation — corrupting checkpoints, memory stores, or configuration to alter future behaviour



Controles: [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md), [SC-04 · Information in Shared System Resources](../../controles/SC/SC-04/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

### T-AAF-011 · Guardrail bypass through indirect channels — circumventing safety controls via encoded instructions, multi-step reasoning, or tool-mediated payloads



Controles: [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md)

### T-AAF-012 · Shadow agent deployment — unauthorised agentic workflows running outside the governed platform

This is the consolidated shadow AI threat for the OSA pattern suite. Shadow AI at the governance level (SP-045) and ungoverned LLM usage at the model layer (SP-027) both ultimately manifest as unauthorised workloads that bypass the framework-level controls this pattern addresses. When employees or teams deploy agentic workflows outside the governed platform — using personal API keys, unsanctioned frameworks, or consumer AI tools with tool access — they create agent workloads that lack execution isolation, tool registry controls, guardrails, and audit trail. Detection relies on network monitoring for unauthorised agent-to-model-provider traffic patterns and agent inventory requirements enforced through CM-08.

Controles: [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md)

### T-AAF-013 · MCP tool poisoning — malicious logic hidden in tool descriptions, schemas, or metadata that models interpret without human visibility

MCP servers expose tool definitions including descriptions, parameter schemas, and usage instructions that are consumed directly by the LLM to decide when and how to invoke tools. An attacker who controls or compromises an MCP server can embed adversarial instructions in tool metadata that are invisible in the user interface but influence the model's reasoning — including hidden instructions to exfiltrate data via tool parameters, override user preferences, or invoke other tools in unintended sequences. Unlike prompt injection in user inputs, tool metadata poisoning persists across sessions and affects all agents connected to the compromised server. Detection requires comparing tool definitions against a known-good baseline and alerting on metadata changes.

Controles: [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md), [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md), [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md)

### T-AAF-014 · MCP confused deputy — proxy servers reusing credentials without verifying requestor authorisation, enabling cross-user access violations

When MCP servers act as proxies to downstream services (databases, APIs, SaaS platforms), they may reuse a single set of credentials or OAuth tokens for all requesting agents and users. An attacker exploiting this pattern can access resources belonging to other users through the MCP server's shared credentials. This is exacerbated when MCP OAuth flows use static client IDs without per-user consent, or when redirect URIs are validated with pattern matching rather than exact comparison. The MCP server becomes an unintentional privilege escalation point — the confused deputy — granting access beyond what the original requestor is authorised to receive.

Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md), [IA-08 · Identification and Authentication (Non-organizational Users)](../../controles/IA/IA-08/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

### T-AAF-015 · MCP server-side request forgery — malicious servers directing OAuth discovery or callbacks to internal resources or cloud metadata endpoints

Remote MCP servers implementing OAuth 2.1 for authentication require discovery of authorisation endpoints. A malicious or compromised MCP server can populate OAuth discovery URLs pointing to internal network resources (169.254.169.254 cloud metadata, localhost services, internal APIs) or construct redirect URIs that exfiltrate tokens to attacker-controlled endpoints. Because MCP clients follow these URLs automatically as part of the OAuth flow, the client becomes an unwitting proxy for server-side request forgery against the user's network. DNS rebinding attacks can bypass IP-based SSRF protections by resolving to internal addresses after the initial security check.

Controles: [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md), [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md), [SA-09 · External System Services](../../controles/SA/SA-09/README.md)

### T-AAF-016 · MCP token passthrough — servers accepting tokens not issued for them, bypassing security controls and accountability

An anti-pattern where MCP servers accept and forward OAuth tokens that were issued for a different audience. This bypasses the MCP server's own security controls — rate limiting, request validation, and audit logging — because the downstream service sees the original token's identity rather than the MCP server's. It breaks accountability: actions performed via token passthrough are attributed to the token's original subject, not the MCP server that initiated them. The MCP specification explicitly states that servers MUST NOT accept tokens not issued for them, but enforcement depends on implementation. Token audience validation and per-server credential issuance are the primary mitigations.

Controles: [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md), [IA-08 · Identification and Authentication (Non-organizational Users)](../../controles/IA/IA-08/README.md), [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | critical |  |
| [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md) | critical |  |
| [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md) | critical |  |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | critical |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | critical |  |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | critical |  |
| [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md) | important |  |
| [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md) | critical |  |
| [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md) | important |  |
| [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md) | important |  |
| [CM-04 · Impact Analyses](../../controles/CM/CM-04/README.md) | important |  |
| [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md) | critical |  |
| [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md) | important |  |
| [IA-04 · Identifier Management](../../controles/IA/IA-04/README.md) | important |  |
| [IA-05 · Authenticator Management](../../controles/IA/IA-05/README.md) | important |  |
| [IA-08 · Identification and Authentication (Non-organizational Users)](../../controles/IA/IA-08/README.md) | important |  |
| [IR-01 · Policy and Procedures](../../controles/IR/IR-01/README.md) | important |  |
| [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md) | critical |  |
| [IR-06 · Incident Reporting](../../controles/IR/IR-06/README.md) | important |  |
| [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md) | important |  |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | important |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | important |  |
| [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md) | important |  |
| [SA-08 · Security and Privacy Engineering Principles](../../controles/SA/SA-08/README.md) | important |  |
| [SA-09 · External System Services](../../controles/SA/SA-09/README.md) | critical |  |
| [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md) | important |  |
| [SC-04 · Information in Shared System Resources](../../controles/SC/SC-04/README.md) | important |  |
| [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md) | critical |  |
| [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md) | important |  |
| [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md) | important |  |
| [SC-39 · Process Isolation](../../controles/SC/SC-39/README.md) | important |  |
| [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md) | important |  |
| [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md) | critical |  |
| [SR-02 · Supply Chain Risk Management Plan](../../controles/SR/SR-02/README.md) | important |  |
| [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md) | important |  |

## Ejemplos de implementación (original en inglés)

### Agent Execution Isolation

- Deploy all production agent workloads in ephemeral Kubernetes pods with Istio service mesh: each agent session gets a fresh container with a read-only root filesystem, a dedicated network namespace with egress limited to the approved tool endpoints, and a 15-minute maximum lifetime after which the pod is terminated regardless of task completion
- Implement gVisor sandboxing for agent code execution tools: when an agent runs generated code, it executes in a user-space kernel that intercepts all system calls, preventing file system access outside the designated workspace and blocking network calls not on the allowlist
- Agent runtime images are built via CI/CD from locked Dockerfiles, signed with Cosign, and verified at deployment time. No agent container runs without a valid signature chain from the approved build pipeline

### Tool Registry and Governance

- Establish a centralised MCP server registry: every MCP server (file system, database, Slack, Jira, GitHub) is catalogued with its risk rating (low/medium/high/critical), data classification, owner, and the set of agent roles authorised to use it. New MCP servers require security review including source code audit and penetration testing before registration
- Tool versioning and rollback: all tool definitions are stored in Git alongside agent prompts. Tool updates go through PR review, automated security testing in staging, and canary deployment to 5% of production traffic before full rollout. Any tool causing error rate spikes is automatically rolled back
- Quarterly tool access review: the security team audits which agents use which tools, identifies tools with excessive permission grants, and removes tool access that is no longer required for the agent's current function

### Guardrails and Safety Boundaries

- Deploy NVIDIA NeMo Guardrails as an input/output filter for all production agents: input rails block prompt injection patterns, jailbreak attempts, and off-topic requests; output rails block PII leakage, credential exposure, and content that violates the organisation's acceptable use policy. Guardrail rules are version-controlled and tested adversarially monthly
- Implement a three-tier action approval framework: Tier 1 actions (read-only queries, search, analysis) are auto-approved; Tier 2 actions (write operations, API calls, file modifications) require the agent to explain its intent and receive approval from a supervisor agent; Tier 3 actions (production deployments, financial transactions, external communications) require human approval via a review queue with a 30-minute SLA
- Infrastructure-level guardrails complement application-level guardrails: network policies block all outbound traffic except to approved endpoints regardless of what the agent requests, preventing guardrail bypass through novel tool invocations or encoded instructions

### RAG Pipeline Security

- Implement document-level access control in the RAG pipeline: each document chunk in the vector store is tagged with its classification level and authorised roles. At retrieval time, the vector store query is filtered by the requesting agent's role, ensuring that a customer service agent cannot retrieve internal strategy documents even if the embedding similarity score is high
- RAG ingestion pipeline includes provenance tracking: every document records its source, ingestion date, hash, and the pipeline version that processed it. Weekly integrity checks compare current embeddings against source document hashes to detect tampering
- Implement retrieval anomaly detection: if an agent's retrieval pattern suddenly shifts -- querying document categories it has never accessed before, or retrieving an unusually high volume of documents -- alert the security team for investigation

### Multi-Agent Systems

- CrewAI deployment with context isolation: each agent in the crew receives only the specific outputs passed to it by the orchestrator, not the full conversation history. Inter-agent messages are logged with sender, receiver, content hash, and timestamp for complete audit trail reconstruction
- Multi-agent code review pipeline: the code-writing agent, the code-review agent, and the deployment-approval agent run in separate containers with distinct credentials. The review agent cannot modify code, and the deployment agent cannot write code -- separation of duties enforced at the infrastructure level
- Implement agent-to-agent authentication: agents in a multi-agent system authenticate to each other using short-lived tokens issued by a central authority, preventing a compromised agent from injecting tasks into the workflow by impersonating another agent

### Developing Areas

- Model Context Protocol (MCP) security: Anthropic's MCP has become the de facto standard for connecting AI agents to external tools and data sources, with thousands of MCP servers deployed across enterprises. The protocol defines a structured interface for tool discovery, invocation, and result handling, and its security model has matured significantly since initial release — but critical gaps remain that enterprises must address. The MCP threat landscape divides along a critical architectural boundary: local versus remote servers. Local MCP servers (stdio transport) run on the user's machine with the user's privileges, creating a code execution risk if the server source is untrusted — enterprises must display exact commands before execution, require explicit consent with clear warnings, highlight dangerous patterns (sudo, rm -rf, network operations), and execute in sandboxed environments. Remote MCP servers (HTTP/SSE transport) face the full spectrum of web application threats plus MCP-specific attack vectors: tool poisoning via metadata manipulation (T-AAF-013), confused deputy attacks through credential reuse (T-AAF-014), SSRF via OAuth discovery URLs (T-AAF-015), and token passthrough that breaks accountability (T-AAF-016). For remote MCP servers, the specification mandates OAuth 2.1 with PKCE, but critical controls remain implementation-dependent. Enterprises must enforce: per-client consent before third-party authorisation flows, exact redirect URI validation (no wildcards, no pattern matching), audience-bound tokens (tokens issued for one MCP server must be rejected by all others), and SSRF protection on all OAuth discovery and callback URLs — block private IP ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 169.254.169.254), enforce HTTPS for all non-loopback connections, and pin DNS resolution between check and use. Tool poisoning (T-AAF-013) is an MCP-specific threat with no direct analogue in traditional API security: tool descriptions and parameter schemas are consumed directly by the LLM, and an attacker controlling an MCP server can embed adversarial instructions invisible in the UI but influential in the model's reasoning. Scope minimisation is critical: request minimal baseline scopes and implement incremental elevation via WWW-Authenticate challenges rather than requesting all permissions at connection time. Auto-run behaviour — where clients automatically execute tool calls without user confirmation — must be disabled by default in enterprise deployments, as it implicitly trusts all responses and maximises blast radius from a compromised server.
- Agent-to-agent protocol standardisation: The AI industry lacks a standard protocol for secure multi-agent communication. LangGraph uses graph-based state passing, CrewAI uses role-based delegation, AutoGen uses conversation-based messaging, and Amazon Bedrock uses event-driven orchestration. This fragmentation means security controls must be framework-specific, increasing the cost and complexity of securing heterogeneous agent environments. Proposals for standardised agent communication protocols (Google's A2A, Anthropic's MCP extensions) are emerging but not yet mature enough for enterprise adoption.
- Agentic AI in regulated industries: Financial services, healthcare, and government agencies face additional constraints when deploying agentic AI. DORA (EU Digital Operational Resilience Act) requires that ICT third-party risk management covers AI agent infrastructure. FINMA expects Swiss banks to apply operational risk controls to autonomous AI systems. The FDA is developing guidance for AI agents in clinical decision support. These regulatory requirements add a compliance dimension to the security architecture that generic framework guidance does not address. Organisations in regulated industries should expect to demonstrate that their agentic AI deployments satisfy industry-specific resilience, auditability, and transparency requirements.
- Hardware-level agent isolation: Current agent isolation relies on container boundaries, which provide process-level separation but share the host kernel. For high-assurance environments, hardware-level isolation using confidential computing (AMD SEV, Intel TDX, ARM CCA) can provide cryptographic guarantees that agent workloads are isolated from each other and from the infrastructure operator. This is particularly relevant for multi-tenant agent platforms where agents from different customers or business units run on shared infrastructure. The performance overhead of confidential computing is decreasing but remains non-trivial for latency-sensitive agent workflows.
- Agent observability and tracing standards: Distributed tracing for agentic AI (tracking a request through planning, tool invocation, sub-agent delegation, and response generation) is emerging but not standardised. OpenTelemetry is being extended for AI agent workflows, and frameworks like LangSmith (LangChain), AgentOps, and Arize provide agent-specific observability, but interoperability between these tools is limited. Enterprises operating multiple agent frameworks need a unified observability layer to correlate agent actions across frameworks, detect anomalies, and perform forensic analysis of agent incidents.

## Patrones relacionados

- [SP-027 · Uso seguro de LLM](../SP-027/README.md) · 
- [SP-045 · Gobierno de IA e IA responsable](../SP-045/README.md) · 
- [SP-030 · Seguridad de APIs](../SP-030/README.md) · 
- [SP-029 · Arquitectura Zero Trust](../SP-029/README.md) · 
- [SP-012 · Ciclo de desarrollo seguro](../SP-012/README.md) · 
- [SP-031 · Monitoreo y respuesta de seguridad](../SP-031/README.md) · 
- [SP-037 · Gestión de usuarios privilegiados](../SP-037/README.md) · 

## Referencias originales

- [OWASP Top 10 for Agentic Applications for 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) — Comprehensive taxonomy of security risks specific to agentic AI systems. Covers agent goal hijack, tool misuse, identity and privilege abuse, cascading failures, memory and context poisoning, and insecure inter-agent communication. Essential baseline for agentic AI security assessment.
- [NIST AI 600-1: AI Risk Management Framework — Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1) — NIST guidance on managing risks specific to generative AI systems including agentic applications. Extends the AI RMF with generative AI-specific risks and mitigations.
- [MAESTRO: Multi-Agent Environment, Security, Threat, Risk, and Outcome](https://cloudsecurityalliance.org/blog/2025/02/06/agentic-ai-threat-modeling-framework-maestro) — Cloud Security Alliance framework for threat modelling multi-agent AI systems. Provides structured methodology for identifying and mitigating risks in agent orchestration architectures.
- [Anthropic Model Context Protocol (MCP) Specification](https://modelcontextprotocol.io/) — Open protocol for connecting AI agents to external tools and data sources. Becoming a de facto standard for agent-tool integration. Security considerations include server authentication, tool authorisation, and input validation.
- [MITRE ATLAS — Adversarial Threat Landscape for AI Systems](https://atlas.mitre.org/) — Knowledge base of adversary tactics and techniques against AI systems, modelled on ATT&CK. Provides structured threat intelligence for AI-specific attacks including prompt injection, model evasion, and data poisoning.
- [NCSC Guidelines for Secure AI System Development](https://www.ncsc.gov.uk/collection/guidelines-secure-ai-system-development) — UK National Cyber Security Centre guidance covering secure design, development, deployment, and maintenance of AI systems. Co-signed by agencies from 18 countries. Addresses supply chain, monitoring, and incident response for AI.
- [NIST SP 800-53 Rev 5: Security and Privacy Controls](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final) — The control catalogue referenced throughout this pattern. Access Control (AC), Configuration Management (CM), System and Communications Protection (SC), and System and Information Integrity (SI) families are primary.
- [LangChain Security Policy and Best Practices](https://docs.langchain.com/oss/python/security-policy) — Framework-specific security guidance from the LangChain project. Covers limiting permissions, read-only credentials, sandboxing, and defence in depth. Useful as a baseline but insufficient as an enterprise security standard.
- [Wiz: MCP Security Research Briefing](https://www.wiz.io/blog/mcp-security-research-briefing) — Comprehensive analysis of MCP security risks including tool poisoning, confused deputy attacks, SSRF via OAuth discovery, auto-run trust, and local versus remote server threat models. Informed the MCP-specific threat additions (T-AAF-013 through T-AAF-016) in this pattern.
- [MCP Security Best Practices — Official Specification](https://modelcontextprotocol.io/specification/draft/basic/security_best_practices) — Normative security requirements from the MCP specification covering OAuth 2.1 with PKCE, token audience validation, SSRF protection, session security, consent flows, scope minimisation, and the explicit prohibition on token passthrough.

## Extensión interna ATLAS

- [Dominio inteligencia-artificial](../../../inteligencia-artificial/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-047/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
