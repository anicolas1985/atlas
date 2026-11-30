# AC-05 · Separation of Duties

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AC-05.json)

## Requisito original (inglés)

a. Identify and document [Assignment: organization-defined duties of individuals requiring separation]; and
b. Define system access authorizations to support separation of duties.

## Orientación complementaria

Separation of duties addresses the potential for abuse of authorized privileges and helps to reduce the risk of malevolent activity without collusion. Separation of duties includes dividing mission or business functions and support functions among different individuals or roles, conducting system support functions with different individuals, and ensuring that security personnel who administer access control functions do not also administer audit functions. Because separation of duty violations can span systems and application domains, organizations consider the entirety of systems and system components when developing policy on separation of duties. Separation of duties is enforced through the account management activities in AC-2, access control mechanisms in AC-3, and identity management activities in IA-2, IA-4, and IA-12.

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control


## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-004 · Publicación y localización SOA](../../../patrones/SP-004/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-044 · Ciclo de vida de identidades SaaS](../../../patrones/SP-044/README.md)
- [SP-045 · Gobierno de IA e IA responsable](../../../patrones/SP-045/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.3
- **iso_27002_2022**: 5.3
- **cobit_2019**: DSS05, DSS06
- **pci_dss_v4**: 3.7.6, 6.2.3.1, 6.5.4
- **nist_csf_2**: PR.AA-05
- **cis_controls_v8**: 
- **soc2_tsc**: CC1.3, CC3.3, CC5.1, CC6.3
- **finos_ccc**: 
- **iso_42001_2023**: A.3.2
- **iec_62443**: 3-3 SR 1.3
- **asd_e8**: 
- **nis2**: Art. 21(2)(i)
- **apra_cps_234**: 
- **mas_trm**: 9
- **pra_op_resilience**: 
- **bsi_grundschutz**: OPS.1.1.2, ORP.1, ORP.4
- **anssi**: Hygiene.15, Hygiene.17, SecNumCloud.10.4
- **osfi_b13**: B-13.1.1, B-13.3.2
- **finma_circular**: IV.B.d(59), IV.B.d(60)
- **gdpr**: Art.24(1), Art.32(1)(b), Art.5(1)(f)
- **dora**: Art.9(4)(c), Art.9(4)(d)
- **bio2**: 5.3, 8.2
- **rbi_csf**: Annex1.8, ITGRCA.19
- **fisc**: FISC.T2
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3
- **hkma_tme1**: 4.1, 7.4
- **mlps_2**: 8.1.10.4, 8.1.4.2
- **dnb_good_practice**: DNB.17.2, DNB.7.1
- **cra**: 
- **swift_cscf**: SWIFT.1.2, SWIFT.5.1
- **cbb_tm**: TM-6
- **cbuae**: CR-4
- **nca_ecc**: 2-2
- **qatar_nia**: AC
- **sama_csf**: 1.5, 3.1
- **uae_ia**: T9
- **bog_cisd**: CISD-VIII
- **bom_ctrm**: 3.3
- **cbe_csf**: CD-1, CTO-1
- **cbn_csf**: Part3.2, Part9
- **popia**: s19
- **sa_js2**: JS2-7.1
- **bcbs_239**: Principle 1
- **bot_cyber**: A1.2, A2.7
- **cpmi_pfmi**: CG.PR
- **ecb_croe**: CROE.2.3.1
- **ffiec_is**: II.C.7, II.C.7(b), II.C.7(c)
- **hipaa_sr**: §164.308(a)(3)(i), §164.308(a)(3)(ii)(A), §164.308(a)(4)(i), §164.308(a)(4)(ii)(A), §164.308(a)(4)(ii)(C), §164.312(a)(1)
- **iosco_cyber**: PROT-1
- **nydfs_500**: 500.7
- **sebi_cscrf**: PR.AA
- **cmmc_2**: AC
- **nerc_cip**: 
- **nrc_73_54**: RG5.71-A-AC
- **tsa_psd**: SD-2 Sec B
- **ieee_1686**: 5.1
- **ferc_cip**: 
- **doe_c2m2**: ACCESS
- **api_1164**: Sec 6
- **awia**: 
- **iaea_nss**: Sec 5.3
- **pci_pts**: 
- **fips_140**: FIPS 140-3 §7.4
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 1, 5, 6
- **common_criteria**: CC Part 2 — FDP, CC Part 2 — FMT
- **isae_3402**: Clause 4
- **fca_sysc_13**: SYSC 13.6.2, SYSC 13.7.3
- **fda_21_cfr_11**: §11.10(d), §11.10(g)
- **fda_cyber**: 
- **hitrust_csf**: 01.a
- **iso_27799**: 9.3
- **lloyds_ms**: MS2.1, MS5.1, MS8.3
- **naic_ds**: 4-access, 4B
- **nhs_dspt**: NDG-4.1, NDG-4.4
- **pra_ss1_23**: P2.2, P2.4, P4.1, P-IT.1
- **solvency_ii**: EIOPA-ICT-4.4
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: IAM-04, IAM-09
- **csa_aicm**: IAM-04, IAM-09, IAM-19
- **ccss_v9**: 1.02.2, 1.04.3, 1.05.3
- **mica**: Art.36(1), Art.63(2), Art.65(1), Art.86(1), Art.92(1)
- **basel_sco60**: SCO60.55, SCO60.60, SCO60.61, SCO60.62, SCO60.63, SCO60.66
- **bssc**: KMS-04, KMS-06, GSP-11
- **sec_custody_digital**: SEC-CD-02, SEC-CD-03, SEC-CD-04, SEC-CD-05, SEC-CD-16, SEC-CD-19
- **dpdpa**: 
- **nist_ai_rmf_1**: GOVERN 3.2
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.01.04
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: 
- **ncsc_caf**: 
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: GC.9.1, PERS.2.3, TEST.4.1
- **bsi_c5**: OIS-04, IAM-01, DEV-03, PSS-08

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
