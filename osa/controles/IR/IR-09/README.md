# IR-09 · Information Spillage Response

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IR-09.json)

## Requisito original (inglés)

Respond to information spills by:
a. Assigning [Assignment: organization-defined personnel or roles] with responsibility for responding to information spills;
b. Identifying the specific information involved in the system contamination;
c. Alerting [Assignment: organization-defined personnel or roles] of the information spill using a method of communication not associated with the spill;
d. Isolating the contaminated system or system component;
e. Eradicating the information from the contaminated system or component;
f. Identifying other systems or system components that may have been subsequently contaminated; and
g. Performing the following additional actions: [Assignment: organization-defined actions].

## Orientación complementaria

Information spillage refers to instances where information is placed on systems that are not authorized to process such information. Information spills occur when information that is thought to be a certain classification or impact level is transmitted to a system and subsequently is determined to be of a higher classification or impact level. At that point, corrective action is required. The nature of the response is based on the classification or impact level of the spilled information, the security capabilities of the system, the specific nature of the contaminated storage media, and the access authorizations of individuals with authorized access to the contaminated system. The methods used to communicate information about the spill after the fact do not involve methods directly associated with the actual spill to minimize the risk of further spreading the contamination before such contamination is isolated and eradicated.

## Baselines

Bajo: False · Moderado: False · Alto: False

## Mejoras de control

- **IR-09(01) Responsible Personnel**: 
- **IR-09(02) Training**: Provide information spillage response training [Assignment: organization-defined frequency].
- **IR-09(03) Post-spill Operations**: Implement the following procedures to ensure that organizational personnel impacted by information spills can continue to carry out assigned tasks while contaminated systems are undergoing corrective actions: [Assignment: organization-defined procedures].
- **IR-09(04) Exposure to Unauthorized Personnel**: Employ the following controls for personnel exposed to information not within assigned access authorizations: [Assignment: organization-defined controls].

## Patrones que referencian este control

- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)

## Mapeos a marcos

- **iso_27001_2022**: 
- **iso_27002_2022**: 
- **cobit_2019**: DSS02
- **pci_dss_v4**: 12.10.7
- **nist_csf_2**: 
- **cis_controls_v8**: 
- **soc2_tsc**: CC7.3
- **finos_ccc**: CCC-C15
- **iso_42001_2023**: A.3.3, A.8.4
- **iec_62443**: 
- **asd_e8**: 
- **nis2**: Art. 21(2)(b), Art. 23
- **apra_cps_234**: Para 25
- **mas_trm**: 
- **pra_op_resilience**: 
- **bsi_grundschutz**: DER.2.1
- **anssi**: Hygiene.35, Hygiene.40, SecNumCloud.17.1
- **osfi_b13**: B-13.2.5, B-13.3.4
- **finma_circular**: IV.A(41), IV.A(43), IV.A(45), IV.A(46), IV.C(70), IV.D(71), IV.D(73), IV.D(74)
- **gdpr**: Art.33(2), Art.33(5)
- **dora**: Art.17(1), Art.17(2), Art.17(3)
- **bio2**: 5.26
- **rbi_csf**: Annex1.19, Annex1.22
- **fisc**: FISC.O4
- **lgpd_bcb**: LGPD.Art.48, BCB.Art.7
- **hkma_tme1**: 
- **mlps_2**: 
- **dnb_good_practice**: 
- **cra**: 
- **swift_cscf**: 
- **cbb_tm**: TM-13
- **cbuae**: CR-9
- **nca_ecc**: 2-13
- **qatar_nia**: IM
- **sama_csf**: 3.6
- **uae_ia**: T11
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 5.1
- **cbe_csf**: CD-2
- **cbn_csf**: Part3.6
- **popia**: s22
- **sa_js2**: JS2-7.4
- **bot_cyber**: 
- **cpmi_pfmi**: CG.RR
- **ecb_croe**: CROE.2.5.1
- **ffiec_is**: III.C
- **hipaa_sr**: §164.308(a)(6)(i), §164.308(a)(6)(ii)
- **iosco_cyber**: RR-1
- **sebi_cscrf**: RS.AN, RS.MA
- **cmmc_2**: IR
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
- **hitrust_csf**: 11.b
- **iso_27799**: 16.2
- **lloyds_ms**: MS8.5
- **naic_ds**: 
- **nhs_dspt**: NDG-6.2
- **pra_ss1_23**: 
- **solvency_ii**: EIOPA-ICT-4.9
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: 
- **csa_aicm**: 
- **ccss_v9**: 
- **mica**: 
- **basel_sco60**: 
- **bssc**: 
- **sec_custody_digital**: SEC-CD-11
- **dpdpa**: 
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: LLM02
- **bsi_grundschutz_pp**: 
- **bsi_c5**: 

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
