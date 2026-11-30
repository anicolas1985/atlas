# SC-28 · Protection of Information at Rest

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-28.json)

## Requisito original (inglés)

Protect the [Selection (one or more): confidentiality; integrity] of the following information at rest: [Assignment: organization-defined information at rest].

## Orientación complementaria

Information at rest refers to the state of information when it is not in process or in transit and is located on system components. Such components include internal or external hard disk drives, storage area network devices, or databases. However, the focus of protecting information at rest is not on the type of storage device or frequency of access but rather on the state of the information. Information at rest addresses the confidentiality and integrity of information and covers user information and system information. System-related information that requires protection includes configurations or rule sets for firewalls, intrusion detection and prevention systems, filtering routers, and authentication information. Organizations may employ different mechanisms to achieve confidentiality and integrity protections, including the use of cryptographic mechanisms and file share scanning. Integrity protection can be achieved, for example, by implementing write-once-read-many (WORM) technologies. When adequate protection of information at rest cannot otherwise be achieved, organizations may employ other controls, including frequent scanning to identify malicious code at rest and secure offline storage in lieu of online storage.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **SC-28(01) Cryptographic Protection**: Implement cryptographic mechanisms to prevent unauthorized disclosure and modification of the following information at rest on [Assignment: organization-defined system components or media]: [Assignment: organization-defined information].
- **SC-28(02) Offline Storage**: Remove the following information from online storage and store offline in a secure location: [Assignment: organization-defined information].
- **SC-28(03) Cryptographic Keys**: Provide protected storage for cryptographic keys [Selection (one): [Assignment: organization-defined safeguards]; hardware-protected key store].

## Patrones que referencian este control

- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.10, A.5.33
- **iso_27002_2022**: 5.10, 5.33
- **cobit_2019**: APO14
- **pci_dss_v4**: 3.3.2, 3.3.3, 3.5.1, 3.5.1.1, 3.5.1.2, 3.5.1.3, 3.6.1, 3.6.1.2, 3.7.3, 8.3.2
- **nist_csf_2**: PR.DS-01
- **cis_controls_v8**: CIS 3.6, CIS 3.9, CIS 3.11
- **soc2_tsc**: CC6.1, CC6.7, PI1.4, PI1.5
- **finos_ccc**: CCC-C02
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 4.1
- **asd_e8**: 
- **nis2**: Art. 21(2)(h)
- **apra_cps_234**: Para 22-23
- **mas_trm**: 10, 15
- **pra_op_resilience**: SS2/21-11.1
- **bsi_grundschutz**: CON.1, CON.7, OPS.1.2.4, SYS.2.1
- **anssi**: Hygiene.19
- **osfi_b13**: 
- **finma_circular**: 
- **gdpr**: Art.32(1)(a), Art.5(1)(f), Rec.83
- **dora**: Art.9(3)
- **bio2**: 6.7, 7.9, 8.1, 8.11, 8.24
- **rbi_csf**: Annex1.15, ITGRCA.16
- **fisc**: FISC.T4, FISC.T5
- **lgpd_bcb**: LGPD.Art.11, LGPD.Art.46, BCB.Art.3
- **hkma_tme1**: 5.1, 6.2
- **mlps_2**: 8.1.4.7, 8.1.4.8, 8.2
- **dnb_good_practice**: DNB.12.3
- **cra**: CRA.I.2b, CRA.I.2e
- **swift_cscf**: SWIFT.1.3, SWIFT.2.5A, SWIFT.5.4, SWIFT.6.3
- **cbb_tm**: TM-9
- **cbuae**: CR-5, CR-8
- **nca_ecc**: 2-3, 2-6, 2-7, 2-8, 4-2
- **qatar_nia**: CS
- **sama_csf**: 3.4, 4.3
- **uae_ia**: T4, T8
- **bog_cisd**: CISD-V, CISD-VI, CISD-XII
- **bom_ctrm**: 3.10, 3.12, 3.4
- **cbe_csf**: CTO-2, CTO-3
- **cbn_csf**: Part3.3, Part3.4
- **popia**: s19
- **sa_js2**: JS2-8.2, JS2-8.3
- **bcbs_239**: Principle 2, Principle 3
- **bot_cyber**: A2.2, A2.10
- **cpmi_pfmi**: CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.2.2, CROE.2.3.3
- **ffiec_is**: II.C.13, II.C.13(a), II.C.18, II.C.19
- **hipaa_sr**: §164.310(c), §164.310(d)(2)(iv), §164.312(a)(1), §164.312(a)(2)(iv), §164.312(c)(1), §164.312(c)(2)
- **iosco_cyber**: PROT-3
- **nydfs_500**: 500.15
- **sebi_cscrf**: DATALOC, PR.CS, PR.DS
- **cmmc_2**: MP, SC
- **nerc_cip**: CIP-010-4, CIP-011-3
- **nrc_73_54**: 73.54(c)(1), RG5.71-A-SC
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: Sec 8
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: C
- **fips_140**: FIPS 140-3 §7.8, FIPS 140-3 §7.9
- **cbest**: CBEST.9
- **tiber_eu**: TIBER.CONF
- **pci_hsm**: 
- **common_criteria**: CC Part 2 — FCS
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.10(b), §11.10(c), §11.70
- **fda_cyber**: SA-2, SA-4
- **hitrust_csf**: 01.d, 09.f, 10.c, 13.e
- **iso_27799**: 10.1, 12.3, 6.3, H.4
- **lloyds_ms**: 
- **naic_ds**: 4-encryption, 4B
- **nhs_dspt**: NDG-1.1, NDG-9.6, NDG-9.7
- **pra_ss1_23**: P-IT.3
- **solvency_ii**: Art.49(3), DR.266-DataSec, EIOPA-Cloud-GL9, EIOPA-ICT-4.7
- **owasp_masvs_v2**: MASVS-STORAGE-1, MASVS-STORAGE-2
- **csa_ccm_v4**: CEK-03, DSP-07, DSP-17, UEM-08
- **csa_aicm**: CEK-03, DSP-07, DSP-17, UEM-08
- **ccss_v9**: 1.01.1, 1.01.4, 1.03.1, 1.03.6, 1.05.5
- **mica**: Art.40(1), Art.55(1), Art.63(1), Art.67(1), Art.62(9), Art.97(1), Art.98(1)
- **basel_sco60**: 
- **bssc**: GSP-09, GSP-13
- **sec_custody_digital**: SEC-CD-08
- **dpdpa**: Act.8(5), Rules.6(1)(a), Rules.Sch1.B.7, Rules.Sch2
- **nist_ai_rmf_1**: 
- **eu_ai_act**: Art.4a, Art.15(5), Art.55(1)(d)
- **nist_800_171_r3**: 03.08.05, 03.13.08
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI06
- **ncsc_caf**: B3.c, B3.d
- **owasp_llm_top10_2026**: LLM02, LLM09
- **bsi_grundschutz_pp**: BES.4.6, DLS.2.3, SENS.6.2, NOT.4.14, KONF.1.5, KONF.3.1, KONF.3.2, KONF.11.8
- **bsi_c5**: AM-12, OPS-19, OPS-31, OPS-34, OPS-35, CRY-05, CRY-10

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
