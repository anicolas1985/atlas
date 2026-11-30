# SC-07 · Boundary Protection

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-07.json)

## Requisito original (inglés)

a. Monitor and control communications at the external managed interfaces to the system and at key internal managed interfaces within the system;
b. Implement subnetworks for publicly accessible system components that are [Selection (one): physically; logically] separated from internal organizational networks; and
c. Connect to external networks or systems only through managed interfaces consisting of boundary protection devices arranged in accordance with an organizational security and privacy architecture.

## Orientación complementaria

Managed interfaces include gateways, routers, firewalls, guards, network-based malicious code analysis, virtualization systems, or encrypted tunnels implemented within a security architecture. Subnetworks that are physically or logically separated from internal networks are referred to as demilitarized zones or DMZs. Restricting or prohibiting interfaces within organizational systems includes restricting external web traffic to designated web servers within managed interfaces, prohibiting external traffic that appears to be spoofing internal addresses, and prohibiting internal traffic that appears to be spoofing external addresses. [SP 800-189] provides additional information on source address validation techniques to prevent ingress and egress of traffic with spoofed addresses. Commercial telecommunications services are provided by network components and consolidated management systems shared by customers. These services may also include third party-provided access lines and other service elements. Such services may represent sources of increased risk despite contract security provisions. Boundary protection may be implemented as a common control for all or part of an organizational network such that the boundary to be protected is greater than a system-specific boundary (i.e., an authorization boundary).

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SC-07(01) Physically Separated Subnetworks**: 
- **SC-07(02) Public Access**: 
- **SC-07(03) Access Points**: Limit the number of external network connections to the system.
- **SC-07(04) External Telecommunications Services**: a. Implement a managed interface for each external telecommunication service;
b. Establish a traffic flow policy for each managed interface;
c. Protect the confidentiality and integrity of the information being transmitted across each interface;
d. Document each exception to the traffic flow policy with a supporting mission or business need and duration of that need;
e. Review exceptions to the traffic flow policy [Assignment: organization-defined frequency] and remove exceptions that are no longer supported by an explicit mission or business need;
f. Prevent unauthorized exchange of control plane traffic with external networks;
g. Publish information to enable remote networks to detect unauthorized control plane traffic from internal networks; and
h. Filter unauthorized control plane traffic from external networks.
- **SC-07(05) Deny by Default — Allow by Exception**: Deny network communications traffic by default and allow network communications traffic by exception [Selection (one or more): at managed interfaces; for [Assignment: organization-defined systems]].
- **SC-07(06) Response to Recognized Failures**: 
- **SC-07(07) Split Tunneling for Remote Devices**: Prevent split tunneling for remote devices connecting to organizational systems unless the split tunnel is securely provisioned using [Assignment: organization-defined safeguards].
- **SC-07(08) Route Traffic to Authenticated Proxy Servers**: Route [Assignment: organization-defined internal communications traffic] to [Assignment: organization-defined external networks] through authenticated proxy servers at managed interfaces.
- **SC-07(09) Restrict Threatening Outgoing Communications Traffic**: a. Detect and deny outgoing communications traffic posing a threat to external systems; and
b. Audit the identity of internal users associated with denied communications.
- **SC-07(10) Prevent Exfiltration**: a. Prevent the exfiltration of information; and
b. Conduct exfiltration tests [Assignment: organization-defined frequency].
- **SC-07(11) Restrict Incoming Communications Traffic**: Only allow incoming communications from [Assignment: organization-defined authorized sources] to be routed to [Assignment: organization-defined authorized destinations].
- **SC-07(12) Host-based Protection**: Implement [Assignment: organization-defined host-based boundary protection mechanisms] at [Assignment: organization-defined system components].
- **SC-07(13) Isolation of Security Tools, Mechanisms, and Support Components**: Isolate [Assignment: organization-defined information security tools, mechanisms, and support components] from other internal system components by implementing physically separate subnetworks with managed interfaces to other components of the system.
- **SC-07(14) Protect Against Unauthorized Physical Connections**: Protect against unauthorized physical connections at [Assignment: organization-defined managed interfaces].
- **SC-07(15) Networked Privileged Accesses**: Route networked, privileged accesses through a dedicated, managed interface for purposes of access control and auditing.
- **SC-07(16) Prevent Discovery of System Components**: Prevent the discovery of specific system components that represent a managed interface.
- **SC-07(17) Automated Enforcement of Protocol Formats**: Enforce adherence to protocol formats.
- **SC-07(18) Fail Secure**: Prevent systems from entering unsecure states in the event of an operational failure of a boundary protection device.
- **SC-07(19) Block Communication from Non-organizationally Configured Hosts**: Block inbound and outbound communications traffic between [Assignment: organization-defined communication clients] that are independently configured by end users and external service providers.
- **SC-07(20) Dynamic Isolation and Segregation**: Provide the capability to dynamically isolate [Assignment: organization-defined system components] from other system components.
- **SC-07(21) Isolation of System Components**: Employ boundary protection mechanisms to isolate [Assignment: organization-defined system components] supporting [Assignment: organization-defined missions and/or business functions].
- **SC-07(22) Separate Subnets for Connecting to Different Security Domains**: Implement separate network addresses to connect to systems in different security domains.
- **SC-07(23) Disable Sender Feedback on Protocol Validation Failure**: Disable feedback to senders on protocol format validation failure.
- **SC-07(24) Personally Identifiable Information**: For systems that process personally identifiable information:
a. Apply the following processing rules to data elements of personally identifiable information: [Assignment: organization-defined processing rules];
b. Monitor for permitted processing at the external interfaces to the system and at key internal boundaries within the system;
c. Document each processing exception; and
d. Review and remove exceptions that are no longer supported.
- **SC-07(25) Unclassified National Security System Connections**: Prohibit the direct connection of [Assignment: organization-defined unclassified national security system] to an external network without the use of [Assignment: organization-defined boundary protection device].
- **SC-07(26) Classified National Security System Connections**: Prohibit the direct connection of a classified national security system to an external network without the use of [Assignment: organization-defined boundary protection device].
- **SC-07(27) Unclassified Non-national Security System Connections**: Prohibit the direct connection of [Assignment: organization-defined unclassified non-national security system] to an external network without the use of [Assignment: organization-defined boundary protection device].
- **SC-07(28) Connections to Public Networks**: Prohibit the direct connection of [Assignment: organization-defined system] to a public network.
- **SC-07(29) Separate Subnets to Isolate Functions**: Implement [Selection (one): physically; logically] separate subnetworks to isolate the following critical system components and functions: [Assignment: organization-defined critical system components and functions].

