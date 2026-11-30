# SI-19 · De-identification

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SI-19.json)

## Requisito original (inglés)

a. Remove the following elements of personally identifiable information from datasets: [Assignment: organization-defined elements of personally identifiable information]; and
b. Evaluate [Assignment: organization-defined frequency] for effectiveness of de-identification.

## Orientación complementaria

De-identification is the general term for the process of removing the association between a set of identifying data and the data subject. Many datasets contain information about individuals that can be used to distinguish or trace an individual’s identity, such as name, social security number, date and place of birth, mother’s maiden name, or biometric records. Datasets may also contain other information that is linked or linkable to an individual, such as medical, educational, financial, and employment information. Personally identifiable information is removed from datasets by trained individuals when such information is not (or no longer) necessary to satisfy the requirements envisioned for the data. For example, if the dataset is only used to produce aggregate statistics, the identifiers that are not needed for producing those statistics are removed. Removing identifiers improves privacy protection since information that is removed cannot be inadvertently disclosed or improperly used. Organizations may be subject to specific de-identification definitions or methods under applicable laws, regulations, or policies. Re-identification is a residual risk with de-identified data. Re-identification attacks can vary, including combining new datasets or other improvements in data analytics. Maintaining awareness of potential attacks and evaluating for the effectiveness of the de-identification over time support the management of this residual risk.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **SI-19(01) Collection**: De-identify the dataset upon collection by not collecting personally identifiable information.
- **SI-19(02) Archiving**: Prohibit archiving of personally identifiable information elements if those elements in a dataset will not be needed after the dataset is archived.
- **SI-19(03) Release**: Remove personally identifiable information elements from a dataset prior to its release if those elements in the dataset do not need to be part of the data release.
- **SI-19(04) Removal, Masking, Encryption, Hashing, or Replacement of Direct Identifiers**: Remove, mask, encrypt, hash, or replace direct identifiers in a dataset.
- **SI-19(05) Statistical Disclosure Control**: Manipulate numerical data, contingency tables, and statistical findings so that no individual or organization is identifiable in the results of the analysis.
- **SI-19(06) Differential Privacy**: Prevent disclosure of personally identifiable information by adding non-deterministic noise to the results of mathematical operations before the results are reported.
- **SI-19(07) Validated Algorithms and Software**: Perform de-identification using validated algorithms and software that is validated to implement the algorithms.
- **SI-19(08) Motivated Intruder**: Perform a motivated intruder test on the de-identified dataset to determine if the identified data remains or if the de-identified data can be re-identified.

## Patrones que referencian este control



## Mapeos a marcos

- **iso_27001_2022**: A.8.11
- **iso_27002_2022**: 8.11
- **cobit_2019**: 
- **pci_dss_v4**: 3.5.1
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: P4.3
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: CON.2
- **anssi**: SecNumCloud.19.3
- **osfi_b13**: 
- **finma_circular**: 
- **gdpr**: 
- **dora**: 
- **bio2**: 8.11
- **rbi_csf**: Annex1.15
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: CRA.I.2g, CRA.I.2m
- **swift_cscf**: 
- **cbb_tm**: TM-9
- **nca_ecc**: 2-7
- **bot_cyber**: 
- **iosco_cyber**: PROT-3
- **sebi_cscrf**: PR.DS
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
- **common_criteria**: CC Part 2 — FPR
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 
- **iso_27799**: 14.3, H.4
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
- **dpdpa**: Rules.6(1)(a)
- **nist_ai_rmf_1**: MEASURE 2.10
- **eu_ai_act**: Art.4a
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: LLM02
- **bsi_grundschutz_pp**: ASST.3.7, ASST.3.8
- **bsi_c5**: OPS-11, DEV-07, INQ-03

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
