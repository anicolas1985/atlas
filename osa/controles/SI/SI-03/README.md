# SI-03 · Malicious Code Protection

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/SI-03.json)

## Requisito original (inglés)

a. Implement [Selection (one or more): signature based; non-signature based] malicious code protection mechanisms at system entry and exit points to detect and eradicate malicious code;
b. Automatically update malicious code protection mechanisms as new releases are available in accordance with organizational configuration management policy and procedures;
c. Configure malicious code protection mechanisms to:
1. Perform periodic scans of the system [Assignment: organization-defined frequency] and real-time scans of files from external sources at [Selection (one or more): endpoint; network entry and exit points] as the files are downloaded, opened, or executed in accordance with organizational policy; and
2. [Selection (one or more): block malicious code; quarantine malicious code; take [Assignment: organization-defined action]]; and send alert to [Assignment: organization-defined personnel or roles] in response to malicious code detection; and
d. Address the receipt of false positives during malicious code detection and eradication and the resulting potential impact on the availability of the system.

## Orientación complementaria

System entry and exit points include firewalls, remote access servers, workstations, electronic mail servers, web servers, proxy servers, notebook computers, and mobile devices. Malicious code includes viruses, worms, Trojan horses, and spyware. Malicious code can also be encoded in various formats contained within compressed or hidden files or hidden in files using techniques such as steganography. Malicious code can be inserted into systems in a variety of ways, including by electronic mail, the world-wide web, and portable storage devices. Malicious code insertions occur through the exploitation of system vulnerabilities. A variety of technologies and methods exist to limit or eliminate the effects of malicious code.

Malicious code protection mechanisms include both signature- and nonsignature-based technologies. Nonsignature-based detection mechanisms include artificial intelligence techniques that use heuristics to detect, analyze, and describe the characteristics or behavior of malicious code and to provide controls against such code for which signatures do not yet exist or for which existing signatures may not be effective. Malicious code for which active signatures do not yet exist or may be ineffective includes polymorphic malicious code (i.e., code that changes signatures when it replicates). Nonsignature-based mechanisms also include reputation-based technologies. In addition to the above technologies, pervasive configuration management, comprehensive software integrity controls, and anti-exploitation software may be effective in preventing the execution of unauthorized code. Malicious code may be present in commercial off-the-shelf software as well as custom-built software and could include logic bombs, backdoors, and other types of attacks that could affect organizational mission and business functions.

