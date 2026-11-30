# AU-05 · Response to Audit Logging Process Failures

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AU-05.json)

## Requisito original (inglés)

a. Alert [Assignment: organization-defined personnel or roles] within [Assignment: organization-defined time period] in the event of an audit logging process failure; and
b. Take the following additional actions: [Assignment: organization-defined additional actions].

## Orientación complementaria

Audit logging process failures include software and hardware errors, failures in audit log capturing mechanisms, and reaching or exceeding audit log storage capacity. Organization-defined actions include overwriting oldest audit records, shutting down the system, and stopping the generation of audit records. Organizations may choose to define additional actions for audit logging process failures based on the type of failure, the location of the failure, the severity of the failure, or a combination of such factors. When the audit logging process failure is related to storage, the response is carried out for the audit log storage repository (i.e., the distinct system component where the audit logs are stored), the system on which the audit logs reside, the total audit log storage capacity of the organization (i.e., all audit log storage repositories combined), or all three. Organizations may decide to take no additional actions after alerting designated roles or personnel.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **AU-05(01) Storage Capacity Warning**: Provide a warning to [Assignment: organization-defined personnel, roles, and/or locations] within [Assignment: organization-defined time period] when allocated audit log storage volume reaches [Assignment: organization-defined percentage] of repository maximum audit log storage capacity.
- **AU-05(02) Real-time Alerts**: Provide an alert within [Assignment: organization-defined real-time period] to [Assignment: organization-defined personnel, roles, and/or locations] when the following audit failure events occur: [Assignment: organization-defined audit logging failure events requiring real-time alerts].
- **AU-05(03) Configurable Traffic Volume Thresholds**: Enforce configurable network communications traffic volume thresholds reflecting limits on audit log storage capacity and [Selection: reject; delay] network traffic above those thresholds.
- **AU-05(04) Shutdown on Failure**: Invoke a [Selection (one): full system shutdown; partial system shutdown; degraded operational mode with limited mission or business functionality available] in the event of [Assignment: organization-defined audit logging failures], unless an alternate audit logging capability exists.
- **AU-05(05) Alternate Audit Logging Capability**: Provide an alternate audit logging capability in the event of a failure in primary audit logging capability that implements [Assignment: organization-defined alternate audit logging functionality].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 10.7.2
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: CC7.2
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 2.9
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.5
- **anssi**: Hygiene.29, SecNumCloud.13.7
- **osfi_b13**: B-13.3.3
- **finma_circular**: IV.A(41), IV.C(66), IV.C(67)
- **gdpr**: Art.32(1)(b), Art.32(1)(d)
- **dora**: Art.10(1), Art.10(2)
- **bio2**: 8.15
- **rbi_csf**: Annex1.16
- **fisc**: FISC.O11
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: CRA.I.2l
- **swift_cscf**: 
- **cbb_tm**: TM-12
- **cbuae**: CR-3
- **nca_ecc**: 2-12
- **qatar_nia**: OS
- **uae_ia**: T7
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 4.2
- **cbe_csf**: CD-1
- **cbn_csf**: Part3.5
- **sa_js2**: JS2-7.3
- **bcbs_239**: Principle 5
- **cpmi_pfmi**: CG.DE
- **ecb_croe**: CROE.2.4
- **ffiec_is**: III.B
- **hipaa_sr**: §164.312(b)
- **iosco_cyber**: DET-1
- **nydfs_500**: 500.6
- **sebi_cscrf**: DE.AU
- **cmmc_2**: AU
- **nerc_cip**: CIP-007-6
- **nrc_73_54**: RG5.71-A-AU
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
- **fda_21_cfr_11**: §11.10(e)
- **fda_cyber**: SA-5
- **hitrust_csf**: 09.g
- **iso_27799**: 12.4
- **lloyds_ms**: MS8.12
- **naic_ds**: 4-audit
- **nhs_dspt**: 
- **pra_ss1_23**: P5.3
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: LOG-13
- **csa_aicm**: LOG-13
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: SEC-CD-15
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.03.04
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: C1.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: DET.3.4, DET.4.1
- **bot_cyber**: 
- **bsi_c5**: OPS-17

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
