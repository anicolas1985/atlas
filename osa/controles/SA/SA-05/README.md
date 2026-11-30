# SA-05 · System Documentation

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SA-05.json)

## Requisito original (inglés)

a. Obtain or develop administrator documentation for the system, system component, or system service that describes:
1. Secure configuration, installation, and operation of the system, component, or service;
2. Effective use and maintenance of security and privacy functions and mechanisms; and
3. Known vulnerabilities regarding configuration and use of administrative or privileged functions;
b. Obtain or develop user documentation for the system, system component, or system service that describes:
1. User-accessible security and privacy functions and mechanisms and how to effectively use those functions and mechanisms;
2. Methods for user interaction, which enables individuals to use the system, component, or service in a more secure manner and protect individual privacy; and
3. User responsibilities in maintaining the security of the system, component, or service and privacy of individuals;
c. Document attempts to obtain system, system component, or system service documentation when such documentation is either unavailable or nonexistent and take [Assignment: organization-defined actions] in response; and
d. Distribute documentation to [Assignment: organization-defined personnel or roles].

## Orientación complementaria

System artifacts and documentation created by the developer helps organizational personnel understand the implementation and operation of controls. Organizations consider establishing specific measures to determine the quality and completeness of the content provided. System documentation may be used to delineate roles, responsibilities, and expectations of the developer and organization, support the management of supply chain risk, incident response, and other functions. Personnel or roles that require documentation include system owners, system security officers, and system administrators. Attempts to obtain documentation include contacting manufacturers or suppliers and conducting web-based searches. The inability to obtain documentation may occur due to the age of the system or component or the lack of support from developers and contractors. When documentation cannot be obtained, organizations may need to recreate the documentation if it is essential to the implementation or operation of the controls. The protection provided for the documentation is commensurate with the security category or classification of the system. Documentation that addresses system vulnerabilities may require an increased level of protection. Secure operation of the system includes initially starting the system and resuming secure system operation after a lapse in system operation.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SA-05(01) Functional Properties of Security Controls**: 
- **SA-05(02) Security-relevant External System Interfaces**: 
- **SA-05(03) High-level Design**: 
- **SA-05(04) Low-level Design**: 
- **SA-05(05) Source Code**: 

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-020 · TLS para transporte de correo](../../../patrones/SP-020/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 7.5, A.5.37
- **iso_27002_2022**: 5.37
- **cobit_2019**: BAI08
- **pci_dss_v4**: 3.7.9
- **nist_csf_2**: ID.AM-02, ID.RA-09
- **cis_controls_v8**: 
- **soc2_tsc**: CC2.2, PI1.1
- **finos_ccc**: 
- **iso_42001_2023**: A.6.2.3, A.6.2.7, A.8.2
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.5, SecNumCloud.15.2
- **osfi_b13**: B-13.2.2
- **finma_circular**: IV.A(28), IV.A(36)
- **gdpr**: Art.30(1)
- **dora**: Art.8(1), Art.8(4)
- **bio2**: 5.37
- **rbi_csf**: 
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.9.5
- **dnb_good_practice**: 
- **cra**: CRA.Info.4, CRA.Info.5, CRA.Info.8a, CRA.Info.8b, CRA.Info.8c, CRA.Info.8d, CRA.Info.8e, CRA.Info.8f
- **swift_cscf**: 
- **qatar_nia**: SD
- **uae_ia**: T10
- **bog_cisd**: CISD-SDLC
- **bcbs_239**: Principle 2
- **cpmi_pfmi**: PFMI.P17
- **hipaa_sr**: §164.316(b)(1), §164.316(b)(2)(ii)
- **iosco_cyber**: ID-1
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
- **isae_3402**: Clause 9
- **fca_sysc_13**: SYSC 13.6.5
- **fda_21_cfr_11**: §11.10(k)
- **fda_cyber**: SPDF-3, TR-1, TR-2, TR-3
- **hitrust_csf**: 
- **iso_27799**: 12.1
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: P3.1, P3.5
- **solvency_ii**: EIOPA-ICT-4.3
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: Art.84(1)
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: MAP 2.2, MEASURE 2.9, MANAGE 1.4
- **eu_ai_act**: Art.9(5), Art.11, Art.13, Art.14(4), Art.53(1)(a)-(b)
- **nist_800_171_r3**: 
- **nist_ssdf**: PW.4.1, PW.9.2, RV.2.2
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B4.c
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BES.7.4, SENS.2.3, DEV.4.8, DEV.5.2, DEV.5.3
- **bot_cyber**: A2.7
- **bsi_c5**: OIS-03, OIS-09, OPS-32, OPS-33, PI-01, PSS-01, PSS-07

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
