# CM-02 · Baseline Configuration

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/CM-02.json)

## Requisito original (inglés)

a. Develop, document, and maintain under configuration control, a current baseline configuration of the system; and
b. Review and update the baseline configuration of the system:
1. [Assignment: organization-defined frequency];
2. When required due to [Assignment: organization-defined circumstances]; and
3. When system components are installed or upgraded.

## Orientación complementaria

Baseline configurations for systems and system components include connectivity, operational, and communications aspects of systems. Baseline configurations are documented, formally reviewed, and agreed-upon specifications for systems or configuration items within those systems. Baseline configurations serve as a basis for future builds, releases, or changes to systems and include security and privacy control implementations, operational procedures, information about system components, network topology, and logical placement of components in the system architecture. Maintaining baseline configurations requires creating new baselines as organizational systems change over time. Baseline configurations of systems reflect the current enterprise architecture.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **CM-02(01) Reviews and Updates**: 
- **CM-02(02) Automation Support for Accuracy and Currency**: Maintain the currency, completeness, accuracy, and availability of the baseline configuration of the system using [Assignment: organization-defined automated mechanisms].
- **CM-02(03) Retention of Previous Configurations**: Retain [Assignment: organization-defined number] of previous versions of baseline configurations of the system to support rollback.
- **CM-02(04) Unauthorized Software**: 
- **CM-02(05) Authorized Software**: 
- **CM-02(06) Development and Test Environments**: Maintain a baseline configuration for system development and test environments that is managed separately from the operational baseline configuration.
- **CM-02(07) Configure Systems and Components for High-risk Areas**: a. Issue [Assignment: organization-defined systems or system components] with [Assignment: organization-defined configurations] to individuals traveling to locations that the organization deems to be of significant risk; and
b. Apply the following controls to the systems or components when the individuals return from travel: [Assignment: organization-defined controls].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.9
- **iso_27002_2022**: 8.9
- **cobit_2019**: BAI10
- **pci_dss_v4**: 1.2.1, 1.2.7, 1.2.8, 2.2.1, 6.5.1
- **nist_csf_2**: PR.PS-01
- **cis_controls_v8**: CIS 4.1, CIS 4.2, CIS 4.6, CIS 12.3, CIS 16.7, CIS 16.8
- **soc2_tsc**: CC5.2, CC7.1, CC8.1
- **finos_ccc**: CCC-C14
- **iso_42001_2023**: A.4.2, A.6.2.3
- **iec_62443**: 3-3 SR 7.6
- **asd_e8**: 
- **nis2**: Art. 21(2)(g)
- **apra_cps_234**: 
- **mas_trm**: 11
- **pra_op_resilience**: 
- **bsi_grundschutz**: NET.1.2, NET.3.1, SYS.1.1, SYS.2.1
- **anssi**: Hygiene.18, Hygiene.5, SecNumCloud.13.1
- **osfi_b13**: B-13.2.2
- **finma_circular**: IV.A(28), IV.A(29), IV.A(30), IV.A(31)
- **gdpr**: Art.25(1), Art.32(1)(b)
- **dora**: Art.7(1), Art.9(1)
- **bio2**: 5.37, 8.31, 8.9
- **rbi_csf**: Annex1.5
- **fisc**: FISC.T7, FISC.T14, FISC.O3, FISC.O13
- **lgpd_bcb**: 
- **hkma_tme1**: 5.2
- **mlps_2**: 8.1.10.4, 8.1.10.6, 8.1.9.5
- **dnb_good_practice**: DNB.10.3, DNB.10.5, DNB.13.1, DNB.13.2, DNB.3.2
- **cra**: CRA.I.2b, CRA.Info.3
- **swift_cscf**: SWIFT.2.3
- **cbb_tm**: TM-5
- **cbuae**: CR-7
- **nca_ecc**: 2-3, 5-1
- **qatar_nia**: OS, SD
- **sama_csf**: 3.3, 3.5, 3.8, 4.3
- **uae_ia**: T7
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.1, 3.2
- **cbe_csf**: CTO-12, CTO-7
- **cbn_csf**: Part3.3
- **popia**: s19
- **sa_js2**: JS2-7.2
- **bcbs_239**: Principle 2
- **bot_cyber**: A2.6
- **cpmi_pfmi**: CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.3.4
- **ffiec_is**: II.C.10, II.C.2
- **iosco_cyber**: ID-4
- **nydfs_500**: 500.8
- **sebi_cscrf**: PR.IP
- **cmmc_2**: CM
- **nerc_cip**: CIP-010-4
- **nrc_73_54**: RG5.71-B-CM
- **tsa_psd**: 
- **ieee_1686**: 5.4
- **ferc_cip**: Order 887
- **doe_c2m2**: ASSET
- **api_1164**: Sec 7
- **awia**: AWWA Sec 2
- **iaea_nss**: Sec 5.4
- **pci_pts**: K
- **fips_140**: FIPS 140-3 §7.6
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 8
- **common_criteria**: 
- **isae_3402**: Clause 4, Clause 9
- **fca_sysc_13**: SYSC 13.7.1, SYSC 13.7.2
- **fda_21_cfr_11**: §11.10(f)
- **fda_cyber**: PU-2, SA-3
- **hitrust_csf**: 09.a
- **iso_27799**: 12.1
- **lloyds_ms**: MS8.4
- **naic_ds**: 4-config, 4B
- **nhs_dspt**: NDG-8.3
- **pra_ss1_23**: P3.3, P-IT.3
- **solvency_ii**: DR.266, EIOPA-ICT-4.8
- **owasp_masvs_v2**: MASVS-CODE-1, MASVS-CODE-2
- **csa_ccm_v4**: AIS-06, CCC-06, CCC-07, IVS-04, IVS-05, UEM-03, UEM-05, UEM-07
- **csa_aicm**: AIS-06, CCC-06, CCC-07, I&S-04, I&S-05, UEM-03, UEM-05, UEM-07
- **ccss_v9**: 
- **mica**: Art.62(5)
- **basel_sco60**: SCO60.14, SCO60.51, SCO60.65
- **bssc**: NOS-03, GSP-14
- **sec_custody_digital**: SEC-CD-08
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.04.01, 03.04.12
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B4.b
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ASST.3.15, ASST.6.3, ASST.6.4, TEST.2.1, TEST.4.3, TEST.5.4, SENS.9.6, ARCH.2.5, KONF.2.1, KONF.10.1
- **bsi_c5**: OPS-26, OPS-27, OPS-34, OPS-35, DEV-09

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
