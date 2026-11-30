# AC-04 · Information Flow Enforcement

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/AC-04.json)

## Requisito original (inglés)

Enforce approved authorizations for controlling the flow of information within the system and between connected systems based on [Assignment: organization-defined information flow control policies].

## Orientación complementaria

Information flow control regulates where information can travel within a system and between systems (in contrast to who is allowed to access the information) and without regard to subsequent accesses to that information. Flow control restrictions include blocking external traffic that claims to be from within the organization, keeping export-controlled information from being transmitted in the clear to the Internet, restricting web requests that are not from the internal web proxy server, and limiting information transfers between organizations based on data structures and content. Transferring information between organizations may require an agreement specifying how the information flow is enforced (see CA-03). Transferring information between systems in different security or privacy domains with different security or privacy policies introduces the risk that such transfers violate one or more domain security or privacy policies. In such situations, information owners/stewards provide guidance at designated policy enforcement points between connected systems. Organizations consider mandating specific architectural solutions to enforce specific security and privacy policies. Enforcement includes prohibiting information transfers between connected systems (i.e., allowing access only), verifying write permissions before accepting information from another security or privacy domain or connected system, employing hardware mechanisms to enforce one-way information flows, and implementing trustworthy regrading mechanisms to reassign security or privacy attributes and labels.

Organizations commonly employ information flow control policies and enforcement mechanisms to control the flow of information between designated sources and destinations within systems and between connected systems. Flow control is based on the characteristics of the information and/or the information path. Enforcement occurs, for example, in boundary protection devices that employ rule sets or establish configuration settings that restrict system services, provide a packet-filtering capability based on header information, or provide a message-filtering capability based on message content. Organizations also consider the trustworthiness of filtering and/or inspection mechanisms (i.e., hardware, firmware, and software components) that are critical to information flow enforcement. Control enhancements 3 through 32 primarily address cross-domain solution needs that focus on more advanced filtering techniques, in-depth analysis, and stronger flow enforcement mechanisms implemented in cross-domain products, such as high-assurance guards. Such capabilities are generally not available in commercial off-the-shelf products. Information flow enforcement also applies to control plane traffic (e.g., routing and DNS).

## Baselines

Bajo: False · Moderado: True · Alto: True

## Mejoras de control

