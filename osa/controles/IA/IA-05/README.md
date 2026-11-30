# IA-05 · Authenticator Management

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IA-05.json)

## Requisito original (inglés)

Manage system authenticators by:
a. Verifying, as part of the initial authenticator distribution, the identity of the individual, group, role, service, or device receiving the authenticator;
b. Establishing initial authenticator content for any authenticators issued by the organization;
c. Ensuring that authenticators have sufficient strength of mechanism for their intended use;
d. Establishing and implementing administrative procedures for initial authenticator distribution, for lost or compromised or damaged authenticators, and for revoking authenticators;
e. Changing default authenticators prior to first use;
f. Changing or refreshing authenticators [Assignment: organization-defined time period by authenticator type] or when [Assignment: organization-defined events] occur;
g. Protecting authenticator content from unauthorized disclosure and modification;
h. Requiring individuals to take, and having devices implement, specific controls to protect authenticators; and
i. Changing authenticators for group or role accounts when membership to those accounts changes.

## Orientación complementaria

Authenticators include passwords, cryptographic devices, biometrics, certificates, one-time password devices, and ID badges. Device authenticators include certificates and passwords. Initial authenticator content is the actual content of the authenticator (e.g., the initial password). In contrast, the requirements for authenticator content contain specific criteria or characteristics (e.g., minimum password length). Developers may deliver system components with factory default authentication credentials (i.e., passwords) to allow for initial installation and configuration. Default authentication credentials are often well known, easily discoverable, and present a significant risk. The requirement to protect individual authenticators may be implemented via control PL-04 or PS-06 for authenticators in the possession of individuals and by controls AC-03, AC-06, and SC-28 for authenticators stored in organizational systems, including passwords stored in hashed or encrypted formats or files containing encrypted or hashed passwords accessible with administrator privileges.

Systems support authenticator management by organization-defined settings and restrictions for various authenticator characteristics (e.g., minimum password length, validation time window for time synchronous one-time tokens, and number of allowed rejections during the verification stage of biometric authentication). Actions can be taken to safeguard individual authenticators, including maintaining possession of authenticators, not sharing authenticators with others, and immediately reporting lost, stolen, or compromised authenticators. Authenticator management includes issuing and revoking authenticators for temporary access when no longer needed.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **IA-05(01) Password-based Authentication**: For password-based authentication:
a. Maintain a list of commonly-used, expected, or compromised passwords and update the list [Assignment: organization-defined frequency] and when organizational passwords are suspected to have been compromised directly or indirectly;
b. Verify, when users create or update passwords, that the passwords are not found on the list of commonly-used, expected, or compromised passwords in IA-5(1)(a);
c. Transmit passwords only over cryptographically-protected channels;
d. Store passwords using an approved salted key derivation function, preferably using a keyed hash;
e. Require immediate selection of a new password upon account recovery;
f. Allow user selection of long passwords and passphrases, including spaces and all printable characters;
g. Employ automated tools to assist the user in selecting strong password authenticators; and
h. Enforce the following composition and complexity rules: [Assignment: organization-defined composition and complexity rules].
- **IA-05(02) Public Key-based Authentication**: a. For public key-based authentication:
1. Enforce authorized access to the corresponding private key; and
2. Map the authenticated identity to the account of the individual or group; and
b. When public key infrastructure (PKI) is used:
1. Validate certificates by constructing and verifying a certification path to an accepted trust anchor, including checking certificate status information; and
2. Implement a local cache of revocation data to support path discovery and validation.
- **IA-05(03) In-person or Trusted External Party Registration**: 
- **IA-05(04) Automated Support for Password Strength Determination**: 
- **IA-05(05) Change Authenticators Prior to Delivery**: Require developers and installers of system components to provide unique authenticators or change default authenticators prior to delivery and installation.
- **IA-05(06) Protection of Authenticators**: Protect authenticators commensurate with the security category of the information to which use of the authenticator permits access.
- **IA-05(07) No Embedded Unencrypted Static Authenticators**: Ensure that unencrypted static authenticators are not embedded in applications or other forms of static storage.
- **IA-05(08) Multiple System Accounts**: Implement [Assignment: organization-defined security controls] to manage the risk of compromise due to individuals having accounts on multiple systems.
- **IA-05(09) Federated Credential Management**: Use the following external organizations to federate credentials: [Assignment: organization-defined external organizations].
- **IA-05(10) Dynamic Credential Binding**: Bind identities and authenticators dynamically using the following rules: [Assignment: organization-defined binding rules].
- **IA-05(11) Hardware Token-based Authentication**: 
- **IA-05(12) Biometric Authentication Performance**: For biometric-based authentication, employ mechanisms that satisfy the following biometric quality requirements [Assignment: organization-defined biometric quality requirements].
- **IA-05(13) Expiration of Cached Authenticators**: Prohibit the use of cached authenticators after [Assignment: organization-defined time period].
- **IA-05(14) Managing Content of PKI Trust Stores**: For PKI-based authentication, employ an organization-wide methodology for managing the content of PKI trust stores installed across all platforms, including networks, operating systems, browsers, and applications.
- **IA-05(15) GSA-approved Products and Services**: Use only General Services Administration-approved products and services for identity, credential, and access management.
- **IA-05(16) In-person or Trusted External Party Authenticator Issuance**: Require that the issuance of [Assignment: organization-defined types of and/or specific authenticators] be conducted [Selection (one): in person; by a trusted external party] before [Assignment: organization-defined registration authority] with authorization by [Assignment: organization-defined personnel or roles].
- **IA-05(17) Presentation Attack Detection for Biometric Authenticators**: Employ presentation attack detection mechanisms for biometric-based authentication.
- **IA-05(18) Password Managers**: a. Employ [Assignment: organization-defined password managers] to generate and manage passwords; and
b. Protect the passwords using [Assignment: organization-defined controls].

