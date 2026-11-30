# SC-39 · Process Isolation

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-39.json)

## Requisito original (inglés)

Maintain a separate execution domain for each executing system process.

## Orientación complementaria

Systems can maintain separate execution domains for each executing process by assigning each process a separate address space. Each system process has a distinct address space so that communication between processes is performed in a manner controlled through the security functions, and one process cannot modify the executing code of another process. Maintaining separate execution domains for executing processes can be achieved, for example, by implementing separate address spaces. Process isolation technologies, including sandboxing or virtualization, logically separate software and firmware from other software, firmware, and data. Process isolation helps limit the access of potentially untrusted software to other system resources. The capability to maintain separate execution domains is available in commercial operating systems that employ multi-state processor technologies.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SC-39(01) Hardware Separation**: Implement hardware separation mechanisms to facilitate process isolation.
- **SC-39(02) Separate Execution Domain Per Thread**: Maintain a separate execution domain for each thread in [Assignment: organization-defined multi-threaded processing].

## Patrones que referencian este control

- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 2.2.3
- **nist_csf_2**: PR.DS-01, PR.DS-10, PR.PS-03, PR.IR-03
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
- **bio2**: 
- **rbi_csf**: 
- **fisc**: FISC.T14
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: CRA.I.2k
- **swift_cscf**: SWIFT.1.3
- **cbb_tm**: TM-8
- **cbuae**: CR-7
- **qatar_nia**: CS
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.2
- **cbe_csf**: CTO-6
- **cbn_csf**: Part3.3
- **sa_js2**: JS2-7.2
- **bot_cyber**: 
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.5
- **ffiec_is**: II.C.15(a), II.C.2
- **iosco_cyber**: PROT-2
- **sebi_cscrf**: PR.NS
- **cmmc_2**: SC
- **nerc_cip**: 
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: Order 887
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: 
- **fips_140**: FIPS 140-3 §7.6
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 
- **iso_27799**: 
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: NDG-9.2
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
- **owasp_agentic_top10_2026**: ASI02, ASI04, ASI05, ASI10
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: LLM05, LLM07
- **bsi_grundschutz_pp**: KONF.6.1, KONF.6.14
- **bsi_c5**: OPS-31

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
