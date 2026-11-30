# PM-01 · Information Security Program Plan

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/PM-01.json)

## Requisito original (inglés)

a. Develop and disseminate an organization-wide information security program plan that:
1. Provides an overview of the requirements for the security program and a description of the security program management controls and common controls in place or planned for meeting those requirements;
2. Includes the identification and assignment of roles, responsibilities, management commitment, coordination among organizational entities, and compliance;
3. Reflects the coordination among organizational entities responsible for information security; and
4. Is approved by a senior official with responsibility and accountability for the risk being incurred to organizational operations (including mission, functions, image, and reputation), organizational assets, individuals, other organizations, and the Nation;
b. Review and update the organization-wide information security program plan [Assignment: organization-defined frequency] and following [Assignment: organization-defined events]; and
c. Protect the information security program plan from unauthorized disclosure and modification.

## Orientación complementaria

An information security program plan is a formal document that provides an overview of the security requirements for an organization-wide information security program and describes the program management controls and common controls in place or planned for meeting those requirements. An information security program plan can be represented in a single document or compilations of documents. Privacy program plans and supply chain risk management plans are addressed separately in PM-18 and SR-2, respectively.

An information security program plan documents implementation details about program management and common controls. The plan provides sufficient information about the controls (including specification of parameters for assignment and selection operations, explicitly or by reference) to enable implementations that are unambiguously compliant with the intent of the plan and a determination of the risk to be incurred if the plan is implemented as intended. Updates to information security program plans include organizational changes and problems identified during plan implementation or control assessments.

Program management controls may be implemented at the organization level or the mission or business process level, and are essential for managing the organization’s information security program. Program management controls are distinct from common, system-specific, and hybrid controls because program management controls are independent of any particular system. Together, the individual system security plans and the organization-wide information security program plan provide complete coverage for the security controls employed within the organization.

Common controls available for inheritance by organizational systems are documented in an appendix to the organization’s information security program plan unless the controls are included in a separate security plan for a system. The organization-wide information security program plan indicates which separate security plans contain descriptions of common controls.

Events that may precipitate an update to the information security program plan include, but are not limited to, organization-wide assessment or audit findings, security incidents or breaches, or changes in laws, executive orders, directives, regulations, policies, standards, and guidelines.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control


## Patrones que referencian este control

