# SA-17 · Developer Security and Privacy Architecture and Design

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SA-17.json)

## Requisito original (inglés)

Require the developer of the system, system component, or system service to produce a design specification and security and privacy architecture that:
a. Is consistent with the organization’s security and privacy architecture that is an integral part the organization’s enterprise architecture;
b. Accurately and completely describes the required security and privacy functionality, and the allocation of controls among physical and logical components; and
c. Expresses how individual security and privacy functions, mechanisms, and services work together to provide required security and privacy capabilities and a unified approach to protection.

## Orientación complementaria

Developer security and privacy architecture and design are directed at external developers, although they could also be applied to internal (in-house) development. In contrast, PL-8 is directed at internal developers to ensure that organizations develop a security and privacy architecture that is integrated with the enterprise architecture. The distinction between SA-17 and PL-8 is especially important when organizations outsource the development of systems, system components, or system services and when there is a requirement to demonstrate consistency with the enterprise architecture and security and privacy architecture of the organization. [ISO 15408-2], [ISO 15408-3], and [SP 800-160-1] provide information on security architecture and design, including formal policy models, security-relevant components, formal and informal correspondence, conceptually simple design, and structuring for least privilege and testing.

## Baselines

Bajo: False · Moderado: False · Alto: True

## Mejoras de control

- **SA-17(01) Formal Policy Model**: Require the developer of the system, system component, or system service to:
a. Produce, as an integral part of the development process, a formal policy model describing the [Assignment: organization-defined elements of organizational security and privacy policy] to be enforced; and
b. Prove that the formal policy model is internally consistent and sufficient to enforce the defined elements of the organizational security and privacy policy when implemented.
- **SA-17(02) Security-relevant Components**: Require the developer of the system, system component, or system service to:
a. Define security-relevant hardware, software, and firmware; and
b. Provide a rationale that the definition for security-relevant hardware, software, and firmware is complete.
- **SA-17(03) Formal Correspondence**: Require the developer of the system, system component, or system service to:
a. Produce, as an integral part of the development process, a formal top-level specification that specifies the interfaces to security-relevant hardware, software, and firmware in terms of exceptions, error messages, and effects;
b. Show via proof to the extent feasible with additional informal demonstration as necessary, that the formal top-level specification is consistent with the formal policy model;
c. Show via informal demonstration, that the formal top-level specification completely covers the interfaces to security-relevant hardware, software, and firmware;
d. Show that the formal top-level specification is an accurate description of the implemented security-relevant hardware, software, and firmware; and
e. Describe the security-relevant hardware, software, and firmware mechanisms not addressed in the formal top-level specification but strictly internal to the security-relevant hardware, software, and firmware.
- **SA-17(04) Informal Correspondence**: Require the developer of the system, system component, or system service to:
a. Produce, as an integral part of the development process, an informal descriptive top-level specification that specifies the interfaces to security-relevant hardware, software, and firmware in terms of exceptions, error messages, and effects;
b. Show via [Selection (one): informal demonstration; convincing argument with formal methods as feasible] that the descriptive top-level specification is consistent with the formal policy model;
c. Show via informal demonstration, that the descriptive top-level specification completely covers the interfaces to security-relevant hardware, software, and firmware;
d. Show that the descriptive top-level specification is an accurate description of the interfaces to security-relevant hardware, software, and firmware; and
e. Describe the security-relevant hardware, software, and firmware mechanisms not addressed in the descriptive top-level specification but strictly internal to the security-relevant hardware, software, and firmware.
- **SA-17(05) Conceptually Simple Design**: Require the developer of the system, system component, or system service to:
a. Design and structure the security-relevant hardware, software, and firmware to use a complete, conceptually simple protection mechanism with precisely defined semantics; and
b. Internally structure the security-relevant hardware, software, and firmware with specific regard for this mechanism.
- **SA-17(06) Structure for Testing**: Require the developer of the system, system component, or system service to structure security-relevant hardware, software, and firmware to facilitate testing.
- **SA-17(07) Structure for Least Privilege**: Require the developer of the system, system component, or system service to structure security-relevant hardware, software, and firmware to facilitate controlling access with least privilege.
- **SA-17(08) Orchestration**: Design [Assignment: organization-defined critical systems or system components] with coordinated behavior to implement the following capabilities: [Assignment: organization-defined capabilities, by system or component].
- **SA-17(09) Design Diversity**: Use different designs for [Assignment: organization-defined critical systems or system components] to satisfy a common set of requirements or to provide equivalent functionality.

## Patrones que referencian este control

- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.25, A.8.27
- **iso_27002_2022**: 8.25, 8.27
- **cobit_2019**: APO03, BAI03
- **pci_dss_v4**: 
- **nist_csf_2**: ID.RA-09, ID.IM-01, PR.PS-06
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 5, 6
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: 
- **osfi_b13**: 
- **finma_circular**: 
- **gdpr**: 
- **dora**: 
- **bio2**: 8.25, 8.27
- **rbi_csf**: Annex1.6
- **fisc**: FISC.T1, FISC.T6, FISC.O10
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.2.3, 8.1.3.6, 8.1.4.6
- **dnb_good_practice**: DNB.2.1
- **cra**: CRA.I.1
- **swift_cscf**: 
- **cbb_tm**: TM-7
- **cbuae**: CR-6
- **nca_ecc**: 1-6
- **qatar_nia**: SD
- **sama_csf**: 1.4, 3.2
- **uae_ia**: T10
- **bog_cisd**: CISD-SDLC
- **bom_ctrm**: 3.1, 3.11
- **cbe_csf**: CTO-4
- **cbn_csf**: Part5.1
- **sa_js2**: JS2-SA
- **bcbs_239**: Principle 2, Principle 6
- **bot_cyber**: A2.7
- **ffiec_is**: II.C.17, II.C.2
- **iosco_cyber**: PROT-6
- **nydfs_500**: 500.8
- **sebi_cscrf**: PR.AS
- **nerc_cip**: 
- **nrc_73_54**: 
- **tsa_psd**: SD-2 Sec F
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: ARCHITECTURE
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: F
- **fips_140**: FIPS 140-3 §7.2
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 1 — ST, CC Part 3 — SAR
- **isae_3402**: Clause 9
- **fca_sysc_13**: 
- **fda_21_cfr_11**: §11.10(a)
- **fda_cyber**: SPDF-1, SPDF-3, TM-2
- **hitrust_csf**: 10.b, 10.d
- **iso_27799**: 14.2
- **lloyds_ms**: BP2.1
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: P3.1, P3.5
- **solvency_ii**: EIOPA-ICT-4.11
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: SCO60.51
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: MAP 4.2
- **eu_ai_act**: Art.11, Art.53(1)(a)-(b)
- **nist_800_171_r3**: 
- **nist_ssdf**: PW.1.2
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BES.4.5, BES.7.4, DEV.2.1, DEV.2.2, DEV.2.3
- **bsi_c5**: DEV-05

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
