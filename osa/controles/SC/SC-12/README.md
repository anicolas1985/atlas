# SC-12 · Cryptographic Key Establishment and Management

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-12.json)

## Requisito original (inglés)

Establish and manage cryptographic keys when cryptography is employed within the system in accordance with the following key management requirements: [Assignment: organization-defined requirements for key generation, distribution, storage, access, and destruction].

## Orientación complementaria

Cryptographic key management and establishment can be performed using manual procedures or automated mechanisms with supporting manual procedures. Organizations define key management requirements in accordance with applicable laws, executive orders, directives, regulations, policies, standards, and guidelines and specify appropriate options, parameters, and levels. Organizations manage trust stores to ensure that only approved trust anchors are part of such trust stores. This includes certificates with visibility external to organizational systems and certificates related to the internal operations of systems. [NIST CMVP] and [NIST CAVP] provide additional information on validated cryptographic modules and algorithms that can be used in cryptographic key management and establishment.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SC-12(01) Availability**: Maintain availability of information in the event of the loss of cryptographic keys by users.
- **SC-12(02) Symmetric Keys**: Produce, control, and distribute symmetric cryptographic keys using [Selection (one): NIST FIPS-validated; NSA-approved] key management technology and processes.
- **SC-12(03) Asymmetric Keys**: Produce, control, and distribute asymmetric cryptographic keys using [Selection (one): NSA-approved key management technology and processes; prepositioned keying material; DoD-approved or DoD-issued Medium Assurance PKI certificates; DoD-approved or DoD-issued Medium Hardware Assurance PKI certificates and hardware security tokens that protect the user’s private key; certificates issued in accordance with organization-defined requirements].
- **SC-12(04) PKI Certificates**: 
- **SC-12(05) PKI Certificates / Hardware Tokens**: 
- **SC-12(06) Physical Control of Keys**: Maintain physical control of cryptographic keys when stored information is encrypted by external service providers.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.24
- **iso_27002_2022**: 8.24
- **cobit_2019**: 
- **pci_dss_v4**: 2.3.2, 3.5.1, 3.5.1.1, 3.5.1.3, 3.6.1, 3.6.1.1, 3.6.1.2, 3.6.1.3, 3.6.1.4, 3.7.1, 3.7.2, 3.7.3, 3.7.4, 3.7.5, 3.7.6, 3.7.7, 3.7.9, 4.2.1.1
- **nist_csf_2**: PR.DS-01, PR.DS-02
- **cis_controls_v8**: 
- **soc2_tsc**: CC6.1
- **finos_ccc**: CCC-C02
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(h)
- **apra_cps_234**: Para 22-23
- **mas_trm**: 10
- **pra_op_resilience**: 
- **bsi_grundschutz**: CON.1
- **anssi**: Hygiene.12, RGS.2.3, SecNumCloud.11.1
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.C(63), IV.C(64)
- **gdpr**: Art.32(1)(a), Rec.83
- **dora**: Art.9(3)
- **bio2**: 5.14, 8.24
- **rbi_csf**: ITGRCA.16
- **fisc**: FISC.T4, FISC.T11, FISC.T12
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3, BCB.PIX
- **hkma_tme1**: 5.1
- **mlps_2**: 8.1.10.7, 8.1.2.2
- **dnb_good_practice**: DNB.18.3, DNB.18.5
- **cra**: CRA.I.2e
- **swift_cscf**: SWIFT.2.1, SWIFT.2.5A
- **cbb_tm**: TM-9
- **cbuae**: CR-8
- **nca_ecc**: 2-8
- **qatar_nia**: CS
- **sama_csf**: 3.4, 4.3
- **uae_ia**: T8
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.4
- **cbe_csf**: CTO-3
- **cbn_csf**: Part3.3
- **popia**: s19
- **sa_js2**: JS2-8.3
- **bot_cyber**: A2.2
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.3
- **ffiec_is**: II.C.13(b), II.C.15(c), II.C.16, II.C.19
- **hipaa_sr**: §164.312(a)(2)(iv), §164.312(e)(1), §164.312(e)(2)(ii)
- **iosco_cyber**: PROT-3
- **nydfs_500**: 500.15
- **sebi_cscrf**: DATALOC, PR.DS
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
- **pci_pts**: D, E
- **fips_140**: FIPS 140-3 §7.9
- **cbest**: CBEST.9
- **tiber_eu**: 
- **pci_hsm**: 3, 4, 5, 6, 9
- **common_criteria**: CC Part 2 — FCS
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.30
- **fda_cyber**: SA-2
- **hitrust_csf**: 10.c
- **iso_27799**: 10.1, 10.2, 13.2, H.2
- **lloyds_ms**: BP2.1
- **naic_ds**: 4-encryption, 4B
- **nhs_dspt**: NDG-9.6
- **pra_ss1_23**: 
- **solvency_ii**: DR.266-DataSec, EIOPA-ICT-4.7
- **owasp_masvs_v2**: MASVS-STORAGE-1, MASVS-CRYPTO-1, MASVS-CRYPTO-2
- **csa_ccm_v4**: CEK-01, CEK-02, CEK-08, CEK-09, CEK-10, CEK-11, CEK-12, CEK-13, CEK-14, CEK-15, CEK-16, CEK-17, CEK-18, CEK-19, CEK-20, CEK-21
- **csa_aicm**: CEK-01, CEK-02, CEK-08, CEK-09, CEK-10, CEK-11, CEK-12, CEK-13, CEK-14, CEK-15, CEK-16, CEK-17, CEK-18, CEK-19, CEK-20, CEK-21
- **ccss_v9**: 1.01.1, 1.01.2, 1.01.4, 1.01.5, 1.01.6, 1.01.7, 1.02.1, 1.02.2, 1.02.3, 1.02.4, 1.02.5, 1.02.6, 1.03.1, 1.03.2, 1.03.6, 1.05.5, 1.06.1
- **mica**: Art.40(1), Art.55(1), Art.63(1), Art.67(1), Art.76(1), Art.97(1)
- **basel_sco60**: SCO60.11, SCO60.21, SCO60.23, SCO60.41, SCO60.51, SCO60.61, SCO60.63, SCO60.64, SCO60.65, SCO60.66
- **bssc**: NOS-08, TIS-07, KMS-01, KMS-02, KMS-03, KMS-04, KMS-05, KMS-07, KMS-08, KMS-09, KMS-10, GSP-13
- **sec_custody_digital**: SEC-CD-02, SEC-CD-03, SEC-CD-06, SEC-CD-07, SEC-CD-08, SEC-CD-12, SEC-CD-13, SEC-CD-16
- **dpdpa**: Act.8(5), Rules.6(1)(a), Rules.Sch1.B.2, Rules.Sch1.B.7
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.13.10
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI10
- **ncsc_caf**: B3.b, B3.c
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: DLS.2.3, BER.3.21, BER.7.1, BER.7.2, BER.7.3, BER.7.4, BER.7.5, BER.7.6, BER.7.7, BER.7.9, BER.7.10, BER.7.11, BER.7.13, BER.7.14, BER.7.15, BER.7.16, KONF.1.5, KONF.2.2, KONF.3.1, KONF.10.2, KONF.13.6
- **bsi_c5**: OPS-32, CRY-01, CRY-05, CRY-06, CRY-07, CRY-08, CRY-09, CRY-10, CRY-11, CRY-12, CRY-13, CRY-14, CRY-15, CRY-16, CRY-17, CRY-18, CRY-19

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
