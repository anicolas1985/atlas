# PL-02 · System Security and Privacy Plans

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/PL-02.json)

## Requisito original (inglés)

a. Develop security and privacy plans for the system that:
1. Are consistent with the organization’s enterprise architecture;
2. Explicitly define the constituent system components;
3. Describe the operational context of the system in terms of mission and business processes;
4. Identify the individuals that fulfill system roles and responsibilities;
5. Identify the information types processed, stored, and transmitted by the system;
6. Provide the security categorization of the system, including supporting rationale;
7. Describe any specific threats to the system that are of concern to the organization;
8. Provide the results of a privacy risk assessment for systems processing personally identifiable information;
9. Describe the operational environment for the system and any dependencies on or connections to other systems or system components;
10. Provide an overview of the security and privacy requirements for the system;
11. Identify any relevant control baselines or overlays, if applicable;
12. Describe the controls in place or planned for meeting the security and privacy requirements, including a rationale for any tailoring decisions;
13. Include risk determinations for security and privacy architecture and design decisions;
14. Include security- and privacy-related activities affecting the system that require planning and coordination with [Assignment: organization-defined individuals or groups]; and
15. Are reviewed and approved by the authorizing official or designated representative prior to plan implementation.
b. Distribute copies of the plans and communicate subsequent changes to the plans to [Assignment: organization-defined personnel or roles];
c. Review the plans [Assignment: organization-defined frequency];
d. Update the plans to address changes to the system and environment of operation or problems identified during plan implementation or control assessments; and
e. Protect the plans from unauthorized disclosure and modification.

## Orientación complementaria

System security and privacy plans are scoped to the system and system components within the defined authorization boundary and contain an overview of the security and privacy requirements for the system and the controls selected to satisfy the requirements. The plans describe the intended application of each selected control in the context of the system with a sufficient level of detail to correctly implement the control and to subsequently assess the effectiveness of the control. The control documentation describes how system-specific and hybrid controls are implemented and the plans and expectations regarding the functionality of the system. System security and privacy plans can also be used in the design and development of systems in support of life cycle-based security and privacy engineering processes. System security and privacy plans are living documents that are updated and adapted throughout the system development life cycle (e.g., during capability determination, analysis of alternatives, requests for proposal, and design reviews). [Section 2.1] describes the different types of requirements that are relevant to organizations during the system development life cycle and the relationship between requirements and controls.

Organizations may develop a single, integrated security and privacy plan or maintain separate plans. Security and privacy plans relate security and privacy requirements to a set of controls and control enhancements. The plans describe how the controls and control enhancements meet the security and privacy requirements but do not provide detailed, technical descriptions of the design or implementation of the controls and control enhancements. Security and privacy plans contain sufficient information (including specifications of control parameter values for selection and assignment operations explicitly or by reference) to enable a design and implementation that is unambiguously compliant with the intent of the plans and subsequent determinations of risk to organizational operations and assets, individuals, other organizations, and the Nation if the plan is implemented.

Security and privacy plans need not be single documents. The plans can be a collection of various documents, including documents that already exist. Effective security and privacy plans make extensive use of references to policies, procedures, and additional documents, including design and implementation specifications where more detailed information can be obtained. The use of references helps reduce the documentation associated with security and privacy programs and maintains the security- and privacy-related information in other established management and operational areas, including enterprise architecture, system development life cycle, systems engineering, and acquisition. Security and privacy plans need not contain detailed contingency plan or incident response plan information but can instead provide—explicitly or by reference—sufficient information to define what needs to be accomplished by those plans.

Security- and privacy-related activities that may require coordination and planning with other individuals or groups within the organization include assessments, audits, inspections, hardware and software maintenance, acquisition and supply chain risk management, patch management, and contingency plan testing. Planning and coordination include emergency and nonemergency (i.e., planned or non-urgent unplanned) situations. The process defined by organizations to plan and coordinate security- and privacy-related activities can also be included in other documents, as appropriate.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **PL-02(01) Concept of Operations**: 
- **PL-02(02) Functional Architecture**: 
- **PL-02(03) Plan and Coordinate with Other Organizational Entities**: 

## Patrones que referencian este control

- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-018 · Sistema de gestión de seguridad de información](../../../patrones/SP-018/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-043 · Métricas de seguridad](../../../patrones/SP-043/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 7.5, 10.2, A.5.8, A.5.34
- **iso_27002_2022**: 5.8, 5.34
- **cobit_2019**: APO13, BAI02
- **pci_dss_v4**: 1.2.3, 6.5.2, 12.3.2, 12.5.2, 12.5.2.1, 12.5.3
- **nist_csf_2**: ID.AM-03, ID.AM-08, ID.IM-01, ID.IM-02, ID.IM-03, ID.IM-04
- **cis_controls_v8**: CIS 12.4
- **soc2_tsc**: CC2.1, CC2.2, CC5.1, CC5.2
- **finos_ccc**: 
- **iso_42001_2023**: A.2.2, A.6.2.7
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.2, Hygiene.36, Hygiene.5, SecNumCloud.6.2
- **osfi_b13**: B-13.1.2, B-13.1.3
- **finma_circular**: IV.A(23), IV.A(24), IV.A(25), IV.B.a(48)
- **gdpr**: Art.25(1), Art.35(1), Art.35(7)
- **dora**: Art.6(1), Art.6(2)
- **bio2**: 5.37
- **rbi_csf**: 
- **fisc**: FISC.T1
- **lgpd_bcb**: LGPD.Art.37-38, LGPD.Art.50, LGPD.BCB.Integration
- **hkma_tme1**: 7.1, 7.5
- **mlps_2**: 8.1.6, 8.1.9.2
- **dnb_good_practice**: DNB.1.1, DNB.19.3, DNB.6.1
- **cra**: CRA.Info.4, CRA.Info.8a
- **swift_cscf**: 
- **cbb_tm**: TM-2, TM-3
- **cbuae**: CR-14
- **qatar_nia**: GV, RM
- **uae_ia**: T3
- **bog_cisd**: CISD-COMP, CISD-I, CISD-ISMS
- **bom_ctrm**: 1.3, 3.1
- **cbe_csf**: GOV-1, GOV-3
- **cbn_csf**: Part1.3, Part3.1, Part6.2
- **popia**: s17, s19
- **sa_js2**: JS2-5, JS2-9
- **bcbs_239**: Principle 1, Principle 8, Principle 9
- **cpmi_pfmi**: PFMI.P15, PFMI.P17, PFMI.P3
- **ecb_croe**: CROE.2.1.1
- **ffiec_is**: I.B, II.C.1, II.C.3, II.C.4, IV.A.4
- **hipaa_sr**: §164.308(a)(1)(i), §164.308(a)(1)(ii)(B), §164.310(a)(2)(ii), §164.314(b)(1), §164.314(b)(2), §164.316(a), §164.316(b)(1), §164.316(b)(2)(ii), §164.316(b)(2)(iii)
- **iosco_cyber**: GOV-1, PFMI-3
- **nydfs_500**: 500.19, 500.2, 500.3
- **sebi_cscrf**: CLASSIFY, GV.PO
- **cmmc_2**: CA
- **nerc_cip**: CIP-003-9
- **nrc_73_54**: 73.54(b), RG5.71-C-PL
- **tsa_psd**: SD-2 Sec E
- **ieee_1686**: 
- **ferc_cip**: Order 706
- **doe_c2m2**: PROGRAM
- **api_1164**: 
- **awia**: AWWA Sec 1
- **iaea_nss**: Sec 3
- **pci_pts**: 
- **fips_140**: 
- **cbest**: CBEST.1
- **tiber_eu**: TIBER.PREP
- **pci_hsm**: 1
- **common_criteria**: CC Part 1 — PP, CC Part 1 — ST
- **isae_3402**: Clause 1, Clause 2, Clause 3, Clause 8, Clause 9
- **fca_sysc_13**: SYSC 13.1-2, SYSC 13.6.5
- **fda_21_cfr_11**: §11.1, §11.10(j), §11.10(k)
- **fda_cyber**: 524B-4, CRA-3, SPDF-1, SPDF-3, TM-3, TR-1, TR-3
- **hitrust_csf**: 00.a, 00.c, 03.b, 04.a, 04.b, 06.a
- **iso_27799**: 12.1, H.1
- **lloyds_ms**: MS8.1
- **naic_ds**: 4, 4B, 4E, 9
- **nhs_dspt**: NDG-5.1, NDG-9.1
- **pra_ss1_23**: P1.1, P1.3, P2.3, P3.5, P5.1
- **solvency_ii**: EIOPA-ICT-4.1
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: BCR-05, CCC-08, CEK-02, DSP-05, GRC-04, GRC-06, GRC-07, HRS-09, IVS-08
- **csa_aicm**: BCR-05, CCC-08, CEK-02, DSP-05, GRC-04, GRC-06, GRC-07, HRS-09, I&S-08
- **ccss_v9**: 
- **mica**: Art.34(5)
- **basel_sco60**: SCO60.1, SCO60.3, SCO60.60
- **bssc**: NOS-01, TIS-08, GSP-01
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: GOVERN 2.1, MAP 1.1, MAP 1.3, MAP 1.4, MAP 2.1, MAP 3.3, MAP 4.2, MEASURE 2.10
- **eu_ai_act**: Art.11
- **nist_800_171_r3**: 03.15.02
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: A2.a, A3.a, B4.c
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: GC.6.1, STM.1.1, STM.1.2, STM.2.1, STM.5.1, UMS.1.1, UMS.5.2, PERF.1.3, PERS.2.4, BES.1.6, ARCH.2.4, ARCH.2.5
- **bot_cyber**: 
- **bsi_c5**: OIS-01, OIS-03, COS-07, COM-01

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
