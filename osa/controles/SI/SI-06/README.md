# SI-06 · Security and Privacy Function Verification

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SI-06.json)

## Requisito original (inglés)

a. Verify the correct operation of [Assignment: organization-defined security and privacy functions];
b. Perform the verification of the functions specified in SI-06a [Selection (one or more): [Assignment: organization-defined system transitional states]; upon command by user with appropriate privilege; [Assignment: organization-defined frequency]];
c. Alert [Assignment: organization-defined personnel or roles] to failed security and privacy verification tests; and
d. [Selection (one or more): Shut the system down; Restart the system; [Assignment: organization-defined alternative action(s)]] when anomalies are discovered.

## Orientación complementaria

Transitional states for systems include system startup, restart, shutdown, and abort. System notifications include hardware indicator lights, electronic alerts to system administrators, and messages to local computer consoles. In contrast to security function verification, privacy function verification ensures that privacy functions operate as expected and are approved by the senior agency official for privacy or that privacy attributes are applied or used as expected.

## Baselines

Bajo: False · Moderado: False · Alto: True

## Mejoras de control

- **SI-06(01) Notification of Failed Security Tests**: 
- **SI-06(02) Automation Support for Distributed Testing**: Implement automated mechanisms to support the management of distributed security and privacy function testing.
- **SI-06(03) Report Verification Results**: Report the results of security and privacy function verification to [Assignment: organization-defined personnel or roles].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 10.7.2
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: 
- **iso_42001_2023**: A.6.2.4
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.31, SecNumCloud.13.6
- **osfi_b13**: B-13.3.3, B-13.3.5
- **finma_circular**: IV.D(75), IV.D(76)
- **gdpr**: Art.32(1)(d), Art.5(1)(d)
- **dora**: Art.10(1), Art.10(2)
- **bio2**: 
- **rbi_csf**: 
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: CRA.II.3
- **swift_cscf**: 
- **popia**: s16
- **bcbs_239**: Principle 3, Principle 7
- **bot_cyber**: 
- **cpmi_pfmi**: CG.TE
- **ecb_croe**: CROE.2.6.1
- **iosco_cyber**: DET-2, DET-4, TEST-3
- **cmmc_2**: SI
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
- **fips_140**: FIPS 140-3 §7.10
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FPT
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.7.1, SYSC 13.7.5
- **fda_21_cfr_11**: §11.10(a), §11.300(e)
- **fda_cyber**: SA-5
- **hitrust_csf**: 10.d
- **iso_27799**: 
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: P3.2, P4.3, P5.2
- **solvency_ii**: 
- **owasp_masvs_v2**: MASVS-RESILIENCE-1
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: SCO60.14, SCO60.21, SCO60.52
- **bssc**: 
- **sec_custody_digital**: SEC-CD-13
- **dpdpa**: Rules.6(1)(g)
- **nist_ai_rmf_1**: MANAGE 2.4
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: A2.c
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: TEST.5.4, DET.4.1, DET.4.3, KONF.7.7
- **bsi_c5**: OPS-17

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
