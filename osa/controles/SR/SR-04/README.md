# SR-04 · Provenance

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SR-04-provenance.json)

## Requisito original (inglés)

Document, monitor, and maintain valid provenance of the following systems, system components, and associated data: [Assignment: organization-defined systems, system components, and associated data].

## Orientación complementaria

Every system and system component has a point of origin and may be changed throughout its existence. Provenance is the chronology of the origin, development, ownership, location, and changes to a system or system component and associated data. It may also include personnel and processes used to interact with or make modifications to the system, component, or associated data. Organizations consider developing procedures (see SR-01) for allocating responsibilities for the creation, maintenance, and monitoring of provenance for systems and system components; transferring provenance documentation and responsibility between organizations; and preventing and monitoring for unauthorized changes to the provenance records. Organizations have methods to document, monitor, and maintain valid provenance baselines for systems, system components, and related data. These actions help track, assess, and document any changes to the provenance, including changes in supply chain elements or configuration, and help ensure non-repudiation of provenance information and the provenance change records. Provenance considerations are addressed throughout the system development life cycle and incorporated into contracts and other arrangements, as appropriate.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **SR-04(01) Identity**: Establish and maintain unique identification of the following supply chain elements, processes, and personnel associated with the identified system and critical system components: [Assignment: organization-defined supply chain elements, processes, and personnel associated with organization-defined systems and critical system components].
- **SR-04(02) Track and Trace**: Establish and maintain unique identification of the following systems and critical system components for tracking through the supply chain: [Assignment: organization-defined systems and critical system components].
- **SR-04(03) Validate as Genuine and Not Altered**: Employ the following controls to validate that the system or system component received is genuine and has not been altered: [Assignment: organization-defined controls].
- **SR-04(04) Supply Chain Integrity — Pedigree**: Employ [Assignment: organization-defined controls] and conduct [Assignment: organization-defined analysis] to ensure the integrity of the system and system components by validating the internal composition and provenance of critical or mission-essential technologies, products, and services.

## Patrones que referencian este control

- [SP-012 · Ciclo de desarrollo seguro](../../../patrones/SP-012/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-040 · Criptografía poscuántica](../../../patrones/SP-040/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-042 · Gestión de riesgos de terceros](../../../patrones/SP-042/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.21, A.8.30
- **iso_27002_2022**: 5.21, 8.30
- **cobit_2019**: 
- **pci_dss_v4**: 6.3.2
- **nist_csf_2**: 
- **cis_controls_v8**: CIS 16.4, CIS 16.5
- **soc2_tsc**: 
- **finos_ccc**: 
- **iso_42001_2023**: A.7.5
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: 
- **apra_cps_234**: 
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: 
- **anssi**: Hygiene.42, SecNumCloud.16.1
- **osfi_b13**: B-13.4.1
- **finma_circular**: V(109), V(110)
- **gdpr**: Art.28(3)(a), Art.28(3)(h)
- **dora**: Art.28(5), Art.30(2)(a)
- **bio2**: 
- **rbi_csf**: 
- **fisc**: 
- **lgpd_bcb**: 
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: CRA.II.1
- **swift_cscf**: 
- **cbb_tm**: TM-15
- **qatar_nia**: SD
- **uae_ia**: T10
- **bot_cyber**: 
- **ffiec_is**: II.C.14
- **iosco_cyber**: PROT-7
- **sebi_cscrf**: PR.AS
- **nerc_cip**: CIP-010-4, CIP-013-2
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
- **fca_sysc_13**: SYSC 13.9.2
- **fda_21_cfr_11**: 
- **fda_cyber**: 524B-1, SBOM-1, SBOM-2, SBOM-3, ST-4
- **hitrust_csf**: 05.b
- **iso_27799**: 
- **lloyds_ms**: MS8.8
- **naic_ds**: 
- **nhs_dspt**: NDG-10.1, NDG-10.4
- **pra_ss1_23**: 
- **solvency_ii**: DR.272, EIOPA-Cloud-GL3
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: TVM-05
- **csa_aicm**: TVM-05
- **ccss_v9**: 
- **mica**: Art.66(3)
- **basel_sco60**: SCO60.54
- **bssc**: NOS-02
- **sec_custody_digital**: 
- **dpdpa**: 
- **nist_ai_rmf_1**: MAP 4.1, MANAGE 3.2
- **eu_ai_act**: Art.10(1)-(2), Art.15(5), Art.53(1)(d)
- **nist_800_171_r3**: 
- **nist_ssdf**: PO.1.3, PS.3.1, PS.3.2, PW.4.1, PW.4.4, RV.1.1
- **owasp_agentic_top10_2026**: ASI04
- **ncsc_caf**: A4.b
- **owasp_llm_top10_2026**: LLM04, LLM05
- **bsi_grundschutz_pp**: ASST.2.3, BES.1.3, BES.5.6, BES.7.4, KONF.1.3, DEV.4.2, DEV.4.3, DEV.4.4
- **bsi_c5**: DEV-13, DEV-14, PSS-11

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
