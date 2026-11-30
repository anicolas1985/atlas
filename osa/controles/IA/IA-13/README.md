# IA-13 · Identity Providers and Authorization Servers

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IA-13-identity-providers-and-authorization-servers.json)

## Requisito original (inglés)

Employ identity providers and authorization servers to manage user, device, and non-person entity (NPE) identities, attributes, and access rights supporting authentication and authorization decisions in accordance with [Assignment: organization-defined identification and authentication policy] using [Assignment: organization-defined mechanisms].

## Orientación complementaria

Identity providers, both internal and external to the organization, manage the user, device, and NPE authenticators and issue statements, often called identity assertions, attesting to identities of other systems or systems components. Authorization servers create and issue access tokens to identified and authenticated users and devices that can be used to gain access to system or information resources. For example, single sign-on (SSO) provides identity provider and authorization server functions. Authenticator management (to include credential management) is covered by IA-05.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **IA-13(01) Protection of Cryptographic Keys**: Cryptographic keys that protect access tokens are generated, managed, and protected from disclosure and misuse.
- **IA-13(02) Verification of Identity Assertions and Access Tokens**: The source and integrity of identity assertions and access tokens are verified before granting access to system and information resources.
- **IA-13(03) Token Management**: In accordance with [Assignment: organization-defined identification and authentication policy], assertions and access tokens are:
a. generated;
b. issued;
c. refreshed;
d. revoked;
e. time-restricted; and
f. audience-restricted.

## Patrones que referencian este control

- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: PR.AA-04, PR.AA-05
- **cis_controls_v8**: CIS 5.6, CIS 6.7, CIS 12.5, CIS 16.11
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
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: 
- **cbuae**: 
- **nca_ecc**: 
- **qatar_nia**: 
- **sama_csf**: 
- **uae_ia**: 
- **bog_cisd**: 
- **bom_ctrm**: 
- **cbe_csf**: 
- **cbn_csf**: 
- **popia**: 
- **sa_js2**: 
- **bcbs_239**: 
- **bot_cyber**: 
- **cpmi_pfmi**: 
- **ecb_croe**: 
- **ffiec_is**: 
- **hipaa_sr**: 
- **iosco_cyber**: 
- **nydfs_500**: 
- **sebi_cscrf**: 
- **cmmc_2**: 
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
- **hitrust_csf**: 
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
- **owasp_agentic_top10_2026**: ASI02, ASI03
- **ncsc_caf**: B2.d
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BER.3.1, BER.3.7, KONF.4.1
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
