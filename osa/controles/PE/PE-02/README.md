# PE-02 · Physical Access Authorizations

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/PE-02.json)

## Requisito original (inglés)

a. Develop, approve, and maintain a list of individuals with authorized access to the facility where the system resides;
b. Issue authorization credentials for facility access;
c. Review the access list detailing authorized facility access by individuals [Assignment: organization-defined frequency]; and
d. Remove individuals from the facility access list when access is no longer required.

## Orientación complementaria

Physical access authorizations apply to employees and visitors. Individuals with permanent physical access authorization credentials are not considered visitors. Authorization credentials include ID badges, identification cards, and smart cards. Organizations determine the strength of authorization credentials needed consistent with applicable laws, executive orders, directives, regulations, policies, standards, and guidelines. Physical access authorizations may not be necessary to access certain areas within facilities that are designated as publicly accessible.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **PE-02(01) Access by Position or Role**: Authorize physical access to the facility where the system resides based on position or role.
- **PE-02(02) Two Forms of Identification**: Require two forms of identification from the following forms of identification for visitor access to the facility where the system resides: [Assignment: organization-defined list of acceptable forms of identification].
- **PE-02(03) Restrict Unescorted Access**: Restrict unescorted access to the facility where the system resides to personnel with [Selection (one or more): security clearances for all information contained within the system; formal access authorizations for all information contained within the system; need for access to all information contained within the system; [Assignment: organization-defined physical access authorizations]].

## Patrones que referencian este control

- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.7.2
- **iso_27002_2022**: 7.2
- **cobit_2019**: DSS01, DSS05
- **pci_dss_v4**: 9.2.1, 9.3.1, 9.3.1.1, 9.3.2, 9.3.3
- **nist_csf_2**: PR.AA-06
- **cis_controls_v8**: 
- **soc2_tsc**: CC6.4
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: INF.1, INF.2
- **anssi**: Hygiene.37, SecNumCloud.12.2
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.9(1)
- **bio2**: 7.2, 7.6
- **rbi_csf**: Annex1.3, ITGRCA.18
- **fisc**: FISC.F1
- **lgpd_bcb**: LGPD.Art.46
- **hkma_tme1**: 
- **mlps_2**: 8.1.1.2, 8.1.10.1, 8.1.8.3
- **dnb_good_practice**: DNB.21.1, DNB.21.2, DNB.8.5
- **cra**: 
- **swift_cscf**: SWIFT.3.1
- **cbb_tm**: TM-10
- **nca_ecc**: 1-11
- **qatar_nia**: HR, PS
- **sama_csf**: 3.7
- **uae_ia**: T6
- **bog_cisd**: CISD-XIV
- **bom_ctrm**: 3.5
- **cbe_csf**: CTO-10
- **cbn_csf**: Part10
- **popia**: s19
- **sa_js2**: JS2-PE
- **bot_cyber**: A2.4
- **cpmi_pfmi**: CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.3.6
- **ffiec_is**: II.C.8
- **hipaa_sr**: §164.310(a)(1), §164.310(a)(2)(i), §164.310(a)(2)(ii), §164.310(a)(2)(iii), §164.310(c)
- **iosco_cyber**: PROT-5
- **sebi_cscrf**: PR.PE
- **cmmc_2**: PE
- **nerc_cip**: CIP-004-7, CIP-006-6
- **nrc_73_54**: RG5.71-B-PE
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: Sec 14
- **awia**: AWWA Sec 3
- **iaea_nss**: Sec 10
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 6
- **common_criteria**: 
- **isae_3402**: Clause 4
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 02.c, 08.a
- **iso_27799**: 11.1
- **lloyds_ms**: PHYS.1
- **naic_ds**: 4B
- **nhs_dspt**: 
- **pra_ss1_23**: P-IT.3
- **solvency_ii**: EIOPA-ICT-4.5
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: DCS-03, DCS-09
- **csa_aicm**: DCS-03, DCS-09
- **ccss_v9**: 1.01.1, 1.01.7, 1.03.6
- **mica**: 
- **basel_sco60**: SCO60.61, SCO60.62, SCO60.63, SCO60.64, SCO60.65
- **bssc**: NOS-09
- **sec_custody_digital**: SEC-CD-02, SEC-CD-06, SEC-CD-08, SEC-CD-16
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.10.01
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B2.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: PERS.6.1, DLS.4.1, GEB.3.3, GEB.3.4, GEB.4.2, GEB.9.6
- **bsi_c5**: PS-04

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
