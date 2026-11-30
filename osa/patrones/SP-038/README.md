# SP-038 · Gestión de vulnerabilidades y parcheo

**Estado OSA:** Activo · **Título original:** Vulnerability Management and Patching

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-038-vulnerability-management.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-038/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-05 · Dispositivos y endpoints](../../capacidades/CA-05/README.md) — Ciclo de parcheo
- [CA-11 · Detección y operaciones de seguridad](../../capacidades/CA-11/README.md) — Gestión y priorización de vulnerabilidades

## Descripción y guía de implementación (original en inglés)

End-to-end vulnerability management pattern covering asset discovery, vulnerability scanning, risk-based prioritisation, patch management lifecycle, exception handling, metrics and reporting, and the organisational challenge of keeping pace with the relentless flow of new vulnerabilities. Addresses the operational reality that vulnerability management is not a project but a permanent capability that must balance remediation speed against operational stability. Maps 25 NIST 800-53 controls across asset management, vulnerability assessment, configuration management, and risk management domains.

### description

Vulnerability Management and Patching is the continuous process of identifying, assessing, prioritising, remediating, and verifying security vulnerabilities across an organisation's technology estate. It is simultaneously one of the most important and most frustrating security disciplines: important because unpatched vulnerabilities are the entry point for the majority of breaches, frustrating because the volume of vulnerabilities is relentless, patching breaks things, operations teams resist change, and the work is never done.

The scale of the problem is staggering. The CVE database publishes 25,000-30,000 new vulnerabilities per year -- roughly 80 per day. A typical enterprise environment runs thousands of assets across multiple operating systems, middleware versions, application stacks, and firmware revisions, each with its own vulnerability profile. Vulnerability scanners generate findings measured in tens of thousands. No organisation can patch everything immediately, which means vulnerability management is fundamentally a prioritisation problem: which vulnerabilities matter most, in which environments, and how quickly must they be addressed.

The vulnerability management lifecycle has six phases. Discovery and Inventory establishes what you have: you cannot secure what you cannot see, and shadow IT, cloud sprawl, and container proliferation mean the asset inventory is perpetually incomplete. Scanning and Detection identifies vulnerabilities through authenticated scanning, agent-based assessment, and passive network monitoring. Prioritisation and Risk Assessment transforms the scanner output from an overwhelming list into an actionable queue: combining CVSS scores with threat intelligence (is this being actively exploited?), asset criticality (is this a crown jewel or a test server?), and exposure (is this internet-facing or buried behind three firewalls?). Remediation executes the fix: patching, configuration change, compensating control, or acceptance. Verification confirms the fix worked: re-scanning to validate that the vulnerability is actually resolved. Reporting and Metrics tracks the programme's effectiveness over time and provides governance visibility.

The organisational challenge is as significant as the technical one. Vulnerability management sits at the intersection of security (who identifies the risk), IT operations (who owns the systems and performs the patching), development (who owns the applications and their dependencies), and business leadership (who owns the risk appetite and approves maintenance windows). Every patch is a change, and every change carries risk: patches that break applications, reboot cycles that disrupt services, and dependency conflicts that cascade through the environment. The most common failure mode is not inability to scan or prioritise, but inability to get patches applied -- the gap between 'vulnerability identified' and 'patch deployed' is where programmes stall.

This pattern addresses both the technical and organisational dimensions, because solving only one without the other produces a programme that either generates reports nobody acts on or deploys patches without understanding the risk.

