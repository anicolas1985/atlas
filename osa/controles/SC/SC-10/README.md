# SC-10 · Network Disconnect

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-10.json)

## Requisito original (inglés)

Terminate the network connection associated with a communications session at the end of the session or after [Assignment: organization-defined time period] of inactivity.

## Orientación complementaria

Network disconnect applies to internal and external networks. Terminating network connections associated with specific communications sessions includes de-allocating TCP/IP address or port pairs at the operating system level and de-allocating the networking assignments at the application level if multiple application sessions are using a single operating system-level network connection. Periods of inactivity may be established by organizations and include time periods by type of network access or for specific network accesses.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control


## Patrones que referencian este control

- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.20
- **iso_27002_2022**: 8.20
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: 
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
- **anssi**: Hygiene.12, SecNumCloud.10.6
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.C(61)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.9(4)(c)
- **bio2**: 
- **rbi_csf**: ITGRCA.20
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-8
- **nca_ecc**: 2-5
- **qatar_nia**: CS
- **sama_csf**: 3.8
- **uae_ia**: T8
- **bcbs_239**: Principle 5
- **bot_cyber**: 
- **ffiec_is**: II.C.15(c), II.C.6, II.C.9
- **hipaa_sr**: §164.312(a)(2)(iii)
- **cmmc_2**: SC
- **nerc_cip**: 
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 5.8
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
- **common_criteria**: CC Part 2 — FRU/FTA/FTP
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: §11.200(a)(1)(i)
- **fda_cyber**: 
- **hitrust_csf**: 01.b
- **iso_27799**: 9.5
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
- **nist_800_171_r3**: 03.13.09
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: KONF.14.5
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
