# CP-06 · Alternate Storage Site

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/CP-06.json)

## Requisito original (inglés)

a. Establish an alternate storage site, including necessary agreements to permit the storage and retrieval of system backup information; and
b. Ensure that the alternate storage site provides controls equivalent to that of the primary site.

## Orientación complementaria

Alternate storage sites are geographically distinct from primary storage sites and maintain duplicate copies of information and data if the primary storage site is not available. Similarly, alternate processing sites provide processing capability if the primary processing site is not available. Geographically distributed architectures that support contingency requirements may be considered alternate storage sites. Items covered by alternate storage site agreements include environmental conditions at the alternate sites, access rules for systems and facilities, physical and environmental protection requirements, and coordination of delivery and retrieval of backup media. Alternate storage sites reflect the requirements in contingency plans so that organizations can maintain essential mission and business functions despite compromise, failure, or disruption in organizational systems.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **CP-06(01) Separation from Primary Site**: Identify an alternate storage site that is sufficiently separated from the primary storage site to reduce susceptibility to the same threats.
- **CP-06(02) Recovery Time and Recovery Point Objectives**: Configure the alternate storage site to facilitate recovery operations in accordance with recovery time and recovery point objectives.
- **CP-06(03) Accessibility**: Identify potential accessibility problems to the alternate storage site in the event of an area-wide disruption or disaster and outline explicit mitigation actions.

## Patrones que referencian este control

- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.29, A.7.5, A.8.14
- **iso_27002_2022**: 5.29, 7.5, 8.14
- **cobit_2019**: DSS04
- **pci_dss_v4**: 9.4.1.1
- **nist_csf_2**: PR.DS-11, PR.IR-04
- **cis_controls_v8**: CIS 11.3, CIS 11.4
- **soc2_tsc**: CC9.1, A1.2
- **finos_ccc**: CCC-C13
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 7.3
- **asd_e8**: E8-8, E8-8 ML2
- **nis2**: Art. 21(2)(c)
- **apra_cps_234**: 
- **mas_trm**: 8
- **pra_op_resilience**: SS1/21-5.3, SS2/21-10.1
- **bsi_grundschutz**: CON.3, DER.4
- **anssi**: Hygiene.30, SecNumCloud.18.3
- **osfi_b13**: B-13.2.6
- **finma_circular**: IV.E(89), IV.E(90), IV.E(91)
- **gdpr**: Art.32(1)(c)
- **dora**: Art.12(2), Art.12(5)
- **bio2**: 5.29, 8.13, 8.14
- **rbi_csf**: ITGRCA.29
- **fisc**: FISC.O5, FISC.F5
- **lgpd_bcb**: BCB.Art.3
- **hkma_tme1**: 
- **mlps_2**: 8.1.4.9
- **dnb_good_practice**: DNB.11.3
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-14
- **cbuae**: CR-13
- **nca_ecc**: 2-9, 3-1, 3-2
- **qatar_nia**: BC
- **uae_ia**: T12, T7
- **bog_cisd**: CISD-BCM, CISD-XII
- **bom_ctrm**: 5.2
- **cbe_csf**: OVM-2
- **cbn_csf**: Part3.7
- **sa_js2**: JS2-7.5
- **bot_cyber**: A2.10
- **cpmi_pfmi**: CG.RR, PFMI.P17
- **ecb_croe**: CROE.2.5.2
- **hipaa_sr**: §164.308(a)(7)(i), §164.308(a)(7)(ii)(A), §164.308(a)(7)(ii)(B), §164.310(a)(2)(i), §164.310(d)(2)(iv)
- **iosco_cyber**: PFMI-17, RR-2
- **nydfs_500**: 500.16
- **sebi_cscrf**: BCP-DR, RC.RP
- **nerc_cip**: CIP-009-6
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: Sec 11
- **awia**: 
- **iaea_nss**: Sec 8
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.8.1, SYSC 13.8.2
- **fda_21_cfr_11**: §11.10(c)
- **fda_cyber**: 
- **hitrust_csf**: 09.d, 12.b
- **iso_27799**: 12.3, 17.2, 17.3
- **lloyds_ms**: MS8.6
- **naic_ds**: 4F-b
- **nhs_dspt**: NDG-7.1, NDG-7.2
- **pra_ss1_23**: 
- **solvency_ii**: DR.266-BCP, EIOPA-ICT-4.10
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: BCR-08
- **csa_aicm**: BCR-08
- **ccss_v9**: 1.03.4
- **mica**: Art.68(5), Art.62(6)
- **basel_sco60**: SCO60.63
- **bssc**: 
- **sec_custody_digital**: SEC-CD-06, SEC-CD-08, SEC-CD-12
- **dpdpa**: Rules.6(1)(d)
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B5.c
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: NOT.4.10, NOT.4.12
- **bsi_c5**: OPS-09

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
