# PT-03 · Personally Identifiable Information Processing Purposes

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/PT-03-personally-identifiable-information-processing-purposes.json)

## Requisito original (inglés)

a. Identify and document the [Assignment: organization-defined purpose(s)] for processing personally identifiable information;
b. Describe the purpose(s) in the public privacy notices and policies of the organization;
c. Restrict the [Assignment: organization-defined processing] of personally identifiable information to only that which is compatible with the identified purpose(s); and
d. Monitor changes in processing personally identifiable information and implement [Assignment: organization-defined mechanisms] to ensure that any changes are made in accordance with [Assignment: organization-defined requirements].

## Orientación complementaria

Identifying and documenting the purpose for processing provides organizations with a basis for understanding why personally identifiable information may be processed. The term "process" includes every step of the information life cycle, including creation, collection, use, processing, storage, maintenance, dissemination, disclosure, and disposal. Identifying and documenting the purpose of processing is a prerequisite to enabling owners and operators of the system and individuals whose information is processed by the system to understand how the information will be processed. This enables individuals to make informed decisions about their engagement with information systems and organizations and to manage their privacy interests. Once the specific processing purpose has been identified, the purpose is described in the organization’s privacy notices, policies, and any related privacy compliance documentation, including privacy impact assessments, system of records notices, [PRIVACT] statements, computer matching notices, and other applicable Federal Register notices.

Organizations take steps to help ensure that personally identifiable information is processed only for identified purposes, including training organizational personnel and monitoring and auditing organizational processing of personally identifiable information.

Organizations monitor for changes in personally identifiable information processing. Organizational personnel consult with the senior agency official for privacy and legal counsel to ensure that any new purposes that arise from changes in processing are compatible with the purpose for which the information was collected, or if the new purpose is not compatible, implement mechanisms in accordance with defined requirements to allow for the new processing, if appropriate. Mechanisms may include obtaining consent from individuals, revising privacy policies, or other measures to manage privacy risks that arise from changes in personally identifiable information processing purposes.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **PT-03(01) Data Tagging**: Attach data tags containing the following purposes to [Assignment: organization-defined elements of personally identifiable information]: [Assignment: organization-defined processing purposes].
- **PT-03(02) Automation**: Track processing purposes of personally identifiable information using [Assignment: organization-defined automated mechanisms].

## Patrones que referencian este control

- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.34
- **iso_27002_2022**: 5.34
- **cobit_2019**: APO14
- **pci_dss_v4**: 
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: CC6.1, P1.1, P2.1, P3.1, P4.1, P6.1
- **finos_ccc**: 
- **iso_42001_2023**: A.5.4, A.9.4
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: CON.2
- **anssi**: Hygiene.8, SecNumCloud.19.3
- **osfi_b13**: B-13.1.3
- **finma_circular**: IV.D(78), IV.D(79), IV.D(80)
- **gdpr**: Art.5(1)(b), Art.6(4), Art.9(1), Art.9(2)
- **dora**: 
- **bio2**: 5.34
- **rbi_csf**: Annex1.15
- **fisc**: 
- **lgpd_bcb**: LGPD.Art.6, LGPD.Art.10, LGPD.Art.11, LGPD.Art.23-26
- **hkma_tme1**: 4.4
- **mlps_2**: 8.1.4.11
- **dnb_good_practice**: 
- **cra**: CRA.I.2g
- **swift_cscf**: 
- **cbb_tm**: TM-9
- **cbuae**: CR-5
- **nca_ecc**: 2-7
- **bom_ctrm**: 3.10
- **cbe_csf**: CTO-2
- **cbn_csf**: Part3.4, Part7.1
- **popia**: s13, s15, s26-27
- **sa_js2**: JS2-8.2
- **bcbs_239**: Principle 4
- **bot_cyber**: 
- **ecb_croe**: CROE.2.3.3
- **ffiec_is**: II.C.16
- **iosco_cyber**: PROT-3
- **nydfs_500**: 500.13, 500.18
- **sebi_cscrf**: PR.DS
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
- **tiber_eu**: TIBER.CONF
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FPR
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 06.a, 13.a, 13.c
- **iso_27799**: 18.2, 5.3, 8.2
- **lloyds_ms**: MS7.1, MS8.7
- **naic_ds**: 3, 4-asset, 8
- **nhs_dspt**: NDG-1.1, NDG-5.4
- **pra_ss1_23**: 
- **solvency_ii**: Art.49(3)
- **owasp_masvs_v2**: MASVS-PRIVACY-1, MASVS-PRIVACY-3, MASVS-PRIVACY-4
- **csa_ccm_v4**: DSP-03, DSP-08, DSP-12, DSP-15
- **csa_aicm**: DSP-03, DSP-08, DSP-12, DSP-15, DSP-20, DSP-24, MDS-09
- **ccss_v9**: 
- **mica**: Art.62(9), Art.98(1)
- **basel_sco60**: 
- **bssc**: GSP-09
- **sec_custody_digital**: 
- **dpdpa**: Act.4, Act.5(1), Act.5(2), Act.6(1), Act.7, Rules.3, Rules.Sch2
- **nist_ai_rmf_1**: MAP 1.1
- **eu_ai_act**: Art.4a, Art.5, Art.10(1)-(2)
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: 
- **bsi_c5**: OPS-11

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
