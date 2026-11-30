# SC-16 · Transmission of Security and Privacy Attributes

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-16.json)

## Requisito original (inglés)

Associate [Assignment: organization-defined security and privacy attributes] with information exchanged between systems and between system components.

## Orientación complementaria

Security and privacy attributes can be explicitly or implicitly associated with the information contained in organizational systems or system components. Attributes are abstractions that represent the basic properties or characteristics of an entity with respect to protecting information or the management of personally identifiable information. Attributes are typically associated with internal data structures, including records, buffers, and files within the system. Security and privacy attributes are used to implement access control and information flow control policies; reflect special dissemination, management, or distribution instructions, including permitted uses of personally identifiable information; or support other aspects of the information security and privacy policies. Privacy attributes may be used independently or in conjunction with security attributes.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **SC-16(01) Integrity Verification**: Verify the integrity of transmitted security and privacy attributes.
- **SC-16(02) Anti-spoofing Mechanisms**: Implement anti-spoofing mechanisms to prevent adversaries from falsifying the security attributes indicating the successful application of the security process.
- **SC-16(03) Cryptographic Binding**: Implement [Assignment: organization-defined mechanisms or techniques] to bind security and privacy attributes to transmitted information.

## Patrones que referencian este control



## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: PR.DS-02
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
- **anssi**: Hygiene.24, RGS.2.2, SecNumCloud.14.2
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.C(63)
- **gdpr**: Art.32(1)(a)
- **dora**: Art.9(3)
- **bio2**: 
- **rbi_csf**: 
- **fisc**: FISC.T12
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: DNB.18.5, DNB.2.2
- **cra**: CRA.I.2f
- **swift_cscf**: 
- **qatar_nia**: CS
- **sa_js2**: JS2-6.1
- **bcbs_239**: Principle 3, Principle 7
- **cpmi_pfmi**: PFMI.P22
- **ffiec_is**: II.C.5
- **iosco_cyber**: PROT-3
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
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 07.b
- **iso_27799**: 
- **lloyds_ms**: BP2.2, MS6.1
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
- **eu_ai_act**: Art.50(2)
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI07
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: 
- **bot_cyber**: 
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
