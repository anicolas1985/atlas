# IR-04 · Incident Handling

**Estado:** No marcado como retirado

[Familia](../README.md) · [JSON completo](../../../datos-originales/data/controls/IR-04.json)

## Requisito original (inglés)

a. Implement an incident handling capability for incidents that is consistent with the incident response plan and includes preparation, detection and analysis, containment, eradication, and recovery;
b. Coordinate incident handling activities with contingency planning activities;
c. Incorporate lessons learned from ongoing incident handling activities into incident response procedures, training, and testing, and implement the resulting changes accordingly; and
d. Ensure the rigor, intensity, scope, and results of incident handling activities are comparable and predictable across the organization.

## Orientación complementaria

Organizations recognize that incident response capabilities are dependent on the capabilities of organizational systems and the mission and business processes being supported by those systems. Organizations consider incident response as part of the definition, design, and development of mission and business processes and systems. Incident-related information can be obtained from a variety of sources, including audit monitoring, physical access monitoring, and network monitoring; user or administrator reports; and reported supply chain events. An effective incident handling capability includes coordination among many organizational entities (e.g., mission or business owners, system owners, authorizing officials, human resources offices, physical security offices, personnel security offices, legal departments, risk executive [function], operations personnel, procurement offices). Suspected security incidents include the receipt of suspicious email communications that can contain malicious code. Suspected supply chain incidents include the insertion of counterfeit hardware or malicious code into organizational systems or system components. For federal agencies, an incident that involves personally identifiable information is considered a breach. A breach results in unauthorized disclosure, the loss of control, unauthorized acquisition, compromise, or a similar occurrence where a person other than an authorized user accesses or potentially accesses personally identifiable information or an authorized user accesses or potentially accesses such information for other than authorized purposes.

## Baselines

Bajo: True · Moderado: True · Alto: True

## Mejoras de control

- **IR-04(01) Automated Incident Handling Processes**: Support the incident handling process using [Assignment: organization-defined automated mechanisms].
- **IR-04(02) Dynamic Reconfiguration**: Include the following types of dynamic reconfiguration for [Assignment: organization-defined system components] as part of the incident response capability: [Assignment: organization-defined types of dynamic reconfiguration].
- **IR-04(03) Continuity of Operations**: Identify [Assignment: organization-defined classes of incidents] and take the following actions in response to those incidents to ensure continuation of organizational mission and business functions: [Assignment: organization-defined actions to take in response to classes of incidents].
- **IR-04(04) Information Correlation**: Correlate incident information and individual incident responses to achieve an organization-wide perspective on incident awareness and response.
- **IR-04(05) Automatic Disabling of System**: Implement a configurable capability to automatically disable the system if [Assignment: organization-defined security violations] are detected.
- **IR-04(06) Insider Threats**: Implement an incident handling capability for incidents involving insider threats.
- **IR-04(07) Insider Threats — Intra-organization Coordination**: Coordinate an incident handling capability for insider threats that includes the following organizational entities [Assignment: organization-defined entities].
- **IR-04(08) Correlation with External Organizations**: Coordinate with [Assignment: organization-defined external organizations] to correlate and share [Assignment: organization-defined incident information] to achieve a cross-organization perspective on incident awareness and more effective incident responses.
- **IR-04(09) Dynamic Response Capability**: Employ [Assignment: organization-defined dynamic response capabilities] to respond to incidents.
- **IR-04(10) Supply Chain Coordination**: Coordinate incident handling activities involving supply chain events with other organizations involved in the supply chain.
- **IR-04(11) Integrated Incident Response Team**: Establish and maintain an integrated incident response team that can be deployed to any location identified by the organization in [Assignment: organization-defined time period].
- **IR-04(12) Malicious Code and Forensic Analysis**: Analyze malicious code and/or other residual artifacts remaining in the system after the incident.
- **IR-04(13) Behavior Analysis**: Analyze anomalous or suspected adversarial behavior in or related to [Assignment: organization-defined environments or resources].
- **IR-04(14) Security Operations Center**: Establish and maintain a security operations center.
- **IR-04(15) Public Relations and Reputation Repair**: a. Manage public relations associated with an incident; and
b. Employ measures to repair the reputation of the organization.

## Patrones que referencian este control

