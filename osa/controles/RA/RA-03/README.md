# RA-03 · Risk Assessment

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/RA-03.json)

## Requisito original (inglés)

a. Conduct a risk assessment, including:
1. Identifying threats to and vulnerabilities in the system;
2. Determining the likelihood and magnitude of harm from unauthorized access, use, disclosure, disruption, modification, or destruction of the system, the information it processes, stores, or transmits, and any related information; and
3. Determining the likelihood and impact of adverse effects on individuals arising from the processing of personally identifiable information;
b. Integrate risk assessment results and risk management decisions from the organization and mission or business process perspectives with system-level risk assessments;
c. Document risk assessment results in [Selection (one): security and privacy plans; risk assessment report; [Assignment: organization-defined document]];
d. Review risk assessment results [Assignment: organization-defined frequency];
e. Disseminate risk assessment results to [Assignment: organization-defined personnel or roles]; and
f. Update the risk assessment [Assignment: organization-defined frequency] or when there are significant changes to the system, its environment of operation, or other conditions that may impact the security or privacy state of the system.

## Orientación complementaria

Risk assessments consider threats, vulnerabilities, likelihood, and impact to organizational operations and assets, individuals, other organizations, and the Nation. Risk assessments also consider risk from external parties, including contractors who operate systems on behalf of the organization, individuals who access organizational systems, service providers, and outsourcing entities.

Organizations can conduct risk assessments at all three levels in the risk management hierarchy (i.e., organization level, mission/business process level, or information system level) and at any stage in the system development life cycle. Risk assessments can also be conducted at various steps in the Risk Management Framework, including preparation, categorization, control selection, control implementation, control assessment, authorization, and control monitoring. Risk assessment is an ongoing activity carried out throughout the system development life cycle.

