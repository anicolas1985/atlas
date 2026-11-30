# SI-04 · System Monitoring

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SI-04.json)

## Requisito original (inglés)

a. Monitor the system to detect:
1. Attacks and indicators of potential attacks in accordance with the following monitoring objectives: [Assignment: organization-defined monitoring objectives]; and
2. Unauthorized local, network, and remote connections;
b. Identify unauthorized use of the system through the following techniques and methods: [Assignment: organization-defined techniques and methods];
c. Invoke internal monitoring capabilities or deploy monitoring devices:
1. Strategically within the system to collect organization-determined essential information; and
2. At ad hoc locations within the system to track specific types of transactions of interest to the organization;
d. Analyze detected events and anomalies;
e. Adjust the level of system monitoring activity when there is a change in risk to organizational operations and assets, individuals, other organizations, or the Nation;
f. Obtain legal opinion regarding system monitoring activities; and
g. Provide [Assignment: organization-defined system monitoring information] to [Assignment: organization-defined personnel or roles] [Selection (one or more): as needed; [Assignment: organization-defined frequency]].

## Orientación complementaria

System monitoring includes external and internal monitoring. External monitoring includes the observation of events occurring at external interfaces to the system. Internal monitoring includes the observation of events occurring within the system. Organizations monitor systems by observing audit activities in real time or by observing other system aspects such as access patterns, characteristics of access, and other actions. The monitoring objectives guide and inform the determination of the events. System monitoring capabilities are achieved through a variety of tools and techniques, including intrusion detection and prevention systems, malicious code protection software, scanning tools, audit record monitoring software, and network monitoring software.

