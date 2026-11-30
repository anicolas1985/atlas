# SP-024 · Patrón iPhone

**Estado OSA:** Publicado · **Título original:** iPhone Pattern

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-024-iphone.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-024/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

- [CA-05 · Dispositivos y endpoints](../../capacidades/CA-05/README.md) — Gestión móvil corporativa

## Descripción y guía de implementación (original en inglés)

Security architecture for managing iOS devices in enterprise environments. Covers device encryption, remote wipe, application control, acceptable use policies, and mobile device lifecycle management for iPhones carrying corporate or sensitive data.

### description

Mobile devices are among the most frequently lost and stolen computing assets in any organisation. An iPhone carrying corporate email, documents, VPN credentials, and authentication tokens represents a concentrated data breach risk that walks out of the office every day. This pattern establishes the security controls needed to protect corporate data on iOS devices, layered on top of the device-independent security practices that apply to all endpoints.

The iPhone's security architecture provides a strong foundation to build on. Hardware-based encryption (the Secure Enclave), mandatory code signing for applications, sandboxed app execution, and a curated App Store significantly reduce the attack surface compared to other mobile platforms. However, the enterprise must still make deliberate decisions about configuration, policy, and management to translate these platform capabilities into effective organisational security. A default-configured iPhone connected to corporate email is not a secured device.

Device encryption is the first and most important control. iOS encrypts all data on the device by default when a passcode is enabled, using hardware-backed AES-256 encryption tied to the device's unique identifier and the user's passcode. The security value of this encryption depends entirely on passcode strength -- a four-digit numeric passcode provides minimal protection against a determined attacker, while a six-digit or alphanumeric passcode makes brute-force extraction significantly harder. Enterprise policy must mandate minimum passcode complexity and auto-lock timeouts.

Remote wipe provides the time-critical safety net when a device is lost or stolen. The combination of device encryption and remote wipe capability gives the organisation a short window -- between the device being reported missing and an attacker potentially gaining access -- to erase the device. This requires that the device has a data connection; an attacker who immediately places the device in airplane mode or a Faraday bag can prevent the wipe command from reaching the device. MDM enrollment and Find My iPhone/Find My network capabilities are essential for this control to function.

Application control addresses the software supply chain risk. While the App Store's review process provides a baseline level of assurance, enterprise environments need additional control over which applications can be installed, which can access corporate data, and how data flows between personal and managed applications. Mobile Device Management (MDM) and Mobile Application Management (MAM) platforms enable managed app deployment, per-app VPN, data loss prevention policies, and containerisation that separates corporate data from personal data on the same device.

