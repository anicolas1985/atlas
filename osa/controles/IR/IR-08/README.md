# IR-08 · Incident Response Plan

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IR-08.json)

## Requisito original (inglés)

a. Develop an incident response plan that:
1. Provides the organization with a roadmap for implementing its incident response capability;
2. Describes the structure and organization of the incident response capability;
3. Provides a high-level approach for how the incident response capability fits into the overall organization;
4. Meets the unique requirements of the organization, which relate to mission, size, structure, and functions;
5. Defines reportable incidents;
6. Provides metrics for measuring the incident response capability within the organization;
7. Defines the resources and management support needed to effectively maintain and mature an incident response capability;
8. Addresses the sharing of incident information;
9. Is reviewed and approved by [Assignment: organization-defined personnel or roles] [Assignment: organization-defined frequency]; and
10. Explicitly designates responsibility for incident response to [Assignment: organization-defined entities, personnel, or roles].
b. Distribute copies of the incident response plan to [Assignment: organization-defined incident response personnel (identified by name and/or by role) and organizational elements];
c. Update the incident response plan to address system and organizational changes or problems encountered during plan implementation, execution, or testing;
d. Communicate incident response plan changes to [Assignment: organization-defined incident response personnel (identified by name and/or by role) and organizational elements]; and
e. Protect the incident response plan from unauthorized disclosure and modification.

## Orientación complementaria

It is important that organizations develop and implement a coordinated approach to incident response. Organizational mission and business functions determine the structure of incident response capabilities. As part of the incident response capabilities, organizations consider the coordination and sharing of information with external organizations, including external service providers and other organizations involved in the supply chain. For incidents involving personally identifiable information (i.e., breaches), include a process to determine whether notice to oversight organizations or affected individuals is appropriate and provide that notice accordingly.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **IR-08(01) Breaches**: Include the following in the Incident Response Plan for breaches involving personally identifiable information:
a. A process to determine if notice to individuals or other organizations, including oversight organizations, is needed;
b. An assessment process to determine the extent of the harm, embarrassment, inconvenience, or unfairness to affected individuals and any mechanisms to mitigate such harms; and
c. Identification of applicable privacy requirements.

## Patrones que referencian este control

- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 7.5, A.5.24
- **iso_27002_2022**: 5.24
- **cobit_2019**: DSS02
- **pci_dss_v4**: 12.10.1, 12.10.2, 12.10.3, 12.10.5, 12.10.6
- **nist_csf_2**: ID.IM-01, ID.IM-02, ID.IM-03, ID.IM-04, DE.AE-03, DE.AE-08, RS.MA-01, RS.MA-05, RS.AN-08, RC.RP-01, RC.RP-02, RC.RP-04, RC.RP-06
- **cis_controls_v8**: CIS 17.1, CIS 17.2, CIS 17.4, CIS 17.5, CIS 17.6, CIS 17.9
- **soc2_tsc**: CC7.3, CC7.4, CC7.5, P6.6
- **finos_ccc**: CCC-C15
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(b)
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: DER.2.1
- **anssi**: 
- **osfi_b13**: 
- **finma_circular**: 
- **gdpr**: 
- **dora**: Art.17(1)
- **bio2**: 5.24
- **rbi_csf**: Annex1.19, ITGRCA.27
- **fisc**: FISC.O4
- **lgpd_bcb**: LGPD.Art.48, BCB.Art.5, BCB.Art.8, BCB.Art.5-Supp
- **hkma_tme1**: 8.2
- **mlps_2**: 8.1.10.10, 8.1.10.11
- **dnb_good_practice**: DNB.15.1
- **cra**: CRA.Art14
- **swift_cscf**: SWIFT.7.1
- **cbb_tm**: TM-13
- **cbuae**: CR-9
- **nca_ecc**: 2-13
- **qatar_nia**: IM
- **sama_csf**: 3.6
- **uae_ia**: T11
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 5.1
- **cbe_csf**: CD-2
- **cbn_csf**: Part3.6
- **popia**: s22
- **sa_js2**: JS2-7.4
- **bcbs_239**: Principle 13
- **bot_cyber**: A1.2, A2.8, S10
- **cpmi_pfmi**: CG.RR, PFMI.P17
- **ecb_croe**: CROE.2.5.1
- **ffiec_is**: III.D
- **hipaa_sr**: §164.308(a)(6)(i), §164.308(a)(6)(ii)
- **iosco_cyber**: PFMI-17, RR-1, RR-5
- **nydfs_500**: 500.16
- **sebi_cscrf**: CCMP, RS.IM, RS.MA
- **cmmc_2**: IR
- **nerc_cip**: CIP-008-6
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: RESPONSE
- **api_1164**: Sec 10
- **awia**: Sec 2013(b), AWWA Sec 6
- **iaea_nss**: Sec 7
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: TIBER.BT
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: INC-1
- **hitrust_csf**: 11.a
- **iso_27799**: 16.1
- **lloyds_ms**: CRM.3, MS8.5
- **naic_ds**: 4F-a
- **nhs_dspt**: NDG-6.1
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.9
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: SEF-01, SEF-03
- **csa_aicm**: SEF-01, SEF-03
- **ccss_v9**: 1.06.1, 1.06.3, 1.06.4
- **mica**: Art.64(1), Art.62(8)
- **basel_sco60**: SCO60.50, SCO60.73
- **bssc**: GSP-05
- **sec_custody_digital**: SEC-CD-11
- **dpdpa**: Act.8(6), Rules.7(1), Rules.7(2)
- **nist_ai_rmf_1**: MANAGE 2.3, MANAGE 4.3
- **eu_ai_act**: Art.17
- **nist_800_171_r3**: 03.06.05
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: D1.a, D1.b, D1.c, D2.b
- **owasp_llm_top10_2026**: LLM02, LLM09
- **bsi_grundschutz_pp**: VRB.7.1, DET.2.1, DET.2.2, REA.1.1, REA.1.2, REA.2.6
- **bsi_c5**: OPS-19, OPS-23, SIM-01, SIM-02, SIM-03, SIM-04

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
