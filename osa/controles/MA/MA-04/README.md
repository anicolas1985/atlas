# MA-04 · Nonlocal Maintenance

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/MA-04.json)

## Requisito original (inglés)

a. Approve and monitor nonlocal maintenance and diagnostic activities;
b. Allow the use of nonlocal maintenance and diagnostic tools only as consistent with organizational policy and documented in the security plan for the system;
c. Employ strong authentication in the establishment of nonlocal maintenance and diagnostic sessions;
d. Maintain records for nonlocal maintenance and diagnostic activities; and
e. Terminate session and network connections when nonlocal maintenance is completed.

## Orientación complementaria

Nonlocal maintenance and diagnostic activities are conducted by individuals who communicate through either an external or internal network. Local maintenance and diagnostic activities are carried out by individuals who are physically present at the system location and not communicating across a network connection. Authentication techniques used to establish nonlocal maintenance and diagnostic sessions reflect the network access requirements in IA-02. Strong authentication requires authenticators that are resistant to replay attacks and employ multi-factor authentication. Strong authenticators include PKI where certificates are stored on a token protected by a password, passphrase, or biometric. Enforcing requirements in MA-04 is accomplished, in part, by other controls. [SP 800-63B] provides additional guidance on strong authentication and authenticators.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **MA-04(01) Logging and Review**: a. Log [Assignment: organization-defined audit events] for nonlocal maintenance and diagnostic sessions; and
b. Review the audit records of the maintenance and diagnostic sessions to detect anomalous behavior.
- **MA-04(02) Document Nonlocal Maintenance**: 
- **MA-04(03) Comparable Security and Sanitization**: a. Require that nonlocal maintenance and diagnostic services be performed from a system that implements a security capability comparable to the capability implemented on the system being serviced; or
b. Remove the component to be serviced from the system prior to nonlocal maintenance or diagnostic services; sanitize the component (for organizational information); and after the service is performed, inspect and sanitize the component (for potentially malicious software) before reconnecting the component to the system.
- **MA-04(04) Authentication and Separation of Maintenance Sessions**: Protect nonlocal maintenance sessions by:
a. Employing [Assignment: organization-defined authenticators that are replay resistant]; and
b. Separating the maintenance sessions from other network sessions with the system by either:
1. Physically separated communications paths; or
2. Logically separated communications paths.
- **MA-04(05) Approvals and Notifications**: a. Require the approval of each nonlocal maintenance session by [Assignment: organization-defined personnel or roles]; and
b. Notify the following personnel or roles of the date and time of planned nonlocal maintenance: [Assignment: organization-defined personnel or roles].
- **MA-04(06) Cryptographic Protection**: Implement the following cryptographic mechanisms to protect the integrity and confidentiality of nonlocal maintenance and diagnostic communications: [Assignment: organization-defined cryptographic mechanisms].
- **MA-04(07) Disconnect Verification**: Verify session and network connection termination after the completion of nonlocal maintenance and diagnostic sessions.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.10, A.8.16
- **iso_27002_2022**: 8.10, 8.16
- **cobit_2019**: DSS01
- **pci_dss_v4**: 8.2.7
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.2.5
- **anssi**: Hygiene.16, Hygiene.24, Hygiene.28, Hygiene.34, SecNumCloud.13.4
- **osfi_b13**: B-13.2.3, B-13.3.2
- **finma_circular**: IV.A(28), IV.B.d(59), IV.C(62)
- **gdpr**: Art.32(1)(a), Art.32(1)(b)
- **dora**: Art.9(4)(a), Art.9(4)(c)
- **bio2**: 7.13
- **rbi_csf**: 
- **fisc**: FISC.F3
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 8.1.10.2
- **dnb_good_practice**: DNB.18.2
- **cra**: 
- **swift_cscf**: 
- **cbe_csf**: CTO-10
- **cbn_csf**: Part3.3
- **bot_cyber**: 
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.4
- **sebi_cscrf**: PR.MA
- **cmmc_2**: MA
- **nerc_cip**: CIP-003-9, CIP-005-7, CIP-006-6, CIP-007-6
- **nrc_73_54**: RG5.71-B-MA
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: K
- **fips_140**: 
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: 
- **hitrust_csf**: 
- **iso_27799**: 
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: 
- **pra_ss1_23**: 
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.07.05
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: B2.c, B4.c
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: ASST.5.3, ASST.5.7, KONF.4.3, KONF.4.4
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
