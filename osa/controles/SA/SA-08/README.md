# SA-08 · Security and Privacy Engineering Principles

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SA-08.json)

## Requisito original (inglés)

Apply the following systems security and privacy engineering principles in the specification, design, development, implementation, and modification of the system and system components: [Assignment: organization-defined systems security and privacy engineering principles].

## Orientación complementaria

Systems security and privacy engineering principles are closely related to and implemented throughout the system development life cycle (see SA-03). Organizations can apply systems security and privacy engineering principles to new systems under development or to systems undergoing upgrades. For existing systems, organizations apply systems security and privacy engineering principles to system upgrades and modifications to the extent feasible, given the current state of hardware, software, and firmware components within those systems.

The application of systems security and privacy engineering principles helps organizations develop trustworthy, secure, and resilient systems and reduces the susceptibility to disruptions, hazards, threats, and the creation of privacy problems for individuals. Examples of system security and privacy engineering principles include: developing layered protections; establishing security and privacy policies, architecture, and controls as the foundation for design and development; incorporating security and privacy requirements into the system development life cycle; delineating physical and logical security boundaries; ensuring that developers are trained on how to build secure software; tailoring controls to meet organizational needs; and performing threat modeling to identify use cases, threat agents, attack vectors and patterns, design patterns, and compensating controls needed to mitigate risk.

