# SC-03 · Security Function Isolation

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SC-03.json)

## Requisito original (inglés)

Isolate security functions from nonsecurity functions.

## Orientación complementaria

Security functions are isolated from nonsecurity functions by means of an isolation boundary implemented within a system via partitions and domains. The isolation boundary controls access to and protects the integrity of the hardware, software, and firmware that perform system security functions. Systems implement code separation in many ways, such as through the provision of security kernels via processor rings or processor modes. For non-kernel code, security function isolation is often achieved through file system protections that protect the code on disk and address space protections that protect executing code. Systems can restrict access to security functions using access control mechanisms and by implementing least privilege capabilities. While the ideal is for all code within the defined security function isolation boundary to only contain security-relevant code, it is sometimes necessary to include nonsecurity functions as an exception. The isolation of security functions from nonsecurity functions can be achieved by applying the systems security engineering design principles in SA-08, including SA-08(01), SA-08(03), SA-08(04), SA-08(10), SA-08(12), SA-08(13), SA-08(14), and SA-08(18).

## Baselines

Bajo: False · Moderado: False · Alto: True

## Mejoras de control

- **SC-03(01) Hardware Separation**: Employ hardware separation mechanisms to implement security function isolation.
- **SC-03(02) Access and Flow Control Functions**: Isolate security functions enforcing access and information flow control from nonsecurity functions and from other security functions.
- **SC-03(03) Minimize Nonsecurity Functionality**: Minimize the number of nonsecurity functions included within the isolation boundary containing security functions.
- **SC-03(04) Module Coupling and Cohesiveness**: Implement security functions as largely independent modules that maximize internal cohesiveness within modules and minimize coupling between modules.
- **SC-03(05) Layered Structures**: Implement security functions as a layered structure minimizing interactions between layers of the design and avoiding any dependence by lower layers on the functionality or correctness of higher layers.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: 
- **pci_dss_v4**: 
- **nist_csf_2**: PR.PS-03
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
- **anssi**: Hygiene.23, SecNumCloud.14.1
- **osfi_b13**: B-13.2.2, B-13.3.2
- **finma_circular**: IV.C(62), IV.C(63)
- **gdpr**: Art.32(1)(a), Art.32(1)(b)
- **dora**: Art.9(4)(a)
- **bio2**: 
- **rbi_csf**: 
- **fisc**: FISC.T3, FISC.T14
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: CRA.I.2k
- **swift_cscf**: 
- **cbb_tm**: TM-8
- **nca_ecc**: 2-3
- **qatar_nia**: CS
- **bog_cisd**: CISD-VI
- **bcbs_239**: Principle 2
- **bot_cyber**: 
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.5
- **ffiec_is**: II.C.15(a), II.C.2
- **hipaa_sr**: §164.308(a)(4)(ii)(A)
- **iosco_cyber**: PROT-2
- **nydfs_500**: 500.8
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
- **fips_140**: FIPS 140-3 §7.3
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
- **solvency_ii**: EIOPA-ICT-4.6
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: IVS-06
- **csa_aicm**: I&S-06
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: SCO60.64
- **bssc**: 
- **sec_custody_digital**: SEC-CD-04
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: LLM08
- **bsi_grundschutz_pp**: 
- **bsi_c5**: IAM-07, CRY-10

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