### keyControlAreas

    [
      "Security Awareness for Mobile Users (AT-02, PL-04): User awareness (AT-02) is foundational for mobile security because the device operates outside the physical and network controls of the corporate environment. Users must understand their responsibilities: enabling passcodes, reporting lost devices immediately, avoiding untrusted Wi-Fi networks, recognising mobile phishing, and understanding what corporate data is on their device. Rules of behaviour (PL-04) should explicitly cover acceptable use of mobile devices -- what corporate data may be stored, what applications may be installed alongside corporate apps, whether personal use is permitted on corporate devices, and the consequences of jailbreaking or circumventing security controls. These rules must be acknowledged before the user receives device access.",
      "Cryptography and Device Encryption (SC-13, IA-07): Use of cryptography (SC-13) governs the encryption of data at rest on the device. iOS provides hardware-backed AES-256 encryption via the Secure Enclave, but its effectiveness depends on passcode policy -- enforce minimum six-digit or alphanumeric passcodes via MDM. Cryptographic module authentication (IA-07) covers the integrity of the encryption implementation itself and the authentication mechanisms used to unlock the device, including biometrics (Face ID, Touch ID) and their integration with the Secure Enclave. Ensure that corporate VPN and email connections use certificate-based authentication with certificates stored in the device's keychain, protected by the Secure Enclave.",
      "Application and Software Control (SA-03, SA-07): User-installed software control (SA-07) is critical in an enterprise mobile context. Define policies for which App Store applications are permitted or blocked, deploy enterprise applications through MDM, and prevent installation of applications from untrusted sources. Detect and respond to jailbroken devices, which bypass the iOS security model entirely. Life cycle support (SA-03) covers the device lifecycle from provisioning through to decommissioning: initial MDM enrollment and configuration, ongoing OS update management, application updates, and secure device wiping at end of life or when an employee departs. Maintain a device inventory with hardware identifiers, assigned users, OS versions, and compliance status.",
      "Access Agreements and Acceptable Use (PS-06): Access agreements (PS-06) formalise the terms under which a user receives access to corporate resources on a mobile device. For corporate-owned devices, the agreement covers acceptable use, monitoring scope, and the organisation's right to wipe the device. For BYOD (bring your own device), the agreement must address the more complex question of organisational rights over a personal device: what corporate data is stored, the organisation's right to selectively wipe corporate data, and the user's obligations regarding device security. Without a clear, signed agreement, the organisation's ability to enforce security policy or perform remote wipe on personal devices is legally and practically compromised.",
      "Malicious Code Protection (SI-03): While iOS's sandboxing and mandatory code signing provide strong protection against traditional malware, the threat landscape is not zero. Mobile-specific threats include malicious profiles, enterprise certificate abuse, and sophisticated spyware (such as Pegasus-class exploits) that target iOS vulnerabilities. MDM-deployed threat detection capabilities, regular OS patching, and monitoring for indicators of compromise (unusual data exfiltration, unexpected profiles, jailbreak indicators) provide layered protection. Ensure that the MDM platform can detect and quarantine non-compliant devices -- for example, devices running outdated iOS versions with known vulnerabilities."
    ]

### assumptions

These recommendations are suggested on top of accepted best practices that are independent of the device type, such as network security, identity management, and data classification. The organisation has or is willing to deploy a Mobile Device Management (MDM) platform capable of enforcing configuration profiles, deploying certificates, and issuing remote wipe commands. Users have been informed about and consented to enterprise management of their device (particularly relevant for BYOD). The device maintains periodic data connectivity to receive management commands, including remote wipe. iOS is kept reasonably up to date, as the encryption and security model depends on the integrity of the operating system.

### typicalChallenges

BYOD environments create tension between organisational security requirements and user privacy expectations -- users resist MDM enrollment on personal devices due to concerns about monitoring and remote wipe scope. Maintaining consistent security policy across a fleet of devices running different iOS versions is difficult, particularly when users delay OS updates. The short window for remote wipe effectiveness means that device loss reporting procedures must be fast and available 24/7 -- a device reported missing on Monday morning after being lost Friday evening may already be compromised. Jailbreaking detection is a cat-and-mouse game as new techniques emerge to hide jailbreak status from MDM checks. Enterprise applications distributed outside the App Store require management of enterprise signing certificates, which have been abused for malware distribution. Cost and operational overhead of MDM platforms for smaller organisations can be significant.

### indications

Apply this pattern whenever iPhones carry corporate or sensitive data, including email, documents, credentials, or access to corporate applications. It applies to both corporate-owned and BYOD devices that access organisational resources. It is mandatory in regulated industries (financial services, healthcare, government) where data protection regulations require encryption and remote wipe capability for mobile devices handling regulated data. Use it when employees travel internationally with devices containing sensitive data, where physical theft and border device inspection are elevated risks.

### contraIndications

If an iPhone is used purely for personal purposes with no corporate data, email, or application access, this pattern does not apply. The pattern is designed for iOS devices and does not directly apply to Android -- while the principles are similar, the control implementations differ significantly. This pattern addresses device-level security; it does not cover the network security of mobile connections (see the Wireless patterns SP-006 and SP-007) or application-level security of mobile apps beyond basic installation control.

### threatResistance

