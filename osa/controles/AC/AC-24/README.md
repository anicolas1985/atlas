# AC-24 · Access Control Decisions

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AC-24.json)

## Requisito original (inglés)

[Selection (one or more): Establish procedures; Implement mechanisms] to ensure [Assignment: organization-defined access control decisions] are applied to each access request prior to access enforcement.

## Orientación complementaria

Access control decisions (also known as authorization decisions) occur when authorization information is applied to specific accesses. In contrast, access enforcement occurs when systems enforce access control decisions. While it is common to have access control decisions and access enforcement implemented by the same entity, it is not required, and it is not always an optimal implementation choice. For some architectures and distributed systems, different entities may make access control decisions and enforce access.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **AC-24(01) Transmit Access Authorization Information**: Transmit [Assignment: organization-defined access authorization information] using [Assignment: organization-defined controls] to [Assignment: organization-defined systems] that enforce access control decisions.
- **AC-24(02) No User or Process Identity**: Enforce access control decisions based on [Assignment: organization-defined security or privacy attributes] that do not include the identity of the user or process acting on behalf of the user.

## Patrones que referencian este control

- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.3
- **iso_27002_2022**: 8.3
- **cobit_2019**: DSS05
- **pci_dss_v4**: 
- **nist_csf_2**: PR.AA-05
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(i)
- **apra_cps_234**: 
- **mas_trm**: 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: ORP.4
- **anssi**: 
- **osfi_b13**: 
- **finma_circular**: 
- **gdpr**: 
- **dora**: 
- **bio2**: 5.15, 8.3
- **rbi_csf**: ITGRCA.19
- **fisc**: FISC.T2
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.4.2
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bom_ctrm**: 3.3
- **cbe_csf**: CTO-1
- **cbn_csf**: Part3.2
- **sa_js2**: JS2-7.1
- **bot_cyber**: 
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.15(b), II.C.7(b)
- **hipaa_sr**: §164.308(a)(4)(i), §164.308(a)(4)(ii)(B), §164.312(a)(1)
- **iosco_cyber**: PROT-1
- **sebi_cscrf**: PR.AA
- **cmmc_2**: AC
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
- **common_criteria**: CC Part 2 — FDP
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: §11.10(g)
- **fda_cyber**: SA-1
- **hitrust_csf**: 
- **iso_27799**: 9.1
- **lloyds_ms**: BP2.1, MS8.3
- **naic_ds**: 
- **nhs_dspt**: NDG-4.1, NDG-4.4
- **pra_ss1_23**: P-IT.1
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
- **owasp_agentic_top10_2026**: ASI02, ASI03
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: LLM01, LLM03
- **bsi_grundschutz_pp**: 
- **bsi_c5**: PSS-09

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