Depending on the security architecture, the distribution and configuration of monitoring devices may impact throughput at key internal and external boundaries as well as at other locations across a network due to the introduction of network throughput latency. If throughput management is needed, such devices are strategically located and deployed as part of an established organization-wide security architecture. Strategic locations for monitoring devices include selected perimeter locations and near key servers and server farms that support critical applications. Monitoring devices are typically employed at the managed interfaces associated with controls SC-07 and AC-17. The information collected is a function of the organizational monitoring objectives and the capability of systems to support such objectives. Specific types of transactions of interest include Hypertext Transfer Protocol (HTTP) traffic that bypasses HTTP proxies. System monitoring is an integral part of organizational continuous monitoring and incident response programs, and output from system monitoring serves as input to those programs. System monitoring requirements, including the need for specific types of system monitoring, may be referenced in other controls (e.g., AC-02g, AC-02(07), AC-02(12)(a), AC-17(01), AU-13, AU-13(01), AU-13(02), CM-03f, CM-06d, MA-03a, MA-04a, SC-05(03)(b), SC-07a, SC-07(24)(b), SC-18b, SC-43b). Adjustments to levels of system monitoring are based on law enforcement information, intelligence information, or other sources of information. The legality of system monitoring activities is based on applicable laws, executive orders, directives, regulations, policies, standards, and guidelines.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SI-04(01) System-wide Intrusion Detection System**: Connect and configure individual intrusion detection tools into a system-wide intrusion detection system.
- **SI-04(02) Automated Tools and Mechanisms for Real-time Analysis**: Employ automated tools and mechanisms to support near real-time analysis of events.
- **SI-04(03) Automated Tool and Mechanism Integration**: Employ automated tools and mechanisms to integrate intrusion detection tools and mechanisms into access control and flow control mechanisms.
- **SI-04(04) Inbound and Outbound Communications Traffic**: a. Determine criteria for unusual or unauthorized activities or conditions for inbound and outbound communications traffic;
b. Monitor inbound and outbound communications traffic [Assignment: organization-defined frequency] for [Assignment: organization-defined unusual or unauthorized activities or conditions].
- **SI-04(05) System-generated Alerts**: Alert [Assignment: organization-defined personnel or roles] when the following system-generated indications of compromise or potential compromise occur: [Assignment: organization-defined compromise indicators].
- **SI-04(06) Restrict Non-privileged Users**: 
- **SI-04(07) Automated Response to Suspicious Events**: a. Notify [Assignment: organization-defined incident response personnel (identified by name and/or by role)] of detected suspicious events; and
b. Take the following actions upon detection: [Assignment: organization-defined least-disruptive actions to terminate suspicious events].
- **SI-04(08) Protection of Monitoring Information**: 
- **SI-04(09) Testing of Monitoring Tools and Mechanisms**: Test intrusion-monitoring tools and mechanisms [Assignment: organization-defined frequency].
- **SI-04(10) Visibility of Encrypted Communications**: Make provisions so that [Assignment: organization-defined encrypted communications traffic] is visible to [Assignment: organization-defined system monitoring tools and mechanisms].
- **SI-04(11) Analyze Communications Traffic Anomalies**: Analyze outbound communications traffic at the external interfaces to the system and selected [Assignment: organization-defined interior points within the system] to discover anomalies.
- **SI-04(12) Automated Organization-generated Alerts**: Alert [Assignment: organization-defined personnel or roles] using [Assignment: organization-defined automated mechanisms] when the following indications of inappropriate or unusual activities with security or privacy implications occur: [Assignment: organization-defined activities that trigger alerts].
- **SI-04(13) Analyze Traffic and Event Patterns**: a. Analyze communications traffic and event patterns for the system;
b. Develop profiles representing common traffic and event patterns; and
c. Use the traffic and event profiles in tuning system-monitoring devices.
- **SI-04(14) Wireless Intrusion Detection**: Employ a wireless intrusion detection system to identify rogue wireless devices and to detect attack attempts and potential compromises or breaches to the system.
- **SI-04(15) Wireless to Wireline Communications**: Employ an intrusion detection system to monitor wireless communications traffic as the traffic passes from wireless to wireline networks.
- **SI-04(16) Correlate Monitoring Information**: Correlate information from monitoring tools and mechanisms employed throughout the system.
- **SI-04(17) Integrated Situational Awareness**: Correlate information from monitoring physical, cyber, and supply chain activities to achieve integrated, organization-wide situational awareness.
- **SI-04(18) Analyze Traffic and Covert Exfiltration**: Analyze outbound communications traffic at external interfaces to the system and at the following interior points to detect covert exfiltration of information: [Assignment: organization-defined interior points within the system].
- **SI-04(19) Risk for Individuals**: Implement [Assignment: organization-defined additional monitoring] of individuals who have been identified by [Assignment: organization-defined sources] as posing an increased level of risk.
- **SI-04(20) Privileged Users**: Implement the following additional monitoring of privileged users: [Assignment: organization-defined additional monitoring].
- **SI-04(21) Probationary Periods**: Implement the following additional monitoring of individuals during [Assignment: organization-defined probationary period]: [Assignment: organization-defined additional monitoring].
- **SI-04(22) Unauthorized Network Services**: a. Detect network services that have not been authorized or approved by [Assignment: organization-defined authorization or approval processes]; and
b. [Selection (one or more): Audit; Alert [Assignment: organization-defined personnel or roles]] when detected.
- **SI-04(23) Host-based Devices**: Implement the following host-based monitoring mechanisms at [Assignment: organization-defined system components]: [Assignment: organization-defined host-based monitoring mechanisms].
- **SI-04(24) Indicators of Compromise**: Discover, collect, and distribute to [Assignment: organization-defined personnel or roles], indicators of compromise provided by [Assignment: organization-defined sources].
- **SI-04(25) Optimize Network Traffic Analysis**: Provide visibility into network traffic at external and key internal system interfaces to optimize the effectiveness of monitoring devices.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-043 · Métricas de seguridad](../../../patrones/SP-043/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.16
- **iso_27002_2022**: 8.16
- **cobit_2019**: DSS01, DSS05, MEA01
- **pci_dss_v4**: 1.4.3, 6.4.2, 10.4.1.1, 11.2.1, 11.5.1, 11.5.1.1, 11.6.1, 12.10.5
- **nist_csf_2**: ID.RA-01, ID.IM-01, ID.IM-02, ID.IM-03, PR.DS-01, PR.DS-02, PR.DS-10, DE.CM-01, DE.CM-06, DE.CM-09, DE.AE-02, DE.AE-03
- **cis_controls_v8**: CIS 13.1, CIS 13.2, CIS 13.3, CIS 13.6, CIS 13.7, CIS 13.8, CIS 13.11, CIS 18.4
- **soc2_tsc**: CC6.6, CC7.2
- **finos_ccc**: CCC-C08
- **iso_42001_2023**: A.6.2.6
- **iec_62443**: 3-3 SR 6.2
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: Para 22-23
- **mas_trm**: 11, 12
- **pra_op_resilience**: SS2/21-7.1
- **bsi_grundschutz**: DER.1
- **anssi**: Hygiene.29, Hygiene.39, SecNumCloud.13.7
- **osfi_b13**: B-13.3.3
- **finma_circular**: IV.C(66), IV.C(67), IV.C(68), IV.C(69)
- **gdpr**: Art.32(1)(b), Art.32(1)(d)
- **dora**: Art.10(1), Art.10(2)
- **bio2**: 5.25, 8.12, 8.16
- **rbi_csf**: Annex1.4, Annex1.13, Annex1.16, Annex1.20
- **fisc**: FISC.O2, FISC.O4
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3, BCB.Art.6, BCB.Art.7, BCB.PIX
- **hkma_tme1**: 4.2, 5.2, 7.2, 7.6, 8.1, 9.3, 9.5
- **mlps_2**: 8.1.10.5, 8.1.3.3, 8.1.4.4, 8.1.4.5, 8.1.5.4, 8.2, 8.3, 8.4, 8.5
- **dnb_good_practice**: DNB.16.1, DNB.19.1
- **cra**: CRA.I.2d, CRA.I.2i, CRA.I.2l
- **swift_cscf**: SWIFT.2.9, SWIFT.6.1, SWIFT.6.4, SWIFT.6.5A
- **cbb_tm**: TM-12, TM-13, TM-8
- **cbuae**: CR-3, CR-7
- **nca_ecc**: 2-12, 2-4, 2-5, 5-1
- **qatar_nia**: IM, OS
- **sama_csf**: 3.3, 3.6
- **uae_ia**: T11, T7
- **bog_cisd**: CISD-VI, CISD-VII
- **bom_ctrm**: 3.2, 4.1, 4.2, 5.1
- **cbe_csf**: CD-1, CTO-6, CTO-7, CTO-8
- **cbn_csf**: Part2.2, Part3.3, Part3.5, Part4
- **popia**: s19
- **sa_js2**: JS2-7.2, JS2-7.3, JS2-7.6, JS2-8.4
- **bcbs_239**: Principle 10
- **bot_cyber**: A2.5, A2.6, A2.10
- **cpmi_pfmi**: CG.DE, PFMI.P17
- **ecb_croe**: CROE.2.3.5, CROE.2.4
- **ffiec_is**: II.C.12, II.C.16, II.C.9, II.D, III.A, III.B, III.C
- **hipaa_sr**: §164.308(a)(1)(ii)(D), §164.308(a)(5)(ii)(B), §164.308(a)(5)(ii)(C), §164.308(a)(6)(ii)
- **iosco_cyber**: DET-1, DET-2, DET-3, DET-4
- **nydfs_500**: 500.14, 500.2, 500.6
- **sebi_cscrf**: DE.CM, DE.DP, PR.NS, RS.AN, SOC
- **cmmc_2**: AU, SI
- **nerc_cip**: CIP-004-7, CIP-005-7, CIP-007-6, CIP-008-6, CIP-010-4, CIP-015-1
- **nrc_73_54**: RG5.71-A-AU, RG5.71-A-SI
- **tsa_psd**: SD-2 Sec C
- **ieee_1686**: 
- **ferc_cip**: Order 881
- **doe_c2m2**: SITUATION
- **api_1164**: Sec 9
- **awia**: AWWA Sec 4, AWWA Sec 5
- **iaea_nss**: Sec 5.5
- **pci_pts**: I, J, L
- **fips_140**: 
- **cbest**: CBEST.5
- **tiber_eu**: TIBER.BT
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FAU
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.5
- **fda_21_cfr_11**: 
- **fda_cyber**: MON-3, PU-3, SA-5
- **hitrust_csf**: 09.c, 09.e, 09.g, 11.a, 11.c
- **iso_27799**: 12.2, 16.2
- **lloyds_ms**: MS2.1, MS8.10, MS8.12, MS8.5
- **naic_ds**: 4, 4-audit, 4-monitoring, 4B, 5
- **nhs_dspt**: NDG-9.3, NDG-9.5, NDG-9.9
- **pra_ss1_23**: P5.2, P5.3
- **solvency_ii**: EIOPA-ICT-4.9
- **owasp_masvs_v2**: MASVS-RESILIENCE-4
- **csa_ccm_v4**: IVS-09, LOG-03, LOG-05, LOG-13, UEM-11
- **csa_aicm**: AIS-12, I&S-09, LOG-03, LOG-05, LOG-13, LOG-14, MDS-05, TVM-11, TVM-13, UEM-11
- **ccss_v9**: 1.02.8, 2.04.2, 2.04.3
- **mica**: Art.68(1), Art.62(5), Art.62(8), Art.88(1), Art.92(1)
- **basel_sco60**: SCO60.13, SCO60.51, SCO60.55, SCO60.64, SCO60.65, SCO60.72
- **bssc**: NOS-06, TIS-05, GSP-12
- **sec_custody_digital**: SEC-CD-11, SEC-CD-16
- **dpdpa**: Act.8(5), Rules.6(1)(c), Rules.Sch1.B.7
- **nist_ai_rmf_1**: MEASURE 2.4, MEASURE 2.6, MEASURE 2.13
- **eu_ai_act**: Art.14(4), Art.15(5), Art.26(5), Art.55(1)(d)
- **nist_800_171_r3**: 03.14.06
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI01, ASI02, ASI03, ASI04, ASI05, ASI06, ASI07, ASI08, ASI09, ASI10
- **ncsc_caf**: B2.b, B2.c, B2.d, C1.a, C1.c, C1.d, C1.f, C2.a
- **owasp_llm_top10_2026**: LLM02, LLM03, LLM05, LLM06, LLM09, LLM10
- **bsi_grundschutz_pp**: PERF.5.1, ASST.2.2, PERS.5.2, ARCH.2.6, ARCH.5.1, DET.4.2, DET.4.3, DET.4.5, DET.4.6, DET.4.11, DET.4.19, DET.5.7, DET.6.1, REA.2.2, REA.2.4, KONF.7.3, KONF.7.4, KONF.7.5, KONF.13.7, KONF.13.8, DEV.7.2
- **bsi_c5**: OPS-10, OPS-13, OPS-25, OPS-34, OPS-35, IAM-06, COS-01, COS-03

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
