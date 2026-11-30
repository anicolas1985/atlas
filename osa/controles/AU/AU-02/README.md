# AU-02 · Event Logging

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AU-02.json)

## Requisito original (inglés)

a. Identify the types of events that the system is capable of logging in support of the audit function: [Assignment: organization-defined event types that the system is capable of logging];
b. Coordinate the event logging function with other organizational entities requiring audit-related information to guide and inform the selection criteria for events to be logged;
c. Specify the following event types for logging within the system: [Assignment: organization-defined event types (subset of the event types defined in AU-02a.) along with the frequency of (or situation requiring) logging for each identified event type];
d. Provide a rationale for why the event types selected for logging are deemed to be adequate to support after-the-fact investigations of incidents; and
e. Review and update the event types selected for logging [Assignment: organization-defined frequency].

## Orientación complementaria

An event is an observable occurrence in a system. The types of events that require logging are those events that are significant and relevant to the security of systems and the privacy of individuals. Event logging also supports specific monitoring and auditing needs. Event types include password changes, failed logons or failed accesses related to systems, security or privacy attribute changes, administrative privilege usage, PIV credential usage, data action changes, query parameters, or external credential usage. In determining the set of event types that require logging, organizations consider the monitoring and auditing appropriate for each of the controls to be implemented. For completeness, event logging includes all protocols that are operational and supported by the system.

To balance monitoring and auditing requirements with other system needs, event logging requires identifying the subset of event types that are logged at a given point in time. For example, organizations may determine that systems need the capability to log every file access successful and unsuccessful, but not activate that capability except for specific circumstances due to the potential burden on system performance. The types of events that organizations desire to be logged may change. Reviewing and updating the set of logged events is necessary to help ensure that the events remain relevant and continue to support the needs of the organization. Organizations consider how the types of logging events can reveal information about individuals that may give rise to privacy risk and how best to mitigate such risks. For example, there is the potential to reveal personally identifiable information in the audit trail, especially if the logging event is based on patterns or time of usage.

