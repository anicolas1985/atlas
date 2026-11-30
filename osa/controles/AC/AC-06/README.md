# AC-06 · Least Privilege

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AC-06.json)

## Requisito original (inglés)

Employ the principle of least privilege, allowing only authorized accesses for users (or processes acting on behalf of users) that are necessary to accomplish assigned organizational tasks.

## Orientación complementaria

Organizations employ least privilege for specific duties and systems. The principle of least privilege is also applied to system processes, ensuring that the processes have access to systems and operate at privilege levels no higher than necessary to accomplish organizational missions or business functions. Organizations consider the creation of additional processes, roles, and accounts as necessary to achieve least privilege. Organizations apply least privilege to the development, implementation, and operation of organizational systems.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **AC-06(01) Authorize Access to Security Functions**: Authorize access for [Assignment: organization-defined individuals or roles] to:
a. [Assignment: organization-defined security functions (deployed in hardware, software, and firmware)]; and
b. [Assignment: organization-defined security-relevant information].
- **AC-06(02) Non-privileged Access for Nonsecurity Functions**: Require that users of system accounts (or roles) with access to [Assignment: organization-defined security functions or security-relevant information] use non-privileged accounts or roles, when accessing nonsecurity functions.
- **AC-06(03) Network Access to Privileged Commands**: Authorize network access to [Assignment: organization-defined privileged commands] only for [Assignment: organization-defined compelling operational needs] and document the rationale for such access in the security plan for the system.
- **AC-06(04) Separate Processing Domains**: Provide separate processing domains to enable finer-grained allocation of user privileges.
- **AC-06(05) Privileged Accounts**: Restrict privileged accounts on the system to [Assignment: organization-defined personnel or roles].
- **AC-06(06) Privileged Access by Non-organizational Users**: Prohibit privileged access to the system by non-organizational users.
- **AC-06(07) Review of User Privileges**: a. Review [Assignment: organization-defined frequency] the privileges assigned to [Assignment: organization-defined roles or classes of users] to validate the need for such privileges; and
b. Reassign or remove privileges, if necessary, to correctly reflect organizational mission and business needs.
- **AC-06(08) Privilege Levels for Code Execution**: Prevent the following software from executing at higher privilege levels than users executing the software: [Assignment: organization-defined software].
- **AC-06(09) Log Use of Privileged Functions**: Log the execution of privileged functions.
- **AC-06(10) Prohibit Non-privileged Users from Executing Privileged Functions**: Prevent non-privileged users from executing privileged functions.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-005 · Consumo interno de servicios SOA](../../../patrones/SP-005/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.15, A.8.2, A.8.18
- **iso_27002_2022**: 5.15, 8.2, 8.18
- **cobit_2019**: DSS05, DSS06
- **pci_dss_v4**: 1.5.1, 3.4.1, 3.4.2, 3.6.1, 3.6.1.3, 5.3.5, 7.2.1, 7.2.2, 7.2.4, 7.2.5, 7.2.5.1, 7.2.6, 7.3.1, 7.3.3, 10.2.1.2, 10.3.1, 10.6.3
- **nist_csf_2**: PR.AA-05
- **cis_controls_v8**: CIS 3.3, CIS 5.4, CIS 6.8
- **soc2_tsc**: CC5.2, CC6.1, CC6.3
- **finos_ccc**: CCC-C11, CCC-C12
- **iso_42001_2023**: A.3.2, A.9.2
- **iec_62443**: 3-3 SR 1.3, 3-3 SR 2.1
- **asd_e8**: E8-5, E8-5 ML1, E8-5 ML2, E8-5 ML3, E8-8 ML3
- **nis2**: Art. 21(2)(i)
- **apra_cps_234**: Para 22-23
- **mas_trm**: 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.2, ORP.4
- **anssi**: Hygiene.14, Hygiene.15, Hygiene.16, Hygiene.17, SecNumCloud.10.3, SecNumCloud.10.4
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.B.d(60), IV.C(61)
- **gdpr**: Art.25(2), Art.32(1)(b), Art.5(1)(c), Art.5(1)(f)
- **dora**: Art.9(4)(c), Art.9(4)(d)
- **bio2**: 5.15, 5.18, 8.18, 8.2, 8.3
- **rbi_csf**: Annex1.8, ITGRCA.19
- **fisc**: FISC.T2
- **lgpd_bcb**: LGPD.Art.6, LGPD.Art.46, BCB.Art.3
- **hkma_tme1**: 6.1, 7.4
- **mlps_2**: 8.1.10.4, 8.1.4.2, 8.1.5.1
- **dnb_good_practice**: DNB.17.2, DNB.7.1
- **cra**: CRA.I.2d
- **swift_cscf**: SWIFT.1.2, SWIFT.5.1, SWIFT.6.3
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-VIII
- **bom_ctrm**: 3.3
- **cbe_csf**: CD-1, CTO-1
- **cbn_csf**: Part3.2, Part9
- **popia**: s10, s19
- **sa_js2**: JS2-7.1
- **bcbs_239**: Principle 11
- **bot_cyber**: A2.3
- **cpmi_pfmi**: CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.13(a), II.C.15, II.C.15(a), II.C.15(b), II.C.18, II.C.7, II.C.7(b)
- **hipaa_sr**: §164.308(a)(3)(i), §164.308(a)(3)(ii)(A), §164.308(a)(3)(ii)(B), §164.308(a)(4)(i), §164.308(a)(4)(ii)(A), §164.308(a)(4)(ii)(B), §164.308(a)(4)(ii)(C), §164.312(a)(1), §164.314(b)(2)
- **iosco_cyber**: PROT-1
- **nydfs_500**: 500.6, 500.7
- **sebi_cscrf**: PR.AA
- **cmmc_2**: AC
- **nerc_cip**: CIP-004-7, CIP-005-7
- **nrc_73_54**: RG5.71-A-AC
- **tsa_psd**: SD-2 Sec B
- **ieee_1686**: 5.1
- **ferc_cip**: 
- **doe_c2m2**: ACCESS
- **api_1164**: Sec 6
- **awia**: AWWA Sec 3
- **iaea_nss**: Sec 5.3
- **pci_pts**: 
- **fips_140**: FIPS 140-3 §7.4
- **cbest**: 
- **tiber_eu**: TIBER.CONF
- **pci_hsm**: 1, 4, 5, 8
- **common_criteria**: CC Part 2 — FDP, CC Part 2 — FMT
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.6.2, SYSC 13.7.3
- **fda_21_cfr_11**: §11.10(d), §11.10(g)
- **fda_cyber**: SA-1, SA-4
- **hitrust_csf**: 01.a, 13.c, 13.e
- **iso_27799**: 9.1, 9.3, 9.5, H.4
- **lloyds_ms**: MS1.1, MS5.1, MS8.3
- **naic_ds**: 4-access, 4-audit, 4B
- **nhs_dspt**: NDG-1.1, NDG-4.1, NDG-4.4
- **pra_ss1_23**: P2.4, P3.3, P3.6, P4.4, P-IT.1
- **solvency_ii**: EIOPA-ICT-4.4
- **owasp_masvs_v2**: MASVS-PRIVACY-1
- **csa_ccm_v4**: IAM-04, IAM-05, IAM-08, IAM-09, IAM-10, IAM-11, IAM-16, LOG-04
- **csa_aicm**: IAM-04, IAM-05, IAM-08, IAM-09, IAM-10, IAM-11, IAM-16, IAM-18, IAM-19, LOG-04, MDS-07
- **ccss_v9**: 1.03.5, 1.04.3, 1.05.1, 1.05.3
- **mica**: Art.36(1), Art.40(1), Art.55(1), Art.63(1), Art.65(1), Art.67(1), Art.86(1), Art.92(1), Art.97(1)
- **basel_sco60**: SCO60.55, SCO60.61, SCO60.62, SCO60.64, SCO60.66, SCO60.72
- **bssc**: NOS-05, NOS-08, TIS-07, KMS-04, KMS-05, KMS-06, KMS-09, GSP-11
- **sec_custody_digital**: SEC-CD-02, SEC-CD-03, SEC-CD-04, SEC-CD-05, SEC-CD-16
- **dpdpa**: Act.8(5), Rules.6(1)(b), Rules.Sch1.B.7
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.4a
- **nist_800_171_r3**: 03.01.05, 03.01.06, 03.01.07
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI01, ASI02, ASI03, ASI05, ASI06, ASI08, ASI10
- **ncsc_caf**: B2.a, B2.c, B2.d, B4.c
- **owasp_llm_top10_2026**: LLM01, LLM03, LLM05, LLM07, LLM08, LLM10
- **bsi_grundschutz_pp**: ASST.3.12, TEST.1.3, SENS.10.2, SENS.10.5, BER.2.2, BER.3.3, BER.3.6, BER.4.1, BER.4.4, DET.3.1, KONF.1.4, KONF.6.1, KONF.6.2, KONF.6.4, KONF.6.6, KONF.6.7, KONF.6.8, KONF.7.13, DEV.2.3, DEV.2.4, DEV.2.5
- **bsi_c5**: IAM-01, IAM-05, IAM-06, CRY-11, SSO-03, PSS-08

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