Organizations that apply systems security and privacy engineering concepts and principles can facilitate the development of trustworthy, secure systems, system components, and system services; reduce risk to acceptable levels; and make informed risk management decisions. System security engineering principles can also be used to protect against certain supply chain risks, including incorporating tamper-resistant hardware into a design.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SA-08(01) Clear Abstractions**: Implement the security design principle of clear abstractions.
- **SA-08(02) Least Common Mechanism**: Implement the security design principle of least common mechanism in [Assignment: organization-defined systems or system components].
- **SA-08(03) Modularity and Layering**: Implement the security design principles of modularity and layering in [Assignment: organization-defined systems or system components].
- **SA-08(04) Partially Ordered Dependencies**: Implement the security design principle of partially ordered dependencies in [Assignment: organization-defined systems or system components].
- **SA-08(05) Efficiently Mediated Access**: Implement the security design principle of efficiently mediated access in [Assignment: organization-defined systems or system components].
- **SA-08(06) Minimized Sharing**: Implement the security design principle of minimized sharing in [Assignment: organization-defined systems or system components].
- **SA-08(07) Reduced Complexity**: Implement the security design principle of reduced complexity in [Assignment: organization-defined systems or system components].
- **SA-08(08) Secure Evolvability**: Implement the security design principle of secure evolvability in [Assignment: organization-defined systems or system components].
- **SA-08(09) Trusted Components**: Implement the security design principle of trusted components in [Assignment: organization-defined systems or system components].
- **SA-08(10) Hierarchical Trust**: Implement the security design principle of hierarchical trust in [Assignment: organization-defined systems or system components].
- **SA-08(11) Inverse Modification Threshold**: Implement the security design principle of inverse modification threshold in [Assignment: organization-defined systems or system components].
- **SA-08(12) Hierarchical Protection**: Implement the security design principle of hierarchical protection in [Assignment: organization-defined systems or system components].
- **SA-08(13) Minimized Security Elements**: Implement the security design principle of minimized security elements in [Assignment: organization-defined systems or system components].
- **SA-08(14) Least Privilege**: Implement the security design principle of least privilege in [Assignment: organization-defined systems or system components].
- **SA-08(15) Predicate Permission**: Implement the security design principle of predicate permission in [Assignment: organization-defined systems or system components].
- **SA-08(16) Self-reliant Trustworthiness**: Implement the security design principle of self-reliant trustworthiness in [Assignment: organization-defined systems or system components].
- **SA-08(17) Secure Distributed Composition**: Implement the security design principle of secure distributed composition in [Assignment: organization-defined systems or system components].
- **SA-08(18) Trusted Communications Channels**: Implement the security design principle of trusted communications channels in [Assignment: organization-defined systems or system components].
- **SA-08(19) Continuous Protection**: Implement the security design principle of continuous protection in [Assignment: organization-defined systems or system components].
- **SA-08(20) Secure Metadata Management**: Implement the security design principle of secure metadata management in [Assignment: organization-defined systems or system components].
- **SA-08(21) Self-analysis**: Implement the security design principle of self-analysis in [Assignment: organization-defined systems or system components].
- **SA-08(22) Accountability and Traceability**: Implement the security design principle of accountability and traceability in [Assignment: organization-defined systems or system components].
- **SA-08(23) Secure Defaults**: Implement the security design principle of secure defaults in [Assignment: organization-defined systems or system components].
- **SA-08(24) Secure Failure and Recovery**: Implement the security design principle of secure failure and recovery in [Assignment: organization-defined systems or system components].
- **SA-08(25) Economic Security**: Implement the security design principle of economic security in [Assignment: organization-defined systems or system components].
- **SA-08(26) Performance Security**: Implement the security design principle of performance security in [Assignment: organization-defined systems or system components].
- **SA-08(27) Human Factored Security**: Implement the security design principle of human factored security in [Assignment: organization-defined systems or system components].
- **SA-08(28) Acceptable Security**: Implement the security design principle of acceptable security in [Assignment: organization-defined systems or system components].
- **SA-08(29) Repeatable and Documented Procedures**: Implement the security design principle of repeatable and documented procedures in [Assignment: organization-defined systems or system components].
- **SA-08(30) Procedural Rigor**: Implement the security design principle of procedural rigor in [Assignment: organization-defined systems or system components].
- **SA-08(31) Secure System Modification**: Implement the security design principle of secure system modification in [Assignment: organization-defined systems or system components].
- **SA-08(32) Sufficient Documentation**: Implement the security design principle of sufficient documentation in [Assignment: organization-defined systems or system components].
- **SA-08(33) Minimization**: Implement the privacy principle of minimization using [Assignment: organization-defined processes].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-004 · Publicación y localización SOA](../../../patrones/SP-004/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.27, A.8.28
- **iso_27002_2022**: 8.27, 8.28
- **cobit_2019**: APO03, APO04, BAI02, BAI03
- **pci_dss_v4**: 6.2.1, 6.2.4
- **nist_csf_2**: ID.AM-08, ID.IM-01, ID.IM-02, ID.IM-03, PR.DS-10, PR.PS-06, PR.IR-03
- **cis_controls_v8**: CIS 16.10
- **soc2_tsc**: CC8.1
- **finos_ccc**: 
- **iso_42001_2023**: A.6.1.2, A.6.1.3
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(e)
- **apra_cps_234**: 
- **mas_trm**: 5, 6
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.23, Hygiene.36, SecNumCloud.15.3
- **osfi_b13**: B-13.2.2, B-13.3.2
- **finma_circular**: IV.A(28), IV.A(29), IV.B.d(59)
- **gdpr**: Art.25(1), Art.25(2), Rec.78
- **dora**: Art.7(1), Art.9(1)
- **bio2**: 5.8, 8.25, 8.26, 8.27
- **rbi_csf**: Annex1.6
- **fisc**: FISC.T1, FISC.T6, FISC.O10, FISC.O13
- **lgpd_bcb**: 
- **hkma_tme1**: 5.3
- **mlps_2**: 8.1.9.4
- **dnb_good_practice**: DNB.2.1, DNB.3.2
- **cra**: CRA.I.1, CRA.I.2b, CRA.I.2g, CRA.I.2j
- **swift_cscf**: 
- **cbb_tm**: TM-7
- **cbuae**: CR-6
- **nca_ecc**: 1-6, 2-14, 2-3, 5-1
- **qatar_nia**: SD
- **sama_csf**: 1.4, 3.2
- **uae_ia**: T10
- **bog_cisd**: CISD-IX, CISD-SDLC
- **bom_ctrm**: 3.1, 3.11
- **cbe_csf**: CTO-4
- **cbn_csf**: Part4, Part5.1, Part5.2
- **sa_js2**: JS2-SA
- **bcbs_239**: Principle 2, Principle 6
- **bot_cyber**: A2.7
- **cpmi_pfmi**: PFMI.P17, PFMI.P3
- **ecb_croe**: CROE.2.3.4
- **ffiec_is**: II.C.17, II.C.2, II.C.3
- **iosco_cyber**: LE-3, PROT-6
- **nydfs_500**: 500.8
- **sebi_cscrf**: PR.AS, PR.IP
- **cmmc_2**: SC
- **nerc_cip**: 
- **nrc_73_54**: 
- **tsa_psd**: SD-2 Sec F
- **ieee_1686**: 5.10
- **ferc_cip**: 
- **doe_c2m2**: ARCHITECTURE
- **api_1164**: Sec 5
- **awia**: 
- **iaea_nss**: Sec 5.1
- **pci_pts**: F
- **fips_140**: FIPS 140-3 §7.2
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 1 — PP, CC Part 1 — ST, CC Part 3 — SAR
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.7.1, SYSC 13.8.4
- **fda_21_cfr_11**: §11.10(a)
- **fda_cyber**: SPDF-1, SPDF-3, TM-2, TM-3
- **hitrust_csf**: 09.b, 10.a, 10.d
- **iso_27799**: 14.1, 14.2
- **lloyds_ms**: BP2.1, MS1.1
- **naic_ds**: 4-config
- **nhs_dspt**: 
- **pra_ss1_23**: P3.1
- **solvency_ii**: EIOPA-ICT-4.11
- **owasp_masvs_v2**: MASVS-CRYPTO-1, MASVS-CRYPTO-2, MASVS-RESILIENCE-2, MASVS-RESILIENCE-3, MASVS-RESILIENCE-4, MASVS-PRIVACY-2
- **csa_ccm_v4**: AIS-01, AIS-02, AIS-04, DSP-07
- **csa_aicm**: AIS-01, AIS-02, AIS-04, AIS-08, AIS-10, AIS-14, AIS-15, DSP-07, DSP-20, MDS-01, MDS-09, MDS-10
- **ccss_v9**: 
- **mica**: Art.68(1), Art.68(5), Art.69(1), Art.70(1), Art.72(1), Art.62(5)
- **basel_sco60**: SCO60.2, SCO60.14, SCO60.21, SCO60.51, SCO60.52, SCO60.64, SCO60.65
- **bssc**: TIS-03, KMS-02
- **sec_custody_digital**: SEC-CD-03, SEC-CD-06, SEC-CD-08
- **dpdpa**: Act.6(1), Act.8(4), Rules.Sch2
- **nist_ai_rmf_1**: GOVERN 1.2, GOVERN 4.1, MAP 1.6, MAP 2.2
- **eu_ai_act**: Art.9(5)
- **nist_800_171_r3**: 03.16.01
- **nist_ssdf**: PO.1.1, PO.1.2, PO.2.2, PO.5.1, PS.2.1, PS.3.2, PW.1.1, PW.1.2, PW.4.1, PW.4.2, PW.9.2
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B1.a, B4.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BES.4.5, BES.4.6, DEV.2.1, DEV.2.3, DEV.4.9
- **bsi_c5**: DEV-01

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
