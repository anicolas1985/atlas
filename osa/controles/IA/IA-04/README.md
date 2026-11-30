# IA-04 · Identifier Management

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IA-04.json)

## Requisito original (inglés)

Manage system identifiers by:
a. Receiving authorization from [Assignment: organization-defined personnel or roles] to assign an individual, group, role, service, or device identifier;
b. Selecting an identifier that identifies an individual, group, role, service, or device;
c. Assigning the identifier to the intended individual, group, role, service, or device; and
d. Preventing reuse of identifiers for [Assignment: organization-defined time period].

## Orientación complementaria

Common device identifiers include Media Access Control (MAC) addresses, Internet Protocol (IP) addresses, or device-unique token identifiers. The management of individual identifiers is not applicable to shared system accounts. Typically, individual identifiers are the usernames of the system accounts assigned to those individuals. In such instances, the account management activities of AC-02 use account names provided by IA-04. Identifier management also addresses individual identifiers not necessarily associated with system accounts. Preventing the reuse of identifiers implies preventing the assignment of previously used individual, group, role, service, or device identifiers to different individuals, groups, roles, services, or devices.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **IA-04(01) Prohibit Account Identifiers as Public Identifiers**: Prohibit the use of system account identifiers that are the same as public identifiers for individual accounts.
- **IA-04(02) Supervisor Authorization**: 
- **IA-04(03) Multiple Forms of Certification**: 
- **IA-04(04) Identify User Status**: Manage individual identifiers by uniquely identifying each individual as [Assignment: organization-defined characteristic identifying individual status].
- **IA-04(05) Dynamic Management**: Manage individual identifiers dynamically in accordance with [Assignment: organization-defined dynamic identifier policy].
- **IA-04(06) Cross-organization Management**: Coordinate with the following external organizations for cross-organization management of identifiers: [Assignment: organization-defined external organizations].
- **IA-04(07) In-person Registration**: 
- **IA-04(08) Pairwise Pseudonymous Identifiers**: Generate pairwise pseudonymous identifiers.
- **IA-04(09) Attribute Maintenance and Protection**: Maintain the attributes for each uniquely identified individual, device, or service in [Assignment: organization-defined protected central storage].

## Patrones que referencian este control

- [SP-019 · Intercambio seguro de archivos](../../../patrones/SP-019/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.16
- **iso_27002_2022**: 5.16
- **cobit_2019**: DSS05
- **pci_dss_v4**: 8.2.1, 8.2.4
- **nist_csf_2**: PR.AA-01
- **cis_controls_v8**: 
- **soc2_tsc**: CC6.1, CC6.2
- **finos_ccc**: CCC-C11
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: ORP.4
- **anssi**: Hygiene.11, Hygiene.32, Hygiene.6, Hygiene.7, SecNumCloud.10.2
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.B.d(60)
- **gdpr**: Art.32(1)(b), Art.5(1)(f)
- **dora**: Art.9(4)(c), Art.9(4)(d)
- **bio2**: 5.16
- **rbi_csf**: Annex1.8, ITGRCA.19
- **fisc**: FISC.T2
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.4.1
- **dnb_good_practice**: DNB.17.1, DNB.17.2
- **cra**: CRA.I.2d
- **swift_cscf**: 
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-VIII
- **bom_ctrm**: 3.3
- **cbe_csf**: CTO-1
- **cbn_csf**: Part3.2
- **popia**: s19
- **sa_js2**: JS2-7.1
- **bot_cyber**: 
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.15, II.C.7(b)
- **hipaa_sr**: §164.308(a)(3)(ii)(C), §164.308(a)(4)(ii)(C), §164.308(a)(5)(ii)(D), §164.312(a)(2)(i), §164.312(d)
- **iosco_cyber**: PROT-1
- **nydfs_500**: 500.7
- **sebi_cscrf**: PR.AA
- **cmmc_2**: AC, IA
- **nerc_cip**: CIP-007-6
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: ACCESS
- **api_1164**: 
- **awia**: 
- **iaea_nss**: Sec 5.2
- **pci_pts**: 
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FIA
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.10(d), §11.100(a), §11.100(b), §11.200(a)(2), §11.300(a), §11.300(c)
- **fda_cyber**: SA-1
- **hitrust_csf**: 01.a, 02.c
- **iso_27799**: 7.3, 9.3
- **lloyds_ms**: MS8.3
- **naic_ds**: 4-access, 4B
- **nhs_dspt**: NDG-4.1, NDG-4.2
- **pra_ss1_23**: P-IT.1
- **solvency_ii**: EIOPA-ICT-4.4
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: IAM-03, IAM-06, IAM-13
- **csa_aicm**: IAM-03, IAM-06, IAM-13
- **ccss_v9**: 
- **mica**: Art.63(2)
- **basel_sco60**: SCO60.62
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.05.05
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B2.d
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BER.1.4, BER.2.1, BER.2.2, BER.3.2, BER.3.5, BER.3.14, KONF.12.1
- **bsi_c5**: IAM-01, IAM-02

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
