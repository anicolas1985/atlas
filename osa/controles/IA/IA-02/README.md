# IA-02 · Identification and Authentication (Organizational Users)

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IA-02.json)

## Requisito original (inglés)

Uniquely identify and authenticate organizational users and associate that unique identification with processes acting on behalf of those users.

## Orientación complementaria

Organizations can satisfy the identification and authentication requirements by complying with the requirements in [HSPD 12]. Organizational users include employees or individuals who organizations consider to have an equivalent status to employees (e.g., contractors and guest researchers). Unique identification and authentication of users applies to all accesses other than those that are explicitly identified in AC-14 and that occur through the authorized use of group authenticators without individual authentication. Since processes execute on behalf of groups and roles, organizations may require unique identification of individuals in group accounts or for detailed accountability of individual activity.

Organizations employ passwords, physical authenticators, or biometrics to authenticate user identities or, in the case of multi-factor authentication, some combination thereof. Access to organizational systems is defined as either local access or network access. Local access is any access to organizational systems by users or processes acting on behalf of users, where access is obtained through direct connections without the use of networks. Network access is access to organizational systems by users (or processes acting on behalf of users) where access is obtained through network connections (i.e., nonlocal accesses). Remote access is a type of network access that involves communication through external networks. Internal networks include local area networks and wide area networks.

