# AC-03 · Access Enforcement

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AC-03.json)

## Requisito original (inglés)

Enforce approved authorizations for logical access to information and system resources in accordance with applicable access control policies.

## Orientación complementaria

Access control policies control access between active entities or subjects (i.e., users or processes acting on behalf of users) and passive entities or objects (i.e., devices, files, records, domains) in organizational systems. In addition to enforcing authorized access at the system level and recognizing that systems can host many applications and services in support of mission and business functions, access enforcement mechanisms can also be employed at the application and service level to provide increased information security and privacy. In contrast to logical access controls that are implemented within the system, physical access controls are addressed by the controls in the Physical and Environmental Protection (PE) family.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **AC-03(01) Restricted Access to Privileged Functions**: 
- **AC-03(02) Dual Authorization**: Enforce dual authorization for [Assignment: organization-defined privileged commands and/or other organization-defined actions].
- **AC-03(03) Mandatory Access Control**: Enforce [Assignment: organization-defined mandatory access control policy] over the set of covered subjects and objects specified in the policy, and where the policy:
a. Is uniformly enforced across the covered subjects and objects within the system;
b. Specifies that a subject that has been granted access to information is constrained from doing any of the following;
1. Passing the information to unauthorized subjects or objects;
2. Granting its privileges to other subjects;
3. Changing one or more security attributes (specified by the policy) on subjects, objects, the system, or system components;
4. Choosing the security attributes and attribute values (specified by the policy) to be associated with newly created or modified objects; and
5. Changing the rules governing access control; and
c. Specifies that [Assignment: organization-defined subjects] may explicitly be granted [Assignment: organization-defined privileges] such that they are not limited by any defined subset (or all) of the above constraints.
- **AC-03(04) Discretionary Access Control**: Enforce [Assignment: organization-defined discretionary access control policy] over the set of covered subjects and objects specified in the policy, and where the policy specifies that a subject that has been granted access to information can do one or more of the following:
a. Pass the information to any other subjects or objects;
b. Grant its privileges to other subjects;
c. Change security attributes on subjects, objects, the system, or the system’s components;
d. Choose the security attributes to be associated with newly created or revised objects; or
e. Change the rules governing access control.
- **AC-03(05) Security-relevant Information**: Prevent access to [Assignment: organization-defined security-relevant information] except during secure, non-operable system states.
- **AC-03(06) Protection of User and System Information**: 
- **AC-03(07) Role-based Access Control**: Enforce a role-based access control policy over defined subjects and objects and control access based upon [Assignment: organization-defined roles and users authorized to assume such roles].
- **AC-03(08) Revocation of Access Authorizations**: Enforce the revocation of access authorizations resulting from changes to the security attributes of subjects and objects based on [Assignment: organization-defined rules governing the timing of revocations of access authorizations].
- **AC-03(09) Controlled Release**: Release information outside of the system only if:
a. The receiving [Assignment: organization-defined system or system component] provides [Assignment: organization-defined controls]; and
b. [Assignment: organization-defined controls] are used to validate the appropriateness of the information designated for release.
- **AC-03(10) Audited Override of Access Control Mechanisms**: Employ an audited override of automated access control mechanisms under [Assignment: organization-defined conditions] by [Assignment: organization-defined roles].
- **AC-03(11) Restrict Access to Specific Information Types**: Restrict access to data repositories containing [Assignment: organization-defined information types].
- **AC-03(12) Assert and Enforce Application Access**: a. Require applications to assert, as part of the installation process, the access needed to the following system applications and functions: [Assignment: organization-defined system applications and functions];
b. Provide an enforcement mechanism to prevent unauthorized access; and
c. Approve access changes after initial installation of the application.
- **AC-03(13) Attribute-based Access Control**: Enforce attribute-based access control policy over defined subjects and objects and control access based upon [Assignment: organization-defined attributes to assume access permissions].
- **AC-03(14) Individual Access**: Provide [Assignment: organization-defined mechanisms] to enable individuals to have access to the following elements of their personally identifiable information: [Assignment: organization-defined elements].
- **AC-03(15) Discretionary and Mandatory Access Control**: a. Enforce [Assignment: organization-defined mandatory access control policy] over the set of covered subjects and objects specified in the policy; and
b. Enforce [Assignment: organization-defined discretionary access control policy] over the set of covered subjects and objects specified in the policy.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-004 · Publicación y localización SOA](../../../patrones/SP-004/README.md)
- [SP-005 · Consumo interno de servicios SOA](../../../patrones/SP-005/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-020 · TLS para transporte de correo](../../../patrones/SP-020/README.md)
- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.15, A.5.33, A.8.3, A.8.4, A.8.18, A.8.20, A.8.26
- **iso_27002_2022**: 5.15, 5.33, 8.3, 8.4, 8.18, 8.20, 8.26
- **cobit_2019**: DSS05, DSS06
- **pci_dss_v4**: 1.2.8, 3.3.3, 3.4.1, 3.5.1.3, 3.7.6, 3.7.7, 6.5.3, 7.2.1, 7.2.6, 7.3.1, 7.3.2, 7.3.3, A1.1.1, A1.1.2, A1.1.3
- **nist_csf_2**: PR.AA-05, PR.DS-10, PR.IR-01
- **cis_controls_v8**: CIS 3.3, CIS 6.8
- **soc2_tsc**: CC6.1, CC6.3, PI1.4, P5.1
- **finos_ccc**: CCC-C05, CCC-C11
- **iso_42001_2023**: A.9.2, A.9.4
- **iec_62443**: 3-3 SR 2.1, 3-3 SR 4.1
- **asd_e8**: E8-8 ML3
- **nis2**: Art. 21(2)(i)
- **apra_cps_234**: Para 22-23
- **mas_trm**: 15, 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: ORP.4, SYS.1.1, SYS.2.1
- **anssi**: Hygiene.14, Hygiene.15, Hygiene.17, SecNumCloud.10.3
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.B.d(60), IV.C(61)
- **gdpr**: Art.25(2), Art.32(1)(b), Art.5(1)(f)
- **dora**: Art.9(4)(c)
- **bio2**: 5.15, 8.3, 8.4
- **rbi_csf**: Annex1.8, ITGRCA.19
- **fisc**: FISC.T2, FISC.T5, FISC.T11
- **lgpd_bcb**: LGPD.Art.11, LGPD.Art.46, BCB.Art.3, BCB.PIX, BCB.OpenFinance
- **hkma_tme1**: 6.1
- **mlps_2**: 8.1.3.2, 8.1.4.2, 8.2, 8.4, 8.5
- **dnb_good_practice**: DNB.12.3, DNB.17.2, DNB.20.1
- **cra**: CRA.I.2d
- **swift_cscf**: SWIFT.2.11A, SWIFT.2.9, SWIFT.5.1, SWIFT.5.4, SWIFT.6.3
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2, 2-7
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-IX, CISD-VIII
- **bom_ctrm**: 3.3
- **cbe_csf**: CTO-1, CTO-5
- **cbn_csf**: Part3.2, Part5.2
- **popia**: s19
- **sa_js2**: JS2-7.1
- **bcbs_239**: Principle 11
- **bot_cyber**: A2.3
- **cpmi_pfmi**: CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.13(a), II.C.15, II.C.15(a), II.C.15(b), II.C.18, II.C.7(b)
- **hipaa_sr**: §164.308(a)(3)(i), §164.308(a)(3)(ii)(A), §164.308(a)(4)(i), §164.308(a)(4)(ii)(B), §164.308(a)(4)(ii)(C), §164.310(b), §164.312(a)(1), §164.312(a)(2)(i), §164.312(a)(2)(ii), §164.314(b)(2)
- **iosco_cyber**: PROT-1
- **nydfs_500**: 500.7
- **sebi_cscrf**: PR.AA
- **cmmc_2**: AC
- **nerc_cip**: CIP-003-9, CIP-004-7, CIP-005-7, CIP-007-6, CIP-011-3, CIP-012-2
- **nrc_73_54**: 73.54(c)(1), RG5.71-A-AC
- **tsa_psd**: SD-2 Sec B
- **ieee_1686**: 5.1, 5.9
- **ferc_cip**: 
- **doe_c2m2**: ACCESS
- **api_1164**: Sec 6
- **awia**: AWWA Sec 3
- **iaea_nss**: Sec 5.3
- **pci_pts**: 
- **fips_140**: 
- **cbest**: CBEST.9
- **tiber_eu**: TIBER.CONF
- **pci_hsm**: 4, 8
- **common_criteria**: CC Part 2 — FDP
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.10(d), §11.10(g)
- **fda_cyber**: SA-1, SA-4
- **hitrust_csf**: 01.a, 01.c, 13.e
- **iso_27799**: 9.1, 9.5, H.4
- **lloyds_ms**: MS1.1, MS2.1, MS5.1, MS6.1, MS8.3
- **naic_ds**: 4-access, 4B
- **nhs_dspt**: NDG-1.1, NDG-4.1
- **pra_ss1_23**: P3.3, P3.6, P-IT.1
- **solvency_ii**: DR.266-DataSec, EIOPA-ICT-4.4
- **owasp_masvs_v2**: MASVS-STORAGE-1, MASVS-AUTH-1, MASVS-AUTH-3, MASVS-PLATFORM-1, MASVS-PRIVACY-1, MASVS-PRIVACY-4
- **csa_ccm_v4**: DSP-17, IAM-16
- **csa_aicm**: DSP-17, IAM-16, MDS-07
- **ccss_v9**: 1.03.5, 1.05.1
- **mica**: Art.40(1), Art.55(1), Art.63(1), Art.67(1), Art.62(9), Art.97(1)
- **basel_sco60**: SCO60.61, SCO60.62, SCO60.66
- **bssc**: NOS-05, TIS-07, KMS-06, KMS-09, GSP-11
- **sec_custody_digital**: SEC-CD-02, SEC-CD-05
- **dpdpa**: Act.11, Act.8(5), Rules.6(1)(b), Rules.Sch1.B.3-4, Rules.Sch1.B.7, Rules.Sch2
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.4a, Art.15(5), Art.55(1)(d)
- **nist_800_171_r3**: 03.01.02
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI01, ASI02, ASI03, ASI05, ASI06, ASI09
- **ncsc_caf**: B2.a, B3.c
- **owasp_llm_top10_2026**: LLM01, LLM02, LLM03, LLM05, LLM07, LLM08, LLM09
- **bsi_grundschutz_pp**: ASST.3.12, BER.3.22, BER.3.23, BER.4.1, BER.4.7, BER.4.8, BER.5.10, BER.5.11, BER.5.12, KONF.1.4, KONF.6.1, KONF.6.2, KONF.6.4, KONF.6.5, KONF.6.6, KONF.6.7, KONF.6.8, KONF.6.9, KONF.6.11, KONF.6.13, KONF.12.7, DEV.2.5
- **bsi_c5**: OPS-19, OPS-34, OPS-35, IAM-01, IAM-02, IAM-07, CRY-18, CRY-19, INQ-03, PSS-08, PSS-09

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