## Patrones que referencian este control

- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-019 · Intercambio seguro de archivos](../../../patrones/SP-019/README.md)
- [SP-020 · TLS para transporte de correo](../../../patrones/SP-020/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.14, A.8.12, A.8.16, A.8.20, A.8.22, A.8.23
- **iso_27002_2022**: 5.14, 8.12, 8.16, 8.20, 8.22, 8.23
- **cobit_2019**: DSS05
- **pci_dss_v4**: 1.2.1, 1.2.5, 1.2.7, 1.3.1, 1.3.2, 1.3.3, 1.4.1, 1.4.2, 1.4.3, 1.4.4, 1.4.5, 1.5.1, 6.4.2, 11.5.1, 11.5.1.1, A1.1.1
- **nist_csf_2**: PR.DS-01, PR.DS-02, PR.DS-10, PR.IR-01, DE.CM-01
- **cis_controls_v8**: CIS 3.12, CIS 3.13, CIS 4.4, CIS 4.5, CIS 9.2, CIS 9.3, CIS 12.2, CIS 12.8, CIS 13.4, CIS 13.8, CIS 13.10
- **soc2_tsc**: CC5.2, CC6.1, CC6.6, CC6.7
- **finos_ccc**: CCC-C05, CCC-C09
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 5.1, 3-3 SR 5.2
- **asd_e8**: E8-5 ML2
- **nis2**: 
- **apra_cps_234**: Para 22-23
- **mas_trm**: 11, 14, 15
- **pra_op_resilience**: SS2/21-14.1
- **bsi_grundschutz**: APP.3.1, NET.1.1, NET.1.2, NET.3.1
- **anssi**: Hygiene.22, Hygiene.23, Hygiene.27, SecNumCloud.14.1, SecNumCloud.14.4
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.C(62), IV.C(63)
- **gdpr**: Art.32(1)(a), Art.32(1)(b), Art.5(1)(f)
- **dora**: Art.9(4)(a)
- **bio2**: 5.14, 5.23, 8.12, 8.20, 8.21, 8.22, 8.23, 8.27
- **rbi_csf**: Annex1.4, Annex1.10, Annex1.14, Annex1.15
- **fisc**: FISC.T3, FISC.T8, FISC.T9, FISC.T10, FISC.T11, FISC.T13
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3, BCB.Art.13, BCB.PIX, BCB.OpenFinance
- **hkma_tme1**: 5.2, 6.3, 7.2, 7.3
- **mlps_2**: 8.1.2.1, 8.1.3.1, 8.1.3.2, 8.1.3.3, 8.2, 8.3, 8.5
- **dnb_good_practice**: DNB.18.1, DNB.18.4, DNB.20.1
- **cra**: CRA.I.2i, CRA.I.2j
- **swift_cscf**: SWIFT.1.1, SWIFT.1.3, SWIFT.1.4, SWIFT.1.5, SWIFT.2.3, SWIFT.6.5A
- **cbb_tm**: TM-8
- **cbuae**: CR-7
- **nca_ecc**: 2-14, 2-3, 2-4, 2-5, 4-2, 5-1
- **qatar_nia**: CS
- **sama_csf**: 2.1, 3.3, 4.3
- **uae_ia**: T8
- **bog_cisd**: CISD-IX, CISD-VI, CISD-VIII, CISD-XI, CISD-XII, CISD-XIII
- **bom_ctrm**: 3.13, 3.2
- **cbe_csf**: CRM-2, CTO-11, CTO-5, CTO-6, CTO-8
- **cbn_csf**: Part3.1, Part3.3, Part5.1, Part5.2
- **popia**: s19, s72
- **sa_js2**: JS2-7.2, JS2-7.6
- **bcbs_239**: Principle 2
- **bot_cyber**: A2.5
- **cpmi_pfmi**: CG.DE, CG.PR, PFMI.P17, PFMI.P22
- **ecb_croe**: CROE.2.3.5, CROE.2.4
- **ffiec_is**: II.C.12, II.C.16, II.C.2, II.C.6, II.C.9
- **hipaa_sr**: §164.308(a)(4)(ii)(A), §164.312(e)(1), §164.314(b)(1), §164.314(b)(2)
- **iosco_cyber**: DET-4, PFMI-20, PROT-2
- **nydfs_500**: 500.14, 500.2
- **sebi_cscrf**: EMAIL-SEC, PR.CS, PR.NS
- **cmmc_2**: SC
- **nerc_cip**: CIP-002-5.1a, CIP-003-9, CIP-005-7, CIP-007-6, CIP-010-4, CIP-012-2, CIP-015-1
- **nrc_73_54**: 73.54(c)(1), 73.54(c)(2), RG5.71-A-SC
- **tsa_psd**: SD-2 Sec A, SD-2 Sec F
- **ieee_1686**: 5.6
- **ferc_cip**: Order 881, Order 887, Order 2222
- **doe_c2m2**: ARCHITECTURE
- **api_1164**: Sec 5
- **awia**: AWWA Sec 4
- **iaea_nss**: Sec 5.1, Sec 5.6
- **pci_pts**: E
- **fips_140**: FIPS 140-3 §7.3
- **cbest**: CBEST.5
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FDP, CC Part 2 — FPT
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.30
- **fda_cyber**: PU-3, TM-2
- **hitrust_csf**: 01.b, 01.d, 05.c, 09.e
- **iso_27799**: 13.1, H.2, H.3
- **lloyds_ms**: MS8.9
- **naic_ds**: 4, 4-monitoring, 4B
- **nhs_dspt**: NDG-9.2, NDG-9.4, NDG-9.5
- **pra_ss1_23**: P-IT.3
- **solvency_ii**: EIOPA-ICT-4.6
- **owasp_masvs_v2**: MASVS-NETWORK-1, MASVS-PLATFORM-1, MASVS-PLATFORM-2
- **csa_ccm_v4**: IVS-03, IVS-05, IVS-06, IVS-08, IVS-09, UEM-10, UEM-11
- **csa_aicm**: AIS-08, I&S-03, I&S-05, I&S-06, I&S-08, I&S-09, IAM-17, UEM-10, UEM-11
- **ccss_v9**: 
- **mica**: Art.68(1), Art.62(5)
- **basel_sco60**: SCO60.21, SCO60.41, SCO60.51, SCO60.64, SCO60.65
- **bssc**: NOS-04, TIS-04
- **sec_custody_digital**: SEC-CD-09
- **dpdpa**: Act.8(5), Rules.13(4), Rules.Sch1.B.7
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.55(1)(d)
- **nist_800_171_r3**: 03.13.01, 03.13.06
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI02, ASI05, ASI07, ASI08, ASI10
- **ncsc_caf**: B4.a, B5.b
- **owasp_llm_top10_2026**: LLM01, LLM05, LLM06, LLM10
- **bsi_grundschutz_pp**: BES.7.2, ARCH.2.1, ARCH.2.2, ARCH.2.3, ARCH.4.1, ARCH.5.1, ARCH.5.2, ARCH.6.1, DET.4.5, DET.4.11, KONF.6.16, KONF.7.15, KONF.11.7
- **bsi_c5**: AM-12, IAM-07, COS-01, COS-02, COS-03, COS-04, COS-05, COS-06, PI-01, SSO-08, PSS-10

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
