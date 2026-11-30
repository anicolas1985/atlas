# AU-06 · Audit Record Review, Analysis, and Reporting

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AU-06.json)

## Requisito original (inglés)

a. Review and analyze system audit records [Assignment: organization-defined frequency] for indications of [Assignment: organization-defined inappropriate or unusual activity] and the potential impact of the inappropriate or unusual activity;
b. Report findings to [Assignment: organization-defined personnel or roles]; and
c. Adjust the level of audit record review, analysis, and reporting within the system when there is a change in risk based on law enforcement information, intelligence information, or other credible sources of information.

## Orientación complementaria

Audit record review, analysis, and reporting covers information security- and privacy-related logging performed by organizations, including logging that results from the monitoring of account usage, remote access, wireless connectivity, mobile device connection, configuration settings, system component inventory, use of maintenance tools and non-local maintenance, physical access, temperature and humidity, equipment delivery and removal, communications at system interfaces, and use of mobile code or Voice over Internet Protocol (VoIP). Findings can be reported to organizational entities that include the incident response team, help desk, and security or privacy offices. If organizations are prohibited from reviewing and analyzing audit records or unable to conduct such activities, the review or analysis may be carried out by other organizations granted such authority. The frequency, scope, and/or depth of the audit record review, analysis, and reporting may be adjusted to meet organizational needs based on new information received.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **AU-06(01) Automated Process Integration**: Integrate audit record review, analysis, and reporting processes using [Assignment: organization-defined automated mechanisms].
- **AU-06(02) Automated Security Alerts**: 
- **AU-06(03) Correlate Audit Record Repositories**: Analyze and correlate audit records across different repositories to gain organization-wide situational awareness.
- **AU-06(04) Central Review and Analysis**: Provide and implement the capability to centrally review and analyze audit records from multiple components within the system.
- **AU-06(05) Integrated Analysis of Audit Records**: Integrate analysis of audit records with analysis of [Selection (one or more): vulnerability scanning information; performance data; system monitoring information; [Assignment: organization-defined data/information collected from other sources]] to further enhance the ability to identify inappropriate or unusual activity.
- **AU-06(06) Correlation with Physical Monitoring**: Correlate information from audit records with information obtained from monitoring physical access to further enhance the ability to identify suspicious, inappropriate, unusual, or malevolent activity.
- **AU-06(07) Permitted Actions**: Specify the permitted actions for each [Selection (one or more): system process; role; user] associated with the review, analysis, and reporting of audit record information.
- **AU-06(08) Full Text Analysis of Privileged Commands**: Perform a full text analysis of logged privileged commands in a physically distinct component or subsystem of the system, or other system that is dedicated to that analysis.
- **AU-06(09) Correlation with Information from Nontechnical Sources**: Correlate information from nontechnical sources with audit record information to enhance organization-wide situational awareness.
- **AU-06(10) Audit Level Adjustment**: 

## Patrones que referencian este control

- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-019 · Intercambio seguro de archivos](../../../patrones/SP-019/README.md)
- [SP-020 · TLS para transporte de correo](../../../patrones/SP-020/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-043 · Métricas de seguridad](../../../patrones/SP-043/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.25, A.6.8, A.7.4, A.8.15
- **iso_27002_2022**: 5.25, 6.8, 7.4, 8.15
- **cobit_2019**: DSS06, MEA01, MEA02
- **pci_dss_v4**: 10.4.1, 10.4.1.1, 10.4.2, 10.4.2.1, 10.4.3, 10.6.3
- **nist_csf_2**: PR.PS-04, DE.AE-02, DE.AE-03
- **cis_controls_v8**: CIS 8.1, CIS 8.9, CIS 8.11, CIS 13.1
- **soc2_tsc**: CC7.2, CC7.3
- **finos_ccc**: CCC-C04, CCC-C08, CCC-C17
- **iso_42001_2023**: A.6.2.6, A.6.2.8
- **iec_62443**: 3-3 SR 6.1
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: Para 22-23
- **mas_trm**: 12
- **pra_op_resilience**: SS2/21-15.1
- **bsi_grundschutz**: DER.1, OPS.1.1.5
- **anssi**: Hygiene.29, Hygiene.39, SecNumCloud.13.7, SecNumCloud.17.1
- **osfi_b13**: B-13.3.3
- **finma_circular**: IV.C(66), IV.C(67), IV.C(68), IV.C(69)
- **gdpr**: Art.32(1)(d), Art.33(3)(d)
- **dora**: Art.10(1), Art.10(2)
- **bio2**: 5.28, 5.36, 8.15, 8.16, 8.34
- **rbi_csf**: Annex1.16, Annex1.20, Annex1.22, ITGRCA.15, ITGRCA.30
- **fisc**: FISC.O2, FISC.O11
- **lgpd_bcb**: LGPD.Art.48, BCB.Art.6, BCB.Art.8
- **hkma_tme1**: 8.1
- **mlps_2**: 8.1.3.5, 8.1.4.3, 8.1.5.2, 8.1.5.4
- **dnb_good_practice**: DNB.16.1
- **cra**: CRA.I.2d, CRA.I.2l
- **swift_cscf**: SWIFT.2.9, SWIFT.6.4
- **cbb_tm**: TM-12, TM-13, TM-16
- **cbuae**: CR-3
- **nca_ecc**: 1-8, 2-12
- **qatar_nia**: IM, OS
- **sama_csf**: 1.9, 3.6
- **uae_ia**: T11, T7
- **bog_cisd**: CISD-IV, CISD-VII
- **bom_ctrm**: 1.5, 4.2, 5.1
- **cbe_csf**: CD-1
- **cbn_csf**: Part3.5, Part9
- **popia**: s19, s22, s73-99
- **sa_js2**: JS2-7.3, JS2-9
- **bcbs_239**: Principle 10, Principle 12, Principle 7
- **bot_cyber**: A2.3, A2.6
- **cpmi_pfmi**: CG.DE, PFMI.P17
- **ecb_croe**: CROE.2.4
- **ffiec_is**: II.C.15, II.C.18, II.D, III.B, III.C, IV.A.4
- **hipaa_sr**: §164.308(a)(1)(ii)(D), §164.308(a)(5)(ii)(C), §164.308(a)(6)(ii), §164.312(b)
- **iosco_cyber**: DET-1, DET-2, DET-4
- **nydfs_500**: 500.14, 500.17, 500.6
- **sebi_cscrf**: AUDIT, DE.AU, DE.CM, RS.AN, SOC
- **cmmc_2**: AU
- **nerc_cip**: CIP-004-7, CIP-006-6, CIP-007-6, CIP-015-1
- **nrc_73_54**: RG5.71-A-AU
- **tsa_psd**: SD-2 Sec C
- **ieee_1686**: 5.2
- **ferc_cip**: Order 881
- **doe_c2m2**: SITUATION
- **api_1164**: Sec 9
- **awia**: AWWA Sec 5
- **iaea_nss**: Sec 5.5
- **pci_pts**: L
- **fips_140**: 
- **cbest**: CBEST.5
- **tiber_eu**: TIBER.BT
- **pci_hsm**: 10, 8
- **common_criteria**: CC Part 2 — FAU
- **isae_3402**: Clause 10, Clause 4, Clause 6
- **fca_sysc_13**: SYSC 13.7.5
- **fda_21_cfr_11**: §11.10(e)
- **fda_cyber**: SA-5
- **hitrust_csf**: 09.g, 11.b
- **iso_27799**: 12.4, 9.2
- **lloyds_ms**: MS2.1, MS5.1, MS8.12, MS8.5
- **naic_ds**: 4-audit, 4B, 5, 6-a
- **nhs_dspt**: 
- **pra_ss1_23**: P3.4, P3.6, P4.5, P5.2, P-IT.2
- **solvency_ii**: Art.46, EIOPA-ICT-4.9
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: AA-05, LOG-03, LOG-04, LOG-05, LOG-13, SEF-06
- **csa_aicm**: A&A-05, AIS-12, LOG-03, LOG-04, LOG-05, LOG-13, LOG-14, MDS-05, SEF-06
- **ccss_v9**: 1.02.8, 2.01.3, 2.03.1, 2.03.2, 2.04.2, 2.04.3
- **mica**: Art.62(8), Art.88(1), Art.92(1)
- **basel_sco60**: SCO60.13, SCO60.23, SCO60.55, SCO60.72, SCO60.73, SCO60.74
- **bssc**: NOS-06, GSP-12
- **sec_custody_digital**: SEC-CD-11, SEC-CD-14, SEC-CD-15, SEC-CD-16, SEC-CD-18, SEC-CD-20
- **dpdpa**: Act.8(5), Rules.6(1)(c), Rules.Sch1.B.7
- **nist_ai_rmf_1**: MEASURE 2.4
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.03.05
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B1.b, B2.c, B2.d, C1.a, C1.c, C1.d, C1.f
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ASST.3.6, DET.4.6, DET.6.1, KONF.13.7, KONF.13.8
- **bsi_c5**: OIS-04, OPS-05, OPS-13, OPS-14, IAM-01, IAM-06, CRY-18, COS-01, INQ-03

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
