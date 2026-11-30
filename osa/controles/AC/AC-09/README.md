# AC-09 · Previous Logon Notification

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AC-09.json)

## Requisito original (inglés)

Notify the user, upon successful logon to the system, of the date and time of the last logon.

## Orientación complementaria

Previous logon notification is applicable to system access via human user interfaces and access to systems that occurs in other types of architectures. Information about the last successful logon allows the user to recognize if the date and time provided is not consistent with the user’s last access.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **AC-09(01) Unsuccessful Logons**: Notify the user, upon successful logon, of the number of unsuccessful logon attempts since the last successful logon.
- **AC-09(02) Successful and Unsuccessful Logons**: Notify the user, upon successful logon, of the number of [Selection (one): successful logons; unsuccessful logon attempts; both] during [Assignment: organization-defined time period].
- **AC-09(03) Notification of Account Changes**: Notify the user, upon successful logon, of changes to [Assignment: organization-defined security-related characteristics or parameters of the user’s account] during [Assignment: organization-defined time period].
- **AC-09(04) Additional Logon Information**: Notify the user, upon successful logon, of the following additional information: [Assignment: organization-defined additional information].

## Patrones que referencian este control

- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.5
- **iso_27002_2022**: 8.5
- **cobit_2019**: DSS05
- **pci_dss_v4**: 
- **nist_csf_2**: DE.CM-09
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
- **anssi**: Hygiene.29, SecNumCloud.13.7
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59)
- **gdpr**: Art.32(1)(d), Art.5(1)(f)
- **dora**: Art.10(1)
- **bio2**: 
- **rbi_csf**: 
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 4.2, 4.4
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bom_ctrm**: 3.3
- **bot_cyber**: 
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.15
- **iosco_cyber**: PROT-1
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
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 01.c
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
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: KONF.11.6, DEV.4.1
- **bsi_c5**: IAM-09, PSS-07

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
