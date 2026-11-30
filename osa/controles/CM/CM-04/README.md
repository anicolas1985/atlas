# CM-04 · Impact Analyses

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/CM-04.json)

## Requisito original (inglés)

Analyze changes to the system to determine potential security and privacy impacts prior to change implementation.

## Orientación complementaria

Organizational personnel with security or privacy responsibilities conduct impact analyses. Individuals conducting impact analyses possess the necessary skills and technical expertise to analyze the changes to systems as well as the security or privacy ramifications. Impact analyses include reviewing security and privacy plans, policies, and procedures to understand control requirements; reviewing system design documentation and operational procedures to understand control implementation and how specific system changes might affect the controls; reviewing the impact of changes on organizational supply chain partners with stakeholders; and determining how potential changes to a system create new risks to the privacy of individuals and the ability of implemented controls to mitigate those risks. Impact analyses also include risk assessments to understand the impact of the changes and determine if additional controls are required.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **CM-04(01) Separate Test Environments**: Analyze changes to the system in a separate test environment before implementation in an operational environment, looking for security and privacy impacts due to flaws, weaknesses, incompatibility, or intentional malice.
- **CM-04(02) Verification of Controls**: After system changes, verify that the impacted controls are implemented correctly, operating as intended, and producing the desired outcome with regard to meeting the security and privacy requirements for the system.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.9, A.8.31
- **iso_27002_2022**: 8.9, 8.31
- **cobit_2019**: APO11, BAI05, BAI06, BAI07, BAI10
- **pci_dss_v4**: 1.2.2, 6.5.1, 6.5.2, 6.5.3, 11.3.1.3, 11.3.2.1
- **nist_csf_2**: ID.RA-07, PR.PS-01
- **cis_controls_v8**: CIS 16.8
- **soc2_tsc**: CC3.4, CC8.1
- **finos_ccc**: CCC-C07
- **iso_42001_2023**: A.6.2.6
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: SS1/21-11.1
- **bsi_grundschutz**: OPS.1.1.3, OPS.1.1.6
- **anssi**: Hygiene.34, SecNumCloud.13.2
- **osfi_b13**: B-13.2.3, B-13.3.3
- **finma_circular**: IV.A(36), IV.A(37), IV.A(38), IV.C(66)
- **gdpr**: Art.32(1)(d), Art.35(1)
- **dora**: Art.25(1), Art.9(4)(e)
- **bio2**: 5.37, 8.31, 8.32, 8.9
- **rbi_csf**: Annex1.6, Annex1.7, ITGRCA.13, ITGRCA.14
- **fisc**: FISC.O3
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.10.8, 8.1.9.4
- **dnb_good_practice**: DNB.10.1, DNB.10.2, DNB.10.3, DNB.10.4
- **cra**: CRA.II.2, CRA.Info.8b
- **swift_cscf**: 
- **cbb_tm**: TM-11, TM-5, TM-7
- **nca_ecc**: 2-3
- **qatar_nia**: OS, SD
- **sama_csf**: 3.2, 3.5
- **uae_ia**: T10, T7
- **bom_ctrm**: 3.6
- **cbe_csf**: CTO-12, CTO-9
- **sa_js2**: JS2-8.5
- **bcbs_239**: Principle 6
- **bot_cyber**: A2.6, A2.7, A6.1
- **ecb_croe**: CROE.2.3.4
- **ffiec_is**: II.A.2, II.C.10, II.C.17
- **iosco_cyber**: PROT-6, TEST-3
- **nydfs_500**: 500.5, 500.8
- **sebi_cscrf**: PR.IP
- **cmmc_2**: CM
- **nerc_cip**: CIP-010-4
- **nrc_73_54**: RG5.71-B-CM
- **tsa_psd**: SD-2 Sec D
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: Sec 7
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.4, SYSC 13.8.4
- **fda_21_cfr_11**: §11.10(a)
- **fda_cyber**: PU-1
- **hitrust_csf**: 09.a, 10.d
- **iso_27799**: 12.5, 14.2
- **lloyds_ms**: MS8.4
- **naic_ds**: 4-config, 4E
- **nhs_dspt**: NDG-8.2
- **pra_ss1_23**: P3.3, P3.4
- **solvency_ii**: EIOPA-ICT-4.11, EIOPA-ICT-4.8
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: CCC-02, DSP-15, IVS-05
- **csa_aicm**: CCC-02, DSP-15, I&S-05
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: SCO60.52
- **bssc**: NOS-10
- **sec_custody_digital**: 
- **dpdpa**: Rules.13(3)
- **nist_ai_rmf_1**: GOVERN 4.2
- **eu_ai_act**: Art.43
- **nist_800_171_r3**: 03.04.04
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI08
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ASST.5.4, BES.7.1, TEST.2.2, TEST.3.1, TEST.4.1, TEST.5.4, TEST.5.5, ARCH.7.3, DEV.4.11
- **bsi_c5**: AM-06, OPS-27, OPS-29, CRY-02, DEV-03, DEV-06, DEV-12, PSS-09

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
