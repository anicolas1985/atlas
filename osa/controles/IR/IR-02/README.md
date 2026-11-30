# IR-02 · Incident Response Training

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IR-02.json)

## Requisito original (inglés)

a. Provide incident response training to system users consistent with assigned roles and responsibilities:
1. Within [Assignment: organization-defined time period] of assuming an incident response role or responsibility or acquiring system access;
2. When required by system changes; and
3. [Assignment: organization-defined frequency] thereafter; and
b. Review and update incident response training content [Assignment: organization-defined frequency] and following [Assignment: organization-defined events].

## Orientación complementaria

Incident response training is associated with the assigned roles and responsibilities of organizational personnel to ensure that the appropriate content and level of detail are included in such training. For example, users may only need to know who to call or how to recognize an incident; system administrators may require additional training on how to handle incidents; and incident responders may receive more specific training on forensics, data collection techniques, reporting, system recovery, and system restoration. Incident response training includes user training in identifying and reporting suspicious activities from external and internal sources. Incident response training for users may be provided as part of AT-02 or AT-03. Events that may precipitate an update to incident response training content include, but are not limited to, incident response plan testing or response to an actual incident (lessons learned), assessment or audit findings, or changes in applicable laws, executive orders, directives, regulations, policies, standards, and guidelines.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **IR-02(01) Simulated Events**: Incorporate simulated events into incident response training to facilitate the required response by personnel in crisis situations.
- **IR-02(02) Automated Training Environments**: Provide an incident response training environment using [Assignment: organization-defined automated mechanisms].
- **IR-02(03) Breach**: Provide incident response training on how to identify and respond to a breach, including the organization’s process for reporting a breach.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-006 · Red inalámbrica privada](../../../patrones/SP-006/README.md)
- [SP-007 · Hotspot inalámbrico público](../../../patrones/SP-007/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-014 · Concientización y formación](../../../patrones/SP-014/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.6.3
- **iso_27002_2022**: 6.3
- **cobit_2019**: DSS02
- **pci_dss_v4**: 12.10.4, 12.10.4.1
- **nist_csf_2**: 
- **cis_controls_v8**: CIS 14.6, CIS 17.7
- **soc2_tsc**: 
- **finos_ccc**: 
- **iso_42001_2023**: A.8.4
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(b)
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.35, Hygiene.4, SecNumCloud.17.1
- **osfi_b13**: B-13.2.5, B-13.3.4
- **finma_circular**: IV.A(41), IV.A(42), IV.C(70), IV.D(71)
- **gdpr**: Art.33(2), Art.39(1)(b)
- **dora**: Art.13(6), Art.17(3)(d)
- **bio2**: 5.24
- **rbi_csf**: Annex1.19, ITGRCA.27
- **fisc**: FISC.O4
- **lgpd_bcb**: BCB.Art.5
- **hkma_tme1**: 8.2
- **mlps_2**: 
- **dnb_good_practice**: DNB.15.1
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-13
- **cbuae**: CR-9
- **nca_ecc**: 2-13
- **qatar_nia**: IM
- **sama_csf**: 3.6
- **uae_ia**: T11
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 5.1
- **cbe_csf**: CD-2
- **cbn_csf**: Part3.6
- **popia**: s22
- **sa_js2**: JS2-7.4
- **bot_cyber**: A1.5
- **cpmi_pfmi**: CG.RR, PFMI.P17
- **ecb_croe**: CROE.2.5.1
- **ffiec_is**: III.D
- **hipaa_sr**: §164.308(a)(6)(i)
- **iosco_cyber**: RR-1
- **nydfs_500**: 500.16
- **sebi_cscrf**: RS.MA
- **cmmc_2**: IR
- **nerc_cip**: CIP-003-9, CIP-004-7, CIP-008-6
- **nrc_73_54**: RG5.71-B-CP
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: RESPONSE
- **api_1164**: Sec 10
- **awia**: Sec 2013(b), AWWA Sec 6
- **iaea_nss**: Sec 7
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: TIBER.BT
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: INC-1
- **hitrust_csf**: 11.a
- **iso_27799**: 16.1
- **lloyds_ms**: CRM.3, MS8.5
- **naic_ds**: 4F-a
- **nhs_dspt**: NDG-6.1
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.9
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: DCS-11, SEF-03
- **csa_aicm**: DCS-11, SEF-03
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: GSP-05
- **sec_custody_digital**: SEC-CD-11
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.06.04
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: D1.a, D1.b
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: SENS.10.3, REA.1.3
- **bsi_c5**: HR-03

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
