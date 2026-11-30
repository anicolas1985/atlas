# CM-06 · Configuration Settings

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/CM-06.json)

## Requisito original (inglés)

a. Establish and document configuration settings for components employed within the system that reflect the most restrictive mode consistent with operational requirements using [Assignment: organization-defined common secure configurations];
b. Implement the configuration settings;
c. Identify, document, and approve any deviations from established configuration settings for [Assignment: organization-defined system components] based on [Assignment: organization-defined operational requirements]; and
d. Monitor and control changes to the configuration settings in accordance with organizational policies and procedures.

## Orientación complementaria

Configuration settings are the parameters that can be changed in the hardware, software, or firmware components of the system that affect the security and privacy posture or functionality of the system. Information technology products for which configuration settings can be defined include mainframe computers, servers, workstations, operating systems, mobile devices, input/output devices, protocols, and applications. Parameters that impact the security posture of systems include registry settings; account, file, or directory permission settings; and settings for functions, protocols, ports, services, and remote connections. Privacy parameters are parameters impacting the privacy posture of systems, including the parameters required to satisfy other privacy controls. Privacy parameters include settings for access controls, data processing preferences, and processing and retention permissions. Organizations establish organization-wide configuration settings and subsequently derive specific configuration settings for systems. The established settings become part of the configuration baseline for the system.

Common secure configurations (also known as security configuration checklists, lockdown and hardening guides, and security reference guides) provide recognized, standardized, and established benchmarks that stipulate secure configuration settings for information technology products and platforms as well as instructions for configuring those products or platforms to meet operational requirements. Common secure configurations can be developed by a variety of organizations, including information technology product developers, manufacturers, vendors, federal agencies, consortia, academia, industry, and other organizations in the public and private sectors.