### keyControlAreas

    [
      "Asset Discovery and Inventory Management (CM-08, CM-08(1), RA-05, PM-05, SA-09): You cannot patch what you cannot find. CM-08 mandates a system component inventory: every server, workstation, network device, container, cloud instance, and IoT device must be catalogued with its owner, classification, operating system, installed software, and network location. CM-08(1) requires automated discovery: tools that continuously scan the network for new devices, query cloud APIs for new instances, and monitor container orchestrators for new workloads, because manual inventory is always outdated. RA-05 requires that vulnerability scanning covers the complete inventory: every asset in the inventory must be scanned, and any asset discovered by the scanner but not in the inventory is an immediate finding. PM-05 tracks the information system inventory at the programme level: how many assets exist, what percentage are managed, what percentage are scanned, and what percentage are within patch compliance SLAs. SA-09 extends inventory to external services: SaaS platforms, cloud services, and third-party managed infrastructure that process corporate data have their own vulnerability profiles managed by the provider, but the organisation must verify that provider patching meets its requirements. The inventory problem is worse than most organisations admit: cloud auto-scaling creates ephemeral instances that exist for hours, container deployments spin up hundreds of instances from a single image, and shadow IT projects create systems that nobody in security knows about.",
      "Vulnerability Scanning and Detection (RA-05, SI-02, CA-07, SI-04, CM-06): Scanning is the engine. RA-05 mandates vulnerability monitoring and scanning: authenticated scans (with credentials that can check installed patch levels and configurations) running on a defined schedule -- weekly for critical assets, fortnightly for standard, monthly at minimum. Authenticated scanning is essential: unauthenticated scans miss 30-50% of vulnerabilities because they cannot see what is installed behind a firewall or login prompt. SI-02 identifies flaws that require remediation: the scanner output is the input to the remediation workflow. CA-07 provides continuous monitoring: moving beyond scheduled scans to continuous assessment using agents (Qualys, Tenable, Rapid7) that report vulnerability status in real time, detecting new vulnerabilities within hours of asset deployment or CVE publication. SI-04 feeds additional vulnerability intelligence from system monitoring: EDR agents detecting vulnerable software versions, network monitoring identifying systems running insecure protocols, and cloud security posture management detecting misconfigured services. CM-06 identifies configuration vulnerabilities that are not CVE-based: default credentials, unnecessary services, insecure protocol versions, and missing hardening settings that scanners detect through compliance benchmarks (CIS Benchmarks, DISA STIGs). Configuration vulnerabilities are often higher risk than software CVEs because they are trivial to exploit and never addressed by vendor patches.",
      "Risk-Based Prioritisation (RA-03, RA-05, PM-16, CA-02, RA-02): Not all vulnerabilities are equal. RA-03 assesses risk for each vulnerability in context: CVSS base score provides severity, but context determines actual risk. A CVSS 9.8 on an air-gapped test server is less urgent than a CVSS 7.5 on an internet-facing production system processing financial transactions. RA-05 incorporates threat intelligence: is this vulnerability being actively exploited in the wild (CISA KEV catalogue, vendor advisories, threat intelligence feeds)? Actively exploited vulnerabilities jump to the front of the queue regardless of CVSS score. PM-16 provides threat awareness from external sources: sector-specific threat intelligence (FS-ISAC for financial services, H-ISAC for healthcare) that identifies vulnerabilities being targeted in your industry. CA-02 assesses control effectiveness: compensating controls (WAF rules, network segmentation, endpoint protection) that reduce exploitability buy time for remediation without eliminating the vulnerability. RA-02 categorises assets by criticality: crown jewels (trading systems, payment systems, customer data stores) receive the tightest SLAs, while lower-criticality assets receive proportionally longer remediation windows. Effective prioritisation reduces actionable findings from tens of thousands to hundreds, making the queue manageable. Organisations that try to treat all vulnerabilities equally end up patching nothing effectively.",
      "Patch Management Lifecycle (SI-02, CM-03, CM-04, CM-02, SA-10): Patching is a change management discipline. SI-02 mandates flaw remediation within defined timeframes: SLAs based on risk rating (Critical: 48 hours for actively exploited/internet-facing, 7 days otherwise; High: 14 days; Medium: 30 days; Low: 90 days). CM-03 governs patch deployment through change management: every patch is a change that requires testing, approval, and rollback capability. Emergency patches (actively exploited critical vulnerabilities) use an expedited change process that compresses approval without eliminating it. CM-04 analyses security impact of patches: testing in non-production environments to identify application breakage, performance degradation, and dependency conflicts before production deployment. Test coverage must include the applications that run on the patched systems, not just the OS patch itself. CM-02 maintains baseline configurations: patched systems must match the approved baseline, and patching is an opportunity to detect and correct configuration drift. SA-10 manages software updates through the development pipeline: application dependency patches (library updates, framework patches) follow the SDLC process (SP-012) with automated SCA driving the remediation workflow. Patch deployment automation (WSUS, SCCM, Ansible, Chef, cloud-native patch managers) is essential for scale, but automation without testing creates its own risk -- a bad patch automatically deployed to 5,000 servers is worse than a manually deployed bad patch on 50.",
      "Exception Management and Risk Acceptance (RA-03, CA-02, PM-09, PL-02, CM-03): Not everything can be patched. RA-03 assesses residual risk when patching is not feasible: legacy systems that cannot accept patches (end-of-life software, embedded systems, OT environments), patches that break critical applications, and maintenance windows that are too infrequent for the SLA. CA-02 validates compensating controls for exceptions: network isolation, WAF rules, enhanced monitoring, application-layer mitigations, or virtual patching (IPS signatures that block exploit attempts). Every exception must be documented, approved by a risk owner at appropriate seniority, time-limited (maximum 90 days before re-review), and tracked in a risk register. PM-09 establishes the risk management strategy that defines acceptable residual risk: what level of vulnerability exposure is the organisation willing to accept, and who has authority to approve exceptions at each risk level. PL-02 documents exceptions in the system security plan. CM-03 ensures that exception expiry triggers re-evaluation: when an exception expires, the vulnerability must be remediated, the exception re-approved with updated justification, or the system decommissioned. The most dangerous exceptions are the ones that become permanent: a 'temporary' exception for a legacy system that nobody wants to decommission becomes a permanent unpatched exposure that everyone forgets about until it is exploited.",
      "Metrics, Reporting, and Governance (CA-07, PM-14, RA-05, AU-06, PM-05): Metrics drive behaviour. CA-07 provides continuous monitoring of vulnerability posture: dashboards showing current vulnerability counts by severity and age, patch compliance rates by asset group, and trend lines that indicate whether the programme is winning or losing. PM-14 reports to governance: monthly metrics to the security committee, quarterly metrics to the board risk committee, and immediate escalation when critical vulnerabilities exceed SLA. Key metrics include: mean-time-to-remediate (MTTR) by severity -- this is the single most important metric because it measures actual remediation speed, not just identification; patch compliance rate (percentage of assets within SLA); vulnerability density (vulnerabilities per asset, trending over time); scanner coverage (percentage of inventory scanned within the last cycle); exception count and age (how many vulnerabilities are in accepted-risk status and for how long); and re-open rate (vulnerabilities that were marked remediated but reappeared, indicating failed patching). RA-05 tracks scanning effectiveness: false positive rates, scan failure rates, and coverage gaps. AU-06 analyses vulnerability trends: are the same vulnerability types recurring (indicating systemic issues), are specific teams consistently failing SLAs (indicating resource or prioritisation problems), and are specific asset types chronically unpatched (indicating architectural problems). PM-05 provides programme-level metrics: total asset count, managed asset count, scan coverage, and overall risk posture trend.",
      "Automation and Tooling Integration (RA-05, SI-02, CM-03, CA-07, SA-09): Scale demands automation. RA-05 implements automated scanning: agent-based continuous assessment (Qualys, Tenable, Rapid7) that eliminates the lag between scheduled scans and provides real-time visibility. SI-02 automates remediation workflows: scanner findings automatically create tickets in ITSM (ServiceNow, Jira), assigned to the correct team based on asset ownership, with SLA timers and escalation rules. CM-03 integrates patch deployment with change management: automated patch deployment tools (WSUS, Intune, Ansible, AWS Systems Manager) that deploy approved patches within maintenance windows and report deployment status back to the vulnerability management platform. CA-07 provides automated compliance reporting: dashboards that pull data from scanners, CMDB, and patch management tools to show real-time posture without manual spreadsheet compilation. SA-09 monitors third-party vulnerability management: cloud provider security bulletins, SaaS vendor status pages, and managed service provider patch compliance reports integrated into the overall vulnerability view. The integration between vulnerability scanner, CMDB, ITSM, and patch management tools is the technical backbone of the programme: without integration, teams spend more time managing spreadsheets than remediating vulnerabilities."
    ]

