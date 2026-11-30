# SC-05 · Denial-of-service Protection

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-05.json)

## Requisito original (inglés)

a. [Selection (one): Protect against; Limit] the effects of the following types of denial-of-service events: [Assignment: organization-defined types of denial-of-service events]; and
b. Employ the following controls to achieve the denial-of-service objective: [Assignment: organization-defined controls by type of denial-of-service event].

## Orientación complementaria

Denial-of-service events may occur due to a variety of internal and external causes, such as an attack by an adversary or a lack of planning to support organizational needs with respect to capacity and bandwidth. Such attacks can occur across a wide range of network protocols (e.g., IPv4, IPv6). A variety of technologies are available to limit or eliminate the origination and effects of denial-of-service events. For example, boundary protection devices can filter certain types of packets to protect system components on internal networks from being directly affected by or the source of denial-of-service attacks. Employing increased network capacity and bandwidth combined with service redundancy also reduces the susceptibility to denial-of-service events.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SC-05(01) Restrict Ability to Attack Other Systems**: Restrict the ability of individuals to launch the following denial-of-service attacks against other systems: [Assignment: organization-defined denial-of-service attacks].
- **SC-05(02) Capacity, Bandwidth, and Redundancy**: Manage capacity, bandwidth, or other redundancy to limit the effects of information flooding denial-of-service attacks.
- **SC-05(03) Detection and Monitoring**: a. Employ the following monitoring tools to detect indicators of denial-of-service attacks against, or launched from, the system: [Assignment: organization-defined monitoring tools]; and
b. Monitor the following system resources to determine if sufficient resources exist to prevent effective denial-of-service attacks: [Assignment: organization-defined system resources].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-005 · Consumo interno de servicios SOA](../../../patrones/SP-005/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.6
- **iso_27002_2022**: 8.6
- **cobit_2019**: BAI04
- **pci_dss_v4**: 
- **nist_csf_2**: PR.IR-01, DE.CM-01
- **cis_controls_v8**: 
- **soc2_tsc**: A1.1
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 7.1, 3-3 SR 7.2
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.22, Hygiene.27, SecNumCloud.14.4
- **osfi_b13**: B-13.2.6, B-13.3.2
- **finma_circular**: IV.B.d(59), IV.C(62), IV.C(65)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.9(2)
- **bio2**: 8.6
- **rbi_csf**: Annex1.4, ITGRCA.11
- **fisc**: FISC.T3
- **lgpd_bcb**: 
- **hkma_tme1**: 9.2, 9.3, 9.5
- **mlps_2**: 
- **dnb_good_practice**: DNB.18.1
- **cra**: CRA.I.2h
- **swift_cscf**: 
- **cbb_tm**: TM-8
- **cbuae**: CR-7
- **nca_ecc**: 2-5
- **qatar_nia**: CS
- **sama_csf**: 3.3
- **uae_ia**: T7
- **bog_cisd**: CISD-VI
- **cbe_csf**: CTO-6
- **cbn_csf**: Part3.3
- **sa_js2**: JS2-7.2
- **bcbs_239**: Principle 5
- **bot_cyber**: A2.5, S8
- **cpmi_pfmi**: CG.DE, PFMI.P17
- **ecb_croe**: CROE.2.3.5, CROE.2.4
- **iosco_cyber**: DET-2
- **sebi_cscrf**: PR.NS
- **cmmc_2**: SC
- **nerc_cip**: CIP-003-9, CIP-005-7, CIP-007-6, CIP-015-1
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
- **common_criteria**: CC Part 2 — FRU/FTA/FTP
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.7.2, SYSC 13.8.2
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 09.e
- **iso_27799**: 
- **lloyds_ms**: MS8.9
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.6
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: IVS-02, IVS-09
- **csa_aicm**: I&S-02, I&S-09
- **ccss_v9**: 
- **mica**: Art.68(1), Art.68(5), Art.62(5)
- **basel_sco60**: SCO60.51, SCO60.53, SCO60.65
- **bssc**: NOS-04
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B5.b
- **owasp_llm_top10_2026**: LLM06
- **bsi_grundschutz_pp**: ARCH.9.1, ARCH.9.2, ARCH.9.3, ARCH.9.4, ARCH.9.5, DET.4.12, DET.4.13, DET.4.14, DET.4.15, DET.4.16, DET.4.17, KONF.15.3
- **bsi_c5**: OPS-02, COS-01

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
