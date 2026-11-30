# AC-20 · Use of External Systems

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AC-20.json)

## Requisito original (inglés)

a. [Selection (one or more): Establish [Assignment: organization-defined terms and conditions]; Identify [Assignment: organization-defined controls asserted to be implemented on external systems]], consistent with the trust relationships established with other organizations owning, operating, and/or maintaining external systems, allowing authorized individuals to:
1. Access the system from external systems; and
2. Process, store, or transmit organization-controlled information using external systems; or
b. Prohibit the use of [Assignment: organizationally-defined types of external systems].

## Orientación complementaria

External systems are systems that are used by but not part of organizational systems, and for which the organization has no direct control over the implementation of required controls or the assessment of control effectiveness. External systems include personally owned systems, components, or devices; privately owned computing and communications devices in commercial or public facilities; systems owned or controlled by nonfederal organizations; systems managed by contractors; and federal information systems that are not owned by, operated by, or under the direct supervision or authority of the organization. External systems also include systems owned or operated by other components within the same organization and systems within the organization with different authorization boundaries. Organizations have the option to prohibit the use of any type of external system or prohibit the use of specified types of external systems, (e.g., prohibit the use of any external system that is not organizationally owned or prohibit the use of personally-owned systems).

For some external systems (i.e., systems operated by other organizations), the trust relationships that have been established between those organizations and the originating organization may be such that no explicit terms and conditions are required. Systems within these organizations may not be considered external. These situations occur when, for example, there are pre-existing information exchange agreements (either implicit or explicit) established between organizations or components or when such agreements are specified by applicable laws, executive orders, directives, regulations, policies, or standards. Authorized individuals include organizational personnel, contractors, or other individuals with authorized access to organizational systems and over which organizations have the authority to impose specific rules of behavior regarding system access. Restrictions that organizations impose on authorized individuals need not be uniform, as the restrictions may vary depending on trust relationships between organizations. Therefore, organizations may choose to impose different security restrictions on contractors than on state, local, or tribal governments.

External systems used to access public interfaces to organizational systems are outside the scope of AC-20. Organizations establish specific terms and conditions for the use of external systems in accordance with organizational security policies and procedures. At a minimum, terms and conditions address the specific types of applications that can be accessed on organizational systems from external systems and the highest security category of information that can be processed, stored, or transmitted on external systems. If the terms and conditions with the owners of the external systems cannot be established, organizations may impose restrictions on organizational personnel using those external systems.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **AC-20(01) Limits on Authorized Use**: Permit authorized individuals to use an external system to access the system or to process, store, or transmit organization-controlled information only after:
a. Verification of the implementation of controls on the external system as specified in the organization’s security and privacy policies and security and privacy plans; or
b. Retention of approved system connection or processing agreements with the organizational entity hosting the external system.
- **AC-20(02) Portable Storage Devices — Restricted Use**: Restrict the use of organization-controlled portable storage devices by authorized individuals on external systems using [Assignment: organization-defined restrictions].
- **AC-20(03) Non-organizationally Owned Systems — Restricted Use**: Restrict the use of non-organizationally owned systems or system components to process, store, or transmit organizational information using [Assignment: organization-defined restrictions].
- **AC-20(04) Network Accessible Storage Devices — Prohibited Use**: Prohibit the use of [Assignment: organization-defined network accessible storage devices] in external systems.
- **AC-20(05) Portable Storage Devices — Prohibited Use**: Prohibit the use of organization-controlled portable storage devices by authorized individuals on external systems.

## Patrones que referencian este control

- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-019 · Intercambio seguro de archivos](../../../patrones/SP-019/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.14, A.7.9, A.8.20
- **iso_27002_2022**: 5.14, 7.9, 8.20
- **cobit_2019**: DSS05
- **pci_dss_v4**: 1.5.1
- **nist_csf_2**: ID.AM-02, ID.AM-04
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: CCC-C05
- **iso_42001_2023**: A.10.2
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(i)
- **apra_cps_234**: 
- **mas_trm**: 9
- **pra_op_resilience**: SS2/21-9.1, SS2/21-14.1
- **bsi_grundschutz**: ORP.4
- **anssi**: Hygiene.22, Hygiene.9, SecNumCloud.16.1
- **osfi_b13**: B-13.3.2, B-13.4.1
- **finma_circular**: IV.B.d(59), IV.F(100), V(101)
- **gdpr**: Art.28(1), Art.28(3)(a), Art.32(1)(b)
- **dora**: Art.28(1)(a), Art.28(5)
- **bio2**: 5.10, 5.14, 5.23
- **rbi_csf**: ITGRCA.20
- **fisc**: FISC.T9, FISC.T13, FISC.O6
- **lgpd_bcb**: BCB.Art.11
- **hkma_tme1**: 
- **mlps_2**: 8.1.3.1
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: SWIFT.1.4
- **cbb_tm**: TM-15, TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-6, 4-2
- **qatar_nia**: AC, CS
- **sama_csf**: 3.8, 4.3
- **uae_ia**: T8, T9
- **bog_cisd**: CISD-VIII, CISD-XI, CISD-XII, CISD-XIII
- **bom_ctrm**: 3.2
- **cbe_csf**: CTO-1, CTO-11
- **cbn_csf**: Part2.4, Part3.2
- **sa_js2**: JS2-7.1
- **bcbs_239**: Principle 14
- **bot_cyber**: 
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.2.3
- **ffiec_is**: II.C.13(e), II.C.15(c), II.C.16, II.C.6
- **hipaa_sr**: §164.310(b)
- **iosco_cyber**: PFMI-20
- **nydfs_500**: 500.11, 500.7
- **sebi_cscrf**: PR.CS
- **cmmc_2**: AC
- **nerc_cip**: CIP-003-9, CIP-004-7, CIP-005-7, CIP-010-4, CIP-011-3, CIP-013-2
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: Sec 5.3
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 7, Clause 8
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 01.b, 01.d, 05.c
- **iso_27799**: 13.2, 15.2, 6.3, 8.3, H.2
- **lloyds_ms**: MS13.1, MS6.1, MS8.3
- **naic_ds**: 4-access, 4D
- **nhs_dspt**: NDG-9.7
- **pra_ss1_23**: 
- **solvency_ii**: Art.49(1), DR.272, EIOPA-Cloud-GL3
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: HRS-02, UEM-14
- **csa_aicm**: HRS-02, UEM-14
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: SEC-CD-10
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.01.20
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B2.b, B3.d
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ASST.3.11, DLS.3.5, SENS.2.4
- **bsi_c5**: HR-07, HR-08, AM-12, PS-08

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