- [SP-001 · Módulo cliente](../../../patrones/SP-001/README.md)
- [SP-002 · Módulo servidor](../../../patrones/SP-002/README.md)
- [SP-006 · Red inalámbrica privada](../../../patrones/SP-006/README.md)
- [SP-007 · Hotspot inalámbrico público](../../../patrones/SP-007/README.md)
- [SP-008 · Servidor web público](../../../patrones/SP-008/README.md)
- [SP-017 · Zona de red segura](../../../patrones/SP-017/README.md)
- [SP-019 · Intercambio seguro de archivos](../../../patrones/SP-019/README.md)
- [SP-021 · Colaboración en tiempo real](../../../patrones/SP-021/README.md)
- [SP-023 · Sistemas de control industrial](../../../patrones/SP-023/README.md)
- [SP-027 · Uso seguro de LLM](../../../patrones/SP-027/README.md)
- [SP-029 · Arquitectura Zero Trust](../../../patrones/SP-029/README.md)
- [SP-030 · Seguridad de APIs](../../../patrones/SP-030/README.md)
- [SP-031 · Monitoreo y respuesta de seguridad](../../../patrones/SP-031/README.md)
- [SP-034 · Ciberresiliencia](../../../patrones/SP-034/README.md)
- [SP-035 · Pruebas ofensivas de seguridad](../../../patrones/SP-035/README.md)
- [SP-036 · Respuesta a incidentes](../../../patrones/SP-036/README.md)
- [SP-037 · Gestión de usuarios privilegiados](../../../patrones/SP-037/README.md)
- [SP-039 · Cifrado del lado cliente y privacidad](../../../patrones/SP-039/README.md)
- [SP-043 · Métricas de seguridad](../../../patrones/SP-043/README.md)
- [SP-046 · Gestión de superficie de ataque externa](../../../patrones/SP-046/README.md)
- [SP-047 · Frameworks seguros para agentes de IA](../../../patrones/SP-047/README.md)
- [SP-048 · IA ofensiva y defensa ante deepfakes](../../../patrones/SP-048/README.md)
- [SP-049 · IA en operaciones de seguridad](../../../patrones/SP-049/README.md)
- [SP-051 · Seguridad de activos tokenizados](../../../patrones/SP-051/README.md)
- [SP-052 · Identidad descentralizada y credenciales verificables](../../../patrones/SP-052/README.md)
- [SP-053 · Pruebas de conocimiento cero](../../../patrones/SP-053/README.md)
- [SP-054 · Infraestructura de monedas digitales CBDC](../../../patrones/SP-054/README.md)

## Mapeos a marcos

