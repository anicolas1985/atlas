# SC-21 · Secure Name/Address Resolution Service (Recursive or Caching Resolver)

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-21.json)

## Requisito original (inglés)

Request and perform data origin authentication and data integrity verification on the name/address resolution responses the system receives from authoritative sources.

## Orientación complementaria

Each client of name resolution services either performs this validation on its own or has authenticated channels to trusted validation providers. Systems that provide name and address resolution services for local clients include recursive resolving or caching domain name system (DNS) servers. DNS client resolvers either perform validation of DNSSEC signatures, or clients use authenticated channels to recursive resolvers that perform such validations. Systems that use technologies other than the DNS to map between host and service names and network addresses provide some other means to enable clients to verify the authenticity and integrity of response data.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SC-21(01) Data Origin and Integrity**: 

## Patrones que referencian este control

- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: 
- **cis_controls_v8**: CIS 4.9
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
- **anssi**: Hygiene.23, SecNumCloud.14.1
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.A(28), IV.C(62)
- **gdpr**: Art.32(1)(a)
- **dora**: Art.9(4)(a)
- **bio2**: 
- **rbi_csf**: Annex1.4
- **fisc**: FISC.T3
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: DNB.18.4
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-8
- **cbuae**: CR-7
- **nca_ecc**: 2-5
- **qatar_nia**: CS
- **sama_csf**: 3.3
- **uae_ia**: T8
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.2
- **cbe_csf**: CTO-6
- **cbn_csf**: Part3.3
- **sa_js2**: JS2-7.2
- **bot_cyber**: 
- **ecb_croe**: CROE.2.3.5
- **ffiec_is**: II.C.6
- **sebi_cscrf**: PR.NS
- **cmmc_2**: SC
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
- **hitrust_csf**: 09.e
- **iso_27799**: 
- **lloyds_ms**: MS8.9
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.6
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: NOS-04
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: KONF.4.2, KONF.12.14, KONF.13.10, KONF.14.2
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