The use of encrypted virtual private networks for network connections between organization-controlled endpoints and non-organization-controlled endpoints may be treated as internal networks with respect to protecting the confidentiality and integrity of information traversing the network. Identification and authentication requirements for non-organizational users are described in IA-8.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **IA-02(01) Multi-factor Authentication to Privileged Accounts**: Implement multi-factor authentication for access to privileged accounts.
- **IA-02(02) Multi-factor Authentication to Non-privileged Accounts**: Implement multi-factor authentication for access to non-privileged accounts.
- **IA-02(03) Local Access to Privileged Accounts**: 
- **IA-02(04) Local Access to Non-privileged Accounts**: 
- **IA-02(05) Individual Authentication with Group Authentication**: When shared accounts or authenticators are employed, require users to be individually authenticated before granting access to the shared accounts or resources.
- **IA-02(06) Access to Accounts —separate Device**: Implement multi-factor authentication for [Selection (one or more): local; network; remote] access to [Selection (one or more): privileged accounts; non-privileged accounts] such that:
a. One of the factors is provided by a device separate from the system gaining access; and
b. The device meets [Assignment: organization-defined strength of mechanism requirements].
- **IA-02(07) Network Access to Non-privileged Accounts — Separate Device**: 
- **IA-02(08) Access to Accounts — Replay Resistant**: Implement replay-resistant authentication mechanisms for access to [Selection (one or more): privileged accounts; non-privileged accounts].
- **IA-02(09) Network Access to Non-privileged Accounts — Replay Resistant**: 
- **IA-02(10) Single Sign-on**: Provide a single sign-on capability for [Assignment: organization-defined system accounts and services].
- **IA-02(11) Remote Access — Separate Device**: 
- **IA-02(12) Acceptance of PIV Credentials**: Accept and electronically verify Personal Identity Verification-compliant credentials.
- **IA-02(13) Out-of-band Authentication**: Implement the following out-of-band authentication mechanisms under [Assignment: organization-defined conditions]: [Assignment: organization-defined out-of-band authentication].

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-005 · Consumo interno de servicios SOA](../../../patrones/SP-005/README.md)
- [SP-006 · Red inalámbrica privada](../../../patrones/SP-006/README.md)
- [SP-007 · Hotspot inalámbrico público](../../../patrones/SP-007/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.16
- **iso_27002_2022**: 5.16
- **cobit_2019**: DSS05
- **pci_dss_v4**: 8.2.1, 8.2.2, 8.3.1, 8.3.11, 8.4.1, 8.4.2, 8.4.3, 8.5.1, 8.6.1
- **nist_csf_2**: PR.AA-01, PR.AA-03
- **cis_controls_v8**: CIS 6.3, CIS 6.4, CIS 6.5, CIS 6.7, CIS 12.7
- **soc2_tsc**: CC6.1, CC6.6
- **finos_ccc**: CCC-C03, CCC-C11
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 1.1
- **asd_e8**: E8-7, E8-7 ML1, E8-7 ML2, E8-7 ML3
- **nis2**: Art. 21(2)(j)
- **apra_cps_234**: 
- **mas_trm**: 14, 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: ORP.4
- **anssi**: Hygiene.10, Hygiene.11, Hygiene.12, RGS.2.2, SecNumCloud.10.5
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.B.d(60), IV.C(61)
- **gdpr**: Art.32(1)(b), Art.32(1)(d)
- **dora**: Art.9(4)(c), Art.9(4)(d)
- **bio2**: 5.16, 8.5
- **rbi_csf**: Annex1.8, Annex1.9, ITGRCA.19
- **fisc**: FISC.T2, FISC.T10, FISC.T11
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3, BCB.PIX, BCB.OpenFinance
- **hkma_tme1**: 4.1, 6.1, 7.1, 7.2
- **mlps_2**: 8.1.4.1, 8.2
- **dnb_good_practice**: DNB.17.1
- **cra**: CRA.I.2d
- **swift_cscf**: SWIFT.1.2, SWIFT.4.2
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2, 5-1
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-IX, CISD-VIII
- **bom_ctrm**: 3.13, 3.3
- **cbe_csf**: CTO-1, CTO-5
- **cbn_csf**: Part3.2, Part5.2
- **popia**: s19
- **sa_js2**: JS2-7.1, JS2-8.1
- **bot_cyber**: A2.3
- **cpmi_pfmi**: CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.15, II.C.15(a), II.C.15(b), II.C.15(c), II.C.16, II.C.7(b)
- **hipaa_sr**: §164.310(a)(2)(iii), §164.312(a)(2)(i), §164.312(d)
- **iosco_cyber**: PROT-1
- **nydfs_500**: 500.12, 500.7
- **sebi_cscrf**: PR.AA
- **cmmc_2**: AC, IA
- **nerc_cip**: CIP-004-7, CIP-005-7, CIP-007-6
- **nrc_73_54**: RG5.71-A-AC
- **tsa_psd**: SD-2 Sec B
- **ieee_1686**: 5.1
- **ferc_cip**: Order 850
- **doe_c2m2**: ACCESS
- **api_1164**: Sec 6
- **awia**: AWWA Sec 3
- **iaea_nss**: Sec 5.2
- **pci_pts**: C
- **fips_140**: FIPS 140-3 §7.4
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FIA
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.10(d), §11.100(a), §11.200(a)(1), §11.200(a)(1)(ii), §11.200(a)(2), §11.200(a)(3)
- **fda_cyber**: SA-1
- **hitrust_csf**: 01.a, 01.c
- **iso_27799**: 9.3, 9.4, H.5
- **lloyds_ms**: MS8.3
- **naic_ds**: 4-access, 4B
- **nhs_dspt**: NDG-4.1, NDG-4.3
- **pra_ss1_23**: P-IT.1
- **solvency_ii**: EIOPA-ICT-4.4
- **owasp_masvs_v2**: MASVS-AUTH-1, MASVS-AUTH-2, MASVS-AUTH-3
- **csa_ccm_v4**: IAM-10, IAM-13, IAM-14, IAM-15
- **csa_aicm**: IAM-10, IAM-13, IAM-14, IAM-15, IAM-17
- **ccss_v9**: 1.03.5, 1.04.1, 1.04.3, 1.05.1, 1.05.3
- **mica**: Art.40(1), Art.55(1), Art.63(1), Art.67(1), Art.72(1), Art.76(1)
- **basel_sco60**: SCO60.62, SCO60.66, SCO60.71
- **bssc**: NOS-05, KMS-06, GSP-11
- **sec_custody_digital**: SEC-CD-03, SEC-CD-05, SEC-CD-16
- **dpdpa**: Act.8(5), Rules.6(1)(b), Rules.Sch1.B.7
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.05.01, 03.05.03, 03.05.04
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI03
- **ncsc_caf**: B2.a, B2.c
- **owasp_llm_top10_2026**: LLM03, LLM06
- **bsi_grundschutz_pp**: DLS.2.1, SENS.4.2, BER.2.1, BER.3.5, BER.3.7, BER.3.16, BER.3.17, BER.3.18, BER.5.5, BER.5.8, BER.5.9, KONF.4.1, KONF.4.3, KONF.5.1, KONF.11.1, KONF.11.2, DEV.3.1
- **bsi_c5**: OPS-16, IAM-01, IAM-06, IAM-07, IAM-08, CRY-04, COS-05, PSS-05

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
