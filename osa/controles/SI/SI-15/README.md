# SI-15 · Information Output Filtering

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SI-15.json)

## Requisito original (inglés)

Validate information output from the following software programs and/or applications to ensure that the information is consistent with the expected content: [Assignment: organization-defined software programs and/or applications].

## Orientación complementaria

Certain types of attacks, including SQL injections, produce output results that are unexpected or inconsistent with the output results that would be expected from software programs or applications. Information output filtering focuses on detecting extraneous content, preventing such extraneous content from being displayed, and then alerting monitoring tools that anomalous behavior has been discovered.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control


## Patrones que referencian este control

- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: DSS06
- **pci_dss_v4**: 
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: PI1.4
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
- **bio2**: 
- **rbi_csf**: 
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **cbuae**: CR-6
- **bog_cisd**: CISD-SDLC
- **cbe_csf**: CTO-4
- **sa_js2**: JS2-SA
- **bcbs_239**: Principle 3, Principle 7, Principle 9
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
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 10.b
- **iso_27799**: 
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: P3.2
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: SCO60.70, SCO60.72
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: MEASURE 2.9
- **eu_ai_act**: Art.5, Art.15(5)
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI08
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: LLM01, LLM02, LLM07, LLM08, LLM10
- **bsi_grundschutz_pp**: DEV.2.6
- **bot_cyber**: 
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
