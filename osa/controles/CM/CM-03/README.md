# CM-03 · Configuration Change Control

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/CM-03.json)

## Requisito original (inglés)

a. Determine and document the types of changes to the system that are configuration-controlled;
b. Review proposed configuration-controlled changes to the system and approve or disapprove such changes with explicit consideration for security and privacy impact analyses;
c. Document configuration change decisions associated with the system;
d. Implement approved configuration-controlled changes to the system;
e. Retain records of configuration-controlled changes to the system for [Assignment: organization-defined time period];
f. Monitor and review activities associated with configuration-controlled changes to the system; and
g. Coordinate and provide oversight for configuration change control activities through [Assignment: organization-defined configuration change control element] that convenes [Selection (one or more): [Assignment: organization-defined frequency]; when [Assignment: organization-defined configuration change conditions]].

## Orientación complementaria

Configuration change control for organizational systems involves the systematic proposal, justification, implementation, testing, review, and disposition of system changes, including system upgrades and modifications. Configuration change control includes changes to baseline configurations, configuration items of systems, operational procedures, configuration settings for system components, remediate vulnerabilities, and unscheduled or unauthorized changes. Processes for managing configuration changes to systems include Configuration Control Boards or Change Advisory Boards that review and approve proposed changes. For changes that impact privacy risk, the senior agency official for privacy updates privacy impact assessments and system of records notices. For new systems or major upgrades, organizations consider including representatives from the development organizations on the Configuration Control Boards or Change Advisory Boards. Auditing of changes includes activities before and after changes are made to systems and the auditing activities required to implement such changes. See also SA-10.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **CM-03(01) Automated Documentation, Notification, and Prohibition of Changes**: Use [Assignment: organization-defined automated mechanisms] to:
a. Document proposed changes to the system;
b. Notify [Assignment: organization-defined approval authorities] of proposed changes to the system and request change approval;
c. Highlight proposed changes to the system that have not been approved or disapproved within [Assignment: organization-defined time period];
d. Prohibit changes to the system until designated approvals are received;
e. Document all changes to the system; and
f. Notify [Assignment: organization-defined personnel] when approved changes to the system are completed.
- **CM-03(02) Testing, Validation, and Documentation of Changes**: Test, validate, and document changes to the system before finalizing the implementation of the changes.
- **CM-03(03) Automated Change Implementation**: Implement changes to the current system baseline and deploy the updated baseline across the installed base using [Assignment: organization-defined automated mechanisms].
- **CM-03(04) Security and Privacy Representatives**: Require [Assignment: organization-defined security and privacy representatives] to be members of the [Assignment: organization-defined configuration change control element].
- **CM-03(05) Automated Security Response**: Implement the following security responses automatically if baseline configurations are changed in an unauthorized manner: [Assignment: organization-defined security responses].
- **CM-03(06) Cryptography Management**: Ensure that cryptographic mechanisms used to provide the following controls are under configuration management: [Assignment: organization-defined controls].
- **CM-03(07) Review System Changes**: Review changes to the system [Assignment: organization-defined frequency] or when [Assignment: organization-defined circumstances] to determine whether unauthorized changes have occurred.
- **CM-03(08) Prevent or Restrict Configuration Changes**: Prevent or restrict changes to the configuration of the system under the following circumstances: [Assignment: organization-defined circumstances].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-004 · Publicación y localización SOA](../../../patrones/SP-004/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-019 · Intercambio seguro de archivos](../../../patrones/SP-019/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 8.1, 9.3, A.8.9, A.8.32
- **iso_27002_2022**: 8.9, 8.32
- **cobit_2019**: BAI05, BAI06, BAI07, BAI10
- **pci_dss_v4**: 1.2.2, 6.2.3.1, 6.5.1, 6.5.4, A2.1.2
- **nist_csf_2**: ID.RA-07, PR.PS-01, DE.CM-01, DE.CM-09
- **cis_controls_v8**: 
- **soc2_tsc**: CC5.2, CC6.8, CC8.1
- **finos_ccc**: CCC-C07
- **iso_42001_2023**: A.6.2.5
- **iec_62443**: 3-3 SR 3.4, 3-3 SR 7.6
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 7
- **pra_op_resilience**: SS1/21-11.1
- **bsi_grundschutz**: OPS.1.1.2, OPS.1.1.3
- **anssi**: Hygiene.34, Hygiene.36, SecNumCloud.13.2
- **osfi_b13**: B-13.2.3
- **finma_circular**: IV.A(36), IV.A(37), IV.A(38), IV.A(39), IV.A(40)
- **gdpr**: Art.32(1)(b), Art.32(1)(d)
- **dora**: Art.9(4)(e)
- **bio2**: 5.37, 8.32, 8.9
- **rbi_csf**: Annex1.5, Annex1.7, ITGRCA.9, ITGRCA.13, ITGRCA.14
- **fisc**: FISC.O3, FISC.O12
- **lgpd_bcb**: 
- **hkma_tme1**: 9.5
- **mlps_2**: 8.1.10.4, 8.1.10.6, 8.1.10.8, 8.1.5.1
- **dnb_good_practice**: DNB.10.1, DNB.10.2, DNB.10.5, DNB.13.2
- **cra**: CRA.I.2c, CRA.II.2, CRA.II.7, CRA.Info.8b
- **swift_cscf**: SWIFT.6.2
- **cbb_tm**: TM-11, TM-5
- **cbuae**: CR-7
- **nca_ecc**: 2-3
- **qatar_nia**: OS, SD
- **sama_csf**: 3.3, 3.5
- **uae_ia**: T10, T7
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.6
- **cbe_csf**: CTO-12, CTO-7, CTO-9
- **cbn_csf**: Part3.3
- **popia**: s19
- **sa_js2**: JS2-7.2, JS2-8.5
- **bcbs_239**: Principle 6
- **bot_cyber**: A2.6
- **cpmi_pfmi**: CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.3.4
- **ffiec_is**: II.C.10
- **hipaa_sr**: §164.316(b)(2)(iii)
- **iosco_cyber**: PROT-6
- **nydfs_500**: 500.8
- **sebi_cscrf**: PR.IP
- **cmmc_2**: CM
- **nerc_cip**: CIP-010-4
- **nrc_73_54**: RG5.71-B-CM
- **tsa_psd**: SD-2 Sec D
- **ieee_1686**: 5.4
- **ferc_cip**: 
- **doe_c2m2**: ASSET
- **api_1164**: Sec 7
- **awia**: 
- **iaea_nss**: Sec 5.4
- **pci_pts**: B, F, K
- **fips_140**: FIPS 140-3 §7.11
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 4, 5, 8, 9
- **common_criteria**: 
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.1, SYSC 13.7.4, SYSC 13.8.4
- **fda_21_cfr_11**: §11.10(k)
- **fda_cyber**: PU-1, PU-2, SA-3
- **hitrust_csf**: 09.a, 10.d
- **iso_27799**: 12.5
- **lloyds_ms**: MS5.1, MS8.4
- **naic_ds**: 4-config, 4E
- **nhs_dspt**: NDG-8.2
- **pra_ss1_23**: P3.3, P3.4, P4.4, P5.5
- **solvency_ii**: EIOPA-ICT-4.11, EIOPA-ICT-4.8
- **owasp_masvs_v2**: MASVS-CODE-2
- **csa_ccm_v4**: AIS-06, CCC-01, CCC-02, CCC-03, CCC-04, CCC-05, CCC-07, CCC-08, CCC-09, CEK-05, IVS-07, UEM-05
- **csa_aicm**: AIS-06, AIS-09, AIS-11, CCC-01, CCC-02, CCC-03, CCC-05, CCC-07, CCC-09, CEK-05, I&S-07, MDS-04, MDS-06, MDS-11, UEM-05
- **ccss_v9**: 1.01.3, 1.02.6
- **mica**: 
- **basel_sco60**: SCO60.52
- **bssc**: NOS-10, TIS-08, KMS-07, GSP-14
- **sec_custody_digital**: SEC-CD-07
- **dpdpa**: 
- **nist_ai_rmf_1**: GOVERN 5.2, MANAGE 4.1
- **eu_ai_act**: Art.17
- **nist_800_171_r3**: 03.04.03
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI01, ASI04
- **ncsc_caf**: B4.b
- **owasp_llm_top10_2026**: LLM05
- **bsi_grundschutz_pp**: ASST.5.4, TEST.1.1, TEST.2.1, TEST.2.2, TEST.3.1, TEST.4.1, TEST.4.2, TEST.4.4, TEST.5.1, TEST.5.3, TEST.5.5, ARCH.4.2, DET.4.4, DET.5.10, KONF.2.5, KONF.10.5, DEV.4.10, DEV.4.11, DEV.6.1, DEV.7.1
- **bsi_c5**: AM-06, OPS-16, OPS-27, OPS-28, OPS-34, OPS-35, CRY-01, CRY-02, DEV-03, DEV-06, DEV-07, DEV-08, DEV-10, DEV-15

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