- **iso_27001_2022**: A.5.25, A.5.26, A.5.27, A.8.16
- **iso_27002_2022**: 5.25, 5.26, 5.27, 8.16
- **cobit_2019**: DSS02, DSS03
- **pci_dss_v4**: 10.4.3, 10.7.3, 12.10.1, 12.10.3, 12.10.5, 12.10.6, 12.10.7, A1.2.2, A1.2.3
- **nist_csf_2**: ID.IM-01, ID.IM-02, ID.IM-03, DE.AE-02, DE.AE-03, DE.AE-06, DE.AE-08, RS.MA-02, RS.MA-03, RS.MA-04, RS.MA-05, RS.AN-03, RS.AN-06, RS.AN-07, RS.AN-08, RS.CO-02, RS.CO-03, RS.MI-01, RS.MI-02, RC.RP-01, RC.RP-02, RC.RP-06, RC.CO-03, RC.CO-04
- **cis_controls_v8**: CIS 17.8
- **soc2_tsc**: CC7.3, CC7.4, CC7.5, P6.5
- **finos_ccc**: CCC-C15
- **iso_42001_2023**: A.3.3, A.8.4
- **iec_62443**: 3-3 SR 7.4
- **asd_e8**: 
- **nis2**: Art. 21(2)(b), Art. 21(2)(j)
- **apra_cps_234**: 
- **mas_trm**: 12, 7
- **pra_op_resilience**: SS1/21-8.1
- **bsi_grundschutz**: DER.2.1
- **anssi**: Hygiene.35, Hygiene.39, Hygiene.40, SecNumCloud.17.1, SecNumCloud.17.2
- **osfi_b13**: B-13.2.5, B-13.3.4
- **finma_circular**: IV.A(41), IV.A(42), IV.A(43), IV.C(70), IV.D(71), IV.D(72)
- **gdpr**: Art.33(1), Art.33(3), Art.33(4), Art.34(1)
- **dora**: Art.17(1), Art.17(3), Art.18(1), Art.18(2)
- **bio2**: 5.24, 5.25, 5.26, 5.27, 5.28, 8.16
- **rbi_csf**: Annex1.19, Annex1.22, ITGRCA.9, ITGRCA.27
- **fisc**: FISC.O4
- **lgpd_bcb**: LGPD.Art.48, LGPD.Art.49, BCB.Art.5, BCB.Art.6, BCB.Art.7, BCB.Art.5-Supp
- **hkma_tme1**: 4.3, 8.1, 8.2, 9.3, 9.5
- **mlps_2**: 8.1.10.10, 8.1.5.4
- **dnb_good_practice**: DNB.15.2
- **cra**: CRA.I.2k
- **swift_cscf**: SWIFT.7.1
- **cbb_tm**: TM-12, TM-13, TM-5
- **cbuae**: CR-3, CR-9
- **nca_ecc**: 2-13, 3-2, 5-1
- **qatar_nia**: IM
- **sama_csf**: 3.6
- **uae_ia**: T11
- **bog_cisd**: CISD-VII
- **bom_ctrm**: 4.2, 5.1
- **cbe_csf**: CD-2
- **cbn_csf**: Part3.5, Part3.6
- **popia**: s19, s22
- **sa_js2**: JS2-7.3, JS2-7.4
- **bcbs_239**: Principle 6
- **bot_cyber**: A2.8
- **cpmi_pfmi**: CG.DE, CG.LE, CG.RR, PFMI.P17
- **ecb_croe**: CROE.2.4, CROE.2.5.1, CROE.2.8.1
- **ffiec_is**: III.B, III.C, III.D
- **hipaa_sr**: §164.308(a)(6)(i), §164.308(a)(6)(ii)
- **iosco_cyber**: DET-4, LE-1, PFMI-17, RR-1
- **nydfs_500**: 500.14, 500.16, 500.2
- **sebi_cscrf**: DE.CM, RS.AN, RS.IM, RS.MA, SOC
- **cmmc_2**: IR
- **nerc_cip**: CIP-003-9, CIP-004-7, CIP-005-7, CIP-006-6, CIP-007-6, CIP-008-6, CIP-009-6, CIP-010-4, CIP-012-2, CIP-013-2, CIP-015-1
- **nrc_73_54**: RG5.71-B-CP
- **tsa_psd**: SD-2 Sec C
- **ieee_1686**: 
- **ferc_cip**: Order 881, Order 888
- **doe_c2m2**: RESPONSE
- **api_1164**: Sec 10
- **awia**: Sec 2013(b), AWWA Sec 6
- **iaea_nss**: Sec 7
- **pci_pts**: 
- **fips_140**: 
- **cbest**: CBEST.5
- **tiber_eu**: TIBER.BT, TIBER.CLOSE
- **pci_hsm**: 10
- **common_criteria**: 
- **isae_3402**: 
- **fca_sysc_13**: 
- **fda_21_cfr_11**: 
- **fda_cyber**: INC-1, INC-2, VR-1
- **hitrust_csf**: 11.a, 11.b, 11.c
- **iso_27799**: 16.1, 16.2
- **lloyds_ms**: CRM.3, MS8.5
- **naic_ds**: 4, 4F-a, 4F-b, 5
- **nhs_dspt**: NDG-6.1, NDG-6.3, NDG-6.4
- **pra_ss1_23**: P5.3
- **solvency_ii**: DR.266, EIOPA-ICT-4.9
- **owasp_masvs_v2**: 
- **csa_ccm_v4**: LOG-05, SEF-02, SEF-03, SEF-05, SEF-06
- **csa_aicm**: LOG-05, SEF-02, SEF-03, SEF-05, SEF-06, SEF-09
- **ccss_v9**: 
- **mica**: Art.64(1), Art.62(8), Art.92(1)
- **basel_sco60**: SCO60.23, SCO60.50, SCO60.53, SCO60.55, SCO60.63, SCO60.73, SCO60.82
- **bssc**: TIS-04, GSP-05
- **sec_custody_digital**: SEC-CD-11
- **dpdpa**: Act.8(5), Rules.6(1)(c), Rules.7(1), Rules.7(2), Rules.Sch1.B.7
- **nist_ai_rmf_1**: GOVERN 4.3, GOVERN 6.2, MANAGE 2.3, MANAGE 2.4, MANAGE 4.1, MANAGE 4.2, MANAGE 4.3
- **eu_ai_act**: Art.15(5), Art.20, Art.26(5), Art.55(1)(c), Art.73
- **nist_800_171_r3**: 03.06.01
- **nist_ssdf**: 
- **owasp_agentic_top10_2026**: ASI04, ASI09, ASI10
- **ncsc_caf**: A4.a, C1.d, C1.e, D1.a, D1.b, D2.a, D2.b
- **owasp_llm_top10_2026**: 
- **bsi_grundschutz_pp**: VRB.2.1, VRB.7.1, ASST.6.1, BES.5.10, DET.2.2, DET.2.3, DET.6.1, REA.1.1, REA.2.1, REA.2.2, REA.2.4, REA.2.5, REA.2.6, REA.3.1
- **bsi_c5**: OPS-07, OPS-13, OPS-15, OPS-20, OPS-21, SIM-01, SIM-02, SIM-03, SIM-06

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/controls/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