In situations where malicious code cannot be detected by detection methods or technologies, organizations rely on other types of controls, including secure coding practices, configuration management and control, trusted procurement processes, and monitoring practices to ensure that software does not perform functions other than the functions intended. Organizations may determine that, in response to the detection of malicious code, different actions may be warranted. For example, organizations can define actions in response to malicious code detection during periodic scans, the detection of malicious downloads, or the detection of maliciousness when attempting to open or execute files.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **SI-03(01) Central Management**: 
- **SI-03(02) Automatic Updates**: 
- **SI-03(03) Non-privileged Users**: 
- **SI-03(04) Updates Only by Privileged Users**: Update malicious code protection mechanisms only when directed by a privileged user.
- **SI-03(05) Portable Storage Devices**: 
- **SI-03(06) Testing and Verification**: a. Test malicious code protection mechanisms [Assignment: organization-defined frequency] by introducing known benign code into the system; and
b. Verify that the detection of the code and the associated incident reporting occur.
- **SI-03(07) Nonsignature-based Detection**: 
- **SI-03(08) Detect Unauthorized Commands**: a. Detect the following unauthorized operating system commands through the kernel application programming interface on [Assignment: organization-defined system hardware components]: [Assignment: organization-defined unauthorized operating system commands]; and
b. [Selection (one or more): issue a warning; audit the command execution; prevent the execution of the command].
- **SI-03(09) Authenticate Remote Commands**: 
- **SI-03(10) Malicious Code Analysis**: a. Employ the following tools and techniques to analyze the characteristics and behavior of malicious code: [Assignment: organization-defined tools and techniques]; and
b. Incorporate the results from malicious code analysis into organizational incident response and flaw remediation processes.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-011 · Computación cloud](../../../patrones/SP-011/README.md)
- [SP-015 · Trabajo remoto seguro](../../../patrones/SP-015/README.md)
- [SP-016 · Módulo DMZ](../../../patrones/SP-016/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-024 · Patrón iPhone](../../../patrones/SP-024/README.md)
- [SP-025 · Monitoreo y detección avanzada](../../../patrones/SP-025/README.md)
- [SP-026 · Entorno PCI completo](../../../patrones/SP-026/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-028 · Pipeline DevOps seguro](../../../patrones/SP-028/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.8.7
- **iso_27002_2022**: 8.7
- **cobit_2019**: DSS05
- **pci_dss_v4**: 5.2.1, 5.2.2, 5.3.1, 5.3.2, 5.3.2.1, 5.3.3, 5.4.1
- **nist_csf_2**: PR.DS-01, PR.DS-02, PR.DS-10
- **cis_controls_v8**: CIS 9.6, CIS 9.7, CIS 10.1, CIS 10.2, CIS 10.4, CIS 10.6, CIS 10.7
- **soc2_tsc**: CC6.8
- **finos_ccc**: 
- **iso_42001_2023**: 
- **iec_62443**: 
- **asd_e8**: E8-3, E8-3 ML2
- **nis2**: 
- **apra_cps_234**: Para 22-23
- **mas_trm**: 11
- **pra_op_resilience**: 
- **bsi_grundschutz**: APP.1.1, OPS.1.1.4
- **anssi**: Hygiene.21, SecNumCloud.13.1
- **osfi_b13**: B-13.3.2, B-13.3.3
- **finma_circular**: IV.B.d(59), IV.C(64), IV.C(65)
- **gdpr**: Art.32(1)(b)
- **dora**: Art.9(4)(b)
- **bio2**: 8.23, 8.7
- **rbi_csf**: Annex1.13
- **fisc**: FISC.T7, FISC.T14
- **lgpd_bcb**: LGPD.Art.46, BCB.Art.3
- **hkma_tme1**: 6.2, 7.2, 7.3
- **mlps_2**: 8.1.10.5, 8.1.3.3, 8.1.3.4, 8.1.4.5
- **dnb_good_practice**: DNB.19.1
- **cra**: CRA.I.2i
- **swift_cscf**: SWIFT.6.1
- **cbb_tm**: TM-8
- **cbuae**: CR-7
- **nca_ecc**: 2-3, 2-4
- **qatar_nia**: OS
- **sama_csf**: 3.3
- **uae_ia**: T7
- **bog_cisd**: CISD-VI
- **cbe_csf**: CTO-7, CTO-8
- **cbn_csf**: Part3.3
- **popia**: s19
- **sa_js2**: JS2-7.2, JS2-8.4
- **bot_cyber**: A2.6
- **cpmi_pfmi**: CG.DE, CG.PR
- **ecb_croe**: CROE.2.3.4, CROE.2.4
- **ffiec_is**: II.C.12
- **hipaa_sr**: §164.308(a)(5)(ii)(B)
- **iosco_cyber**: DET-3
- **nydfs_500**: 500.14
- **sebi_cscrf**: DE.DP, PR.ES
- **cmmc_2**: SI
- **nerc_cip**: CIP-003-9, CIP-007-6, CIP-010-4
- **nrc_73_54**: RG5.71-A-SI
- **tsa_psd**: 
- **ieee_1686**: 
- **ferc_cip**: 
- **doe_c2m2**: 
- **api_1164**: Sec 7
- **awia**: 
- **iaea_nss**: Sec 5.4
- **pci_pts**: 
- **fips_140**: FIPS 140-3 §7.6
- **cbest**: 
- **tiber_eu**: 
- **pci_hsm**: 
- **common_criteria**: 
- **isae_3402**: Clause 4
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: PU-3
- **hitrust_csf**: 09.c
- **iso_27799**: 12.2
- **lloyds_ms**: MS8.10
- **naic_ds**: 4-monitoring, 4B
- **nhs_dspt**: NDG-9.3, NDG-9.4
- **pra_ss1_23**: 
- **solvency_ii**: 
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: TVM-02, TVM-04, UEM-09
- **csa_aicm**: TVM-02, TVM-04, UEM-09
- **ccss_v9**: 1.01.3, 1.05.4
- **mica**: 
- **basel_sco60**: SCO60.51, SCO60.64, SCO60.65
- **bssc**: 
- **sec_custody_digital**: 
- **dpdpa**: Act.8(5), Rules.Sch1.B.7
- **nist_ai_rmf_1**: 
- **eu_ai_act**: 
- **nist_800_171_r3**: 03.14.02
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI05
- **ncsc_caf**: B4.c, C1.c
- **owasp_llm_top10_2026**: LLM04
- **bsi_grundschutz_pp**: SENS.6.1, SENS.7.2, ARCH.5.1, DET.4.2, DET.6.2, KONF.7.1, KONF.7.2, KONF.7.5, KONF.7.6, KONF.7.7, KONF.7.8, KONF.13.1
- **bsi_c5**: AM-12, OPS-04, OPS-05, OPS-34, OPS-35, COS-08

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