### assumptions

The organisation has a vulnerability scanning platform deployed or budgeted for. An IT asset management or CMDB capability exists or is being established. Change management processes exist for production systems. Maintenance windows are available for patching (even if limited). System owners are identified for the majority of the technology estate. IT operations teams have the skills and access to deploy patches. Management understands that vulnerability management is a permanent capability, not a one-time project.

### typicalChallenges

The fundamental challenge is volume versus capacity: scanners find vulnerabilities faster than teams can remediate them, creating a backlog that grows over time and demoralises the teams responsible. Patching breaks things: every operations team has war stories of patches that caused outages, which creates institutional resistance to applying patches ('if it ain't broke, don't fix it'). Maintenance windows are scarce: 24/7 operations, global time zones, and change freezes around month-end, quarter-end, and peak trading periods leave narrow windows for patching. Legacy systems cannot be patched: end-of-life operating systems, embedded systems with no vendor support, and OT devices that were never designed for patching create permanent vulnerabilities that can only be mitigated, not fixed. Asset ownership is unclear: nobody claims ownership of the server that runs the legacy application that nobody understands but everyone depends on, which means nobody patches it. Scanner false positives erode trust: if 30% of findings are false positives, teams stop trusting the scanner and start ignoring all findings. Application dependency conflicts: patching the OS breaks the application, upgrading the framework requires code changes, and updating one library conflicts with another. Cloud and container environments change faster than scanning cycles: an ephemeral container may deploy, serve traffic, and terminate before the scanner runs. Metrics are gamed: teams mark vulnerabilities as 'remediated' by applying compensating controls that reduce the count without reducing the risk, or by decommissioning the scanner agent rather than patching the system.

