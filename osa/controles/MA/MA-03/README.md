# MA-03 · Maintenance Tools

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/MA-03.json)

## Requisito original (inglés)

a. Approve, control, and monitor the use of system maintenance tools; and
b. Review previously approved system maintenance tools [Assignment: organization-defined frequency].

## Orientación complementaria

Approving, controlling, monitoring, and reviewing maintenance tools address security-related issues associated with maintenance tools that are not within system authorization boundaries and are used specifically for diagnostic and repair actions on organizational systems. Organizations have flexibility in determining roles for the approval of maintenance tools and how that approval is documented. A periodic review of maintenance tools facilitates the withdrawal of approval for outdated, unsupported, irrelevant, or no-longer-used tools. Maintenance tools can include hardware, software, and firmware items and may be pre-installed, brought in with maintenance personnel on media, cloud-based, or downloaded from a website. Such tools can be vehicles for transporting malicious code, either intentionally or unintentionally, into a facility and subsequently into systems. Maintenance tools can include hardware and software diagnostic test equipment and packet sniffers. The hardware and software components that support maintenance and are a part of the system (including the software implementing utilities such as "ping,""ls,""ipconfig," or the hardware and software implementing the monitoring port of an Ethernet switch) are not addressed by maintenance tools.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **MA-03(01) Inspect Tools**: Inspect the maintenance tools used by maintenance personnel for improper or unauthorized modifications.
- **MA-03(02) Inspect Media**: Check media containing diagnostic and test programs for malicious code before the media are used in the system.
- **MA-03(03) Prevent Unauthorized Removal**: Prevent the removal of maintenance equipment containing organizational information by:
a. Verifying that there is no organizational information contained on the equipment;
b. Sanitizing or destroying the equipment;
c. Retaining the equipment within the facility; or
d. Obtaining an exemption from [Assignment: organization-defined personnel or roles] explicitly authorizing removal of the equipment from the facility.
- **MA-03(04) Restricted Tool Use**: Restrict the use of maintenance tools to authorized personnel only.
- **MA-03(05) Execution with Privilege**: Monitor the use of maintenance tools that execute with increased privilege.
- **MA-03(06) Software Updates and Patches**: Inspect maintenance tools to ensure the latest software updates and patches are installed.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.10
- **iso_27002_2022**: 8.10
- **cobit_2019**: DSS01
- **pci_dss_v4**: 
- **nist_csf_2**: PR.PS-02
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: 
- **iso_42001_2023**: A.4.4
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.20, Hygiene.34, SecNumCloud.13.4
- **osfi_b13**: B-13.2.3
- **finma_circular**: IV.A(28), IV.A(29)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.7(1), Art.9(4)(e)
- **bio2**: 7.13
- **rbi_csf**: 
- **fisc**: FISC.F3
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.10.2
- **dnb_good_practice**: DNB.18.2
- **cra**: 
- **swift_cscf**: 
- **cbe_csf**: CTO-10
- **cbn_csf**: Part3.3
- **bot_cyber**: 
- **hipaa_sr**: §164.310(a)(2)(iv)
- **sebi_cscrf**: PR.MA
- **cmmc_2**: MA
- **nerc_cip**: CIP-003-9, CIP-007-6, CIP-010-4, CIP-011-3
- **nrc_73_54**: RG5.71-B-MA
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: K
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.7.2
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 
- **iso_27799**: 
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.8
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
- **nist_800_171_r3**: 03.07.04
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: 
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
