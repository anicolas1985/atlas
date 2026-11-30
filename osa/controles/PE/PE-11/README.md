# PE-11 · Emergency Power

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/PE-11.json)

## Requisito original (inglés)

Provide an uninterruptible power supply to facilitate [Selection (one or more): an orderly shutdown of the system; transition of the system to long-term alternate power] in the event of a primary power source loss.

## Orientación complementaria

An uninterruptible power supply (UPS) is an electrical system or mechanism that provides emergency power when there is a failure of the main power source. A UPS is typically used to protect computers, data centers, telecommunication equipment, or other electrical equipment where an unexpected power disruption could cause injuries, fatalities, serious mission or business disruption, or loss of data or information. A UPS differs from an emergency power system or backup generator in that the UPS provides near-instantaneous protection from unanticipated power interruptions from the main power source by providing energy stored in batteries, supercapacitors, or flywheels. The battery duration of a UPS is relatively short but provides sufficient time to start a standby power source, such as a backup generator, or properly shut down the system.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **PE-11(01) Alternate Power Supply — Minimal Operational Capability**: Provide an alternate power supply for the system that is activated [Selection (one): manually; automatically] and that can maintain minimally required operational capability in the event of an extended loss of the primary power source.
- **PE-11(02) Alternate Power Supply — Self-contained**: Provide an alternate power supply for the system that is activated [Selection (one): manually; automatically] and that is:
a. Self-contained;
b. Not reliant on external power generation; and
c. Capable of maintaining [Selection (one): minimally required operational capability; full operational capability] in the event of an extended loss of the primary power source.

## Patrones que referencian este control

- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.7.11
- **iso_27002_2022**: 7.11
- **cobit_2019**: DSS01, DSS05
- **pci_dss_v4**: 
- **nist_csf_2**: PR.IR-02
- **cis_controls_v8**: 
- **soc2_tsc**: A1.2
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: INF.1, INF.2
- **anssi**: Hygiene.38, SecNumCloud.12.3
- **osfi_b13**: B-13.2.6
- **finma_circular**: IV.A(28), IV.E(89)
- **gdpr**: 
- **dora**: 
- **bio2**: 7.11, 7.5
- **rbi_csf**: Annex1.3, ITGRCA.11, ITGRCA.18
- **fisc**: FISC.F2
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.1.8
- **dnb_good_practice**: DNB.18.1
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-10
- **nca_ecc**: 1-11
- **qatar_nia**: PS
- **sama_csf**: 3.7
- **uae_ia**: T6
- **bog_cisd**: CISD-XIV
- **bom_ctrm**: 3.5
- **cbe_csf**: CTO-10
- **cbn_csf**: Part10
- **sa_js2**: JS2-PE
- **bot_cyber**: A2.4
- **cpmi_pfmi**: CG.RR, PFMI.P17
- **ecb_croe**: CROE.2.3.6, CROE.2.5.2
- **ffiec_is**: II.C.8
- **hipaa_sr**: §164.308(a)(7)(ii)(C), §164.310(a)(2)(i)
- **iosco_cyber**: PROT-5
- **sebi_cscrf**: PR.PE
- **cmmc_2**: PE
- **nerc_cip**: 
- **nrc_73_54**: RG5.71-B-PE
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: Sec 14
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 4
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 08.b, 09.b
- **iso_27799**: 17.3
- **lloyds_ms**: PHYS.1
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.5
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: BCR-11, DCS-14
- **csa_aicm**: BCR-11, DCS-14
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: SCO60.53, SCO60.65
- **bssc**: NOS-09
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: GEB.9.1, GEB.9.2
- **bsi_c5**: PS-01, PS-06

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
