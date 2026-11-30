# IR-05 · Incident Monitoring

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IR-05.json)

## Requisito original (inglés)

Track and document incidents.

## Orientación complementaria

Documenting incidents includes maintaining records about each incident, the status of the incident, and other pertinent information necessary for forensics as well as evaluating incident details, trends, and handling. Incident information can be obtained from a variety of sources, including network monitoring, incident reports, incident response teams, user complaints, supply chain partners, audit monitoring, physical access monitoring, and user and administrator reports. IR-04 provides information on the types of incidents that are appropriate for monitoring.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **IR-05(01) Automated Tracking, Data Collection, and Analysis**: Track incidents and collect and analyze incident information using [Assignment: organization-defined automated mechanisms].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-006 · Red inalámbrica privada](../../../patrones/SP-006/README.md)
- [SP-007 · Hotspot inalámbrico público](../../../patrones/SP-007/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-043 · Métricas de seguridad](../../../patrones/SP-043/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: DSS02, DSS03
- **pci_dss_v4**: 10.7.3
- **nist_csf_2**: DE.AE-03, RS.MA-02, RS.MA-03, RS.MA-04
- **cis_controls_v8**: 
- **soc2_tsc**: CC7.3, CC7.4, P6.3
- **finos_ccc**: CCC-C15
- **iso_42001_2023**: A.8.4
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(b)
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: DER.1, DER.2.1
- **anssi**: Hygiene.29, Hygiene.39, SecNumCloud.17.1
- **osfi_b13**: B-13.2.5, B-13.3.3
- **finma_circular**: IV.A(41), IV.A(44), IV.C(66), IV.C(67)
- **gdpr**: Art.33(3)(d), Art.33(5)
- **dora**: Art.17(3)(c), Art.18(1)
- **bio2**: 5.25, 5.26
- **rbi_csf**: Annex1.19, ITGRCA.27
- **fisc**: FISC.O4
- **lgpd_bcb**: LGPD.Art.48, BCB.Art.5, BCB.Art.7, BCB.Art.5-Supp
- **hkma_tme1**: 
- **mlps_2**: 8.1.10.10, 8.1.5.4
- **dnb_good_practice**: DNB.15.2
- **cra**: CRA.Art14
- **swift_cscf**: SWIFT.7.1
- **cbb_tm**: TM-13
- **cbuae**: CR-9
- **nca_ecc**: 2-13
- **qatar_nia**: IM
- **sama_csf**: 3.6
- **uae_ia**: T11
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 5.1, 5.3
- **cbe_csf**: CD-2
- **cbn_csf**: Part3.6
- **popia**: s22
- **sa_js2**: JS2-7.4
- **bot_cyber**: A2.8
- **cpmi_pfmi**: CG.LE, CG.RR, PFMI.P17
- **ecb_croe**: CROE.2.5.1, CROE.2.8.1
- **ffiec_is**: III.C, III.D
- **hipaa_sr**: §164.308(a)(1)(ii)(D), §164.308(a)(6)(i), §164.308(a)(6)(ii)
- **iosco_cyber**: LE-1, RR-1
- **nydfs_500**: 500.16
- **sebi_cscrf**: RS.AN, RS.IM, RS.MA, SOC
- **cmmc_2**: IR
- **nerc_cip**: CIP-008-6
- **nrc_73_54**: 73.54(d)(4)
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: SITUATION, RESPONSE
- **api_1164**: Sec 10
- **awia**: AWWA Sec 5, AWWA Sec 6
- **iaea_nss**: Sec 7
- **pci_pts**: 
- **fips_140**: 
- **cbest**: CBEST.5
- **tiber_eu**: TIBER.BT, TIBER.CLOSE
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: INC-1, INC-2, VR-1
- **hitrust_csf**: 11.a, 11.b
- **iso_27799**: 16.2
- **lloyds_ms**: MS8.5
- **naic_ds**: 4F-a, 5
- **nhs_dspt**: NDG-6.1, NDG-6.3
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.9
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: SEF-06
- **csa_aicm**: SEF-06
- **ccss_v9**: 1.02.8
- **mica**: Art.62(8)
- **basel_sco60**: SCO60.23, SCO60.55, SCO60.73
- **bssc**: GSP-05
- **sec_custody_digital**: SEC-CD-11
- **dpdpa**: Rules.7(2)
- **nist_ai_rmf_1**: MANAGE 4.3
- **eu_ai_act**: Art.55(1)(c)
- **nist_800_171_r3**: 03.06.02
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: C1.d, D2.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: DET.6.1, REA.2.3, REA.2.5, REA.2.6, REA.3.1
- **bsi_c5**: OPS-20, OPS-21, SIM-03, SIM-04, SIM-06

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
