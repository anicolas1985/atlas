# SC-17 · Public Key Infrastructure Certificates

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-17.json)

## Requisito original (inglés)

a. Issue public key certificates under an [Assignment: organization-defined certificate policy] or obtain public key certificates from an approved service provider; and
b. Include only approved trust anchors in trust stores or certificate stores managed by the organization.

## Orientación complementaria

Public key infrastructure (PKI) certificates are certificates with visibility external to organizational systems and certificates related to the internal operations of systems, such as application-specific time services. In cryptographic systems with a hierarchical structure, a trust anchor is an authoritative source (i.e., a certificate authority) for which trust is assumed and not derived. A root certificate for a PKI system is an example of a trust anchor. A trust store or certificate store maintains a list of trusted root certificates.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control


## Patrones que referencian este control

- [SP-022 · Seguridad del directorio](../../../patrones/SP-022/README.md)
- [SP-033 · Autenticación con passkeys](../../../patrones/SP-033/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.24
- **iso_27002_2022**: 8.24
- **cobit_2019**: 
- **pci_dss_v4**: 4.2.1, 4.2.1.1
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
- **bsi_grundschutz**: 
- **anssi**: Hygiene.12, RGS.2.3, SecNumCloud.11.1
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.C(63), IV.C(64)
- **gdpr**: Art.32(1)(a), Rec.83
- **dora**: Art.9(3)
- **bio2**: 
- **rbi_csf**: ITGRCA.16
- **fisc**: FISC.T4
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: DNB.18.3
- **cra**: 
- **swift_cscf**: 
- **cbuae**: CR-8
- **nca_ecc**: 2-8
- **qatar_nia**: CS
- **sama_csf**: 3.4
- **bog_cisd**: CISD-VI
- **bom_ctrm**: 3.4
- **cbe_csf**: CTO-3
- **sa_js2**: JS2-8.3
- **bot_cyber**: 
- **ffiec_is**: II.C.19
- **hipaa_sr**: §164.312(e)(2)(ii)
- **cmmc_2**: SC
- **nerc_cip**: 
- **nrc_73_54**: 
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: 
- **awia**: 
- **iaea_nss**: 
- **pci_pts**: D
- **fips_140**: FIPS 140-3 §7.9
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 9
- **common_criteria**: CC Part 2 — FCS
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: §11.30
- **fda_cyber**: SA-2
- **hitrust_csf**: 10.c
- **iso_27799**: 10.2
- **lloyds_ms**: 
- **naic_ds**: 
- **nhs_dspt**: NDG-9.6
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.7
- **owasp_masvs_v2**: MASVS-CRYPTO-2, MASVS-NETWORK-2
- **csa_ccm_v4**: CEK-13
- **csa_aicm**: CEK-13
- **ccss_v9**: 1.02.4
- **mica**: Art.63(1), Art.67(1)
- **basel_sco60**: SCO60.11, SCO60.61
- **bssc**: KMS-01
- **sec_custody_digital**: SEC-CD-02, SEC-CD-06
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI07
- **ncsc_caf**: B2.b
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: BER.7.3, BER.7.9, BER.7.12, BER.7.16, DET.4.8, KONF.2.4, KONF.13.4, KONF.13.10, DEV.7.2
- **bsi_c5**: CRY-08, CRY-15

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
