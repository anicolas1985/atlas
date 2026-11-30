# AU-10 · Non-repudiation

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AU-10.json)

## Requisito original (inglés)

Provide irrefutable evidence that an individual (or process acting on behalf of an individual) has performed [Assignment: organization-defined actions to be covered by non-repudiation].

## Orientación complementaria

Types of individual actions covered by non-repudiation include creating information, sending and receiving messages, and approving information. Non-repudiation protects against claims by authors of not having authored certain documents, senders of not having transmitted messages, receivers of not having received messages, and signatories of not having signed documents. Non-repudiation services can be used to determine if information originated from an individual or if an individual took specific actions (e.g., sending an email, signing a contract, approving a procurement request, or receiving specific information). Organizations obtain non-repudiation services by employing various techniques or mechanisms, including digital signatures and digital message receipts.

## Baselines

Bajo: False · Moderado: False · Alto: True

## Mejoras de control

- **AU-10(01) Association of Identities**: a. Bind the identity of the information producer with the information to [Assignment: organization-defined strength of binding]; and
b. Provide the means for authorized individuals to determine the identity of the producer of the information.
- **AU-10(02) Validate Binding of Information Producer Identity**: a. Validate the binding of the information producer identity to the information at [Assignment: organization-defined frequency]; and
b. Perform [Assignment: organization-defined actions] in the event of a validation error.
- **AU-10(03) Chain of Custody**: Maintain reviewer or releaser credentials within the established chain of custody for information reviewed or released.
- **AU-10(04) Validate Binding of Information Reviewer Identity**: a. Validate the binding of the information reviewer identity to the information at the transfer or release points prior to release or transfer between [Assignment: organization-defined security domains]; and
b. Perform [Assignment: organization-defined actions] in the event of a validation error.
- **AU-10(05) Digital Signatures**: 

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.28
- **iso_27002_2022**: 5.28
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: 
- **iso_42001_2023**: A.7.5
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.5
- **anssi**: Hygiene.29, RGS.2.1, SecNumCloud.13.7
- **osfi_b13**: B-13.3.3
- **finma_circular**: IV.C(66), IV.C(67)
- **gdpr**: Art.5(2)
- **dora**: Art.10(1)
- **bio2**: 
- **rbi_csf**: Annex1.22, ITGRCA.15
- **fisc**: FISC.T11, FISC.T12, FISC.O11
- **lgpd_bcb**: LGPD.Art.42-45
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: CRA.I.2f
- **swift_cscf**: 
- **cbb_tm**: TM-12
- **cbuae**: CR-3
- **nca_ecc**: 2-12
- **qatar_nia**: OS
- **uae_ia**: T7
- **bom_ctrm**: 4.2
- **bcbs_239**: Principle 3, Principle 7
- **hipaa_sr**: §164.312(c)(2), §164.312(e)(2)(i)
- **iosco_cyber**: DET-1
- **sebi_cscrf**: DE.AU, RS.AN
- **cmmc_2**: AU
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
- **common_criteria**: CC Part 2 — FAU
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: §11.10(e), §11.30, §11.50, §11.70
- **fda_cyber**: 
- **hitrust_csf**: 
- **iso_27799**: 
- **lloyds_ms**: MS5.1, MS8.12
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: P3.2, P4.4, P-IT.2
- **solvency_ii**: Pillar3-Reporting
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: IAM-12
- **csa_aicm**: IAM-12
- **ccss_v9**: 1.01.7, 1.04.5, 1.05.1, 1.05.2, 2.02.2, 2.02.3, 2.04.2
- **mica**: 
- **basel_sco60**: SCO60.11, SCO60.55, SCO60.62, SCO60.63, SCO60.66, SCO60.70, SCO60.71, SCO60.73, SCO60.82
- **bssc**: TIS-05, KMS-08
- **sec_custody_digital**: SEC-CD-05, SEC-CD-15, SEC-CD-16
- **dpdpa**: Act.6(10)
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.50(2)
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI06, ASI07, ASI08, ASI09, ASI10
- **ncsc_caf**: C1.b
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ASST.4.4, TEST.4.2, DET.3.6, KONF.12.13, KONF.13.2, KONF.13.3, KONF.13.4
- **bot_cyber**: 
- **bsi_c5**: OPS-15

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
