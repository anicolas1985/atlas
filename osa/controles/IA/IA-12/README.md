# IA-12 · Identity Proofing

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IA-12.json)

## Requisito original (inglés)

a. Identity proof users that require accounts for logical access to systems based on appropriate identity assurance level requirements as specified in applicable standards and guidelines;
b. Resolve user identities to a unique individual; and
c. Collect, validate, and verify identity evidence.

## Orientación complementaria

Identity proofing is the process of collecting, validating, and verifying a user’s identity information for the purposes of establishing credentials for accessing a system. Identity proofing is intended to mitigate threats to the registration of users and the establishment of their accounts. Standards and guidelines specifying identity assurance levels for identity proofing include [SP 800-63-3] and [SP 800-63A]. Organizations may be subject to laws, executive orders, directives, regulations, or policies that address the collection of identity evidence. Organizational personnel consult with the senior agency official for privacy and legal counsel regarding such requirements.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **IA-12(01) Supervisor Authorization**: Require that the registration process to receive an account for logical access includes supervisor or sponsor authorization.
- **IA-12(02) Identity Evidence**: Require evidence of individual identification be presented to the registration authority.
- **IA-12(03) Identity Evidence Validation and Verification**: Require that the presented identity evidence be validated and verified through [Assignment: organizational defined methods of validation and verification].
- **IA-12(04) In-person Validation and Verification**: Require that the validation and verification of identity evidence be conducted in person before a designated registration authority.
- **IA-12(05) Address Confirmation**: Require that a [Selection (one): registration code; notice of proofing] be delivered through an out-of-band channel to verify the users address (physical or digital) of record.
- **IA-12(06) Accept Externally-proofed Identities**: Accept externally-proofed identities at [Assignment: organization-defined identity assurance level].

## Patrones que referencian este control

- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: DSS05
- **pci_dss_v4**: 
- **nist_csf_2**: PR.AA-02
- **cis_controls_v8**: 
- **soc2_tsc**: CC6.2
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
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
- **bio2**: 5.16
- **rbi_csf**: Annex1.8, Annex1.9, ITGRCA.19
- **fisc**: FISC.T2
- **lgpd_bcb**: 
- **hkma_tme1**: 4.1, 6.2
- **mlps_2**: 
- **dnb_good_practice**: DNB.17.1
- **cra**: CRA.I.2d
- **swift_cscf**: 
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-IX
- **bom_ctrm**: 3.3
- **cbe_csf**: CTO-1
- **cbn_csf**: Part3.2
- **sa_js2**: JS2-7.1
- **bot_cyber**: 
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.15, II.C.7(b)
- **hipaa_sr**: §164.312(d)
- **iosco_cyber**: PROT-1
- **sebi_cscrf**: PR.AA
- **cmmc_2**: IA
- **nerc_cip**: CIP-004-7
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: ACCESS
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FIA
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: §11.100(b), §11.200(a)(3)
- **fda_cyber**: SA-1
- **hitrust_csf**: 
- **iso_27799**: 9.3
- **lloyds_ms**: BP2.1, MS8.3
- **naic_ds**: 
- **nhs_dspt**: NDG-4.3
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.4
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 1.03.5, 1.04.4
- **mica**: 
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: Act.9(1), Rules.10, Rules.11
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B2.a, B2.d
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BER.2.1, BER.5.1, BER.5.13
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
