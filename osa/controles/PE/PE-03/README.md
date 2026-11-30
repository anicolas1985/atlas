# PE-03 · Physical Access Control

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/PE-03.json)

## Requisito original (inglés)

a. Enforce physical access authorizations at [Assignment: organization-defined entry and exit points to the facility where the system resides] by:
1. Verifying individual access authorizations before granting access to the facility; and
2. Controlling ingress and egress to the facility using [Selection (one or more): [Assignment: organization-defined physical access control systems or devices]; guards];
b. Maintain physical access audit logs for [Assignment: organization-defined entry or exit points];
c. Control access to areas within the facility designated as publicly accessible by implementing the following controls: [Assignment: organization-defined physical access controls];
d. Escort visitors and control visitor activity [Assignment: organization-defined circumstances requiring visitor escorts and control of visitor activity];
e. Secure keys, combinations, and other physical access devices;
f. Inventory [Assignment: organization-defined physical access devices] every [Assignment: organization-defined frequency]; and
g. Change combinations and keys [Assignment: organization-defined frequency] and/or when keys are lost, combinations are compromised, or when individuals possessing the keys or combinations are transferred or terminated.

## Orientación complementaria

Physical access control applies to employees and visitors. Individuals with permanent physical access authorizations are not considered visitors. Physical access controls for publicly accessible areas may include physical access control logs/records, guards, or physical access devices and barriers to prevent movement from publicly accessible areas to non-public areas. Organizations determine the types of guards needed, including professional security staff, system users, or administrative staff. Physical access devices include keys, locks, combinations, biometric readers, and card readers. Physical access control systems comply with applicable laws, executive orders, directives, policies, regulations, standards, and guidelines. Organizations have flexibility in the types of audit logs employed. Audit logs can be procedural, automated, or some combination thereof. Physical access points can include facility access points, interior access points to systems that require supplemental access controls, or both. Components of systems may be in areas designated as publicly accessible with organizations controlling access to the components.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **PE-03(01) System Access**: Enforce physical access authorizations to the system in addition to the physical access controls for the facility at [Assignment: organization-defined physical spaces containing one or more components of the system].
- **PE-03(02) Facility and Systems**: Perform security checks [Assignment: organization-defined frequency] at the physical perimeter of the facility or system for exfiltration of information or removal of system components.
- **PE-03(03) Continuous Guards**: Employ guards to control [Assignment: organization-defined physical access points] to the facility where the system resides 24 hours per day, 7 days per week.
- **PE-03(04) Lockable Casings**: Use lockable physical casings to protect [Assignment: organization-defined system components] from unauthorized physical access.
- **PE-03(05) Tamper Protection**: Employ [Assignment: organization-defined anti-tamper technologies] to [Selection (one or more): detect; prevent] physical tampering or alteration of [Assignment: organization-defined hardware components] within the system.
- **PE-03(06) Facility Penetration Testing**: 
- **PE-03(07) Physical Barriers**: Limit access using physical barriers.
- **PE-03(08) Access Control Vestibules**: Employ access control vestibules at [Assignment: organization-defined locations within the facility].

## Patrones que referencian este control

- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.7.1, A.7.2, A.7.3, A.7.4, A.8.12
- **iso_27002_2022**: 7.1, 7.2, 7.3, 7.4, 8.12
- **cobit_2019**: DSS01, DSS05
- **pci_dss_v4**: 9.2.1, 9.2.1.1, 9.2.3, 9.3.1, 9.3.1.1, 9.3.2, 9.3.3
- **nist_csf_2**: PR.AA-06, DE.CM-02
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
- **bio2**: 7.1, 7.2, 7.3, 7.6
- **rbi_csf**: Annex1.3, ITGRCA.18
- **fisc**: FISC.F1
- **lgpd_bcb**: LGPD.Art.46
- **hkma_tme1**: 
- **mlps_2**: 8.1.1.2, 8.1.1.3, 8.1.10.1, 8.4, 8.5
- **dnb_good_practice**: DNB.21.1, DNB.21.2
- **cra**: 
- **swift_cscf**: SWIFT.3.1, SWIFT.5.2
- **cbb_tm**: TM-10
- **nca_ecc**: 1-11, 5-1
- **qatar_nia**: PS
- **sama_csf**: 3.7
- **uae_ia**: T6
- **bog_cisd**: CISD-XIV
- **bom_ctrm**: 3.5
- **cbe_csf**: CTO-10
- **cbn_csf**: Part10
- **popia**: s19
- **sa_js2**: JS2-PE
- **bot_cyber**: A2.4
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.6
- **ffiec_is**: II.C.13(a), II.C.8
- **hipaa_sr**: §164.310(a)(1), §164.310(a)(2)(i), §164.310(a)(2)(ii), §164.310(a)(2)(iii), §164.310(b), §164.310(c)
- **iosco_cyber**: PROT-5
- **sebi_cscrf**: PR.PE
- **cmmc_2**: PE
- **nerc_cip**: CIP-003-9, CIP-006-6, CIP-007-6, CIP-014-3
- **nrc_73_54**: RG5.71-B-PE
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: Order 850, Order 888
- **doe_c2m2**: 
- **api_1164**: Sec 14
- **awia**: AWWA Sec 3
- **iaea_nss**: Sec 10
- **pci_pts**: A, D, I
- **fips_140**: FIPS 140-3 §7.7
- **cbest**: 
- **tiber_eu**: TIBER.CONF
- **pci_hsm**: 2, 6, 7
- **common_criteria**: 
- **isae_3402**: Clause 4
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 08.a
- **iso_27799**: 11.1
- **lloyds_ms**: PHYS.1
- **naic_ds**: 4B
- **nhs_dspt**: 
- **pra_ss1_23**: P-IT.3
- **solvency_ii**: EIOPA-ICT-4.5
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: DCS-03, DCS-07, DCS-09
- **csa_aicm**: DCS-03, DCS-07, DCS-09
- **ccss_v9**: 1.01.1, 1.01.7, 1.03.6, 1.05.5
- **mica**: 
- **basel_sco60**: SCO60.61, SCO60.62, SCO60.64
- **bssc**: NOS-09, KMS-03, KMS-05, KMS-09
- **sec_custody_digital**: SEC-CD-02, SEC-CD-06, SEC-CD-08, SEC-CD-16
- **dpdpa**: Rules.6(1)(b)
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.55(1)(d)
- **nist_800_171_r3**: 03.10.07
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B2.a
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: GEB.2.1, GEB.2.2, GEB.3.1, GEB.3.2, GEB.3.3, GEB.3.5, GEB.4.1, GEB.4.2, GEB.4.3, GEB.4.4, GEB.5.1, GEB.5.2, GEB.5.3, GEB.6.2, GEB.6.3, GEB.7.1, GEB.7.2, GEB.7.3, GEB.9.6, SENS.8.4, SENS.8.6, SENS.8.7, DET.4.9, KONF.3.4
- **bsi_c5**: PS-03, PS-04, PS-08

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
