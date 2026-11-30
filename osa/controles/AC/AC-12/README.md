# AC-12 · Session Termination

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AC-12.json)

## Requisito original (inglés)

Automatically terminate a user session after [Assignment: organization-defined conditions or trigger events requiring session disconnect].

## Orientación complementaria

Session termination addresses the termination of user-initiated logical sessions (in contrast to SC-10, which addresses the termination of network connections associated with communications sessions (i.e., network disconnect)). A logical session (for local, network, and remote access) is initiated whenever a user (or process acting on behalf of a user) accesses an organizational system. Such user sessions can be terminated without terminating network sessions. Session termination ends all processes associated with a user’s logical session except for those processes that are specifically created by the user (i.e., session owner) to continue after the session is terminated. Conditions or trigger events that require automatic termination of the session include organization-defined periods of user inactivity, targeted responses to certain types of incidents, or time-of-day restrictions on system use.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **AC-12(01) User-initiated Logouts**: Provide a logout capability for user-initiated communications sessions whenever authentication is used to gain access to [Assignment: organization-defined information resources].
- **AC-12(02) Termination Message**: Display an explicit logout message to users indicating the termination of authenticated communications sessions.
- **AC-12(03) Timeout Warning Message**: Display an explicit message to users indicating that the session will end in [Assignment: organization-defined time until end of session].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-019 · Intercambio seguro de archivos](../../../patrones/SP-019/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: DSS05
- **pci_dss_v4**: 8.2.8
- **nist_csf_2**: PR.AA-03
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
- **anssi**: Hygiene.12, SecNumCloud.10.6
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.C(61)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.9(4)(c)
- **bio2**: 5.15
- **rbi_csf**: Annex1.8, ITGRCA.19
- **fisc**: FISC.T2
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.3.2, 8.1.4.10
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: SWIFT.2.6
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-VIII
- **bom_ctrm**: 3.3
- **cbe_csf**: CTO-1
- **cbn_csf**: Part3.2
- **sa_js2**: JS2-7.1
- **bot_cyber**: 
- **ecb_croe**: CROE.2.3.1
- **hipaa_sr**: §164.310(b), §164.312(a)(2)(iii)
- **iosco_cyber**: PROT-1
- **sebi_cscrf**: PR.AA
- **cmmc_2**: AC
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
- **fda_21_cfr_11**: §11.10(d), §11.200(a)(1)(i)
- **fda_cyber**: 
- **hitrust_csf**: 01.c
- **iso_27799**: 9.4
- **lloyds_ms**: MS8.3
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.4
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
- **nist_800_171_r3**: 03.01.11
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: LLM06
- **bsi_grundschutz_pp**: SENS.4.3, BER.3.12, BER.3.13, KONF.14.5
- **bsi_c5**: PSS-06

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