Event logging requirements, including the need to log specific event types, may be referenced in other controls and control enhancements. These include AC-2(4), AC-3(10), AC-6(9), AC-17(1), CM-3f, CM-5(1), IA-3(3)(b), MA-4(1), MP-4(2), PE-3, PM-21, PT-7, RA-8, SC-7(9), SC-7(15), SI-3(8), SI-4(22), SI-7(8), and SI-10(1). Organizations include event types that are required by applicable laws, executive orders, directives, policies, regulations, standards, and guidelines. Audit records can be generated at various levels, including at the packet level as information traverses the network. Selecting the appropriate level of event logging is an important part of a monitoring and auditing capability and can identify the root causes of problems. When defining event types, organizations consider the logging necessary to cover related event types, such as the steps in distributed, transaction-based processes and the actions that occur in service-oriented architectures.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **AU-02(01) Compilation of Audit Records from Multiple Sources**: 
- **AU-02(02) Selection of Audit Events by Component**: 
- **AU-02(03) Reviews and Updates**: 
- **AU-02(04) Privileged Functions**: 

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-005 · Consumo interno de servicios SOA](../../../patrones/SP-005/README.md)
- [SP-006 · Red inalámbrica privada](../../../patrones/SP-006/README.md)
- [SP-007 · Hotspot inalámbrico público](../../../patrones/SP-007/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-043 · Métricas de seguridad](../../../patrones/SP-043/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.15
- **iso_27002_2022**: 8.15
- **cobit_2019**: DSS06
- **pci_dss_v4**: 5.3.4, 10.2.1, 10.2.1.1, 10.2.1.2, 10.2.1.3, 10.2.1.4, 10.2.1.5, 10.2.1.6, 10.2.1.7, 10.6.3, A1.2.1
- **nist_csf_2**: PR.PS-04
- **cis_controls_v8**: CIS 3.14, CIS 8.1, CIS 8.2, CIS 8.6, CIS 8.7, CIS 8.8
- **soc2_tsc**: CC7.2
- **finos_ccc**: CCC-C04, CCC-C17
- **iso_42001_2023**: A.6.2.8
- **iec_62443**: 3-3 SR 2.8
- **asd_e8**: E8-1 ML2
- **nis2**: 
- **apra_cps_234**: Para 22-23
- **mas_trm**: 15
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.5
- **anssi**: Hygiene.29, SecNumCloud.13.7
- **osfi_b13**: B-13.3.3
- **finma_circular**: IV.C(66), IV.C(67), IV.C(68)
- **gdpr**: Art.30(1)(g), Art.33(3), Art.5(2), Art.7(1)
- **dora**: Art.10(1), Art.10(2)
- **bio2**: 8.15
- **rbi_csf**: Annex1.16, Annex1.17, ITGRCA.15, ITGRCA.17
- **fisc**: FISC.T11, FISC.O2, FISC.O7, FISC.O11
- **lgpd_bcb**: LGPD.Art.6, LGPD.Art.8, LGPD.Art.42-45, BCB.Art.6, BCB.Art.20
- **hkma_tme1**: 5.3
- **mlps_2**: 8.1.3.5, 8.1.4.3, 8.1.5.1, 8.2
- **dnb_good_practice**: 
- **cra**: CRA.I.2d, CRA.I.2l
- **swift_cscf**: SWIFT.1.2, SWIFT.2.9, SWIFT.5.4, SWIFT.6.4
- **cbb_tm**: TM-12
- **cbuae**: CR-3
- **nca_ecc**: 2-12
- **qatar_nia**: OS
- **uae_ia**: T7
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 3.13, 4.2
- **cbe_csf**: CD-1, CTO-5
- **cbn_csf**: Part3.5
- **popia**: s17, s19, s8
- **sa_js2**: JS2-7.3
- **bcbs_239**: Principle 3, Principle 4
- **bot_cyber**: A2.6
- **cpmi_pfmi**: CG.DE, PFMI.P17
- **ecb_croe**: CROE.2.4
- **ffiec_is**: II.C.15, II.C.18, III.B
- **hipaa_sr**: §164.308(a)(1)(ii)(D), §164.308(a)(5)(ii)(C), §164.312(b)
- **iosco_cyber**: DET-1
- **nydfs_500**: 500.6
- **sebi_cscrf**: DE.AU
- **cmmc_2**: AU
- **nerc_cip**: CIP-006-6, CIP-007-6
- **nrc_73_54**: RG5.71-A-AU
- **tsa_psd**: SD-2 Sec C
- **ieee_1686**: 5.2
- **ferc_cip**: 
- **doe_c2m2**: SITUATION
- **api_1164**: Sec 9
- **awia**: AWWA Sec 5
- **iaea_nss**: Sec 5.5
- **pci_pts**: L
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: TIBER.BT
- **pci_hsm**: 6, 8
- **common_criteria**: CC Part 2 — FAU
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.5
- **fda_21_cfr_11**: §11.10(e), §11.50
- **fda_cyber**: SA-5
- **hitrust_csf**: 09.g
- **iso_27799**: 12.4, 9.2, H.4, H.5
- **lloyds_ms**: MS13.2, MS2.1, MS5.1, MS8.12
- **naic_ds**: 4-audit, 4B
- **nhs_dspt**: 
- **pra_ss1_23**: P3.2, P3.4, P4.3, P4.4, P-IT.2
- **solvency_ii**: Pillar3-Reporting
- **owasp_masvs_v2**: MASVS-STORAGE-2
- **csa_ccm_v4**: CEK-09, LOG-01, LOG-07, LOG-08, LOG-10, LOG-11, LOG-12
- **csa_aicm**: CEK-09, DSP-24, LOG-01, LOG-07, LOG-08, LOG-10, LOG-11, LOG-12, LOG-14, LOG-15
- **ccss_v9**: 1.05.2, 2.04.1
- **mica**: Art.68(1), Art.69(1), Art.70(1), Art.72(1), Art.86(1), Art.88(1), Art.92(1)
- **basel_sco60**: SCO60.50, SCO60.55, SCO60.62, SCO60.66, SCO60.73
- **bssc**: NOS-06, GSP-10, GSP-12
- **sec_custody_digital**: SEC-CD-04, SEC-CD-05, SEC-CD-07, SEC-CD-13, SEC-CD-15, SEC-CD-18, SEC-CD-20
- **dpdpa**: Rules.6(1)(c)
- **nist_ai_rmf_1**: MEASURE 2.8
- **eu_ai_act**: Art.12
- **nist_800_171_r3**: 03.03.01
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI01, ASI02, ASI05, ASI10
- **ncsc_caf**: C1.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BER.2.4, BER.3.4, DET.3.1, DET.3.3, KONF.12.12
- **bsi_c5**: OPS-10, OPS-34, CRY-11, CRY-14, CRY-17, CRY-18, CRY-19, SSO-08, PSS-04

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
