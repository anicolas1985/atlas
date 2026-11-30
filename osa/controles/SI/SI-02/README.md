# SI-02 · Flaw Remediation

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SI-02.json)

## Requisito original (inglés)

a. Identify, report, and correct system flaws;
b. Test software and firmware updates related to flaw remediation for effectiveness and potential side effects before installation;
c. Install security-relevant software and firmware updates within [Assignment: organization-defined time period] of the release of the updates; and
d. Incorporate flaw remediation into the organizational configuration management process.

## Orientación complementaria

The need to remediate system flaws applies to all types of software and firmware. Organizations identify systems affected by software flaws, including potential vulnerabilities resulting from those flaws, and report this information to designated organizational personnel with information security and privacy responsibilities. Organizations consider establishing a controlled patching environment for mission-critical systems. Security-relevant updates include patches, service packs, and malicious code signatures. Organizations also address flaws discovered during assessments, continuous monitoring, incident response activities, and system error handling. By incorporating flaw remediation into configuration management processes, required remediation actions can be tracked and verified.

Organization-defined time periods for updating security-relevant software and firmware may vary based on a variety of risk factors, including the security category of the system, the criticality of the update (i.e., severity of the vulnerability related to the discovered flaw), the organizational risk tolerance, the mission supported by the system, or the threat environment. Some types of flaw remediation may require more testing than other types. Organizations determine the type of testing needed for the specific type of flaw remediation activity under consideration and the types of changes that are to be configuration-managed. Flaw remediation testing analyzes both the effectiveness of addressing security issues and any potential side-effects on functionality, system and system component performance, and operations. When implementing remediation activities, organizations consider the order and timing of updates to validate correct execution within the system environment and to support system and component availability needs (i.e., implementing a staggered deployment strategy). Organizations verify that software and firmware updates come from authorized sources prior to downloading.In testing decisions, organizations consider whether security-relevant software or firmware updates are obtained from authorized sources with appropriate digital signatures.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SI-02(01) Central Management**: 
- **SI-02(02) Automated Flaw Remediation Status**: Determine if system components have applicable security-relevant software and firmware updates installed using [Assignment: organization-defined automated mechanisms] [Assignment: organization-defined frequency].
- **SI-02(03) Time to Remediate Flaws and Benchmarks for Corrective Actions**: a. Measure the time between flaw identification and flaw remediation; and
b. Establish the following benchmarks for taking corrective actions: [Assignment: organization-defined benchmarks].
- **SI-02(04) Automated Patch Management Tools**: Employ automated patch management tools to facilitate flaw remediation to the following system components: [Assignment: organization-defined system components].
- **SI-02(05) Automatic Software and Firmware Updates**: Install [Assignment: organization-defined security-relevant software and firmware updates] automatically to [Assignment: organization-defined system components].
- **SI-02(06) Removal of Previous Versions of Software and Firmware**: Remove previous versions of [Assignment: organization-defined software and firmware components] after updated versions have been installed.
- **SI-02(07) Root Cause Analysis**: a. Conduct root cause analysis to identify the underlying causes of issues or failures;
b. Develop actions to address the root cause of the issue or failure;
c. Implement the actions and monitor the implementation for effectiveness.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-043 · Métricas de seguridad](../../../patrones/SP-043/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.6.8, A.8.8, A.8.32
- **iso_27002_2022**: 6.8, 8.8, 8.32
- **cobit_2019**: DSS03
- **pci_dss_v4**: 6.3.1, 6.3.3, 10.7.3, 11.3.1, 11.3.1.1, 11.3.1.3, 11.3.2, 11.3.2.1, 11.4.4, A1.2.3
- **nist_csf_2**: ID.IM-01, ID.IM-02, ID.IM-03, PR.PS-02, RS.AN-03
- **cis_controls_v8**: CIS 7.1, CIS 7.2, CIS 7.3, CIS 7.4, CIS 7.7, CIS 9.1, CIS 12.1, CIS 16.2, CIS 16.3, CIS 16.5
- **soc2_tsc**: CC7.1, CC7.4, CC7.5, CC8.1
- **finos_ccc**: CCC-C10
- **iso_42001_2023**: A.6.2.6
- **iec_62443**: 
- **asd_e8**: E8-2, E8-2 ML1, E8-2 ML2, E8-2 ML3, E8-6, E8-6 ML1, E8-6 ML2, E8-6 ML3
- **nis2**: Art. 21(2)(e), Art. 21(2)(g)
- **apra_cps_234**: Para 19-20, Para 22-23
- **mas_trm**: 7
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.3, SYS.1.1, SYS.2.1
- **anssi**: Hygiene.18, Hygiene.33, Hygiene.34, SecNumCloud.13.6
- **osfi_b13**: B-13.2.4
- **finma_circular**: IV.A(36), IV.B.c(56), IV.B.d(59), IV.C(64)
- **gdpr**: Art.32(1)(b), Art.32(1)(d)
- **dora**: Art.7(2), Art.9(4)(e)
- **bio2**: 8.8
- **rbi_csf**: Annex1.7, ITGRCA.9, ITGRCA.13
- **fisc**: FISC.T7, FISC.O12
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3, BCB.Art.6
- **hkma_tme1**: 5.2, 5.4
- **mlps_2**: 8.1.10.3, 8.1.10.4, 8.1.4.4
- **dnb_good_practice**: DNB.19.2
- **cra**: CRA.I.2a, CRA.I.2c, CRA.II.2, CRA.II.7, CRA.II.8, CRA.Info.8c
- **swift_cscf**: SWIFT.2.2, SWIFT.2.7
- **cbb_tm**: TM-11, TM-5
- **cbuae**: CR-7
- **nca_ecc**: 2-10, 2-3
- **qatar_nia**: OS
- **sama_csf**: 3.5
- **uae_ia**: T7
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.6
- **cbe_csf**: CTO-9
- **cbn_csf**: Part2.3, Part3.3
- **popia**: s19
- **sa_js2**: JS2-7.2, JS2-8.5
- **bot_cyber**: A2.6
- **cpmi_pfmi**: CG.LE, CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.3.4, CROE.2.8.1, CROE.2.8.2
- **ffiec_is**: II.A.2, II.C.11
- **iosco_cyber**: PROT-6, SA-3
- **nydfs_500**: 500.5, 500.8
- **sebi_cscrf**: PR.IP
- **cmmc_2**: SI
- **nerc_cip**: CIP-007-6, CIP-010-4
- **nrc_73_54**: RG5.71-A-SI
- **tsa_psd**: SD-2 Sec D
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: THREAT
- **api_1164**: Sec 7
- **awia**: 
- **iaea_nss**: Sec 5.4
- **pci_pts**: F
- **fips_140**: FIPS 140-3 §7.12
- **cbest**: CBEST.6
- **tiber_eu**: TIBER.REM
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.1, SYSC 13.7.2, SYSC 13.7.4
- **fda_21_cfr_11**: 
- **fda_cyber**: 524B-2, MON-2, PU-1, PU-2, PU-3, SBOM-2, SBOM-3, VR-2
- **hitrust_csf**: 09.c, 10.e
- **iso_27799**: 12.5, 18.4, H.3
- **lloyds_ms**: MS8.11, MS8.4
- **naic_ds**: 4B
- **nhs_dspt**: NDG-8.1, NDG-8.2, NDG-9.9
- **pra_ss1_23**: 
- **solvency_ii**: DR.266, EIOPA-ICT-4.8
- **owasp_masvs_v2**: MASVS-CODE-1, MASVS-CODE-2, MASVS-CODE-3
- **csa_ccm_v4**: AIS-07, IVS-04, TVM-03, TVM-04, UEM-07
- **csa_aicm**: I&S-04, TVM-03, TVM-04, UEM-07
- **ccss_v9**: 2.01.1
- **mica**: Art.62(5)
- **basel_sco60**: SCO60.51, SCO60.65
- **bssc**: NOS-03, NOS-10, GSP-08
- **sec_custody_digital**: SEC-CD-07
- **dpdpa**: Act.8(5), Rules.Sch1.B.7
- **nist_ai_rmf_1**: MANAGE 4.3
- **eu_ai_act**: Art.15(5), Art.20
- **nist_800_171_r3**: 03.14.01
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B4.b, B4.d, D2.a
- **owasp_llm_top10_2026**: LLM04, LLM06
- **bsi_grundschutz_pp**: TEST.4.4, DET.5.1, DET.5.9, DET.5.10, REA.2.6, KONF.8.1, KONF.8.2, DEV.4.5
- **bsi_c5**: OPS-18, OPS-22, OPS-25, OPS-27, OPS-28, OPS-29, CRY-18, PSS-03

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
