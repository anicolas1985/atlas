# IA-08 · Identification and Authentication (Non-organizational Users)

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IA-08.json)

## Requisito original (inglés)

Uniquely identify and authenticate non-organizational users or processes acting on behalf of non-organizational users.

## Orientación complementaria

Non-organizational users include system users other than organizational users explicitly covered by IA-2. Non-organizational users are uniquely identified and authenticated for accesses other than those explicitly identified and documented in AC-14. Identification and authentication of non-organizational users accessing federal systems may be required to protect federal, proprietary, or privacy-related information (with exceptions noted for national security systems). Organizations consider many factors—including security, privacy, scalability, and practicality—when balancing the need to ensure ease of use for access to federal information and systems with the need to protect and adequately mitigate risk.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **IA-08(01) Acceptance of PIV Credentials from Other Agencies**: Accept and electronically verify Personal Identity Verification-compliant credentials from other federal agencies.
- **IA-08(02) Acceptance of External Authenticators**: a. Accept only external authenticators that are NIST-compliant; and
b. Document and maintain a list of accepted external authenticators.
- **IA-08(03) Use of FICAM-approved Products**: 
- **IA-08(04) Use of Defined Profiles**: Conform to the following profiles for identity management [Assignment: organization-defined identity management profiles].
- **IA-08(05) Acceptance of PIV-I Credentials**: Accept and verify federated or PKI credentials that meet [Assignment: organization-defined policy].
- **IA-08(06) Disassociability**: Implement the following measures to disassociate user attributes or identifier assertion relationships among individuals, credential service providers, and relying parties: [Assignment: organization-defined measures].

## Patrones que referencian este control

- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.16
- **iso_27002_2022**: 5.16
- **cobit_2019**: DSS05
- **pci_dss_v4**: 8.3.10.1, 8.4.3
- **nist_csf_2**: PR.AA-01, PR.AA-03
- **cis_controls_v8**: 
- **soc2_tsc**: CC6.1, CC6.6, P5.1
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 1.1
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: ORP.4
- **anssi**: 
- **osfi_b13**: 
- **finma_circular**: 
- **gdpr**: 
- **dora**: Art.9(4)(d)
- **bio2**: 5.16, 8.5
- **rbi_csf**: Annex1.9
- **fisc**: FISC.T2
- **lgpd_bcb**: BCB.PIX, BCB.OpenFinance
- **hkma_tme1**: 4.1, 6.1, 7.2, 7.4, 7.6
- **mlps_2**: 8.1.4.1
- **dnb_good_practice**: DNB.17.1
- **cra**: CRA.I.2d
- **swift_cscf**: 
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-IX, CISD-VIII
- **bom_ctrm**: 3.13, 3.3
- **cbe_csf**: CTO-1, CTO-5
- **cbn_csf**: Part3.2, Part5.2
- **sa_js2**: JS2-7.1, JS2-8.1
- **bot_cyber**: 
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.15, II.C.15(b), II.C.15(c), II.C.16
- **hipaa_sr**: §164.310(a)(2)(iii), §164.312(a)(2)(i), §164.312(d)
- **iosco_cyber**: PROT-1
- **nydfs_500**: 500.12
- **sebi_cscrf**: PR.AA
- **cmmc_2**: IA
- **nerc_cip**: CIP-005-7, CIP-007-6
- **nrc_73_54**: RG5.71-A-AC
- **tsa_psd**: SD-2 Sec B
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: ACCESS
- **api_1164**: Sec 6
- **awia**: 
- **iaea_nss**: Sec 5.2
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 9
- **common_criteria**: CC Part 2 — FIA
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.100(a)
- **fda_cyber**: SA-1
- **hitrust_csf**: 
- **iso_27799**: H.5
- **lloyds_ms**: BP2.1, MS8.3
- **naic_ds**: 4-access
- **nhs_dspt**: NDG-4.3
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.4
- **owasp_masvs_v2**: MASVS-AUTH-1
- **csa_ccm_v4**: IAM-14
- **csa_aicm**: IAM-14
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
- **ncsc_caf**: B2.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: KONF.11.1, KONF.11.2
- **bsi_c5**: PI-01, PSS-05, PSS-07

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
