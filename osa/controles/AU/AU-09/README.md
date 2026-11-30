# AU-09 · Protection of Audit Information

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AU-09.json)

## Requisito original (inglés)

a. Protect audit information and audit logging tools from unauthorized access, modification, and deletion; and
b. Alert [Assignment: organization-defined personnel or roles] upon detection of unauthorized access, modification, or deletion of audit information.

## Orientación complementaria

Audit information includes all information needed to successfully audit system activity, such as audit records, audit log settings, audit reports, and personally identifiable information. Audit logging tools are those programs and devices used to conduct system audit and logging activities. Protection of audit information focuses on technical protection and limits the ability to access and execute audit logging tools to authorized individuals. Physical protection of audit information is addressed by both media protection controls and physical and environmental protection controls.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **AU-09(01) Hardware Write-once Media**: Write audit trails to hardware-enforced, write-once media.
- **AU-09(02) Store on Separate Physical Systems or Components**: Store audit records [Assignment: organization-defined frequency] in a repository that is part of a physically different system or system component than the system or component being audited.
- **AU-09(03) Cryptographic Protection**: Implement cryptographic mechanisms to protect the integrity of audit information and audit tools.
- **AU-09(04) Access by Subset of Privileged Users**: Authorize access to management of audit logging functionality to only [Assignment: organization-defined subset of privileged users or roles].
- **AU-09(05) Dual Authorization**: Enforce dual authorization for [Selection (one or more): movement; deletion] of [Assignment: organization-defined audit information].
- **AU-09(06) Read-only Access**: Authorize read-only access to audit information to [Assignment: organization-defined subset of privileged users or roles].
- **AU-09(07) Store on Component with Different Operating System**: Store audit information on a component running a different operating system than the system or component being audited.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.33, A.8.15
- **iso_27002_2022**: 5.33, 8.15
- **cobit_2019**: 
- **pci_dss_v4**: 10.3.1, 10.3.2, 10.3.3, 10.3.4, A1.2.1
- **nist_csf_2**: PR.DS-10
- **cis_controls_v8**: 
- **soc2_tsc**: PI1.5
- **finos_ccc**: 
- **iso_42001_2023**: A.6.2.8
- **iec_62443**: 3-3 SR 6.1
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: Para 22-23
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.5
- **anssi**: Hygiene.29, SecNumCloud.13.7
- **osfi_b13**: B-13.3.2, B-13.3.3
- **finma_circular**: IV.B.d(59), IV.C(66), IV.C(67)
- **gdpr**: Art.32(1)(b), Art.5(1)(f)
- **dora**: Art.10(1)
- **bio2**: 5.28, 5.33, 8.15
- **rbi_csf**: Annex1.16, Annex1.17, Annex1.22, ITGRCA.15
- **fisc**: FISC.O11
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3, BCB.Art.9, BCB.Art.15, BCB.Art.20
- **hkma_tme1**: 
- **mlps_2**: 8.1.3.5, 8.1.4.3, 8.1.5.2
- **dnb_good_practice**: DNB.20.1
- **cra**: CRA.I.2f, CRA.I.2l
- **swift_cscf**: SWIFT.6.4
- **cbb_tm**: TM-12
- **cbuae**: CR-3
- **nca_ecc**: 2-12
- **qatar_nia**: OS
- **uae_ia**: T7
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 4.2
- **cbe_csf**: CD-1
- **cbn_csf**: Part3.5
- **popia**: s19
- **sa_js2**: JS2-7.3
- **bot_cyber**: A2.6
- **cpmi_pfmi**: CG.DE
- **ecb_croe**: CROE.2.4
- **ffiec_is**: III.B
- **hipaa_sr**: §164.308(a)(1)(ii)(D), §164.312(b)
- **iosco_cyber**: DET-1
- **nydfs_500**: 500.6
- **sebi_cscrf**: DE.AU, RS.AN
- **cmmc_2**: AU
- **nerc_cip**: CIP-004-7
- **nrc_73_54**: RG5.71-A-AU
- **tsa_psd**: 
- **ieee_1686**: 5.2
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: Sec 5.5
- **pci_pts**: L
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FAU
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.G.4
- **fda_21_cfr_11**: §11.10(b), §11.10(e)
- **fda_cyber**: SA-5
- **hitrust_csf**: 09.g, 11.c
- **iso_27799**: 12.4
- **lloyds_ms**: MS8.12
- **naic_ds**: 4-audit, 7
- **nhs_dspt**: 
- **pra_ss1_23**: P-IT.2
- **solvency_ii**: Pillar3-Reporting
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: IAM-12, LOG-02, LOG-04, LOG-09
- **csa_aicm**: IAM-12, LOG-02, LOG-04, LOG-09
- **ccss_v9**: 1.04.5, 1.05.2, 2.04.1, 2.04.2, 2.04.3
- **mica**: Art.63(2), Art.82(1)
- **basel_sco60**: SCO60.23, SCO60.62, SCO60.66
- **bssc**: TIS-07, KMS-09, GSP-12
- **sec_custody_digital**: SEC-CD-05, SEC-CD-15, SEC-CD-16
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.19, Art.26(6)
- **nist_800_171_r3**: 03.01.05, 03.03.08
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI02, ASI08, ASI09, ASI10
- **ncsc_caf**: C1.b
- **owasp_llm_top10_2026**: LLM02, LLM09
- **bsi_grundschutz_pp**: BER.3.4, DET.3.5, REA.2.5
- **bsi_c5**: OPS-11, OPS-12, OPS-14, OPS-15, OPS-16, OPS-17, SIM-03, PSS-04

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
