# CA-08 · Penetration Testing

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/CA-08.json)

## Requisito original (inglés)

Conduct penetration testing [Assignment: organization-defined frequency] on [Assignment: organization-defined systems or system components].

## Orientación complementaria

Penetration testing is a specialized type of assessment conducted on systems or individual system components to identify vulnerabilities that could be exploited by adversaries. Penetration testing goes beyond automated vulnerability scanning and is conducted by agents and teams with demonstrable skills and experience that include technical expertise in network, operating system, and/or application level security. Penetration testing can be used to validate vulnerabilities or determine the degree of penetration resistance of systems to adversaries within specified constraints. Such constraints include time, resources, and skills. Penetration testing attempts to duplicate the actions of adversaries and provides a more in-depth analysis of security- and privacy-related weaknesses or deficiencies. Penetration testing is especially important when organizations are transitioning from older technologies to newer technologies (e.g., transitioning from IPv4 to IPv6 network protocols).

Organizations can use the results of vulnerability analyses to support penetration testing activities. Penetration testing can be conducted internally or externally on the hardware, software, or firmware components of a system and can exercise both physical and technical controls. A standard method for penetration testing includes a pretest analysis based on full knowledge of the system, pretest identification of potential vulnerabilities based on the pretest analysis, and testing designed to determine the exploitability of vulnerabilities. All parties agree to the rules of engagement before commencing penetration testing scenarios. Organizations correlate the rules of engagement for the penetration tests with the tools, techniques, and procedures that are anticipated to be employed by adversaries. Penetration testing may result in the exposure of information that is protected by laws or regulations, to individuals conducting the testing. Rules of engagement, contracts, or other appropriate mechanisms can be used to communicate expectations for how to protect this information. Risk assessments guide the decisions on the level of independence required for the personnel conducting penetration testing.

## Baselines

Bajo: False · Moderado: False · Alto: True

## Mejoras de control

- **CA-08(01) Independent Penetration Testing Agent or Team**: Employ an independent penetration testing agent or team to perform penetration testing on the system or system components.
- **CA-08(02) Red Team Exercises**: Employ the following red-team exercises to simulate attempts by adversaries to compromise organizational systems in accordance with applicable rules of engagement: [Assignment: organization-defined red team exercises].
- **CA-08(03) Facility Penetration Testing**: Employ a penetration testing process that includes [Assignment: organization-defined frequency] [Selection (one or more): announced; unannounced] attempts to bypass or circumvent controls associated with physical access points to the facility.

## Patrones que referencian este control

- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-038 · Gestión de vulnerabilidades y parcheo](../../../patrones/SP-038/README.md)
- [SP-043 · Métricas de seguridad](../../../patrones/SP-043/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: MEA04
- **pci_dss_v4**: 11.4.1, 11.4.2, 11.4.3, 11.4.4, 11.4.5, 11.4.6, 11.4.7, A1.1.4
- **nist_csf_2**: ID.RA-01, ID.IM-01, ID.IM-02, ID.IM-03
- **cis_controls_v8**: CIS 16.13, CIS 18.1, CIS 18.2, CIS 18.5
- **soc2_tsc**: CC4.1
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(f)
- **apra_cps_234**: Para 22-23, Para 24
- **mas_trm**: 13
- **pra_op_resilience**: SS1/21-6.1
- **bsi_grundschutz**: 
- **anssi**: 
- **osfi_b13**: 
- **finma_circular**: 
- **gdpr**: 
- **dora**: Art.24(1), Art.25(1), Art.26
- **bio2**: 8.34
- **rbi_csf**: Annex1.18, ITGRCA.26
- **fisc**: 
- **lgpd_bcb**: BCB.Art.10
- **hkma_tme1**: 3.3
- **mlps_2**: 
- **dnb_good_practice**: DNB.16.1, DNB.16.5, DNB.22.1
- **cra**: CRA.I.2a, CRA.II.3
- **swift_cscf**: SWIFT.7.3A
- **cbuae**: CR-10
- **nca_ecc**: 1-8, 2-11
- **qatar_nia**: OS
- **sama_csf**: 1.9
- **bog_cisd**: CISD-X
- **bom_ctrm**: 4.3
- **cbe_csf**: OVM-3
- **cbn_csf**: Part2.3, Part3.8
- **sa_js2**: JS2-7.7
- **bot_cyber**: A2.6
- **cpmi_pfmi**: CG.TE
- **ecb_croe**: CROE.2.6.1, CROE.2.6.2
- **ffiec_is**: II.A.2, IV.A, IV.A.1, IV.A.2, IV.A.3
- **iosco_cyber**: SA-3, TEST-1, TEST-2, TEST-4
- **nydfs_500**: 500.5
- **sebi_cscrf**: DE.VA, VAPT
- **cmmc_2**: CA, RA
- **nerc_cip**: CIP-010-4
- **nrc_73_54**: RG5.71-C-CA
- **tsa_psd**: SD-1 Sec 3, SD-2 Sec G
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: Sec 15
- **awia**: 
- **iaea_nss**: Sec 11
- **pci_pts**: 
- **fips_140**: FIPS 140-3 §7.10
- **cbest**: CBEST.3, CBEST.4
- **tiber_eu**: TIBER.PREP, TIBER.RT
- **pci_hsm**: 
- **common_criteria**: CC Part 3 — SAR, CEM
- **isae_3402**: Clause 6
- **fca_sysc_13**: 
- **fda_21_cfr_11**: §11.300(e)
- **fda_cyber**: CRA-1, ST-2
- **hitrust_csf**: 06.c
- **iso_27799**: 18.3, 18.4
- **lloyds_ms**: MS8.11, MS9.2
- **naic_ds**: 4-monitoring
- **nhs_dspt**: NDG-9.8
- **pra_ss1_23**: P4.2, P5.4
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: AA-02, AIS-05, TVM-06
- **csa_aicm**: A&A-02, AIS-05, AIS-13, MDS-03, TVM-06, TVM-12
- **ccss_v9**: 1.02.7, 2.01.2, 2.01.3, 2.03.2
- **mica**: 
- **basel_sco60**: 
- **bssc**: TIS-02, GSP-08, GSP-15
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: GOVERN 4.3, MEASURE 1.3, MEASURE 2.7
- **eu_ai_act**: Art.15(5), Art.55(1)(a)
- **hipaa_sr**: §164.308(a)(8)
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI01, ASI06
- **ncsc_caf**: A2.b, A2.c, B4.d
- **owasp_llm_top10_2026**: LLM01, LLM02, LLM05
- **bsi_grundschutz_pp**: GEB.3.7, DET.5.4, DET.5.5
- **bsi_c5**: OPS-18, OPS-22, DEV-07, COM-02, PSS-02

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