- [SP-018 · Sistema de gestión de seguridad de información](../../../patrones/SP-018/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 4.1, 4.2, 4.3, 4.4, 5.2, 5.3, 6.1, 6.2, 7.4, 7.5, 8.1, 9.3, 10.1, A.5.1, A.5.2, A.5.4, A.5.31, A.5.36
- **iso_27002_2022**: 5.1, 5.2, 5.4, 5.31, 5.36
- **cobit_2019**: APO01, APO02, APO04, APO13, BAI05, EDM01, EDM02, EDM05, MEA03
- **pci_dss_v4**: 12.1.1, 12.1.2, 12.1.3, 12.4.1
- **nist_csf_2**: GV.OC-03, GV.PO-01, GV.PO-02, GV.OV-01, GV.SC-03, ID.IM-01, ID.IM-02, ID.IM-03
- **cis_controls_v8**: 
- **soc2_tsc**: CC1.2, CC1.3, CC2.2, CC5.3
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 2-1 4.2
- **asd_e8**: 
- **nis2**: Art. 21(2)(a)
- **apra_cps_234**: Para 15, Para 16-17
- **mas_trm**: 3, 4
- **pra_op_resilience**: SS1/21-3.2, SS2/21-3.1, PS6/21-1.1
- **bsi_grundschutz**: ISMS.1, ORP.1, ORP.5
- **anssi**: Hygiene.2, SecNumCloud.6.1, SecNumCloud.6.2, RGS.1.3
- **osfi_b13**: 
- **finma_circular**: IV.A(23)
- **gdpr**: 
- **dora**: Art.5(1), Art.9(1)
- **bio2**: 5.1, 5.31
- **rbi_csf**: ITGRCA.4, ITGRCA.5, ITGRCA.6, ITGRCA.7, ITGRCA.23, ITGRCA.24
- **fisc**: FISC.O1
- **lgpd_bcb**: LGPD.Art.50, BCB.Art.2, BCB.Art.3, BCB.Art.17, LGPD.BCB.Integration
- **hkma_tme1**: 1.4, 3.1, 3.2
- **mlps_2**: 8.1.6
- **dnb_good_practice**: DNB.1.1, DNB.1.2, DNB.5.1, DNB.5.2, DNB.16.4
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-1, TM-2, TM-3
- **cbuae**: CR-1
- **nca_ecc**: 1-1, 1-2, 1-3, 1-7
- **qatar_nia**: GV
- **sama_csf**: 1.1, 1.2, 1.3, 1.8, 2.2
- **uae_ia**: T1, T3
- **bog_cisd**: CISD-I, CISD-II, CISD-ISMS
- **bom_ctrm**: 1.1, 1.3, 1.4
- **cbe_csf**: GOV-1
- **cbn_csf**: Part1.1, Part1.3, Part6.1, Part7.1
- **popia**: s19, s8
- **sa_js2**: JS2-4, JS2-5
- **bcbs_239**: Principle 1
- **bot_cyber**: A1.1, A1.2, A1.3
- **cpmi_pfmi**: CG.GOV, PFMI.P15, PFMI.P2, PFMI.P3
- **ecb_croe**: CROE.2.1.1
- **ffiec_is**: Appendix A, I.A, I.B, II.C.1
- **hipaa_sr**: §164.308(a)(1)(i), §164.308(a)(2), §164.316(a), §164.316(b)(1), §164.316(b)(2)(ii), §164.316(b)(2)(iii)
- **iosco_cyber**: GOV-1, GOV-2, PFMI-2, PFMI-3
- **nydfs_500**: 500.19, 500.2, 500.3, 500.4
- **sebi_cscrf**: CERTIF, CLASSIFY, GV.OC, GV.PO, GV.RM
- **nerc_cip**: CIP-003-9, CIP-011-3, CIP-012-2, CIP-013-2, CIP-014-3
- **nrc_73_54**: 73.54(a), 73.54(b)
- **tsa_psd**: SD-1 Sec 1, SD-2 Sec E
- **ieee_1686**: 
- **ferc_cip**: Order 706, Order 893
- **doe_c2m2**: PROGRAM
- **api_1164**: 
- **awia**: AWWA Sec 1
- **iaea_nss**: Sec 3
- **pci_pts**: 
- **fips_140**: 
- **cbest**: CBEST.1
- **tiber_eu**: TIBER.PREP
- **pci_hsm**: 1
- **common_criteria**: 
- **isae_3402**: Clause 1, Clause 2, Clause 3
- **fca_sysc_13**: SYSC 13.1-2, SYSC 13.3, SYSC 13.G.1
- **fda_21_cfr_11**: §11.1
- **fda_cyber**: 524B-4, SPDF-1
- **hitrust_csf**: 00.a, 00.c, 04.a, 04.b, 05.a, 13.a
- **iso_27799**: 18.1, 5.1, 5.2, 6.1, H.1
- **lloyds_ms**: CRM.1, GOV.1, MS10.1, MS8.1, MS8.2
- **naic_ds**: 10, 4, 4C, 4E, 7, 9
- **nhs_dspt**: NDG-9.1
- **pra_ss1_23**: P2.1, P2.2, P2.3
- **solvency_ii**: Art.41(1), Art.44(1), DR.258, DR.260, DR.266, EIOPA-ICT-4.1, EIOPA-ICT-4.2
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: GRC-01, GRC-03, GRC-05, GRC-06, GRC-07, SEF-02, STA-01, STA-13
- **csa_aicm**: GRC-01, GRC-03, GRC-05, GRC-06, GRC-07, GRC-09, GRC-10, GRC-12, GRC-14, SEF-02, STA-01, STA-13
- **ccss_v9**: 
- **mica**: Art.34(1), Art.36(1), Art.43(1), Art.54(1), Art.59(1), Art.63(2), Art.64(1), Art.65(1), Art.73(1), Art.62(7), Art.86(1), Art.92(1), Art.94(1), Art.111(1), Art.83(1), Art.84(1)
- **basel_sco60**: SCO60.1, SCO60.3, SCO60.50, SCO60.60
- **bssc**: NOS-01, GSP-01
- **sec_custody_digital**: SEC-CD-01, SEC-CD-14, SEC-CD-17, SEC-CD-18, SEC-CD-19, SEC-CD-20
- **dpdpa**: Rules.6(1)(g)
- **nist_ai_rmf_1**: GOVERN 1.2
- **eu_ai_act**: Art.17
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: A1.a, A1.b, B1.a, B6.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: GC.1.1, GC.1.2, GC.3.1, GC.5.1, GC.9.1, GC.10.1, GC.11.1, VRB.1.1, VRB.2.2, RISK.1.5, PERS.2.1, PERS.2.4
- **bsi_c5**: OIS-01, OIS-02, SP-01, SP-02, COM-01

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
