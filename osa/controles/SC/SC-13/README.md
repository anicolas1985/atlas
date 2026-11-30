# SC-13 · Cryptographic Protection

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-13.json)

## Requisito original (inglés)

a. Determine the [Assignment: organization-defined cryptographic uses]; and
b. Implement the following types of cryptography required for each specified cryptographic use: [Assignment: organization-defined types of cryptography for each specified cryptographic use].

## Orientación complementaria

Cryptography can be employed to support a variety of security solutions, including the protection of classified information and controlled unclassified information, the provision and implementation of digital signatures, and the enforcement of information separation when authorized individuals have the necessary clearances but lack the necessary formal access approvals. Cryptography can also be used to support random number and hash generation. Generally applicable cryptographic standards include FIPS-validated cryptography and NSA-approved cryptography. For example, organizations that need to protect classified information may specify the use of NSA-approved cryptography. Organizations that need to provision and implement digital signatures may specify the use of FIPS-validated cryptography. Cryptography is implemented in accordance with applicable laws, executive orders, directives, regulations, policies, standards, and guidelines.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SC-13(01) FIPS-validated Cryptography**: 
- **SC-13(02) NSA-approved Cryptography**: 
- **SC-13(03) Individuals Without Formal Access Approvals**: 
- **SC-13(04) Digital Signatures**: 

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-006 · Red inalámbrica privada](../../../patrones/SP-006/README.md)
- [SP-007 · Hotspot inalámbrico público](../../../patrones/SP-007/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-019 · Intercambio seguro de archivos](../../../patrones/SP-019/README.md)
- [SP-020 · TLS para transporte de correo](../../../patrones/SP-020/README.md)
- [SP-024 · Patrón iPhone](../../../patrones/SP-024/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.24, A.8.26
- **iso_27002_2022**: 8.24, 8.26
- **cobit_2019**: 
- **pci_dss_v4**: 2.2.7, 3.3.2, 3.3.3, 3.5.1, 3.5.1.1, 3.5.1.2, 3.6.1.1, 3.7.1, 4.2.1, 4.2.1.2, 4.2.2, 8.3.2, 12.3.3, A2.1.3
- **nist_csf_2**: PR.DS-01, PR.DS-02, PR.DS-10
- **cis_controls_v8**: CIS 16.11
- **soc2_tsc**: CC6.1
- **finos_ccc**: CCC-C01
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(h), Art. 21(2)(j)
- **apra_cps_234**: Para 22-23
- **mas_trm**: 10, 14
- **pra_op_resilience**: SS2/21-11.1
- **bsi_grundschutz**: CON.1
- **anssi**: Hygiene.12, Hygiene.19, RGS.2.3, SecNumCloud.11.1
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.C(63), IV.C(64)
- **gdpr**: Art.32(1)(a), Art.5(1)(f), Rec.83
- **dora**: Art.9(3)
- **bio2**: 8.24
- **rbi_csf**: Annex1.10, ITGRCA.16
- **fisc**: FISC.T4, FISC.T8, FISC.T11, FISC.T12
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3, BCB.PIX, BCB.OpenFinance
- **hkma_tme1**: 5.1, 6.2
- **mlps_2**: 8.1.10.7, 8.1.2.2, 8.1.4.8
- **dnb_good_practice**: DNB.18.3, DNB.18.5
- **cra**: CRA.I.2e
- **swift_cscf**: SWIFT.2.1, SWIFT.2.4A
- **cbb_tm**: TM-9
- **cbuae**: CR-5, CR-8
- **nca_ecc**: 2-4, 2-8
- **qatar_nia**: CS
- **sama_csf**: 3.4, 4.3
- **uae_ia**: T8
- **bog_cisd**: CISD-IX, CISD-VI, CISD-XI
- **bom_ctrm**: 3.13, 3.4
- **cbe_csf**: CTO-2, CTO-3, CTO-5
- **cbn_csf**: Part3.3, Part3.4, Part5.2
- **popia**: s19
- **sa_js2**: JS2-8.3
- **bcbs_239**: Principle 11, Principle 3
- **bot_cyber**: A2.2
- **cpmi_pfmi**: CG.PR, PFMI.P22
- **ecb_croe**: CROE.2.3.3
- **ffiec_is**: II.C.13(b), II.C.15(c), II.C.16, II.C.19
- **hipaa_sr**: §164.312(a)(1), §164.312(a)(2)(iv), §164.312(e)(1), §164.312(e)(2)(ii)
- **iosco_cyber**: PROT-3
- **nydfs_500**: 500.15
- **sebi_cscrf**: DATALOC, EMAIL-SEC, PR.DS
- **cmmc_2**: SC
- **nerc_cip**: CIP-012-2
- **nrc_73_54**: RG5.71-A-SC
- **tsa_psd**: 
- **ieee_1686**: 5.5
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: Sec 8
- **awia**: 
- **iaea_nss**: Sec 5.6
- **pci_pts**: C, D, E, J
- **fips_140**: FIPS 140-3 §7.2, FIPS 140-3 §7.3, FIPS 140-3 §7.9
- **cbest**: CBEST.9
- **tiber_eu**: 
- **pci_hsm**: 3, 4, 5, 9
- **common_criteria**: CC Part 2 — FCS
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.30, §11.300(d)
- **fda_cyber**: SA-2
- **hitrust_csf**: 01.c, 10.c
- **iso_27799**: 10.1, 13.2, H.2, H.5
- **lloyds_ms**: BP2.1
- **naic_ds**: 4-encryption, 4B
- **nhs_dspt**: NDG-1.1, NDG-9.6
- **pra_ss1_23**: 
- **solvency_ii**: DR.266-DataSec, EIOPA-ICT-4.7
- **owasp_masvs_v2**: MASVS-STORAGE-1, MASVS-CRYPTO-1, MASVS-AUTH-2, MASVS-NETWORK-1, MASVS-RESILIENCE-2, MASVS-RESILIENCE-3, MASVS-RESILIENCE-4
- **csa_ccm_v4**: CEK-01, CEK-03, CEK-04, CEK-05, CEK-06, CEK-07, CEK-10, DSP-10, LOG-10, UEM-08
- **csa_aicm**: AIS-14, CEK-01, CEK-03, CEK-04, CEK-05, CEK-06, CEK-07, CEK-10, DSP-10, DSP-22, LOG-10, MDS-06, UEM-08
- **ccss_v9**: 1.01.2, 1.01.6, 1.02.1, 1.02.2, 1.03.1
- **mica**: Art.40(1), Art.55(1), Art.63(1), Art.67(1), Art.76(1)
- **basel_sco60**: SCO60.11, SCO60.21, SCO60.23, SCO60.51, SCO60.61, SCO60.63, SCO60.64, SCO60.66, SCO60.71
- **bssc**: NOS-08, KMS-01, KMS-02, KMS-03, KMS-08, GSP-13
- **sec_custody_digital**: SEC-CD-02, SEC-CD-03, SEC-CD-06, SEC-CD-07, SEC-CD-08
- **dpdpa**: Act.8(5), Rules.6(1)(a), Rules.Sch1.B.2, Rules.Sch1.B.7
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.13.11
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B3.b, B3.c
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: DLS.2.2, TEST.5.2, ARCH.3.4, ARCH.6.2, BER.5.4, BER.7.1, BER.7.2, BER.7.5, BER.7.6, BER.7.8, NOT.4.8, KONF.2.2, KONF.3.2, KONF.10.2, KONF.13.3, KONF.14.1, DEV.3.4
- **bsi_c5**: OPS-32, IAM-09, CRY-01, CRY-04, CRY-05, CRY-06, COS-08

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
