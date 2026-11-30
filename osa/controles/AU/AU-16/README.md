# AU-16 · Cross-organizational Audit Logging

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AU-16.json)

## Requisito original (inglés)

Employ [Assignment: organization-defined methods] for coordinating [Assignment: organization-defined audit information] among external organizations when audit information is transmitted across organizational boundaries.

## Orientación complementaria

When organizations use systems or services of external organizations, the audit logging capability necessitates a coordinated, cross-organization approach. For example, maintaining the identity of individuals who request specific services across organizational boundaries may often be difficult, and doing so may prove to have significant performance and privacy ramifications. Therefore, it is often the case that cross-organizational audit logging simply captures the identity of individuals who issue requests at the initial system, and subsequent systems record that the requests originated from authorized individuals. Organizations consider including processes for coordinating audit information requirements and protection of audit information in information exchange agreements.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **AU-16(01) Identity Preservation**: Preserve the identity of individuals in cross-organizational audit trails.
- **AU-16(02) Sharing of Audit Information**: Provide cross-organizational audit information to [Assignment: organization-defined organizations] based on [Assignment: organization-defined cross-organizational sharing agreements].
- **AU-16(03) Disassociability**: Implement [Assignment: organization-defined measures] to disassociate individuals from audit information transmitted across organizational boundaries.

## Patrones que referencian este control



## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: A1.2.1
- **nist_csf_2**: PR.DS-02
- **cis_controls_v8**: CIS 8.12
- **soc2_tsc**: 
- **finos_ccc**: CCC-C17
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: 
- **osfi_b13**: 
- **finma_circular**: 
- **gdpr**: 
- **dora**: 
- **bio2**: 
- **rbi_csf**: 
- **fisc**: 
- **lgpd_bcb**: BCB.Art.15
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-12
- **qatar_nia**: OS
- **bog_cisd**: CISD-COMP
- **bot_cyber**: 
- **cmmc_2**: AU
- **nerc_cip**: 
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 6
- **fca_sysc_13**: SYSC 13.9.3
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 
- **iso_27799**: 
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: 
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.21
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: DET.3.2
- **bsi_c5**: OPS-10, OPS-11, OPS-15, PSS-04

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
