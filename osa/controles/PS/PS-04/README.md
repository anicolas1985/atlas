# PS-04 · Personnel Termination

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/PS-04.json)

## Requisito original (inglés)

Upon termination of individual employment:
a. Disable system access within [Assignment: organization-defined time period];
b. Terminate or revoke any authenticators and credentials associated with the individual;
c. Conduct exit interviews that include a discussion of [Assignment: organization-defined information security topics];
d. Retrieve all security-related organizational system-related property; and
e. Retain access to organizational information and systems formerly controlled by terminated individual.

## Orientación complementaria

System property includes hardware authentication tokens, system administration technical manuals, keys, identification cards, and building passes. Exit interviews ensure that terminated individuals understand the security constraints imposed by being former employees and that proper accountability is achieved for system-related property. Security topics at exit interviews include reminding individuals of nondisclosure agreements and potential limitations on future employment. Exit interviews may not always be possible for some individuals, including in cases related to the unavailability of supervisors, illnesses, or job abandonment. Exit interviews are important for individuals with security clearances. The timely execution of termination actions is essential for individuals who have been terminated for cause. In certain situations, organizations consider disabling the system accounts of individuals who are being terminated prior to the individuals being notified.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **PS-04(01) Post-employment Requirements**: a. Notify terminated individuals of applicable, legally binding post-employment requirements for the protection of organizational information; and
b. Require terminated individuals to sign an acknowledgment of post-employment requirements as part of the organizational termination process.
- **PS-04(02) Automated Actions**: Use [Assignment: organization-defined automated mechanisms] to [Selection (one or more): notify [Assignment: organization-defined personnel or roles] of individual termination actions; disable access to system resources].

## Patrones que referencian este control

- [SP-014 · Concientización y formación](../../../patrones/SP-014/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.11, A.6.5
- **iso_27002_2022**: 5.11, 6.5
- **cobit_2019**: 
- **pci_dss_v4**: 3.7.5, 8.2.5, 9.3.1, 9.3.1.1
- **nist_csf_2**: 
- **cis_controls_v8**: CIS 6.2
- **soc2_tsc**: CC6.2, CC6.3, CC6.4
- **finos_ccc**: 
- **iso_42001_2023**: A.3.2
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(i)
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: ORP.2
- **anssi**: Hygiene.32, Hygiene.7, SecNumCloud.8.4
- **osfi_b13**: B-13.1.1, B-13.3.2
- **finma_circular**: IV.B.d(59), IV.B.d(60)
- **gdpr**: Art.29, Art.32(1)(b)
- **dora**: Art.9(4)(c)
- **bio2**: 5.11, 6.5
- **rbi_csf**: Annex1.8
- **fisc**: FISC.O8
- **lgpd_bcb**: LGPD.Art.47
- **hkma_tme1**: 
- **mlps_2**: 8.1.8.1
- **dnb_good_practice**: DNB.8.5
- **cra**: 
- **swift_cscf**: SWIFT.5.2
- **cbb_tm**: TM-6
- **nca_ecc**: 1-9
- **qatar_nia**: HR
- **sama_csf**: 1.7
- **uae_ia**: T5
- **bog_cisd**: CISD-XV
- **bom_ctrm**: 3.8
- **cbe_csf**: CD-1, GOV-2
- **cbn_csf**: Part9
- **sa_js2**: JS2-8.6
- **bot_cyber**: A1.4
- **ecb_croe**: CROE.2.3.2
- **ffiec_is**: II.C.7
- **hipaa_sr**: §164.308(a)(3)(i), §164.308(a)(3)(ii)(C)
- **iosco_cyber**: GOV-4
- **nydfs_500**: 500.7
- **cmmc_2**: PS
- **nerc_cip**: CIP-004-7
- **nrc_73_54**: RG5.71-C-PS
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: WORKFORCE
- **api_1164**: Sec 13
- **awia**: 
- **iaea_nss**: Sec 9
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.6.4
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 02.c
- **iso_27799**: 7.3, 8.3
- **lloyds_ms**: MS8.3
- **naic_ds**: 4-access, 4-personnel, 4B
- **nhs_dspt**: NDG-4.2
- **pra_ss1_23**: 
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: HRS-05, HRS-06, IAM-07
- **csa_aicm**: HRS-05, HRS-06, IAM-07
- **ccss_v9**: 1.04.1, 1.04.2, 1.06.2
- **mica**: 
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: SEC-CD-16
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.09.02
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B2.d
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: PERS.6.1, SENS.8.9, BER.2.5, BER.3.9, BER.4.8, BER.5.3
- **bsi_c5**: HR-05, AM-08, IAM-04

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
