# CM-05 · Access Restrictions for Change

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/CM-05.json)

## Requisito original (inglés)

Define, document, approve, and enforce physical and logical access restrictions associated with changes to the system.

## Orientación complementaria

Changes to the hardware, software, or firmware components of systems or the operational procedures related to the system can potentially have significant effects on the security of the systems or individuals’ privacy. Therefore, organizations permit only qualified and authorized individuals to access systems for purposes of initiating changes. Access restrictions include physical and logical access controls (see AC-03 and PE-03), software libraries, workflow automation, media libraries, abstract layers (i.e., changes implemented into external interfaces rather than directly into systems), and change windows (i.e., changes occur only during specified times).

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **CM-05(01) Automated Access Enforcement and Audit Records**: a. Enforce access restrictions using [Assignment: organization-defined automated mechanisms]; and
b. Automatically generate audit records of the enforcement actions.
- **CM-05(02) Review System Changes**: 
- **CM-05(03) Signed Components**: 
- **CM-05(04) Dual Authorization**: Enforce dual authorization for implementing changes to [Assignment: organization-defined system components and system-level information].
- **CM-05(05) Privilege Limitation for Production and Operation**: a. Limit privileges to change system components and system-related information within a production or operational environment; and
b. Review and reevaluate privileges [Assignment: organization-defined frequency].
- **CM-05(06) Limit Library Privileges**: Limit privileges to change software resident within software libraries.
- **CM-05(07) Automatic Implementation of Security Safeguards**: 

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.2, A.8.4, A.8.9, A.8.19, A.8.31, A.8.32
- **iso_27002_2022**: 8.2, 8.4, 8.9, 8.19, 8.31, 8.32
- **cobit_2019**: BAI06, BAI10
- **pci_dss_v4**: 1.2.8, 5.3.5, 6.5.4
- **nist_csf_2**: PR.PS-01
- **cis_controls_v8**: 
- **soc2_tsc**: CC6.8, CC8.1
- **finos_ccc**: CCC-C07
- **iso_42001_2023**: A.6.2.5
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.2
- **anssi**: Hygiene.15, Hygiene.16, Hygiene.17, Hygiene.34, SecNumCloud.13.2
- **osfi_b13**: B-13.2.3, B-13.3.2
- **finma_circular**: IV.A(36), IV.A(37), IV.B.d(59)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.9(4)(c), Art.9(4)(e)
- **bio2**: 5.37, 8.19, 8.32, 8.4, 8.9
- **rbi_csf**: Annex1.5, Annex1.7, ITGRCA.13
- **fisc**: FISC.O3
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.10.8, 8.1.5.1
- **dnb_good_practice**: DNB.10.1, DNB.10.5, DNB.7.1
- **cra**: 
- **swift_cscf**: SWIFT.6.2
- **cbb_tm**: TM-5
- **cbuae**: CR-7
- **nca_ecc**: 2-3
- **qatar_nia**: OS, SD
- **sama_csf**: 3.5
- **uae_ia**: T10, T7
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.6
- **cbe_csf**: CTO-12
- **cbn_csf**: Part3.3
- **sa_js2**: JS2-7.2
- **bot_cyber**: A2.6
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.4
- **ffiec_is**: II.C.10, II.C.7(c)
- **iosco_cyber**: PROT-6
- **sebi_cscrf**: PR.IP
- **cmmc_2**: CM
- **nerc_cip**: CIP-004-7, CIP-010-4
- **nrc_73_54**: RG5.71-B-CM
- **tsa_psd**: 
- **ieee_1686**: 5.4
- **ferc_cip**: 
- **doe_c2m2**: ASSET
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: B
- **fips_140**: FIPS 140-3 §7.11
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 4
- **common_criteria**: CC Part 2 — FMT
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.6.2, SYSC 13.7.4
- **fda_21_cfr_11**: §11.10(k)
- **fda_cyber**: SA-3
- **hitrust_csf**: 09.a
- **iso_27799**: 
- **lloyds_ms**: MS5.1, MS8.4
- **naic_ds**: 4-config
- **nhs_dspt**: NDG-4.4
- **pra_ss1_23**: P3.3, P3.4
- **solvency_ii**: EIOPA-ICT-4.11, EIOPA-ICT-4.8
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: CCC-03, CCC-04
- **csa_aicm**: CCC-03, CCC-04, IAM-19, MDS-04, MDS-07
- **ccss_v9**: 1.01.3
- **mica**: 
- **basel_sco60**: SCO60.52, SCO60.66
- **bssc**: TIS-08, GSP-14
- **sec_custody_digital**: SEC-CD-05
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.04.05
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI05
- **ncsc_caf**: B4.b
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: TEST.1.3, ARCH.4.2, KONF.5.1, KONF.6.4, KONF.7.9, DEV.2.4
- **bsi_c5**: OIS-04, DEV-08

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
