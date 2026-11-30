# SC-18 · Mobile Code

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-18.json)

## Requisito original (inglés)

a. Define acceptable and unacceptable mobile code and mobile code technologies; and
b. Authorize, monitor, and control the use of mobile code within the system.

## Orientación complementaria

Mobile code includes any program, application, or content that can be transmitted across a network (e.g., embedded in an email, document, or website) and executed on a remote system. Decisions regarding the use of mobile code within organizational systems are based on the potential for the code to cause damage to the systems if used maliciously. Mobile code technologies include Java applets, JavaScript, HTML5, WebGL, and VBScript. Usage restrictions and implementation guidelines apply to both the selection and use of mobile code installed on servers and mobile code downloaded and executed on individual workstations and devices, including notebook computers and smart phones. Mobile code policy and procedures address specific actions taken to prevent the development, acquisition, and introduction of unacceptable mobile code within organizational systems, including requiring mobile code to be digitally signed by a trusted source.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **SC-18(01) Identify Unacceptable Code and Take Corrective Actions**: Identify [Assignment: organization-defined unacceptable mobile code] and take [Assignment: organization-defined corrective actions].
- **SC-18(02) Acquisition, Development, and Use**: Verify that the acquisition, development, and use of mobile code to be deployed in the system meets [Assignment: organization-defined mobile code requirements].
- **SC-18(03) Prevent Downloading and Execution**: Prevent the download and execution of [Assignment: organization-defined unacceptable mobile code].
- **SC-18(04) Prevent Automatic Execution**: Prevent the automatic execution of mobile code in [Assignment: organization-defined software applications] and enforce [Assignment: organization-defined actions] prior to executing the code.
- **SC-18(05) Allow Execution Only in Confined Environments**: Allow execution of permitted mobile code only in confined virtual machine environments.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 6.4.3, 11.6.1
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: 
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 3-3 SR 2.4
- **asd_e8**: E8-3, E8-3 ML2, E8-4, E8-4 ML1
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: APP.1.1
- **anssi**: Hygiene.20, Hygiene.22, SecNumCloud.13.1
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.C(64)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.9(4)(e)
- **bio2**: 
- **rbi_csf**: 
- **fisc**: FISC.T8
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: DNB.19.1
- **cra**: 
- **swift_cscf**: 
- **nca_ecc**: 2-3
- **ffiec_is**: II.C.12
- **sebi_cscrf**: PR.ES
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
- **pci_pts**: 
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
- **lloyds_ms**: MS8.10
- **naic_ds**: 
- **nhs_dspt**: NDG-9.3, NDG-9.5
- **pra_ss1_23**: 
- **solvency_ii**: 
- **owasp_masvs_v2**: MASVS-CODE-4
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
- **nist_800_171_r3**: 03.13.13
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI05
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: LLM10
- **bsi_grundschutz_pp**: SENS.7.9, KONF.3.8, KONF.6.14, KONF.6.15, KONF.7.12, KONF.12.1, KONF.13.1
- **bot_cyber**: 
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
