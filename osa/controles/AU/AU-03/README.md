# AU-03 · Content of Audit Records

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AU-03.json)

## Requisito original (inglés)

Ensure that audit records contain information that establishes the following:
a. What type of event occurred;
b. When the event occurred;
c. Where the event occurred;
d. Source of the event;
e. Outcome of the event; and
f. Identity of any individuals, subjects, or objects/entities associated with the event.

## Orientación complementaria

Audit record content that may be necessary to support the auditing function includes event descriptions (item a), time stamps (item b), source and destination addresses (item c), user or process identifiers (items d and f), success or fail indications (item e), and filenames involved (items a, c, e, and f) . Event outcomes include indicators of event success or failure and event-specific results, such as the system security and privacy posture after the event occurred. Organizations consider how audit records can reveal information about individuals that may give rise to privacy risks and how best to mitigate such risks. For example, there is the potential to reveal personally identifiable information in the audit trail, especially if the trail records inputs or is based on patterns or time of usage.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **AU-03(01) Additional Audit Information**: Generate audit records containing the following additional information: [Assignment: organization-defined additional information].
- **AU-03(02) Centralized Management of Planned Audit Record Content**: 
- **AU-03(03) Limit Personally Identifiable Information Elements**: Limit personally identifiable information contained in audit records to the following elements identified in the privacy risk assessment: [Assignment: organization-defined elements].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.28, A.8.15
- **iso_27002_2022**: 5.28, 8.15
- **cobit_2019**: DSS06
- **pci_dss_v4**: 10.2.2
- **nist_csf_2**: PR.PS-04
- **cis_controls_v8**: CIS 8.5
- **soc2_tsc**: PI1.2
- **finos_ccc**: CCC-C04, CCC-C17
- **iso_42001_2023**: A.6.2.8
- **iec_62443**: 3-3 SR 2.8
- **asd_e8**: E8-1 ML2
- **nis2**: 
- **apra_cps_234**: Para 22-23
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.5
- **anssi**: Hygiene.29, SecNumCloud.13.7
- **osfi_b13**: B-13.3.3
- **finma_circular**: IV.C(66), IV.C(67)
- **gdpr**: Art.30(1)(g), Art.33(3)(a), Art.33(3)(b), Art.7(1)
- **dora**: Art.10(1)
- **bio2**: 5.28, 8.15
- **rbi_csf**: Annex1.16, Annex1.17, ITGRCA.15
- **fisc**: FISC.O2, FISC.O11
- **lgpd_bcb**: LGPD.Art.8, LGPD.Art.42-45, BCB.Art.20
- **hkma_tme1**: 5.3
- **mlps_2**: 8.1.3.5, 8.1.4.3
- **dnb_good_practice**: 
- **cra**: CRA.I.2d, CRA.I.2l
- **swift_cscf**: SWIFT.6.4
- **cbb_tm**: TM-12
- **cbuae**: CR-3
- **nca_ecc**: 2-12
- **qatar_nia**: OS
- **uae_ia**: T7
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 3.13, 4.2
- **cbe_csf**: CD-1, CTO-5
- **cbn_csf**: Part3.5
- **sa_js2**: JS2-7.3
- **bcbs_239**: Principle 3
- **bot_cyber**: A2.6
- **cpmi_pfmi**: CG.DE, PFMI.P17
- **ecb_croe**: CROE.2.4
- **ffiec_is**: II.C.15, II.C.18, III.B
- **hipaa_sr**: §164.308(a)(1)(ii)(D), §164.312(b)
- **iosco_cyber**: DET-1
- **nydfs_500**: 500.6
- **sebi_cscrf**: DE.AU
- **cmmc_2**: AU
- **nerc_cip**: CIP-006-6, CIP-007-6, CIP-008-6
- **nrc_73_54**: RG5.71-A-AU
- **tsa_psd**: 
- **ieee_1686**: 5.2
- **ferc_cip**: 
- **doe_c2m2**: SITUATION
- **api_1164**: Sec 9
- **awia**: 
- **iaea_nss**: Sec 5.5
- **pci_pts**: L
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 8
- **common_criteria**: CC Part 2 — FAU
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.5
- **fda_21_cfr_11**: §11.10(e), §11.50
- **fda_cyber**: SA-5
- **hitrust_csf**: 09.g
- **iso_27799**: 12.4, H.4
- **lloyds_ms**: MS8.12
- **naic_ds**: 4-audit, 4B
- **nhs_dspt**: 
- **pra_ss1_23**: P3.2, P4.3, P4.4, P-IT.2
- **solvency_ii**: Pillar3-Reporting
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: LOG-07, LOG-08, LOG-11, LOG-12
- **csa_aicm**: LOG-07, LOG-08, LOG-11, LOG-12, LOG-15
- **ccss_v9**: 1.05.2, 2.04.1
- **mica**: Art.68(1)
- **basel_sco60**: SCO60.55, SCO60.62, SCO60.66, SCO60.73
- **bssc**: GSP-12
- **sec_custody_digital**: SEC-CD-04, SEC-CD-15, SEC-CD-18, SEC-CD-20
- **dpdpa**: Rules.6(1)(c)
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.12
- **nist_800_171_r3**: 03.03.02
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: C1.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BER.2.4, DET.3.1, DET.3.3, KONF.12.12
- **bsi_c5**: OPS-11, OPS-15, DEV-08, PSS-04

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
