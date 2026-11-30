# CP-10 · System Recovery and Reconstitution

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/CP-10.json)

## Requisito original (inglés)

Provide for the recovery and reconstitution of the system to a known state within [Assignment: organization-defined time period consistent with recovery time and recovery point objectives] after a disruption, compromise, or failure.

## Orientación complementaria

Recovery is executing contingency plan activities to restore organizational mission and business functions. Reconstitution takes place following recovery and includes activities for returning systems to fully operational states. Recovery and reconstitution operations reflect mission and business priorities; recovery point, recovery time, and reconstitution objectives; and organizational metrics consistent with contingency plan requirements. Reconstitution includes the deactivation of interim system capabilities that may have been needed during recovery operations. Reconstitution also includes assessments of fully restored system capabilities, reestablishment of continuous monitoring activities, system reauthorization (if required), and activities to prepare the system and organization for future disruptions, breaches, compromises, or failures. Recovery and reconstitution capabilities can include automated mechanisms and manual procedures. Organizations establish recovery time and recovery point objectives as part of contingency planning.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **CP-10(01) Contingency Plan Testing**: 
- **CP-10(02) Transaction Recovery**: Implement transaction recovery for systems that are transaction-based.
- **CP-10(03) Compensating Security Controls**: 
- **CP-10(04) Restore Within Time Period**: Provide the capability to restore system components within [Assignment: organization-defined restoration time periods] from configuration-controlled and integrity-protected information representing a known, operational state for the components.
- **CP-10(05) Failover Capability**: 
- **CP-10(06) Component Protection**: Protect system components used for recovery and reconstitution.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.29
- **iso_27002_2022**: 5.29
- **cobit_2019**: DSS04
- **pci_dss_v4**: 
- **nist_csf_2**: RC.RP-01, RC.RP-02, RC.RP-05
- **cis_controls_v8**: CIS 11.1
- **soc2_tsc**: CC7.5, A1.2
- **finos_ccc**: CCC-C13
- **iso_42001_2023**: A.4.5
- **iec_62443**: 3-3 SR 7.3, 3-3 SR 7.4
- **asd_e8**: E8-8
- **nis2**: Art. 21(2)(c)
- **apra_cps_234**: 
- **mas_trm**: 8
- **pra_op_resilience**: 
- **bsi_grundschutz**: DER.4
- **anssi**: Hygiene.30, Hygiene.35, SecNumCloud.18.3
- **osfi_b13**: B-13.2.6, B-13.3.4
- **finma_circular**: IV.C(70), IV.D(71), IV.D(72), IV.E(89), IV.E(90)
- **gdpr**: Art.32(1)(c), Art.32(1)(d)
- **dora**: Art.11(1), Art.11(2), Art.11(4)
- **bio2**: 5.29, 5.30
- **rbi_csf**: ITGRCA.27, ITGRCA.29
- **fisc**: FISC.O5
- **lgpd_bcb**: BCB.Art.3
- **hkma_tme1**: 9.5
- **mlps_2**: 8.1.10.9, 8.1.4.9
- **dnb_good_practice**: DNB.11.1, DNB.11.4
- **cra**: CRA.I.2h
- **swift_cscf**: 
- **cbb_tm**: TM-14
- **cbuae**: CR-13
- **nca_ecc**: 2-9, 3-1, 3-2
- **qatar_nia**: BC, OS
- **uae_ia**: T12
- **bog_cisd**: CISD-BCM
- **bom_ctrm**: 5.2
- **cbe_csf**: OVM-2
- **cbn_csf**: Part3.6, Part3.7
- **popia**: s19
- **sa_js2**: JS2-7.5
- **bcbs_239**: Principle 5
- **bot_cyber**: A2.9, S8
- **cpmi_pfmi**: CG.RR, PFMI.P17
- **ecb_croe**: CROE.2.5.2
- **ffiec_is**: III.D
- **hipaa_sr**: §164.308(a)(7)(i), §164.308(a)(7)(ii)(B), §164.308(a)(7)(ii)(C), §164.312(a)(2)(ii)
- **iosco_cyber**: PFMI-17, RR-2, RR-3
- **nydfs_500**: 500.16
- **sebi_cscrf**: BCP-DR, RC.RP
- **nerc_cip**: CIP-009-6
- **nrc_73_54**: RG5.71-B-CP
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: RESPONSE
- **api_1164**: Sec 11
- **awia**: 
- **iaea_nss**: Sec 8
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.8.1, SYSC 13.8.2
- **fda_21_cfr_11**: §11.10(c)
- **fda_cyber**: SA-6
- **hitrust_csf**: 09.d, 12.b
- **iso_27799**: 17.2, 9.2
- **lloyds_ms**: CRM.3, MS8.6
- **naic_ds**: 4F-b
- **nhs_dspt**: NDG-7.2
- **pra_ss1_23**: P-IT.3
- **solvency_ii**: DR.266-BCP, EIOPA-ICT-4.10
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: BCR-09, CCC-09
- **csa_aicm**: BCR-09, CCC-09
- **ccss_v9**: 1.03.2
- **mica**: Art.68(5), Art.62(6)
- **basel_sco60**: SCO60.21, SCO60.23, SCO60.53, SCO60.63
- **bssc**: NOS-07, KMS-10, GSP-06
- **sec_custody_digital**: SEC-CD-12
- **dpdpa**: Rules.6(1)(d)
- **nist_ai_rmf_1**: MANAGE 2.3, MANAGE 4.1, MANAGE 4.3
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI10
- **ncsc_caf**: B5.a, B5.c, D1.b
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: TEST.4.3, NOT.3.1, NOT.4.15, KONF.12.1
- **bsi_c5**: OPS-06, OPS-21

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