Unless an attacker is able to shield the phone from data connections, the combination of remote wipe and device encryption gives the organisation a short time window to activate remote wipe after a device is detected as stolen. Hardware encryption protected by a strong passcode resists physical data extraction by opportunistic thieves and criminals with low technical capability. Application sandboxing and mandatory code signing resist malware installation and data leakage between applications. MDM-enforced configuration prevents users from weakening security settings. These methods protect against opportunistic theft and casual data compromise. Targeted attacks against a specific person's iPhone by a sophisticated adversary with the intent to steal data from that specific device (nation-state level, Pegasus-class exploits) require additional protection mechanisms beyond what this pattern covers, including physical security awareness, high-value target protocols, and potentially hardware-level protections.

## Amenazas y controles

### T-IP-001 · Device Theft or Loss Leading to Data Breach



Controles: [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md), [IA-07 · Cryptographic Module Authentication](../../controles/IA/IA-07/README.md), [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md)

### T-IP-002 · Malicious Application Installation



Controles: [SA-07 · User-installed Software](../../controles/SA/SA-07/README.md), [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md), [SA-03 · System Development Life Cycle](../../controles/SA/SA-03/README.md)

### T-IP-003 · Jailbreak Bypassing iOS Security Model



Controles: [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md), [SA-07 · User-installed Software](../../controles/SA/SA-07/README.md), [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md)

### T-IP-004 · Corporate Data Leakage to Personal Apps



Controles: [SA-07 · User-installed Software](../../controles/SA/SA-07/README.md), [PS-06 · Access Agreements](../../controles/PS/PS-06/README.md), [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md)

### T-IP-005 · Remote Wipe Prevention by Shielding Device



Controles: [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md), [IA-07 · Cryptographic Module Authentication](../../controles/IA/IA-07/README.md), [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md)

### T-IP-006 · User Weakening Security Configuration



Controles: [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md), [PS-06 · Access Agreements](../../controles/PS/PS-06/README.md), [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md)

### T-IP-007 · Delayed Device Loss Reporting Extending Exposure Window



Controles: [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md), [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md), [PS-06 · Access Agreements](../../controles/PS/PS-06/README.md)

### T-IP-008 · Targeted Spyware or Zero-Day Exploitation