### indications

This pattern applies to every organisation that operates technology -- vulnerability management is not optional. It is particularly critical for: organisations with internet-facing systems where unpatched vulnerabilities are directly exploitable, regulated industries where vulnerability management is explicitly required (PCI DSS Requirement 6, DORA ICT risk management, FCA operational resilience), organisations with large and heterogeneous technology estates where manual tracking is impossible, organisations that have experienced breaches through unpatched vulnerabilities, environments running legacy or end-of-life systems that require formal exception management, organisations with cyber insurance that requires demonstrated vulnerability management capability, and any organisation that wants to reduce its attack surface systematically rather than reactively.

### contraIndications

There are no contraindications for vulnerability management -- every organisation needs it. The scale and tooling varies: a five-person company can manage vulnerabilities through automated OS updates and a monthly manual review, while an enterprise needs a full scanning platform, ITSM integration, and a dedicated vulnerability management team. Organisations should not deploy vulnerability scanning without first establishing the remediation capability and process to act on findings -- scanning without remediation just produces expensive reports that document risk without reducing it.

### threatResistance

Vulnerability Management directly reduces the attack surface that adversaries exploit. Known exploited vulnerabilities are remediated within aggressive SLAs, eliminating the entry points used by the majority of opportunistic attackers and many advanced persistent threats (RA-05, SI-02). Internet-facing vulnerabilities receive the tightest SLAs because they are directly accessible to any attacker globally (RA-05, SC-07). Ransomware initial access vectors -- commonly unpatched VPN appliances, Exchange servers, and web applications -- are prioritised through threat intelligence integration that highlights the CVEs being weaponised by ransomware operators (RA-05, PM-16). Supply chain vulnerabilities in third-party libraries are detected by SCA and remediated through dependency patching workflows (RA-05, SA-09). Configuration vulnerabilities (default credentials, unnecessary services, insecure protocols) that automated tools cannot detect through CVE scanning are identified through compliance benchmarks and remediated through configuration management (CM-06, CM-02). Zero-day vulnerabilities where no patch exists are mitigated through compensating controls (virtual patching, network isolation, enhanced monitoring) until vendor patches are available (CA-02, SC-07). The key metric is mean-time-to-remediate for actively exploited critical vulnerabilities: organisations that achieve 48-hour MTTR for this category eliminate the vast majority of vulnerability-based risk.