- **AC-04(01) Object Security and Privacy Attributes**: Use [Assignment: organization-defined security and privacy attributes] associated with [Assignment: organization-defined information, source, and destination objects] to enforce [Assignment: organization-defined information flow control policies] as a basis for flow control decisions.
- **AC-04(02) Processing Domains**: Use protected processing domains to enforce [Assignment: organization-defined information flow control policies] as a basis for flow control decisions.
- **AC-04(03) Dynamic Information Flow Control**: Enforce [Assignment: organization-defined information flow control policies].
- **AC-04(04) Flow Control of Encrypted Information**: Prevent encrypted information from bypassing [Assignment: organization-defined information flow control mechanisms] by [Selection (one or more): decrypting the information; blocking the flow of the encrypted information; terminating communications sessions attempting to pass encrypted information; [Assignment: organization-defined procedure or method]].
- **AC-04(05) Embedded Data Types**: Enforce [Assignment: organization-defined limitations] on embedding data types within other data types.
- **AC-04(06) Metadata**: Enforce information flow control based on [Assignment: organization-defined metadata].
- **AC-04(07) One-way Flow Mechanisms**: Enforce one-way information flows through hardware-based flow control mechanisms.
- **AC-04(08) Security and Privacy Policy Filters**: a. Enforce information flow control using [Assignment: organization-defined security or privacy policy filters] as a basis for flow control decisions for [Assignment: organization-defined information flows]; and
b. [Selection (one or more): Block; Strip; Modify; Quarantine] data after a filter processing failure in accordance with [Assignment: organization-defined security or privacy policy].
- **AC-04(09) Human Reviews**: Enforce the use of human reviews for [Assignment: organization-defined information flows] under the following conditions: [Assignment: organization-defined conditions].
- **AC-04(10) Enable and Disable Security or Privacy Policy Filters**: Provide the capability for privileged administrators to enable and disable [Assignment: organization-defined security or privacy policy filters] under the following conditions: [Assignment: organization-defined conditions].
- **AC-04(11) Configuration of Security or Privacy Policy Filters**: Provide the capability for privileged administrators to configure [Assignment: organization-defined security or privacy policy filters] to support different security or privacy policies.
- **AC-04(12) Data Type Identifiers**: When transferring information between different security domains, use [Assignment: organization-defined data type identifiers] to validate data essential for information flow decisions.
- **AC-04(13) Decomposition into Policy-relevant Subcomponents**: When transferring information between different security domains, decompose information into [Assignment: organization-defined policy-relevant subcomponents] for submission to policy enforcement mechanisms.
- **AC-04(14) Security or Privacy Policy Filter Constraints**: When transferring information between different security domains, implement [Assignment: organization-defined security or privacy policy filters] requiring fully enumerated formats that restrict data structure and content.
- **AC-04(15) Detection of Unsanctioned Information**: When transferring information between different security domains, examine the information for the presence of [Assignment: organization-defined unsanctioned information] and prohibit the transfer of such information in accordance with the [Assignment: organization-defined security or privacy policy].
- **AC-04(16) Information Transfers on Interconnected Systems**: 
- **AC-04(17) Domain Authentication**: Uniquely identify and authenticate source and destination points by [Selection (one or more): organization; system; application; service; individual] for information transfer.
- **AC-04(18) Security Attribute Binding**: 
- **AC-04(19) Validation of Metadata**: When transferring information between different security domains, implement [Assignment: organization-defined security or privacy policy filters] on metadata.
- **AC-04(20) Approved Solutions**: Employ [Assignment: organization-defined solutions in approved configurations] to control the flow of [Assignment: organization-defined information] across security domains.
- **AC-04(21) Physical or Logical Separation of Information Flows**: Separate information flows logically or physically using [Assignment: organization-defined mechanisms and/or techniques] to accomplish [Assignment: organization-defined required separations by types of information].
- **AC-04(22) Access Only**: Provide access from a single device to computing platforms, applications, or data residing in multiple different security domains, while preventing information flow between the different security domains.
- **AC-04(23) Modify Non-releasable Information**: When transferring information between different security domains, modify non-releasable information by implementing [Assignment: organization-defined modification action].
- **AC-04(24) Internal Normalized Format**: When transferring information between different security domains, parse incoming data into an internal normalized format and regenerate the data to be consistent with its intended specification.
- **AC-04(25) Data Sanitization**: When transferring information between different security domains, sanitize data to minimize [Selection (one or more): delivery of malicious content, command and control of malicious code, malicious code augmentation, and steganography encoded data; spillage of sensitive information] in accordance with [Assignment: organization-defined policy].
- **AC-04(26) Audit Filtering Actions**: When transferring information between different security domains, record and audit content filtering actions and results for the information being filtered.
- **AC-04(27) Redundant/Independent Filtering Mechanisms**: When transferring information between different security domains, implement content filtering solutions that provide redundant and independent filtering mechanisms for each data type.
- **AC-04(28) Linear Filter Pipelines**: When transferring information between different security domains, implement a linear content filter pipeline that is enforced with discretionary and mandatory access controls.
- **AC-04(29) Filter Orchestration Engines**: When transferring information between different security domains, employ content filter orchestration engines to ensure that:
a. Content filtering mechanisms successfully complete execution without errors; and
b. Content filtering actions occur in the correct order and comply with [Assignment: organization-defined policy].
- **AC-04(30) Filter Mechanisms Using Multiple Processes**: When transferring information between different security domains, implement content filtering mechanisms using multiple processes.
- **AC-04(31) Failed Content Transfer Prevention**: When transferring information between different security domains, prevent the transfer of failed content to the receiving domain.
- **AC-04(32) Process Requirements for Information Transfer**: When transferring information between different security domains, the process that transfers information between filter pipelines:
a. Does not filter message content;
b. Validates filtering metadata;
c. Ensures the content associated with the filtering metadata has successfully completed filtering; and
d. Transfers the content to the destination filter pipeline.

## Patrones que referencian este control