Controles: [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md), [SA-03 · System Development Life Cycle](../../controles/SA/SA-03/README.md), [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [AT-02 · Literacy Training and Awareness](../../controles/AT/AT-02/README.md) | important |  |
| [IA-07 · Cryptographic Module Authentication](../../controles/IA/IA-07/README.md) | critical |  |
| [PL-04 · Rules of Behavior](../../controles/PL/PL-04/README.md) | important |  |
| [PS-06 · Access Agreements](../../controles/PS/PS-06/README.md) | important |  |
| [SA-03 · System Development Life Cycle](../../controles/SA/SA-03/README.md) | important |  |
| [SA-07 · User-installed Software](../../controles/SA/SA-07/README.md) | critical |  |
| [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md) | critical |  |
| [SI-03 · Malicious Code Protection](../../controles/SI/SI-03/README.md) | critical |  |

## Ejemplos de implementación (original en inglés)

### MDM and device management platforms

- Microsoft Intune with iOS configuration profiles, conditional access, and app protection policies
- Jamf Pro for Apple-specific MDM with zero-touch deployment and compliance monitoring
- VMware Workspace ONE (AirWatch) with per-app VPN and data loss prevention
- Kandji with automated compliance enforcement and blueprint-based device management

### iOS security configurations

- Apple Configurator 2 for supervised device setup and restriction profiles
- Managed Apple IDs with Apple Business Manager for corporate app deployment
- Per-app VPN configuration routing corporate app traffic through encrypted tunnels
- Managed Open In restrictions preventing corporate data from being shared to personal apps

### Enterprise mobile security

- CrowdStrike Falcon for Mobile providing iOS threat detection and jailbreak detection
- Lookout Mobile Endpoint Security with phishing URL detection and app risk assessment
- Zimperium zIPS for on-device machine learning threat detection on iOS

### Developing Areas

- Managed Apple IDs versus personal Apple IDs in enterprise environments remain a source of architectural friction. Apple Business Manager supports managed Apple IDs for corporate device management, but they lack feature parity with personal Apple IDs -- no personal iCloud, limited App Store access, and reduced Continuity features. Many organisations still allow personal Apple IDs on corporate devices as a pragmatic compromise, undermining the managed app ecosystem. Apple is progressively closing this gap, but the transition to fully managed identities requires rethinking the BYOD model that most enterprises depend on.
- EU Digital Markets Act sideloading requirements are creating new security challenges for enterprise iOS management. The DMA requires Apple to allow alternative app marketplaces and direct app installation outside the App Store in the EU, fundamentally undermining one of the strongest security controls in the iOS ecosystem -- the curated App Store with mandatory code review. Enterprise MDM policies will need to evolve to restrict sideloading on managed devices, but the enforcement mechanisms and MDM profile capabilities for controlling alternative marketplace access are still maturing.
- Apple Lockdown Mode for high-risk users represents an emerging tier in enterprise mobile security architecture. Designed for journalists, activists, and executives targeted by state-sponsored spyware, Lockdown Mode dramatically restricts the device's attack surface by disabling JIT compilation, most message attachment types, and incoming FaceTime from unknown contacts. Organisations protecting high-value targets are beginning to mandate Lockdown Mode via MDM profiles, but the usability impact is significant and no established framework exists for determining which users should operate in this mode versus standard configuration.
- MDM bypass techniques continue to evolve as a cat-and-mouse game between Apple's security model and adversaries. Techniques including profile removal on unsupervised devices, USB-C exploit chains, and carrier-level attacks that intercept MDM commands create gaps in enterprise mobile security. Apple's move toward requiring device supervision for full MDM control has helped, but many organisations still manage a mixed fleet of supervised and unsupervised devices with inconsistent security postures.

## Patrones relacionados

- [SP-001 · Módulo cliente](../SP-001/README.md) · 
- [SP-003 · Privacidad en dispositivos móviles](../SP-003/README.md) · 
- [SP-006 · Red inalámbrica privada](../SP-006/README.md) · 
- [SP-007 · Hotspot inalámbrico público](../SP-007/README.md) · 
- [SP-013 · Seguridad de datos](../SP-013/README.md) · 
- [SP-014 · Concientización y formación](../SP-014/README.md) · 

## Referencias originales

- [Apple Platform Security Guide](https://support.apple.com/guide/security/) — Apple's comprehensive documentation of iOS security architecture including Secure Enclave, data protection, app security, and network security. Essential reference for understanding the platform capabilities this pattern builds on.
- [NIST SP 800-124 Rev 2: Guidelines for Managing the Security of Mobile Devices in the Enterprise](https://csrc.nist.gov/publications/detail/sp/800-124/rev-2/final) — NIST guidance on mobile device security covering threats, security technologies, and deployment lifecycle for enterprise mobile device management.
- [CIS Apple iOS Benchmark](https://www.cisecurity.org/benchmark/apple_ios) — Center for Internet Security hardening benchmark for iOS devices with specific configuration recommendations for enterprise environments.
- [NIST SP 800-53 Rev 5: Security and Privacy Controls](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final) — Authoritative source for the AT, IA, PL, PS, SA, SC, and SI family controls referenced in this pattern.
- [Apple Business Manager and MDM Documentation](https://support.apple.com/guide/apple-business-manager/) — Apple's enterprise deployment guide covering managed Apple IDs, automated device enrollment, app distribution, and integration with third-party MDM solutions.
- [OWASP Mobile Application Security Verification Standard (MASVS)](https://mas.owasp.org/MASVS/) — OWASP standard for mobile application security covering data storage, cryptography, authentication, network communication, and platform interaction -- applicable to enterprise apps deployed on managed iOS devices.

## Extensión interna ATLAS

- [Dominio fraude-digital](../../../fraude-digital/README.md)

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-024/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