## Amenazas y controles

### T-VM-001 · Exploitation of known unpatched vulnerability on internet-facing system



Controles: [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md)

### T-VM-002 · Ransomware deployment via unpatched VPN appliance or remote access gateway



Controles: [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md), [PM-16 · Threat Awareness Program](../../controles/PM/PM-16/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md)

### T-VM-003 · Lateral movement exploiting unpatched internal systems after initial access



Controles: [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-VM-004 · Data breach through exploitation of vulnerable web application or API



Controles: [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md), [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md), [CA-08 · Penetration Testing](../../controles/CA/CA-08/README.md)

### T-VM-005 · Supply chain compromise via vulnerable third-party library or component



Controles: [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SA-09 · External System Services](../../controles/SA/SA-09/README.md), [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md), [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md)

### T-VM-006 · Exploitation of end-of-life system with no available security patches



Controles: [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md), [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-VM-007 · Configuration vulnerability exploitation (default credentials, unnecessary services)



Controles: [CM-06 · Configuration Settings](../../controles/CM/CM-06/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md)

### T-VM-008 · Zero-day exploitation before vendor patch availability



Controles: [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md), [PM-16 · Threat Awareness Program](../../controles/PM/PM-16/README.md)

### T-VM-009 · Shadow IT systems unscanned and unpatched outside vulnerability management scope



Controles: [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [PM-05 · System Inventory](../../controles/PM/PM-05/README.md), [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md)

### T-VM-010 · Patch deployment causing operational outage due to insufficient testing



Controles: [CM-04 · Impact Analyses](../../controles/CM/CM-04/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md), [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md)

### T-VM-011 · Container image vulnerability deployed at scale across orchestrated environment



Controles: [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [SA-10 · Developer Configuration Management](../../controles/SA/SA-10/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md)

### T-VM-012 · Regulatory non-compliance due to demonstrably inadequate vulnerability management



Controles: [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md), [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [PM-05 · System Inventory](../../controles/PM/PM-05/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [CA-02 · Control Assessments](../../controles/CA/CA-02/README.md) | important |  |
| [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md) | critical |  |
| [CA-08 · Penetration Testing](../../controles/CA/CA-08/README.md) | standard |  |
| [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md) | important |  |
| [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md) | critical |  |
| [CM-04 · Impact Analyses](../../controles/CM/CM-04/README.md) | important |  |
| [CM-06 · Configuration Settings](../../controles/CM/CM-06/README.md) | important |  |
| [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md) | standard |  |
| [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md) | critical |  |
| [AU-06 · Audit Record Review, Analysis, and Reporting](../../controles/AU/AU-06/README.md) | standard |  |
| [PL-02 · System Security and Privacy Plans](../../controles/PL/PL-02/README.md) | standard |  |
| [PM-05 · System Inventory](../../controles/PM/PM-05/README.md) | important |  |
| [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md) | important |  |
| [PM-14 · Testing, Training, and Monitoring](../../controles/PM/PM-14/README.md) | important |  |
| [PM-16 · Threat Awareness Program](../../controles/PM/PM-16/README.md) | important |  |
| [RA-02 · Security Categorization](../../controles/RA/RA-02/README.md) | important |  |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | critical |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | critical |  |
| [SA-09 · External System Services](../../controles/SA/SA-09/README.md) | important |  |
| [SA-10 · Developer Configuration Management](../../controles/SA/SA-10/README.md) | standard |  |
| [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md) | standard |  |
| [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md) | important |  |
| [SI-02 · Flaw Remediation](../../controles/SI/SI-02/README.md) | critical |  |
| [SI-04 · System Monitoring](../../controles/SI/SI-04/README.md) | important |  |
| [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Scanning and Discovery

- Deploy Tenable/Qualys agents on all server and workstation assets: continuous assessment with 4-hour vulnerability detection SLA for critical CVEs
- Implement cloud-native scanning: AWS Inspector for EC2/ECR, Azure Defender for cloud resources, GCP Security Command Center -- findings federated to central platform
- Conduct monthly unauthenticated external scan of all internet-facing IP ranges: verify patch status from an attacker's perspective, compare with internal scan results
- Deploy container image scanning in CI/CD pipeline: block deployment of images with critical CVEs, generate SBOM for every production image

### Prioritisation and Triage

- Implement risk-based prioritisation: CVSS base score + active exploitation (CISA KEV) + asset criticality (crown jewels, internet-facing, internal) + compensating controls = risk rating
- Reduce actionable queue from 45,000 raw findings to 800 risk-rated items requiring action: 95% noise reduction through context-aware prioritisation
- Establish weekly vulnerability triage meeting: security, IT ops, and development leads review top 20 critical/high findings, assign owners, track remediation progress
- Integrate FS-ISAC threat intelligence feed: auto-escalate any CVE flagged as actively exploited in financial services sector to Critical priority

### Patch Deployment

- Configure WSUS/Intune for automated Windows patching: test ring (48h) -> pilot ring (72h) -> broad deployment, with automatic rollback on failure threshold
- Implement Ansible-based Linux patching: playbooks for RHEL/Ubuntu patching, staged rollout across environments, compliance verification post-patch
- Establish emergency patching process: actively exploited Critical CVE -> emergency CAB (2-hour turnaround) -> phased deployment within 48 hours
- Deploy AWS Systems Manager Patch Manager: automated patching of EC2 fleet within maintenance windows, compliance dashboard showing patch status across all accounts

### Metrics and Governance

- Build vulnerability management dashboard: MTTR by severity (target: Critical <48h, High <14d), patch compliance rate (target: >95%), exception count and age
- Produce monthly CISO report: vulnerability trend (improving/degrading), top 10 overdue Critical/High, exception register summary, team-level SLA compliance
- Implement SLA breach escalation: Critical >48h -> auto-escalate to infrastructure director, >7d -> auto-escalate to CTO, >14d -> auto-escalate to CISO
- Track vulnerability density trend: vulnerabilities per 100 assets, targeted 20% year-over-year reduction, used as input to security investment business case

### Developing Areas

- EPSS (Exploit Prediction Scoring System) is emerging as a more actionable prioritisation signal than CVSS alone, predicting the probability of exploitation within 30 days based on real-world data. However, EPSS adoption remains below 15% of enterprises, and most vulnerability management platforms default to CVSS-based prioritisation. The combination of EPSS probability, CVSS severity, CISA KEV status, and asset criticality into a unified risk score is the direction of travel but lacks standardised methodology.
- VEX (Vulnerability Exploitability eXchange) promises to reduce false-positive noise by allowing software vendors to communicate whether a CVE actually affects their specific product version and configuration. Adoption is nascent -- fewer than 5% of vendors publish VEX documents -- but regulatory pressure (US Executive Order 14028, EU Cyber Resilience Act) is driving momentum. The challenge is operationalising VEX consumption: integrating vendor-published exploitability data into scanning platforms so that not-affected findings are automatically suppressed.
- Vulnerability prioritisation fatigue at scale is an increasingly recognised organisational failure mode. Enterprises with 50,000+ findings from continuous scanning report that triage meetings, ticket assignment, and remediation tracking consume more analyst time than actual remediation. Emerging approaches include autonomous remediation (auto-patching pre-approved categories), risk-based queue compression (reducing 50,000 findings to 500 actionable items), and SLA automation (auto-escalation without human triage), but each introduces new risks around unintended changes.
- Container and serverless vulnerability management fundamentally challenges traditional scanning models. Container images may be rebuilt from scratch daily, making point-in-time scanning irrelevant. Serverless functions have no persistent infrastructure to scan. The shift to scanning at build time (image scanning in CI/CD) rather than at runtime (agent-based scanning of deployed systems) is well understood but inconsistently implemented, with an estimated 40% of production container images deployed without any vulnerability scan.
- Coordinated vulnerability disclosure is under strain as the volume of discovered vulnerabilities increases and researcher-vendor relationships become more adversarial. The average time from vendor notification to patch availability remains 60-90 days for major software vendors, during which disclosed vulnerabilities may leak or be independently discovered by threat actors. Bug bounty platforms have professionalised disclosure but created new challenges around scope disputes, duplicate findings, and the economics of vulnerability hoarding versus responsible disclosure.

## Patrones relacionados

- [SP-012 · Ciclo de desarrollo seguro](../SP-012/README.md) · 
- [SP-028 · Pipeline DevOps seguro](../SP-028/README.md) · 
- [SP-031 · Monitoreo y respuesta de seguridad](../SP-031/README.md) · 
- [SP-035 · Pruebas ofensivas de seguridad](../SP-035/README.md) · 
- [SP-036 · Respuesta a incidentes](../SP-036/README.md) · 

## Referencias originales

- [NIST SP 800-40 Rev 4: Guide to Enterprise Patch Management Planning](https://csrc.nist.gov/publications/detail/sp/800-40/rev-4/final) — NIST's comprehensive guide to enterprise patch management. Covers the full lifecycle from planning through deployment to verification.
- [CISA Known Exploited Vulnerabilities (KEV) Catalogue](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) — Authoritative catalogue of vulnerabilities being actively exploited. Essential input for risk-based prioritisation -- KEV entries should receive the highest remediation priority.
- [FIRST: Common Vulnerability Scoring System (CVSS) v4.0](https://www.first.org/cvss/v4-0/) — The industry-standard vulnerability severity scoring system. CVSS v4.0 adds supplemental metrics for threat intelligence context, improving prioritisation.
- [NIST SP 800-53 Rev 5: Security and Privacy Controls](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final) — The control catalogue referenced throughout this pattern. Risk Assessment (RA) and System and Information Integrity (SI) families are primary.
- [CIS Controls v8: Control 7 - Continuous Vulnerability Management](https://www.cisecurity.org/controls/continuous-vulnerability-management) — CIS guidance on continuous vulnerability management including implementation groups aligned to organisational maturity.
- [Qualys: Vulnerability Management, Detection, and Response (VMDR)](https://www.qualys.com/apps/vulnerability-management-detection-response/) — Enterprise vulnerability management platform. Reference implementation for agent-based continuous scanning, risk-based prioritisation, and automated remediation.
- [Kenna Security (Cisco): Risk-Based Vulnerability Management](https://www.kennasecurity.com/) — Pioneered risk-based vulnerability management using machine learning to predict which vulnerabilities are most likely to be exploited. Now part of Cisco.
- [EPSS: Exploit Prediction Scoring System](https://www.first.org/epss/) — Data-driven model predicting the probability of a vulnerability being exploited in the wild. Complements CVSS for risk-based prioritisation.

## Extensión interna ATLAS

- [Dominio fraude-digital](../../../fraude-digital/README.md)
- [Dominio monitoreo-y-deteccion](../../../monitoreo-y-deteccion/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-038/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