- [SP-005 · Consumo interno de servicios SOA](../../../patrones/SP-005/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-013 · Seguridad de datos](../../../patrones/SP-013/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-020 · TLS para transporte de correo](../../../patrones/SP-020/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-041 · Baseline seguro de aplicaciones (archivado)](../../../patrones/SP-041/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-050 · Arquitectura de seguridad móvil](../../../patrones/SP-050/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.14, A.8.10, A.8.11, A.8.22, A.8.23
- **iso_27002_2022**: 5.14, 8.10, 8.11, 8.22, 8.23
- **cobit_2019**: APO14, DSS05, DSS06
- **pci_dss_v4**: 1.3.1, 1.3.2, 1.3.3, 1.4.2, 1.4.4, 3.4.2
- **nist_csf_2**: ID.AM-03, PR.DS-10, PR.IR-01, DE.CM-09
- **cis_controls_v8**: CIS 9.3, CIS 9.6, CIS 13.4, CIS 13.10
- **soc2_tsc**: CC6.1, CC6.7
- **finos_ccc**: CCC-C05, CCC-C09
- **iso_42001_2023**: A.9.4
- **iec_62443**: 3-3 SR 2.1, 3-3 SR 5.1
- **asd_e8**: 
- **nis2**: Art. 21(2)(i)
- **apra_cps_234**: 
- **mas_trm**: 9
- **pra_op_resilience**: SS2/21-11.1
- **bsi_grundschutz**: NET.1.1, ORP.4
- **anssi**: Hygiene.23, Hygiene.27, SecNumCloud.14.1
- **osfi_b13**: B-13.3.2
- **finma_circular**: IV.B.d(59), IV.C(62), IV.C(63)
- **gdpr**: Art.32(1)(a), Art.44, Art.46(1), Art.5(1)(f)
- **dora**: Art.9(4)(a)
- **bio2**: 5.14, 8.12, 8.20, 8.23, 8.3
- **rbi_csf**: Annex1.4, Annex1.15, Annex1.20, ITGRCA.17, ITGRCA.19
- **fisc**: FISC.T2, FISC.T3, FISC.T5, FISC.T8, FISC.T13
- **lgpd_bcb**: LGPD.Art.23-26, LGPD.Art.33-36, LGPD.Art.46, BCB.Art.3, BCB.Art.13, BCB.Art.14, BCB.PIX, BCB.OpenFinance
- **hkma_tme1**: 5.2
- **mlps_2**: 8.1.2.1, 8.1.3.2, 8.2, 8.5
- **dnb_good_practice**: DNB.12.3, DNB.18.4, DNB.18.5
- **cra**: CRA.I.2j
- **swift_cscf**: SWIFT.1.1, SWIFT.1.3, SWIFT.1.4, SWIFT.1.5, SWIFT.2.4A
- **cbb_tm**: TM-6, TM-8
- **cbuae**: CR-4, CR-5
- **nca_ecc**: 2-14, 2-5, 2-7
- **qatar_nia**: AC, CS
- **sama_csf**: 3.1, 3.3
- **uae_ia**: T8, T9
- **bog_cisd**: CISD-VIII, CISD-XI, CISD-XIII
- **bom_ctrm**: 3.10, 3.2
- **cbe_csf**: CTO-1, CTO-2, CTO-5, CTO-6, CTO-8
- **cbn_csf**: Part3.2, Part3.4, Part5.2
- **popia**: s19, s72
- **sa_js2**: JS2-7.1, JS2-8.2
- **bcbs_239**: Principle 11
- **bot_cyber**: A2.5
- **cpmi_pfmi**: CG.PR, PFMI.P17, PFMI.P22
- **ecb_croe**: CROE.2.3.5
- **ffiec_is**: II.C.13, II.C.13(b), II.C.6, II.C.9
- **hipaa_sr**: §164.308(a)(3)(ii)(A), §164.308(a)(4)(i), §164.308(a)(4)(ii)(A), §164.308(a)(4)(ii)(B), §164.310(b), §164.314(b)(1), §164.314(b)(2)
- **iosco_cyber**: PFMI-20, PROT-2
- **nydfs_500**: 500.18
- **sebi_cscrf**: DATALOC, EMAIL-SEC, PR.AA, PR.DS, PR.NS
- **cmmc_2**: AC
- **nerc_cip**: CIP-003-9, CIP-005-7, CIP-010-4, CIP-011-3, CIP-012-2
- **nrc_73_54**: 73.54(c)(1), 73.54(c)(2)
- **tsa_psd**: SD-2 Sec A
- **ieee_1686**: 5.6
- **ferc_cip**: Order 887, Order 2222
- **doe_c2m2**: ARCHITECTURE
- **api_1164**: Sec 5, Sec 8
- **awia**: AWWA Sec 4
- **iaea_nss**: Sec 5.1, Sec 5.6
- **pci_pts**: E, J
- **fips_140**: FIPS 140-3 §7.3
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 3
- **common_criteria**: CC Part 2 — FDP
- **isae_3402**: Clause 4
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: SA-4, TM-2
- **hitrust_csf**: 01.b, 09.e
- **iso_27799**: 13.1, 13.2, 9.5, H.2, H.4
- **lloyds_ms**: BP2.2, MS13.2, MS6.1, MS8.9
- **naic_ds**: 4B, 8
- **nhs_dspt**: NDG-9.2, NDG-9.5
- **pra_ss1_23**: 
- **solvency_ii**: Art.49(3), DR.266-DataSec, EIOPA-Cloud-GL9, EIOPA-ICT-4.6
- **owasp_masvs_v2**: MASVS-STORAGE-2, MASVS-PLATFORM-1, MASVS-PLATFORM-2, MASVS-PLATFORM-3
- **csa_ccm_v4**: DSP-05, DSP-10, IVS-03, IVS-06, UEM-11
- **csa_aicm**: AIS-08, DSP-05, DSP-10, DSP-22, I&S-03, I&S-06, UEM-11
- **ccss_v9**: 1.05.4
- **mica**: Art.63(1), Art.68(1), Art.76(1)
- **basel_sco60**: SCO60.64
- **bssc**: NOS-04, TIS-04
- **sec_custody_digital**: SEC-CD-04
- **dpdpa**: Act.16, Rules.13(4), Rules.15
- **nist_ai_rmf_1**: MAP 3.5
- **eu_ai_act**: Art.4a, Art.14(1)-(3)
- **nist_800_171_r3**: 03.01.03
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI01, ASI06, ASI07, ASI08, ASI09
- **ncsc_caf**: B3.c, B4.a
- **owasp_llm_top10_2026**: LLM01, LLM02, LLM05, LLM10
- **bsi_grundschutz_pp**: ASST.3.2, ARCH.2.2, ARCH.2.3, ARCH.4.2, ARCH.5.1, ARCH.6.1, KONF.6.16, KONF.11.5, KONF.11.7
- **bsi_c5**: IAM-07, COS-02, COS-04, COS-06, SSO-08, PSS-10

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
