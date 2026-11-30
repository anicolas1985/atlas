# SC-36 · Distributed Processing and Storage

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-36.json)

## Requisito original (inglés)

Distribute the following processing and storage components across multiple [Selection (one): physical locations; logical domains]: [Assignment: organization-defined processing and storage components].

## Orientación complementaria

Distributing processing and storage across multiple physical locations or logical domains provides a degree of redundancy or overlap for organizations. The redundancy and overlap increase the work factor of adversaries to adversely impact organizational operations, assets, and individuals. The use of distributed processing and storage does not assume a single primary processing or storage location. Therefore, it allows for parallel processing and storage.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **SC-36(01) Polling Techniques**: a. Employ polling techniques to identify potential faults, errors, or compromises to the following processing and storage components: [Assignment: organization-defined distributed processing and storage components]; and
b. Take the following actions in response to identified faults, errors, or compromises: [Assignment: organization-defined actions].
- **SC-36(02) Synchronization**: Synchronize the following duplicate systems or system components: [Assignment: organization-defined duplicate systems or system components].

## Patrones que referencian este control

- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: PR.IR-03
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: 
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
- **bio2**: 8.14
- **rbi_csf**: 
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 9.4
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **qatar_nia**: CS
- **cpmi_pfmi**: CG.RR
- **ecb_croe**: CROE.2.5.2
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
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.8.2
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 
- **iso_27799**: 17.3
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
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B5.b
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ARCH.8.3, ARCH.9.2, ARCH.9.4, KONF.14.4
- **bot_cyber**: 
- **bsi_c5**: PS-02

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
