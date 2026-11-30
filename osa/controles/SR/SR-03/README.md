# SR-03 · Supply Chain Controls and Processes

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SR-03-supply-chain-controls-and-processes.json)

## Requisito original (inglés)

a. Establish a process or processes to identify and address weaknesses or deficiencies in the supply chain elements and processes of [Assignment: organization-defined system or system component] in coordination with [Assignment: organization-defined supply chain personnel];
b. Employ the following controls to protect against supply chain risks to the system, system component, or system service and to limit the harm or consequences from supply chain-related events: [Assignment: organization-defined supply chain controls]; and
c. Document the selected and implemented supply chain processes and controls in [Selection (one): security and privacy plans; supply chain risk management plan; [Assignment: organization-defined document]].

## Orientación complementaria

Supply chain elements include organizations, entities, or tools employed for the research and development, design, manufacturing, acquisition, delivery, integration, operations and maintenance, and disposal of systems and system components. Supply chain processes include hardware, software, and firmware development processes; shipping and handling procedures; personnel security and physical security programs; configuration management tools, techniques, and measures to maintain provenance; or other programs, processes, or procedures associated with the development, acquisition, maintenance and disposal of systems and system components. Supply chain elements and processes may be provided by organizations, system integrators, or external providers. Weaknesses or deficiencies in supply chain elements or processes represent potential vulnerabilities that can be exploited by adversaries to cause harm to the organization and affect its ability to carry out its core missions or business functions. Supply chain personnel are individuals with roles and responsibilities in the supply chain.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SR-03(01) Diverse Supply Base**: Employ a diverse set of sources for the following system components and services: [Assignment: organization-defined system components and services].
- **SR-03(02) Limitation of Harm**: Employ the following controls to limit harm from potential adversaries identifying and targeting the organizational supply chain: [Assignment: organization-defined controls].
- **SR-03(03) Sub-tier Flow Down**: Ensure that the controls included in the contracts of prime contractors are also included in the contracts of subcontractors.

## Patrones que referencian este control

- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-018 · Sistema de gestión de seguridad de información](../../../patrones/SP-018/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.20, A.5.21
- **iso_27002_2022**: 5.20, 5.21
- **cobit_2019**: APO10
- **pci_dss_v4**: 
- **nist_csf_2**: GV.OC-02, GV.SC-01, GV.SC-02, GV.SC-03, GV.SC-05, GV.SC-07, GV.SC-08, GV.SC-09, GV.SC-10, RS.MA-01, RS.CO-02, RS.CO-03
- **cis_controls_v8**: 
- **soc2_tsc**: CC9.2
- **finos_ccc**: 
- **iso_42001_2023**: A.10.3
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(d)
- **apra_cps_234**: Para 29-33
- **mas_trm**: 16
- **pra_op_resilience**: SS2/21-6.1, SS2/21-8.1, SS2/21-14.1
- **bsi_grundschutz**: 
- **anssi**: Hygiene.42, Hygiene.9, SecNumCloud.16.1, SecNumCloud.16.2
- **osfi_b13**: B-13.4.1
- **finma_circular**: V(104), V(105), V(106), V(107), V(108)
- **gdpr**: Art.28(1), Art.28(2), Art.28(4)
- **dora**: Art.28(2), Art.29(1), Art.30(2)
- **bio2**: 5.19, 5.20, 5.21
- **rbi_csf**: Annex1.11, ITGRCA.10
- **fisc**: FISC.T9, FISC.O6
- **lgpd_bcb**: BCB.Art.11, BCB.Art.12, BCB.Art.11-Supp
- **hkma_tme1**: 
- **mlps_2**: 8.1.10.12, 8.1.9.4
- **dnb_good_practice**: DNB.14.2, DNB.16.3
- **cra**: CRA.I.1
- **swift_cscf**: SWIFT.2.8
- **cbb_tm**: TM-15
- **cbuae**: CR-12
- **nca_ecc**: 4-1, 4-2
- **qatar_nia**: SD
- **sama_csf**: 4.1, 4.2
- **uae_ia**: T10
- **bog_cisd**: CISD-XI, CISD-XII, CISD-XVI
- **bom_ctrm**: 3.9
- **cbe_csf**: CTO-11, OVM-1
- **cbn_csf**: Part2.4
- **popia**: s20, s21
- **sa_js2**: JS2-8.7
- **bot_cyber**: A2.10
- **cpmi_pfmi**: CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.2.3
- **ffiec_is**: II.C.14, II.C.20
- **hipaa_sr**: §164.314(a)(1), §164.314(a)(2)
- **iosco_cyber**: GOV-5, PROT-7
- **nydfs_500**: 500.11
- **sebi_cscrf**: GV.SC
- **nerc_cip**: CIP-010-4, CIP-013-2
- **nrc_73_54**: RG5.71-C-SR
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: Order 829, Order 850
- **doe_c2m2**: THIRD
- **api_1164**: Sec 12
- **awia**: AWWA Sec 7
- **iaea_nss**: Sec 6
- **pci_pts**: G
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 7
- **fca_sysc_13**: SYSC 13.9.1, SYSC 13.9.3, SYSC 13.9.5
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 05.b
- **iso_27799**: 14.1, 15.1, 15.2
- **lloyds_ms**: MS8.8, MS9.3
- **naic_ds**: 4D
- **nhs_dspt**: NDG-10.1, NDG-10.3, NDG-10.4
- **pra_ss1_23**: 
- **solvency_ii**: Art.49(1), Art.49(2), DR.272, EIOPA-Cloud-GL3
- **owasp_masvs_v2**: MASVS-CODE-3
- **csa_ccm_v4**: STA-02, STA-08, STA-14
- **csa_aicm**: STA-02, STA-08, STA-14
- **ccss_v9**: 
- **mica**: Art.66(1)
- **basel_sco60**: SCO60.4, SCO60.41, SCO60.54
- **bssc**: NOS-02, GSP-07
- **sec_custody_digital**: SEC-CD-10
- **dpdpa**: 
- **nist_ai_rmf_1**: GOVERN 6.1, GOVERN 6.2, MAP 4.1, MAP 4.2, MANAGE 3.1
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.17.03
- **nist_ssdf**: PO.1.1, PO.1.2, PO.1.3, PS.3.2, PW.4.1, PW.4.4, RV.1.1
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: A4.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BES.3.2, BES.5.6, BES.8.1, DLS.3.5, KONF.2.7
- **bsi_c5**: SSO-01

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
