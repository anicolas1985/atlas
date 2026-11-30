# AC-19 · Access Control for Mobile Devices

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AC-19.json)

## Requisito original (inglés)

a. Establish configuration requirements, connection requirements, and implementation guidance for organization-controlled mobile devices, to include when such devices are outside of controlled areas; and
b. Authorize the connection of mobile devices to organizational systems.

## Orientación complementaria

A mobile device is a computing device that has a small form factor such that it can easily be carried by a single individual; is designed to operate without a physical connection; possesses local, non-removable or removable data storage; and includes a self-contained power source. Mobile device functionality may also include voice communication capabilities, on-board sensors that allow the device to capture information, and/or built-in features for synchronizing local data with remote locations. Examples include smart phones and tablets. Mobile devices are typically associated with a single individual. The processing, storage, and transmission capability of the mobile device may be comparable to or merely a subset of notebook/desktop systems, depending on the nature and intended purpose of the device. Protection and control of mobile devices is behavior or policy-based and requires users to take physical action to protect and control such devices when outside of controlled areas. Controlled areas are spaces for which organizations provide physical or procedural controls to meet the requirements established for protecting information and systems.

Due to the large variety of mobile devices with different characteristics and capabilities, organizational restrictions may vary for the different classes or types of such devices. Usage restrictions and specific implementation guidance for mobile devices include configuration management, device identification and authentication, implementation of mandatory protective software, scanning devices for malicious code, updating virus protection software, scanning for critical software updates and patches, conducting primary operating system (and possibly other resident software) integrity checks, and disabling unnecessary hardware.

Usage restrictions and authorization to connect may vary among organizational systems. For example, the organization may authorize the connection of mobile devices to its network and impose a set of usage restrictions, while a system owner may withhold authorization for mobile device connection to specific applications or impose additional usage restrictions before allowing mobile device connections to a system. Adequate security for mobile devices goes beyond the requirements specified in AC-19. Many safeguards for mobile devices are reflected in other controls. AC-20 addresses mobile devices that are not organization-controlled.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **AC-19(01) Use of Writable and Portable Storage Devices**: 
- **AC-19(02) Use of Personally Owned Portable Storage Devices**: 
- **AC-19(03) Use of Portable Storage Devices with No Identifiable Owner**: 
- **AC-19(04) Restrictions for Classified Information**: a. Prohibit the use of unclassified mobile devices in facilities containing systems processing, storing, or transmitting classified information unless specifically permitted by the authorizing official; and
b. Enforce the following restrictions on individuals permitted by the authorizing official to use unclassified mobile devices in facilities containing systems processing, storing, or transmitting classified information:
1. Connection of unclassified mobile devices to classified systems is prohibited;
2. Connection of unclassified mobile devices to unclassified systems requires approval from the authorizing official;
3. Use of internal or external modems or wireless interfaces within the unclassified mobile devices is prohibited; and
4. Unclassified mobile devices and the information stored on those devices are subject to random reviews and inspections by [Assignment: organization-defined security officials], and if classified information is found, the incident handling policy is followed.
c. Restrict the connection of classified mobile devices to classified systems in accordance with [Assignment: organization-defined security policies].
- **AC-19(05) Full Device or Container-based Encryption**: Employ [Selection: full-device encryption; container-based encryption] to protect the confidentiality and integrity of information on [Assignment: organization-defined mobile devices].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-006 · Red inalámbrica privada](../../../patrones/SP-006/README.md)
- [SP-007 · Hotspot inalámbrico público](../../../patrones/SP-007/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.14, A.7.9, A.8.1
- **iso_27002_2022**: 5.14, 7.9, 8.1
- **cobit_2019**: DSS05
- **pci_dss_v4**: 1.5.1, 12.2.1
- **nist_csf_2**: PR.AA-05
- **cis_controls_v8**: CIS 3.6, CIS 4.12
- **soc2_tsc**: CC6.7
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(i)
- **apra_cps_234**: 
- **mas_trm**: 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: CON.7, ORP.4
- **anssi**: Hygiene.19, SecNumCloud.10.6
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.C(64)
- **gdpr**: Art.32(1)(a), Art.32(1)(b)
- **dora**: Art.9(4)(a), Art.9(4)(c)
- **bio2**: 7.9, 8.1
- **rbi_csf**: ITGRCA.20
- **fisc**: FISC.T10
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.3
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-6
- **qatar_nia**: AC
- **sama_csf**: 3.1, 3.3, 3.8
- **uae_ia**: T9
- **bog_cisd**: CISD-VIII
- **bom_ctrm**: 3.12
- **cbe_csf**: CTO-1, CTO-7
- **cbn_csf**: Part3.2
- **sa_js2**: JS2-7.1
- **bot_cyber**: 
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.5
- **ffiec_is**: II.C.15(c)
- **nydfs_500**: 500.7
- **sebi_cscrf**: PR.ES
- **cmmc_2**: AC
- **nerc_cip**: 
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
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.10(h)
- **fda_cyber**: 
- **hitrust_csf**: 01.b, 01.d, 05.c
- **iso_27799**: 11.2, 6.3
- **lloyds_ms**: MS8.3
- **naic_ds**: 4-access
- **nhs_dspt**: NDG-9.7
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.6
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: UEM-01, UEM-13
- **csa_aicm**: UEM-01, UEM-13
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **hipaa_sr**: §164.310(b)
- **nist_800_171_r3**: 03.01.18
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B2.b, B3.d
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ASST.3.11, SENS.7.12, SENS.7.13, SENS.7.14, SENS.8.3, SENS.9.1, SENS.9.3, KONF.2.6, KONF.3.2, KONF.3.3, KONF.3.4, KONF.3.6, KONF.6.1
- **bsi_c5**: HR-07, HR-08, AM-12

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
