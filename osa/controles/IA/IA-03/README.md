# IA-03 · Device Identification and Authentication

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IA-03.json)

## Requisito original (inglés)

Uniquely identify and authenticate [Assignment: organization-defined devices and/or types of devices] before establishing a [Selection (one or more): local; remote; network] connection.

## Orientación complementaria

Devices that require unique device-to-device identification and authentication are defined by type, device, or a combination of type and device. Organization-defined device types include devices that are not owned by the organization. Systems use shared known information (e.g., Media Access Control [MAC], Transmission Control Protocol/Internet Protocol [TCP/IP] addresses) for device identification or organizational authentication solutions (e.g., Institute of Electrical and Electronics Engineers (IEEE) 802.1x and Extensible Authentication Protocol [EAP], RADIUS server with EAP-Transport Layer Security [TLS] authentication, Kerberos) to identify and authenticate devices on local and wide area networks. Organizations determine the required strength of authentication mechanisms based on the security categories of systems and mission or business requirements. Because of the challenges of implementing device authentication on a large scale, organizations can restrict the application of the control to a limited number/type of devices based on mission or business needs.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **IA-03(01) Cryptographic Bidirectional Authentication**: Authenticate [Assignment: organization-defined devices and/or types of devices] before establishing [Selection (one or more): local; remote; network] connection using bidirectional authentication that is cryptographically based.
- **IA-03(02) Cryptographic Bidirectional Network Authentication**: 
- **IA-03(03) Dynamic Address Allocation**: a. Where addresses are allocated dynamically, standardize dynamic address allocation lease information and the lease duration assigned to devices in accordance with [Assignment: organization-defined lease information and lease duration]; and
b. Audit lease information when assigned to a device.
- **IA-03(04) Device Attestation**: Handle device identification and authentication based on attestation by [Assignment: organization-defined configuration management process].

## Patrones que referencian este control

- [SP-006 · Red inalámbrica privada](../../../patrones/SP-006/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-020 · TLS para transporte de correo](../../../patrones/SP-020/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: DSS05
- **pci_dss_v4**: 9.2.2
- **nist_csf_2**: PR.AA-01, PR.AA-03
- **cis_controls_v8**: CIS 1.4, CIS 12.6, CIS 13.5, CIS 13.9
- **soc2_tsc**: CC6.1
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 1.2
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: ORP.4
- **anssi**: Hygiene.26, Hygiene.5, SecNumCloud.10.5
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.C(62)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.9(4)(c)
- **bio2**: 
- **rbi_csf**: 
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.4
- **dnb_good_practice**: 
- **cra**: CRA.I.2d
- **swift_cscf**: SWIFT.2.1
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 5-1
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-IX
- **bom_ctrm**: 3.3
- **cbe_csf**: CTO-1
- **cbn_csf**: Part3.2
- **sa_js2**: JS2-7.1
- **bot_cyber**: 
- **cpmi_pfmi**: PFMI.P22
- **ffiec_is**: II.C.15
- **hipaa_sr**: §164.312(a)(2)(i), §164.312(d)
- **iosco_cyber**: PROT-1
- **cmmc_2**: IA
- **nerc_cip**: CIP-005-7
- **nrc_73_54**: RG5.71-A-AC
- **tsa_psd**: 
- **ieee_1686**: 5.5
- **ferc_cip**: Order 2222
- **doe_c2m2**: ACCESS
- **api_1164**: Sec 6
- **awia**: 
- **iaea_nss**: Sec 5.2
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FIA
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: §11.10(h)
- **fda_cyber**: SA-1
- **hitrust_csf**: 
- **iso_27799**: 
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: 
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: DCS-08
- **csa_aicm**: DCS-08, IAM-18
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: SCO60.61
- **bssc**: KMS-04
- **sec_custody_digital**: SEC-CD-02
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.05.02
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B2.a, B2.b
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ARCH.4.1, ARCH.4.3, BER.2.1
- **bsi_c5**: AM-09, OPS-14, IAM-07, IAM-08, COS-01

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
