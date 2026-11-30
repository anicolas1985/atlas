# SI-07 · Software, Firmware, and Information Integrity

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SI-07.json)

## Requisito original (inglés)

a. Employ integrity verification tools to detect unauthorized changes to the following software, firmware, and information: [Assignment: organization-defined software, firmware, and information]; and
b. Take the following actions when unauthorized changes to the software, firmware, and information are detected: [Assignment: organization-defined actions].

## Orientación complementaria

Unauthorized changes to software, firmware, and information can occur due to errors or malicious activity. Software includes operating systems (with key internal components, such as kernels or drivers), middleware, and applications. Firmware interfaces include Unified Extensible Firmware Interface (UEFI) and Basic Input/Output System (BIOS). Information includes personally identifiable information and metadata that contains security and privacy attributes associated with information. Integrity-checking mechanisms—including parity checks, cyclical redundancy checks, cryptographic hashes, and associated tools—can automatically monitor the integrity of systems and hosted applications.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **SI-07(01) Integrity Checks**: Perform an integrity check of [Assignment: organization-defined software, firmware, and information] [Selection (one or more): at startup; at [Assignment: organization-defined transitional states or security-relevant events]; [Assignment: organization-defined frequency]].
- **SI-07(02) Automated Notifications of Integrity Violations**: Employ automated tools that provide notification to [Assignment: organization-defined personnel or roles] upon discovering discrepancies during integrity verification.
- **SI-07(03) Centrally Managed Integrity Tools**: Employ centrally managed integrity verification tools.
- **SI-07(04) Tamper-evident Packaging**: 
- **SI-07(05) Automated Response to Integrity Violations**: Automatically [Selection (one or more): shut the system down; restart the system; implement [Assignment: organization-defined controls]] when integrity violations are discovered.
- **SI-07(06) Cryptographic Protection**: Implement cryptographic mechanisms to detect unauthorized changes to software, firmware, and information.
- **SI-07(07) Integration of Detection and Response**: Incorporate the detection of the following unauthorized changes into the organizational incident response capability: [Assignment: organization-defined security-relevant changes to the system].
- **SI-07(08) Auditing Capability for Significant Events**: Upon detection of a potential integrity violation, provide the capability to audit the event and initiate the following actions: [Selection (one or more): generate an audit record; alert current user; alert [Assignment: organization-defined personnel or roles]; [Assignment: organization-defined other actions]].
- **SI-07(09) Verify Boot Process**: Verify the integrity of the boot process of the following system components: [Assignment: organization-defined system components].
- **SI-07(10) Protection of Boot Firmware**: Implement the following mechanisms to protect the integrity of boot firmware in [Assignment: organization-defined system components]: [Assignment: organization-defined mechanisms].
- **SI-07(11) Confined Environments with Limited Privileges**: 
- **SI-07(12) Integrity Verification**: Require that the integrity of the following software be verified prior to execution: [Assignment: organization-defined software].
- **SI-07(13) Code Execution in Protected Environments**: 
- **SI-07(14) Binary or Machine Executable Code**: 
- **SI-07(15) Code Authentication**: Implement cryptographic mechanisms to authenticate the following software or firmware components prior to installation: [Assignment: organization-defined software or firmware components].
- **SI-07(16) Time Limit on Process Execution Without Supervision**: Prohibit processes from executing without supervision for more than [Assignment: organization-defined time period].
- **SI-07(17) Runtime Application Self-protection**: Implement [Assignment: organization-defined controls] for application self-protection at runtime.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 6.4.3, 10.3.4, 11.5.2, 11.6.1, 12.10.5
- **nist_csf_2**: ID.RA-09, PR.DS-01, PR.DS-02, PR.DS-10, PR.PS-02, DE.CM-09
- **cis_controls_v8**: CIS 2.7, CIS 10.5
- **soc2_tsc**: CC6.8, CC7.1, PI1.3, PI1.5
- **finos_ccc**: 
- **iso_42001_2023**: A.6.2.4, A.6.2.6
- **iec_62443**: 3-3 SR 3.1, 3-3 SR 3.4
- **asd_e8**: E8-3 ML3
- **nis2**: 
- **apra_cps_234**: Para 22-23
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.20, Hygiene.34, SecNumCloud.13.6
- **osfi_b13**: B-13.3.2, B-13.3.3
- **finma_circular**: IV.B.d(59), IV.C(64), IV.D(78)
- **gdpr**: Art.32(1)(b), Art.5(1)(d), Art.5(1)(f)
- **dora**: Art.9(4)(b), Art.9(4)(e)
- **bio2**: 
- **rbi_csf**: Annex1.2, ITGRCA.14, ITGRCA.17
- **fisc**: FISC.T7, FISC.T12, FISC.T14
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3
- **hkma_tme1**: 5.1, 7.1
- **mlps_2**: 8.1.2.3, 8.1.3.6, 8.1.4.4, 8.1.4.6, 8.1.4.7
- **dnb_good_practice**: 
- **cra**: CRA.I.2b, CRA.I.2c, CRA.I.2f, CRA.II.7
- **swift_cscf**: SWIFT.6.2, SWIFT.6.3
- **cbuae**: CR-7
- **nca_ecc**: 2-3, 5-1
- **qatar_nia**: OS
- **sama_csf**: 3.3
- **uae_ia**: T7
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.6
- **cbe_csf**: CTO-7
- **cbn_csf**: Part3.3
- **popia**: s16, s19
- **sa_js2**: JS2-7.2, JS2-8.4, JS2-8.5
- **bcbs_239**: Principle 3, Principle 7
- **bot_cyber**: 
- **cpmi_pfmi**: CG.DE, CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.3.3, CROE.2.4
- **ffiec_is**: II.C.12, III.B
- **hipaa_sr**: §164.312(c)(1), §164.312(c)(2), §164.312(e)(2)(i)
- **iosco_cyber**: PROT-3, PROT-6, RR-3, TEST-5
- **nydfs_500**: 500.8
- **sebi_cscrf**: PR.ES, PR.IP
- **cmmc_2**: SI
- **nerc_cip**: CIP-003-9, CIP-007-6, CIP-010-4, CIP-012-2, CIP-013-2
- **nrc_73_54**: RG5.71-A-SI
- **tsa_psd**: 
- **ieee_1686**: 5.3
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: Sec 7
- **awia**: 
- **iaea_nss**: Sec 5.4
- **pci_pts**: B, F, L
- **fips_140**: FIPS 140-3 §7.10, FIPS 140-3 §7.5
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 8
- **common_criteria**: CC Part 2 — FPT
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.1, SYSC 13.7.4
- **fda_21_cfr_11**: §11.10(b), §11.10(f), §11.70
- **fda_cyber**: SA-3, ST-1
- **hitrust_csf**: 09.c, 11.c
- **iso_27799**: 
- **lloyds_ms**: MS8.10, MS8.4
- **naic_ds**: 4B, 5
- **nhs_dspt**: 
- **pra_ss1_23**: P3.2, P4.3
- **solvency_ii**: EIOPA-ICT-4.8, Pillar3-Reporting
- **owasp_masvs_v2**: MASVS-RESILIENCE-1, MASVS-RESILIENCE-2, MASVS-RESILIENCE-3, MASVS-RESILIENCE-4
- **csa_ccm_v4**: CCC-04, CCC-07
- **csa_aicm**: AIS-09, AIS-13, AIS-14, CCC-04, CCC-07, MDS-06, MDS-08
- **ccss_v9**: 1.01.3, 1.02.4
- **mica**: Art.88(1)
- **basel_sco60**: SCO60.11, SCO60.14, SCO60.21, SCO60.23, SCO60.51, SCO60.52, SCO60.65, SCO60.71
- **bssc**: NOS-02, TIS-05
- **sec_custody_digital**: SEC-CD-09, SEC-CD-13
- **dpdpa**: Act.8(5), Rules.Sch1.B.7
- **nist_ai_rmf_1**: MAP 3.5, MANAGE 3.2
- **eu_ai_act**: Art.14(1)-(3), Art.15(5), Art.55(1)(d)
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI02, ASI04, ASI06, ASI09
- **ncsc_caf**: A4.b
- **owasp_llm_top10_2026**: LLM04, LLM05
- **bsi_grundschutz_pp**: ASST.6.2, TEST.3.1, BER.7.11, DET.5.10, KONF.2.9, KONF.7.3, KONF.7.11, KONF.7.14, KONF.7.16, KONF.12.1, DEV.4.4
- **bsi_c5**: OPS-26, OPS-33, PI-01, PSS-11

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