Implementation of a common secure configuration may be mandated at the organization level, mission and business process level, system level, or at a higher level, including by a regulatory agency. Common secure configurations include the United States Government Configuration Baseline [USGCB] and security technical implementation guides (STIGs), which affect the implementation of CM-6 and other controls such as AC-19 and CM-7. The Security Content Automation Protocol (SCAP) and the defined standards within the protocol provide an effective method to uniquely identify, track, and control configuration settings.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **CM-06(01) Automated Management, Application, and Verification**: Manage, apply, and verify configuration settings for [Assignment: organization-defined system components] using [Assignment: organization-defined automated mechanisms].
- **CM-06(02) Respond to Unauthorized Changes**: Take the following actions in response to unauthorized changes to [Assignment: organization-defined configuration settings]: [Assignment: organization-defined actions].
- **CM-06(03) Unauthorized Change Detection**: 
- **CM-06(04) Conformance Demonstration**: 

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.9
- **iso_27002_2022**: 8.9
- **cobit_2019**: BAI10
- **pci_dss_v4**: 1.2.1, 1.2.6, 1.5.1, 2.2.1, 2.2.5, 2.2.6, 2.3.1, 5.3.5
- **nist_csf_2**: PR.PS-01, DE.CM-09
- **cis_controls_v8**: CIS 4.1, CIS 4.2, CIS 4.9, CIS 16.7
- **soc2_tsc**: CC6.1, CC7.1, CC8.1
- **finos_ccc**: CCC-C14
- **iso_42001_2023**: A.4.2, A.6.2.3
- **iec_62443**: 3-3 SR 7.6
- **asd_e8**: E8-3, E8-3 ML1, E8-3 ML3, E8-4, E8-4 ML1, E8-4 ML2, E8-4 ML3
- **nis2**: Art. 21(2)(g)
- **apra_cps_234**: 
- **mas_trm**: 11
- **pra_op_resilience**: 
- **bsi_grundschutz**: APP.1.1, NET.1.2, NET.3.1, SYS.1.1, SYS.2.1
- **anssi**: Hygiene.18, Hygiene.20, SecNumCloud.13.1
- **osfi_b13**: B-13.2.2, B-13.3.2
- **finma_circular**: IV.A(28), IV.A(29), IV.C(64)
- **gdpr**: Art.25(1), Art.25(2), Art.32(1)(b)
- **dora**: Art.7(1), Art.9(1)
- **bio2**: 5.37, 8.9
- **rbi_csf**: Annex1.4, Annex1.5
- **fisc**: FISC.T7, FISC.T14, FISC.O3
- **lgpd_bcb**: LGPD.Art.46
- **hkma_tme1**: 5.2
- **mlps_2**: 8.1.10.4, 8.1.10.6, 8.1.5.3
- **dnb_good_practice**: DNB.13.1, DNB.19.2, DNB.20.1, DNB.3.2
- **cra**: CRA.I.2b, CRA.Info.8a
- **swift_cscf**: SWIFT.1.3, SWIFT.2.10, SWIFT.2.3
- **cbb_tm**: TM-5
- **cbuae**: CR-7
- **nca_ecc**: 2-10, 2-3, 5-1
- **qatar_nia**: OS
- **sama_csf**: 3.3, 3.5, 3.8, 4.3
- **uae_ia**: T7
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.1, 3.2
- **cbe_csf**: CTO-12, CTO-6, CTO-7
- **cbn_csf**: Part3.3
- **popia**: s19
- **sa_js2**: JS2-7.2, JS2-8.4
- **bot_cyber**: A2.6, A2.10
- **cpmi_pfmi**: CG.PR, PFMI.P17, PFMI.P22
- **ecb_croe**: CROE.2.3.4
- **ffiec_is**: II.A.2, II.C.10, II.C.15(a), II.C.18
- **hipaa_sr**: §164.316(b)(2)(ii)
- **iosco_cyber**: PROT-6
- **nydfs_500**: 500.5
- **sebi_cscrf**: PR.ES, PR.IP
- **cmmc_2**: CM
- **nerc_cip**: CIP-007-6, CIP-010-4
- **nrc_73_54**: RG5.71-B-CM
- **tsa_psd**: 
- **ieee_1686**: 5.4
- **ferc_cip**: 
- **doe_c2m2**: ASSET
- **api_1164**: Sec 7
- **awia**: 
- **iaea_nss**: Sec 5.4
- **pci_pts**: 
- **fips_140**: FIPS 140-3 §7.2, FIPS 140-3 §7.6
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 8
- **common_criteria**: CC Part 2 — FMT
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.6.5, SYSC 13.7.1
- **fda_21_cfr_11**: §11.10(f)
- **fda_cyber**: PU-2, SPDF-3
- **hitrust_csf**: 09.a
- **iso_27799**: 12.1, 18.4
- **lloyds_ms**: MS8.4
- **naic_ds**: 4-config, 4B
- **nhs_dspt**: NDG-9.9
- **pra_ss1_23**: P3.3, P-IT.3
- **solvency_ii**: DR.266, EIOPA-ICT-4.8
- **owasp_masvs_v2**: MASVS-CRYPTO-1, MASVS-CRYPTO-2, MASVS-CODE-1
- **csa_ccm_v4**: CCC-06, IVS-04, UEM-05, UEM-07
- **csa_aicm**: CCC-06, I&S-04, UEM-05, UEM-07
- **ccss_v9**: 1.02.6
- **mica**: Art.62(1), Art.62(5)
- **basel_sco60**: SCO60.51, SCO60.64, SCO60.65
- **bssc**: NOS-03, TIS-03, GSP-14
- **sec_custody_digital**: SEC-CD-03, SEC-CD-06, SEC-CD-07, SEC-CD-08
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.04.02
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B3.d, B4.b
- **owasp_llm_top10_2026**: LLM06
- **bsi_grundschutz_pp**: ARCH.3.3, BER.5.6, BER.5.7, DET.4.4, KONF.2.1, KONF.2.4, KONF.2.5, KONF.2.6, KONF.4.2, KONF.6.10, KONF.10.1, KONF.10.4, KONF.10.5
- **bsi_c5**: SP-03, AM-05, AM-06, OPS-05, OPS-26, OPS-34, OPS-35, COS-03, PSS-11

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
