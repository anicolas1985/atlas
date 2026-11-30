# SC-23 · Session Authenticity

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-23.json)

## Requisito original (inglés)

Protect the authenticity of communications sessions.

## Orientación complementaria

Protecting session authenticity addresses communications protection at the session level, not at the packet level. Such protection establishes grounds for confidence at both ends of communications sessions in the ongoing identities of other parties and the validity of transmitted information. Authenticity protection includes protecting against "man-in-the-middle" attacks, session hijacking, and the insertion of false information into sessions.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **SC-23(01) Invalidate Session Identifiers at Logout**: Invalidate session identifiers upon user logout or other session termination.
- **SC-23(02) User-initiated Logouts and Message Displays**: 
- **SC-23(03) Unique System-generated Session Identifiers**: Generate a unique session identifier for each session with [Assignment: organization-defined randomness requirements] and recognize only session identifiers that are system-generated.
- **SC-23(04) Unique Session Identifiers with Randomization**: 
- **SC-23(05) Allowed Certificate Authorities**: Only allow the use of [Assignment: organization-defined certificate authorities] for verification of the establishment of protected sessions.

## Patrones que referencian este control

- [SP-005 · Consumo interno de servicios SOA](../../../patrones/SP-005/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: CCC-C01
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 14
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.12, Hygiene.24, SecNumCloud.10.5
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.C(63)
- **gdpr**: Art.32(1)(a), Art.32(1)(b)
- **dora**: Art.9(3)
- **bio2**: 
- **rbi_csf**: Annex1.9, ITGRCA.20
- **fisc**: FISC.T8, FISC.T12
- **lgpd_bcb**: BCB.PIX, BCB.OpenFinance
- **hkma_tme1**: 5.3
- **mlps_2**: 
- **dnb_good_practice**: DNB.18.4
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-8
- **nca_ecc**: 2-5
- **qatar_nia**: CS
- **sama_csf**: 3.8
- **uae_ia**: T8
- **bog_cisd**: CISD-IX
- **bom_ctrm**: 3.13
- **cbe_csf**: CTO-5
- **cbn_csf**: Part5.2
- **bot_cyber**: 
- **cpmi_pfmi**: PFMI.P22
- **ffiec_is**: II.C.13(b), II.C.16, II.C.6, II.C.9
- **hipaa_sr**: §164.312(e)(1)
- **nydfs_500**: 500.12
- **cmmc_2**: SC
- **nerc_cip**: CIP-012-2
- **nrc_73_54**: RG5.71-A-SC
- **tsa_psd**: 
- **ieee_1686**: 5.5, 5.8
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: Sec 5.6
- **pci_pts**: E
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 3
- **common_criteria**: CC Part 2 — FRU/FTA/FTP
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: §11.30, §11.300(d)
- **fda_cyber**: SA-2
- **hitrust_csf**: 01.b
- **iso_27799**: 9.5, H.5
- **lloyds_ms**: BP2.1
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: 
- **solvency_ii**: 
- **owasp_masvs_v2**: MASVS-AUTH-1, MASVS-AUTH-3, MASVS-NETWORK-1, MASVS-NETWORK-2
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: GSP-13
- **sec_custody_digital**: SEC-CD-03
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.13.15
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI07
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ARCH.4.3, KONF.11.4, KONF.12.10, KONF.13.10, KONF.13.11, DEV.3.1
- **bsi_c5**: CRY-04, PSS-06

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