Risk assessments can also address information related to the system, including system design, the intended use of the system, testing results, and supply chain-related information or artifacts. Risk assessments can play an important role in control selection processes, particularly during the application of tailoring guidance and in the earliest phases of capability determination.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **RA-03(01) Supply Chain Risk Assessment**: a. Assess supply chain risks associated with [Assignment: organization-defined systems, system components, and system services]; and
b. Update the supply chain risk assessment [Assignment: organization-defined frequency], when there are significant changes to the relevant supply chain, or when changes to the system, environments of operation, or other conditions may necessitate a change in the supply chain.
- **RA-03(02) Use of All-source Intelligence**: Use all-source intelligence to assist in the analysis of risk.
- **RA-03(03) Dynamic Threat Awareness**: Determine the current cyber threat environment on an ongoing basis using [Assignment: organization-defined means].
- **RA-03(04) Predictive Cyber Analytics**: Employ the following advanced automation and analytics capabilities to predict and identify risks to [Assignment: organization-defined systems or system components]: [Assignment: organization-defined advanced automation and analytics capabilities].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-014 · Concientización y formación](../../../patrones/SP-014/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-018 · Sistema de gestión de seguridad de información](../../../patrones/SP-018/README.md)
- [SP-019 · Intercambio seguro de archivos](../../../patrones/SP-019/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-043 · Métricas de seguridad](../../../patrones/SP-043/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 6.1, 8.2, 9.3, A.8.8
- **iso_27002_2022**: 8.8
- **cobit_2019**: APO12, APO13, EDM03
- **pci_dss_v4**: 5.2.3, 5.2.3.1, 5.3.2.1, 7.2.5.1, 8.6.3, 9.5.1.2.1, 10.4.2.1, 11.3.1.1, 12.3.1, 12.3.2, 12.5.3, 12.10.4.1, A2.1.2
- **nist_csf_2**: GV.RM-06, GV.RM-07, GV.SC-03, GV.SC-09, GV.SC-10, ID.AM-05, ID.RA-01, ID.RA-03, ID.RA-04, ID.RA-05, ID.IM-01, ID.IM-02, ID.IM-03, DE.AE-07, RS.AN-08
- **cis_controls_v8**: CIS 15.3
- **soc2_tsc**: CC3.2, CC3.3, CC3.4
- **finos_ccc**: 
- **iso_42001_2023**: A.5.2, A.5.3, A.5.4, A.5.5
- **iec_62443**: 2-1 4.3, 2-1 4.4
- **asd_e8**: 
- **nis2**: Art. 21(2)(a)
- **apra_cps_234**: 
- **mas_trm**: 4
- **pra_op_resilience**: SS1/21-4.1, SS1/21-6.1, SS2/21-4.1, SS2/21-5.1, SS1/21-10.1, SS2/21-16.1
- **bsi_grundschutz**: 
- **anssi**: Hygiene.41, RGS.3.1, SecNumCloud.7.2
- **osfi_b13**: B-13.1.3, B-13.3.1
- **finma_circular**: IV.B.c(54), IV.B.c(55), IV.B.c(56), IV.B.c(57), IV.B.d(58)
- **gdpr**: Art.32(1), Art.35(1), Art.35(7)(c)
- **dora**: Art.6(2), Art.6(5)
- **bio2**: 5.7
- **rbi_csf**: ITGRCA.22, ITGRCA.23, ITGRCA.25
- **fisc**: FISC.O1
- **lgpd_bcb**: LGPD.Art.10, LGPD.Art.37-38, BCB.Art.12, BCB.Art.18, BCB.Art.3-Supp, LGPD.BCB.Integration
- **hkma_tme1**: 1.4, 3.1, 3.3, 5.4, 6.2, 6.4, 7.1, 7.3, 7.5
- **mlps_2**: 8.1.10.3, 8.1.9.2
- **dnb_good_practice**: DNB.10.2, DNB.3.1, DNB.4.1, DNB.4.2
- **cra**: CRA.Info.5
- **swift_cscf**: SWIFT.7.4A
- **cbb_tm**: TM-15, TM-4
- **cbuae**: CR-2
- **nca_ecc**: 1-5, 2-13, 5-1
- **qatar_nia**: RM
- **sama_csf**: 1.8
- **uae_ia**: T2
- **bog_cisd**: CISD-III, CISD-ISMS
- **bom_ctrm**: 1.4, 2.1, 4.1
- **cbe_csf**: CD-1, CRM-1
- **cbn_csf**: Part2.1, Part2.2, Part4, Part5.1
- **popia**: s19
- **sa_js2**: JS2-5, JS2-6.2, JS2-7.6
- **bcbs_239**: Principle 1, Principle 6, Principle 8
- **bot_cyber**: A2.3, A2.10, A3.2, A6.1
- **cpmi_pfmi**: CG.ID, CG.SA, PFMI.P15, PFMI.P17, PFMI.P3
- **ecb_croe**: CROE.2.2.1, CROE.2.7.1, CROE.2.8.2
- **ffiec_is**: II.A, II.A.1, II.B, II.D, III.A
- **hipaa_sr**: §164.308(a)(1)(i), §164.308(a)(1)(ii)(A), §164.308(a)(1)(ii)(B), §164.308(a)(8), §164.316(a)
- **iosco_cyber**: GOV-3, ID-3, PFMI-3, RR-5, SA-1
- **nydfs_500**: 500.2, 500.9
- **sebi_cscrf**: GV.RM, ID.RA
- **cmmc_2**: RA
- **nerc_cip**: CIP-002-5.1a, CIP-012-2, CIP-013-2, CIP-014-3
- **nrc_73_54**: RG5.71-C-PL
- **tsa_psd**: SD-1 Sec 3
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: THREAT, RISK
- **api_1164**: Sec 4
- **awia**: Sec 2013(a)
- **iaea_nss**: Sec 4
- **pci_pts**: 
- **fips_140**: FIPS 140-3 §7.12, FIPS 140-3 §7.8
- **cbest**: CBEST.2
- **tiber_eu**: TIBER.GTL, TIBER.TTI
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 1, Clause 3
- **fca_sysc_13**: SYSC 13.1-2, SYSC 13.5.2, SYSC 13.5.3, SYSC 13.8.4, SYSC 13.G.2
- **fda_21_cfr_11**: §11.2
- **fda_cyber**: 524B-4, CRA-1, CRA-2, CRA-3, INC-2, MON-2, SPDF-2, TM-1, TM-2, TM-3, TR-2, VR-1
- **hitrust_csf**: 00.b, 03.a
- **iso_27799**: H.1
- **lloyds_ms**: CRM.2, MS10.1, MS10.2, MS8.11
- **naic_ds**: 4, 4A, 4E
- **nhs_dspt**: NDG-5.2
- **pra_ss1_23**: P1.2, P3.5, P5.1, P5.4
- **solvency_ii**: Art.44(1), Art.44(2), Art.45, DR.260, DR.266, DR.267, EIOPA-Cloud-GL3, EIOPA-ICT-4.2
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: AA-03, BCR-02, CEK-06, CEK-07, DSP-09, GRC-02, STA-08, STA-14, TVM-08
- **csa_aicm**: A&A-03, BCR-02, CEK-06, CEK-07, DSP-09, DSP-21, GRC-02, GRC-11, GRC-14, MDS-12, MDS-13, STA-08, STA-14, TVM-08, TVM-11
- **ccss_v9**: 
- **mica**: Art.34(5), Art.35(1), Art.41(1), Art.62(1), Art.66(1), Art.47(1)
- **basel_sco60**: SCO60.1, SCO60.3, SCO60.4, SCO60.5, SCO60.13, SCO60.14, SCO60.21, SCO60.41, SCO60.50, SCO60.54, SCO60.74, SCO60.83, SCO60.84, SCO60.85
- **bssc**: TIS-01, TIS-04, TIS-05, TIS-06, GSP-02
- **sec_custody_digital**: SEC-CD-08, SEC-CD-09, SEC-CD-12, SEC-CD-18
- **dpdpa**: Act.10(2)(c), Act.8(5), Act.9(2), Rules.13(1)-(2), Rules.13(3), Rules.Sch1.B.7
- **nist_ai_rmf_1**: GOVERN 1.5, GOVERN 4.2, MAP 1.1, MAP 3.2, MAP 4.1, MAP 5.1, MEASURE 2.6, MEASURE 2.10, MEASURE 3.1, MANAGE 1.4
- **eu_ai_act**: Art.6(4), Art.9(1)-(2), Art.9(9), Art.27, Art.55(1)(b)
- **nist_800_171_r3**: 03.11.01
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: A1.c, A2.a, A2.b, A4.a, B3.a, D1.a, D2.b
- **owasp_llm_top10_2026**: LLM01
- **bsi_grundschutz_pp**: GC.7.2, STM.4.1, UMS.1.2, PERF.1.3, BES.4.1, DLS.3.2, SENS.12.1, DET.5.8
- **bsi_c5**: OIS-05, OIS-07, OIS-08, OIS-10, OPS-31, IAM-08, CRY-01, DEV-11, SSO-02, SSO-03, BCM-02

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
