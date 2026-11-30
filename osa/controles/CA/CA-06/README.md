# CA-06 · Authorization

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/CA-06.json)

## Requisito original (inglés)

a. Assign a senior official as the authorizing official for the system;
b. Assign a senior official as the authorizing official for common controls available for inheritance by organizational systems;
c. Ensure that the authorizing official for the system, before commencing operations:
1. Accepts the use of common controls inherited by the system; and
2. Authorizes the system to operate;
d. Ensure that the authorizing official for common controls authorizes the use of those controls for inheritance by organizational systems;
e. Update the authorizations [Assignment: organization-defined frequency].

## Orientación complementaria

Authorizations are official management decisions by senior officials to authorize operation of systems, authorize the use of common controls for inheritance by organizational systems, and explicitly accept the risk to organizational operations and assets, individuals, other organizations, and the Nation based on the implementation of agreed-upon controls. Authorizing officials provide budgetary oversight for organizational systems and common controls or assume responsibility for the mission and business functions supported by those systems or common controls. The authorization process is a federal responsibility, and therefore, authorizing officials must be federal employees. Authorizing officials are both responsible and accountable for security and privacy risks associated with the operation and use of organizational systems. Nonfederal organizations may have similar processes to authorize systems and senior officials that assume the authorization role and associated responsibilities.

Authorizing officials issue ongoing authorizations of systems based on evidence produced from implemented continuous monitoring programs. Robust continuous monitoring programs reduce the need for separate reauthorization processes. Through the employment of comprehensive continuous monitoring processes, the information contained in authorization packages (i.e., security and privacy plans, assessment reports, and plans of action and milestones) is updated on an ongoing basis. This provides authorizing officials, common control providers, and system owners with an up-to-date status of the security and privacy posture of their systems, controls, and operating environments. To reduce the cost of reauthorization, authorizing officials can leverage the results of continuous monitoring processes to the maximum extent possible as the basis for rendering reauthorization decisions.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **CA-06(01) Joint Authorization — Intra-organization**: Employ a joint authorization process for the system that includes multiple authorizing officials from the same organization conducting the authorization.
- **CA-06(02) Joint Authorization — Inter-organization**: Employ a joint authorization process for the system that includes multiple authorizing officials with at least one authorizing official from an organization external to the organization conducting the authorization.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 9.3
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: CC1.2
- **finos_ccc**: 
- **iso_42001_2023**: A.5.2
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.36, Hygiene.41, RGS.4.1, SecNumCloud.19.2
- **osfi_b13**: B-13.1.3
- **finma_circular**: IV.A(23), IV.A(24), IV.D(75)
- **gdpr**: Art.24(1), Art.36(1)
- **dora**: Art.5(2), Art.6(1)
- **bio2**: 
- **rbi_csf**: ITGRCA.30
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 3.1, 3.3
- **mlps_2**: 
- **dnb_good_practice**: DNB.16.4, DNB.16.5
- **cra**: 
- **swift_cscf**: 
- **cbuae**: CR-14
- **qatar_nia**: GV
- **sama_csf**: 1.9
- **bog_cisd**: CISD-COMP, CISD-II, CISD-ISMS, CISD-IV
- **bom_ctrm**: 1.5, 5.4
- **cbe_csf**: GOV-3
- **cbn_csf**: Part6.2
- **popia**: s57-59
- **bcbs_239**: Principle 1, Principle 12
- **bot_cyber**: 
- **cpmi_pfmi**: PFMI.P3
- **ecb_croe**: CROE.2.2.1
- **ffiec_is**: Appendix A, II.C.4
- **iosco_cyber**: GOV-2
- **sebi_cscrf**: AUDIT, CERTIF, GV.OV
- **cmmc_2**: CA
- **nerc_cip**: CIP-003-9
- **nrc_73_54**: RG5.71-C-PL, RG5.71-C-CA
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: 
- **fips_140**: 
- **cbest**: CBEST.1
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 1 — ST, CCRA
- **isae_3402**: Clause 1, Clause 2, Clause 3
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 
- **iso_27799**: 
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: P2.2, P3.4
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: Art.59(1)
- **basel_sco60**: SCO60.1, SCO60.3, SCO60.60, SCO60.85
- **bssc**: TIS-08, GSP-01
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: GOVERN 2.3, MEASURE 2.6, MANAGE 1.1, MANAGE 1.3, MANAGE 1.4
- **eu_ai_act**: Art.9(5), Art.43
- **hipaa_sr**: §164.308(a)(2), §164.308(a)(8)
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: A1.c
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: UMS.1.2, UMS.5.1, RISK.1.3, RISK.1.10, ASST.3.11, BES.1.5
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
