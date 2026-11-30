# AU-07 · Audit Record Reduction and Report Generation

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AU-07.json)

## Requisito original (inglés)

Provide and implement an audit record reduction and report generation capability that:
a. Supports on-demand audit record review, analysis, and reporting requirements and after-the-fact investigations of incidents; and
b. Does not alter the original content or time ordering of audit records.

## Orientación complementaria

Audit record reduction is a process that manipulates collected audit log information and organizes it into a summary format that is more meaningful to analysts. Audit record reduction and report generation capabilities do not always emanate from the same system or from the same organizational entities that conduct audit logging activities. The audit record reduction capability includes modern data mining techniques with advanced data filters to identify anomalous behavior in audit records. The report generation capability provided by the system can generate customizable reports. Time ordering of audit records can be an issue if the granularity of the timestamp in the record is insufficient.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **AU-07(01) Automatic Processing**: Provide and implement the capability to process, sort, and search audit records for events of interest based on the following content: [Assignment: organization-defined fields within audit records].
- **AU-07(02) Automatic Sort and Search**: 

## Patrones que referencian este control

- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 10.4.1.1
- **nist_csf_2**: PR.PS-04, RS.AN-03, RS.AN-06, RS.AN-07
- **cis_controls_v8**: 
- **soc2_tsc**: CC7.2
- **finos_ccc**: 
- **iso_42001_2023**: A.6.2.8
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.5
- **anssi**: Hygiene.29, SecNumCloud.13.7
- **osfi_b13**: B-13.3.3
- **finma_circular**: IV.C(66), IV.C(67)
- **gdpr**: Art.30(1), Art.5(2)
- **dora**: Art.10(1)
- **bio2**: 8.15
- **rbi_csf**: Annex1.16
- **fisc**: FISC.O11
- **lgpd_bcb**: BCB.Art.20
- **hkma_tme1**: 
- **mlps_2**: 8.1.5.2
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-12
- **cbuae**: CR-3
- **nca_ecc**: 2-12
- **qatar_nia**: IM, OS
- **uae_ia**: T7
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 4.2
- **cbe_csf**: CD-1
- **cbn_csf**: Part3.5
- **sa_js2**: JS2-7.3
- **bcbs_239**: Principle 7, Principle 9
- **bot_cyber**: 
- **cpmi_pfmi**: CG.DE
- **ecb_croe**: CROE.2.4
- **ffiec_is**: III.B, IV.A.4
- **hipaa_sr**: §164.308(a)(1)(ii)(D), §164.312(b)
- **iosco_cyber**: DET-1
- **nydfs_500**: 500.6
- **sebi_cscrf**: DE.AU
- **cmmc_2**: AU
- **nerc_cip**: CIP-005-7, CIP-007-6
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
- **isae_3402**: Clause 10
- **fca_sysc_13**: SYSC 13.7.5
- **fda_21_cfr_11**: §11.10(e)
- **fda_cyber**: 
- **hitrust_csf**: 09.g
- **iso_27799**: 12.4
- **lloyds_ms**: MS8.12
- **naic_ds**: 4-audit, 5
- **nhs_dspt**: 
- **pra_ss1_23**: P-IT.2
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: SEC-CD-15
- **dpdpa**: Rules.6(1)(c)
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.21
- **nist_800_171_r3**: 03.03.06
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: C1.a, C1.b, D2.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: 
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
