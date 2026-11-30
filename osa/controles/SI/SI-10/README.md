# SI-10 · Information Input Validation

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SI-10.json)

## Requisito original (inglés)

Check the validity of the following information inputs: [Assignment: organization-defined information inputs to the system].

## Orientación complementaria

Checking the valid syntax and semantics of system inputs—including character set, length, numerical range, and acceptable values—verifies that inputs match specified definitions for format and content. For example, if the organization specifies that numerical values between 1-100 are the only acceptable inputs for a field in a given application, inputs of "387,""abc," or "%K%" are invalid inputs and are not accepted as input to the system. Valid inputs are likely to vary from field to field within a software application. Applications typically follow well-defined protocols that use structured messages (i.e., commands or queries) to communicate between software modules or system components. Structured messages can contain raw or unstructured data interspersed with metadata or control information. If software applications use attacker-supplied inputs to construct structured messages without properly encoding such messages, then the attacker could insert malicious commands or special characters that can cause the data to be interpreted as control information or metadata. Consequently, the module or component that receives the corrupted output will perform the wrong operations or otherwise interpret the data incorrectly. Prescreening inputs prior to passing them to interpreters prevents the content from being unintentionally interpreted as commands. Input validation ensures accurate and correct inputs and prevents attacks such as cross-site scripting and a variety of injection attacks.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **SI-10(01) Manual Override Capability**: a. Provide a manual override capability for input validation of the following information inputs: [Assignment: organization-defined inputs defined in the base control (SI-10)];
b. Restrict the use of the manual override capability to only [Assignment: organization-defined authorized individuals]; and
c. Audit the use of the manual override capability.
- **SI-10(02) Review and Resolve Errors**: Review and resolve input validation errors within [Assignment: organization-defined time period].
- **SI-10(03) Predictable Behavior**: Verify that the system behaves in a predictable and documented manner when invalid inputs are received.
- **SI-10(04) Timing Interactions**: Account for timing interactions among system components in determining appropriate responses for invalid inputs.
- **SI-10(05) Restrict Inputs to Trusted Sources and Approved Formats**: Restrict the use of information inputs to [Assignment: organization-defined trusted sources] and/or [Assignment: organization-defined formats].
- **SI-10(06) Injection Prevention**: Prevent untrusted data injections.

## Patrones que referencian este control

- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-005 · Consumo interno de servicios SOA](../../../patrones/SP-005/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: DSS06
- **pci_dss_v4**: 6.2.4
- **nist_csf_2**: PR.DS-10
- **cis_controls_v8**: CIS 16.10
- **soc2_tsc**: PI1.2
- **finos_ccc**: 
- **iso_42001_2023**: A.7.2, A.7.4
- **iec_62443**: 3-3 SR 3.5
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: APP.3.1
- **anssi**: Hygiene.33, SecNumCloud.15.3
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.D(78), IV.D(80), IV.E(84)
- **gdpr**: Art.5(1)(d)
- **dora**: Art.9(4)(e)
- **bio2**: 
- **rbi_csf**: ITGRCA.17
- **fisc**: FISC.T5, FISC.T6, FISC.T8, FISC.T12
- **lgpd_bcb**: BCB.PIX
- **hkma_tme1**: 6.4
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: CRA.I.2f
- **swift_cscf**: 
- **cbb_tm**: TM-7
- **cbuae**: CR-6
- **nca_ecc**: 2-14
- **sama_csf**: 3.2
- **uae_ia**: T7
- **bog_cisd**: CISD-IX, CISD-SDLC
- **bom_ctrm**: 3.13
- **cbe_csf**: CTO-4, CTO-5
- **cbn_csf**: Part5.2
- **popia**: s16
- **sa_js2**: JS2-SA
- **bcbs_239**: Principle 3, Principle 7
- **bot_cyber**: 
- **ffiec_is**: II.C.17
- **hipaa_sr**: §164.312(c)(1)
- **iosco_cyber**: PROT-3, RR-3
- **sebi_cscrf**: PR.AS
- **cmmc_2**: SI
- **nerc_cip**: 
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.1
- **fda_21_cfr_11**: §11.10(f)
- **fda_cyber**: ST-3
- **hitrust_csf**: 10.b
- **iso_27799**: 
- **lloyds_ms**: BP2.2, MS1.1, MS13.2, MS2.1, MS5.1, MS6.1
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: P3.2, P4.3
- **solvency_ii**: Pillar3-Reporting
- **owasp_masvs_v2**: MASVS-PLATFORM-1, MASVS-PLATFORM-2, MASVS-CODE-4
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: Art.68(1), Art.69(1), Art.76(1)
- **basel_sco60**: SCO60.66
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: MAP 3.5, MEASURE 2.6
- **eu_ai_act**: Art.10(3)-(4), Art.14(4), Art.15(1)-(4), Art.15(5), Art.26(4)
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI01, ASI02, ASI05, ASI06, ASI07
- **ncsc_caf**: B4.a
- **owasp_llm_top10_2026**: LLM01, LLM03, LLM05, LLM06, LLM07, LLM08, LLM09, LLM10
- **bsi_grundschutz_pp**: KONF.6.11, KONF.12.1, DEV.2.6, DEV.3.2
- **bsi_c5**: COS-01

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
