# IR-06 · Incident Reporting

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IR-06.json)

## Requisito original (inglés)

a. Require personnel to report suspected incidents to the organizational incident response capability within [Assignment: organization-defined time period]; and
b. Report incident information to [Assignment: organization-defined authorities].

## Orientación complementaria

The types of incidents reported, the content and timeliness of the reports, and the designated reporting authorities reflect applicable laws, executive orders, directives, regulations, policies, standards, and guidelines. Incident information can inform risk assessments, control effectiveness assessments, security requirements for acquisitions, and selection criteria for technology products.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **IR-06(01) Automated Reporting**: Report incidents using [Assignment: organization-defined automated mechanisms].
- **IR-06(02) Vulnerabilities Related to Incidents**: Report system vulnerabilities associated with reported incidents to [Assignment: organization-defined personnel or roles].
- **IR-06(03) Supply Chain Coordination**: Provide incident information to the provider of the product or service and other organizations involved in the supply chain or supply chain governance for systems or system components related to the incident.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-006 · Red inalámbrica privada](../../../patrones/SP-006/README.md)
- [SP-007 · Hotspot inalámbrico público](../../../patrones/SP-007/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.5, A.6.8
- **iso_27002_2022**: 5.5, 6.8
- **cobit_2019**: DSS02
- **pci_dss_v4**: 8.3.8, 9.5.1.3, 12.10.1
- **nist_csf_2**: RS.MA-01, RS.MA-02, RS.MA-03, RS.MA-04, RS.AN-06, RS.AN-07, RS.CO-02, RS.CO-03, RC.CO-03
- **cis_controls_v8**: CIS 17.2, CIS 17.3
- **soc2_tsc**: CC2.2, CC2.3, CC7.3, CC7.4, CC7.5, P6.3, P6.5, P6.6
- **finos_ccc**: CCC-C15
- **iso_42001_2023**: A.3.3, A.8.3, A.8.4
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(b), Art. 23, Art. 29
- **apra_cps_234**: Para 25, Para 26
- **mas_trm**: 
- **pra_op_resilience**: SS1/21-8.1, SS2/21-15.1
- **bsi_grundschutz**: DER.2.1
- **anssi**: Hygiene.40, SecNumCloud.17.1
- **osfi_b13**: B-13.1.4, B-13.2.5, B-13.3.4
- **finma_circular**: IV.A(44), IV.A(45), IV.A(46), IV.B.a(47), IV.D(73), IV.D(74)
- **gdpr**: Art.33(1), Art.33(2), Art.34(1), Art.34(3)
- **dora**: Art.11(7), Art.14, Art.19(1), Art.19(4), Art.20(1)
- **bio2**: 5.25, 5.26, 5.5, 6.8
- **rbi_csf**: Annex1.19, ITGRCA.27
- **fisc**: FISC.O4
- **lgpd_bcb**: LGPD.Art.48, LGPD.Art.49, BCB.Art.5, BCB.Art.8
- **hkma_tme1**: 4.3, 8.2
- **mlps_2**: 8.1.10.10, 8.1.5.4
- **dnb_good_practice**: DNB.15.2
- **cra**: CRA.Art14, CRA.II.4, CRA.II.5
- **swift_cscf**: SWIFT.7.1
- **cbb_tm**: TM-13, TM-16
- **cbuae**: CR-9
- **nca_ecc**: 2-13
- **qatar_nia**: IM
- **sama_csf**: 2.2, 3.6
- **uae_ia**: T11
- **bog_cisd**: CISD-COMP, CISD-VII
- **bom_ctrm**: 5.1
- **cbe_csf**: CD-2
- **cbn_csf**: Part3.6
- **popia**: s22, s73-99
- **sa_js2**: JS2-7.4, JS2-9
- **bot_cyber**: A2.8, S10
- **cpmi_pfmi**: CG.RR, PFMI.P17
- **ecb_croe**: CROE.2.5.1, CROE.2.5.3, CROE.2.7.2
- **ffiec_is**: III.C, III.D
- **hipaa_sr**: §164.308(a)(1)(ii)(D), §164.308(a)(6)(i), §164.308(a)(6)(ii), §164.314(a)(2), §164.314(b)(2)
- **iosco_cyber**: LE-1, RR-1, RR-4, SA-2
- **nydfs_500**: 500.16, 500.17
- **sebi_cscrf**: RC.CO, RS.CO
- **cmmc_2**: IR
- **nerc_cip**: CIP-008-6
- **nrc_73_54**: RG5.71-B-CP, 73.54(d)(4)
- **tsa_psd**: SD-1 Sec 2
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: RESPONSE
- **api_1164**: Sec 10
- **awia**: AWWA Sec 6
- **iaea_nss**: Sec 7
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: TIBER.BT
- **pci_hsm**: 10
- **common_criteria**: 
- **isae_3402**: Clause 10
- **fca_sysc_13**: SYSC 13.4
- **fda_21_cfr_11**: §11.300(c)
- **fda_cyber**: 524B-3, CVD-1, CVD-2, INC-1, INC-3
- **hitrust_csf**: 11.a, 11.b
- **iso_27799**: 16.2, 16.3
- **lloyds_ms**: CRM.3, MS8.5
- **naic_ds**: 4F-a, 5, 6-a, 6-b
- **nhs_dspt**: NDG-6.1, NDG-6.2, NDG-6.3, NDG-6.4
- **pra_ss1_23**: P5.3
- **solvency_ii**: EIOPA-ICT-4.9
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: BCR-07, CEK-19, DSP-18, SEF-07, SEF-08
- **csa_aicm**: BCR-07, CEK-19, DSP-18, SEF-07, SEF-08, SEF-09
- **ccss_v9**: 1.06.2, 2.04.2
- **mica**: Art.62(8)
- **basel_sco60**: SCO60.23, SCO60.73, SCO60.82
- **bssc**: GSP-05, GSP-08
- **sec_custody_digital**: SEC-CD-11
- **dpdpa**: Act.8(6), Rules.7(2)
- **nist_ai_rmf_1**: GOVERN 4.3, MANAGE 4.3
- **eu_ai_act**: Art.20, Art.26(5), Art.55(1)(c), Art.73
- **nist_800_171_r3**: 03.06.02
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI09
- **ncsc_caf**: B6.a, C1.c, C1.e, D1.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: VRB.7.1, ASST.6.1, BES.5.10, SENS.2.2, SENS.2.8, SENS.7.4, DET.2.1, REA.2.6
- **bsi_c5**: OIS-06, SIM-01, SIM-04, SIM-05, SIM-06

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
