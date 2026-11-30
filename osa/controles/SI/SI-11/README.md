# SI-11 · Error Handling

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SI-11.json)

## Requisito original (inglés)

a. Generate error messages that provide information necessary for corrective actions without revealing information that could be exploited; and
b. Reveal error messages only to [Assignment: organization-defined personnel or roles].

## Orientación complementaria

Organizations consider the structure and content of error messages. The extent to which systems can handle error conditions is guided and informed by organizational policy and operational requirements. Exploitable information includes stack traces and implementation details; erroneous logon attempts with passwords mistakenly entered as the username; mission or business information that can be derived from, if not stated explicitly by, the information recorded; and personally identifiable information, such as account numbers, social security numbers, and credit card numbers. Error messages may also provide a covert channel for transmitting information.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control


## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: PI1.3
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.29, SecNumCloud.15.3
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.A(41), IV.C(66)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.9(4)(e)
- **bio2**: 
- **rbi_csf**: 
- **fisc**: FISC.T8
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: CRA.I.2l
- **swift_cscf**: 
- **cbb_tm**: TM-7
- **cbuae**: CR-6
- **nca_ecc**: 2-14
- **sama_csf**: 3.2
- **bog_cisd**: CISD-IX, CISD-SDLC
- **cbe_csf**: CTO-4
- **sa_js2**: JS2-SA
- **bcbs_239**: Principle 3, Principle 7, Principle 9
- **bot_cyber**: 
- **ffiec_is**: II.C.17
- **cmmc_2**: SI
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
- **fca_sysc_13**: SYSC 13.7.1
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 10.b
- **iso_27799**: 
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: P3.2
- **solvency_ii**: 
- **owasp_masvs_v2**: MASVS-STORAGE-2, MASVS-PLATFORM-3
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
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BER.3.8, DEV.3.2, DEV.3.3
- **bsi_c5**: PSS-04

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