## Patrones que referencian este control

- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-032 · Autenticación moderna](../../../patrones/SP-032/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.16, A.5.17
- **iso_27002_2022**: 5.16, 5.17
- **cobit_2019**: DSS05
- **pci_dss_v4**: 2.2.2, 2.3.1, 2.3.2, 3.5.1.3, 4.2.1, 8.2.3, 8.2.4, 8.3.1, 8.3.2, 8.3.3, 8.3.5, 8.3.6, 8.3.7, 8.3.8, 8.3.9, 8.3.10.1, 8.3.11, 8.6.2, 8.6.3
- **nist_csf_2**: PR.AA-01, PR.AA-03
- **cis_controls_v8**: CIS 4.7, CIS 5.2
- **soc2_tsc**: CC6.1, CC6.2, CC6.6
- **finos_ccc**: CCC-C11
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 1.1, 3-3 SR 1.5, 3-3 SR 1.7
- **asd_e8**: E8-5 ML3, E8-7
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: ORP.4
- **anssi**: Hygiene.10, Hygiene.12, RGS.2.2, SecNumCloud.10.5
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.B.d(60), IV.C(61)
- **gdpr**: Art.32(1)(a), Art.32(1)(b)
- **dora**: Art.9(3), Art.9(4)(c), Art.9(4)(d)
- **bio2**: 5.16, 5.17, 8.5
- **rbi_csf**: Annex1.8, Annex1.9, ITGRCA.19
- **fisc**: FISC.T2, FISC.T10
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3, BCB.PIX, BCB.OpenFinance
- **hkma_tme1**: 4.1, 4.3, 5.1, 7.1, 7.4, 7.6
- **mlps_2**: 8.1.10.7, 8.1.4.1
- **dnb_good_practice**: DNB.17.1, DNB.17.2
- **cra**: CRA.I.2d
- **swift_cscf**: SWIFT.4.1, SWIFT.4.2, SWIFT.5.2, SWIFT.5.4
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2
- **qatar_nia**: AC
- **sama_csf**: 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-IX, CISD-VIII
- **bom_ctrm**: 3.3
- **cbe_csf**: CTO-1, CTO-5
- **cbn_csf**: Part3.2
- **popia**: s19
- **sa_js2**: JS2-7.1, JS2-8.1
- **bot_cyber**: A2.3
- **cpmi_pfmi**: CG.PR, PFMI.P17
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.15, II.C.15(a), II.C.7(b)
- **hipaa_sr**: §164.308(a)(4)(ii)(C), §164.308(a)(5)(ii)(D), §164.312(d)
- **iosco_cyber**: PROT-1
- **nydfs_500**: 500.12, 500.7
- **sebi_cscrf**: PR.AA
- **cmmc_2**: AC, IA
- **nerc_cip**: CIP-005-7, CIP-006-6, CIP-007-6, CIP-011-3
- **nrc_73_54**: RG5.71-A-AC
- **tsa_psd**: SD-2 Sec B
- **ieee_1686**: 5.1, 5.7
- **ferc_cip**: 
- **doe_c2m2**: ACCESS
- **api_1164**: Sec 6
- **awia**: AWWA Sec 3
- **iaea_nss**: Sec 5.2
- **pci_pts**: 
- **fips_140**: FIPS 140-3 §7.4, FIPS 140-3 §7.9
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 9
- **common_criteria**: CC Part 2 — FIA
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.7.3
- **fda_21_cfr_11**: §11.10(d), §11.100(a), §11.100(b), §11.200(a)(1), §11.200(a)(1)(ii), §11.200(a)(2), §11.300(a), §11.300(b), §11.300(c), §11.300(e)
- **fda_cyber**: SA-1
- **hitrust_csf**: 01.a, 01.c
- **iso_27799**: 9.3, 9.4
- **lloyds_ms**: MS8.3
- **naic_ds**: 4-access, 4B
- **nhs_dspt**: NDG-4.1, NDG-4.2, NDG-4.3
- **pra_ss1_23**: P-IT.1
- **solvency_ii**: EIOPA-ICT-4.4
- **owasp_masvs_v2**: MASVS-AUTH-1, MASVS-AUTH-2, MASVS-NETWORK-2
- **csa_ccm_v4**: IAM-02, IAM-06, IAM-14, IAM-15
- **csa_aicm**: IAM-02, IAM-06, IAM-14, IAM-15
- **ccss_v9**: 1.04.1, 1.04.2, 1.06.2
- **mica**: Art.40(1), Art.55(1), Art.63(1), Art.67(1), Art.76(1)
- **basel_sco60**: SCO60.61, SCO60.62, SCO60.66
- **bssc**: NOS-05, NOS-08, KMS-06, KMS-07, KMS-08, GSP-11
- **sec_custody_digital**: SEC-CD-02, SEC-CD-03, SEC-CD-05, SEC-CD-06, SEC-CD-07, SEC-CD-16
- **dpdpa**: Rules.6(1)(b)
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.05.07, 03.05.12
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI03
- **ncsc_caf**: B2.a, B4.b
- **owasp_llm_top10_2026**: LLM02, LLM08
- **bsi_grundschutz_pp**: SENS.4.1, SENS.7.16, SENS.10.2, BER.3.19, BER.3.20, BER.3.21, BER.3.24, BER.3.25, BER.5.1, BER.5.2, BER.5.3, BER.5.4, BER.5.5, BER.5.6, BER.5.7, BER.5.10, BER.5.11, BER.5.13, BER.5.14, BER.6.1, BER.6.2, BER.6.3, BER.6.4, BER.6.5, BER.6.6, BER.7.7, BER.7.12, BER.7.13, KONF.1.5, KONF.2.3, KONF.4.1, KONF.10.3, KONF.11.8, KONF.12.1, KONF.12.4, DEV.2.5, DEV.3.4, DEV.4.8
- **bsi_c5**: IAM-03, IAM-08, IAM-09, CRY-08, CRY-09, CRY-13, PSS-07

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
