# SP-053 · Pruebas de conocimiento cero

**Estado OSA:** Borrador · **Título original:** Zero-Knowledge Proof Architecture

[Volver a patrones](../README.md) · [Datos completos originales](../../datos-originales/data/patterns/SP-053-zero-knowledge-proof-architecture.json) · [Fuente original](https://www.opensecurityarchitecture.org/patterns/sp-053/)

## Diagrama de arquitectura

![Diagrama original OSA](diagrama.svg)

## Capacidades relacionadas

Sin relación L2 explícita en el modelo 0.5; no inferir cobertura.

## Descripción y guía de implementación (original en inglés)

Security architecture for zero-knowledge proof (ZKP) systems covering ZK-SNARK and ZK-STARK proof systems, trusted setup ceremony security, ZK-rollup infrastructure security (sequencer, data availability, forced inclusion), privacy-preserving computation, confidential smart contracts, and enterprise ZK applications including interbank settlement, private supply chain verification, and selective disclosure for KYC/AML compliance. Addresses cryptographic circuit security (under-constrained circuits, soundness bugs), proving key management, verification key integrity, and ZK compliance applications (regulatory reporting with privacy, GDPR right to erasure vs. blockchain immutability). Maps 32 NIST 800-53 controls across SC, SA, CA, CM, AU, AC, RA, and SI families.

### description

Zero-knowledge proofs allow one party (the prover) to convince another (the verifier) that a statement is true without revealing the underlying data. This has two enterprise-critical applications: (1) privacy — prove that a transaction is valid without revealing sender, receiver, or amount; (2) scalability — batch-prove thousands of transactions and verify with a single compact proof (ZK-rollups). The security architecture must address the full ZK proof lifecycle: circuit design and auditing, trusted setup ceremony management (or transparent setup for STARKs), proving infrastructure security, verification key distribution and integrity, on-chain verifier deployment, and the governance of ZK-enabled applications. The 'toxic waste' problem — trusted setup ceremonies generate trapdoor information ('toxic waste') that must be destroyed — is the single largest systemic risk in SNARK-based systems. If any participant retains toxic waste, they can forge valid proofs for any statement, breaking the system's soundness entirely and with no on-chain evidence of the compromise.

### keyControlAreas

    [
      "Trusted Setup Ceremony Security (SC-12, SC-13, PE-03): Multi-party computation ceremonies (Powers of Tau, Groth16 circuit-specific ceremonies) where each participant contributes randomness and the toxic waste is destroyed. Security requires: diverse, independent participants (cryptographic community, major institutions, adversarial assumptions about all-but-one honesty); hardware isolation (air-gapped systems, entropy from physical sources); verifiable transcripts published to allow anyone to verify their contribution was included; attestation that the participant's hardware was destroyed or securely wiped after ceremony. PLONK-family SNARKs (PLONK, Marlin, Sonic) use universal setups — a single ceremony supports all circuits of bounded size — reducing ceremony overhead but not eliminating it. ZK-STARKs (StarkNet, Polygon Miden) require no trusted setup, using collision-resistant hash functions instead of elliptic curve pairings, making them post-quantum secure by design.",
      "Circuit Security and Auditing (SA-11, CA-08, SI-10): ZK circuits are arithmetic constraint systems. An under-constrained circuit accepts false proofs as valid — a soundness bug. A perfectly constrained circuit may still have completeness bugs (valid inputs rejected) or implementation bugs (witness computation incorrect). Circuit auditing requires: formal verification of constraint completeness and soundness (using tools such as Circomspect, ZKAP, or manual review); differential testing against a reference implementation; fuzz testing with malformed witnesses; and independent audit by ZK cryptography specialists. Unlike Solidity smart contracts, circuit bugs are often invisible without cryptographic expertise — the circuit may 'look correct' to a non-specialist. The 2023 Circom MIMC hash bug and 2022 Hermez double-spending bug both arose from under-constrained circuits.",
      "Proving Infrastructure Security (SC-28, AC-06, CM-03): Proof generation is computationally intensive (seconds to minutes on commodity hardware, sub-second on GPU clusters). Proving keys — the large public parameters derived from the trusted setup — must be treated as highly sensitive: compromised proving keys don't break soundness but could enable DoS or privacy leaks via malformed proofs. GPU/FPGA prover clusters are high-value infrastructure targets. Security controls: network isolation of prover nodes; secure distribution of proving keys via authenticated channels; integrity verification of proving keys before use (hash against a known-good reference published at ceremony); rate limiting and job authentication to prevent prover DoS; separate proving key signing keys for different circuit versions.",
      "Verification Key Integrity and Distribution (SC-13, CM-08, AU-02): The verification key is the on-chain or off-chain parameter used to verify proofs. If an attacker substitutes a malicious verification key (one for which they hold the corresponding proving key), they can forge arbitrary proofs. Controls: verification keys must be derived deterministically from the trusted setup transcript; on-chain verifier contracts should embed the verification key as an immutable constant (not a mutable storage variable); off-chain verifiers must validate verification keys against a signed registry; key rotation requires a new trusted setup ceremony and upgrade governance with time-lock.",
      "ZK-Rollup Infrastructure Security (SC-07, CA-07, IR-04): ZK-rollups post compressed transaction data and validity proofs to L1. Security concerns: sequencer centralisation (single point of failure and censorship risk — zkSync, StarkNet, Scroll operate centralised sequencers as of 2025); data availability (if compressed data is not available, users cannot reconstruct state — zkSync Era and Polygon zkEVM use Ethereum calldata or blobs; StarkNet uses a DA committee with trust assumptions); forced inclusion (users must be able to force-include transactions if the sequencer censors them — escape hatch mechanisms vary by rollup); proof delay windows (if a validity proof cannot be generated, the rollup halts — requires fallback mode and SLA guarantees for the proving service).",
      "Privacy-Preserving Applications (AC-04, AU-09, SC-08): Private transactions (Zcash Sapling, Aztec, Tornado Cash successors) use ZK proofs to hide transaction amounts and parties while proving no double-spending. Confidential smart contracts (Aztec, Aleo, Secret Network) allow smart contract execution on private state. Security considerations: nullifier management (prevent double-spending without revealing spent notes); memo field encryption (metadata privacy); view keys (selective disclosure to auditors without exposing private state to the public); compliance modes (regulatory view keys mandated by some jurisdictions — FATF Travel Rule tension with ZK privacy).",
      "ZK Compliance Applications (CA-07, PM-09, CM-03): Enterprise ZK applications for regulatory compliance: (1) Solvency proofs — prove reserves exceed liabilities without disclosing asset breakdown (applicable to exchanges post-FTX; Kraken and Coinbase exploring); (2) Tax reporting — prove income and gains for HMRC/IRS submission without exposing full transaction history; (3) Sanctions screening — prove no counterparty is sanctioned without revealing counterparty identity (Zcash-based proposals for compliant private transactions); (4) KYC/AML selective disclosure — credential-based ZK proofs (W3C Verifiable Credentials + ZK extension) allowing users to prove they passed KYC at a regulated institution without revealing which institution or their identity attributes. Architecture must include audit trail for ZK credentials, revocation mechanisms (ZK-friendly revocation registries), and compliance with GDPR right to erasure (ZK commitments on-chain are immutable; personal data must not be in the commitment input, only in the private witness that remains off-chain).",
      "Post-Quantum Considerations (SC-13, SA-15): ZK-STARKs are post-quantum secure (based on hash functions). ZK-SNARKs use elliptic curve pairings that are vulnerable to quantum attack (Shor's algorithm). Migration path: prefer STARK-based systems for new deployments where proof size and verification cost are acceptable (STARKs produce larger proofs than SNARKs but with simpler verifier logic); for SNARK deployments, document the quantum risk timeline and plan migration. Recursive STARK proofs (StarkNet's SHARP prover uses recursive composition to amortise proof costs) maintain post-quantum security throughout the recursion chain. Nova, Supernova, and HyperNova folding schemes introduce new efficiency frontiers but require fresh security analysis."
    ]

### assumptions

Organisations deploying ZK proof systems are assumed to have cryptographic engineering expertise on staff or through specialist advisors. General software security teams cannot safely audit ZK circuits without ZK-specific training. Trusted setup ceremonies require advance planning (months), diverse international participation, and verifiable contribution tooling. On-chain verifier deployment is assumed to be on an EVM-compatible network (Ethereum, ZK-rollup L2); Solana, Aptos, and Sui have native ZK verification primitives but with different security properties. Off-chain ZK applications (enterprise batch verification) avoid blockchain-specific risks but retain all cryptographic and proving infrastructure risks.

### typicalChallenges

The most dangerous challenge is the invisible soundness bug: under-constrained circuits can be exploited silently, with no on-chain evidence of forgery. Circuit auditing is a specialised skill requiring months to develop. Trusted setup ceremony logistics are genuinely difficult — coordinating hundreds of participants across jurisdictions with verifiable hardware attestation. Proof generation latency is often unacceptable for real-time applications without GPU/FPGA investment. Verification key governance — updating keys after circuit bug fixes — requires new ceremonies and creates upgrade governance risks. GDPR compliance with ZK commitments is a genuine tension: once a commitment is on-chain it cannot be erased, but if the private witness (containing personal data) is retained, a DSAR could require disclosure of witness data that would reveal proof inputs.

### indications

Use this pattern when: (1) proving regulatory compliance to regulators or counterparties without disclosing confidential business data; (2) deploying a ZK-rollup for transaction throughput or L2 scaling; (3) building privacy-preserving transaction systems for financial applications; (4) implementing selective disclosure for KYC/AML credentials; (5) building confidential computing applications where even the cloud provider should not see computation inputs.

### contraIndications

Do not use ZK proofs when: simpler cryptographic techniques (TLS, HSM-based signing, secure multi-party computation) solve the problem without the complexity overhead; the team lacks ZK cryptographic expertise (implementation bugs are catastrophic); real-time performance requirements cannot tolerate proof generation latency; or the regulatory environment explicitly requires full transaction transparency (some jurisdictions prohibit privacy-enhancing technologies for financial transactions).

### threatResistance

This pattern primarily resists: forged proof acceptance (soundness bugs, compromised trusted setups), proving infrastructure attacks (DoS, key extraction), verification key substitution, ZK-rollup sequencer censorship and data withholding, and privacy compromise through metadata analysis. It does not address: smart contract vulnerabilities in the application layer (see SP-051), consensus-layer attacks on the underlying L1, or regulatory non-compliance where ZK proofs are not accepted as evidence.

## Amenazas y controles

### T-ZKP-001 · Under-Constrained Circuit Soundness Bug

A ZK circuit that fails to constrain all signals allows an attacker to construct a false witness that satisfies the circuit constraints without satisfying the intended statement. This produces a valid-looking proof for a false claim — e.g., proving possession of a secret without knowing it, or proving a balance is positive when it is negative. The 2022 Hermez double-spending bug and 2023 Circom MIMC hash under-constraint are production examples. Unlike smart contract bugs, circuit soundness bugs can be exploited silently with no on-chain evidence.

Controles: [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md), [CA-08 · Penetration Testing](../../controles/CA/CA-08/README.md), [SA-15 · Development Process, Standards, and Tools](../../controles/SA/SA-15/README.md), [SA-17 · Developer Security and Privacy Architecture and Design](../../controles/SA/SA-17/README.md)

### T-ZKP-002 · Trusted Setup Toxic Waste Retention

In SNARKs using a structured reference string (Groth16, Marlin), the setup ceremony generates trapdoor parameters ('toxic waste') that must be destroyed. If any participant retains the toxic waste, they can forge valid proofs for any statement without detection — breaking the system's soundness guarantee completely and permanently. A single compromised participant is sufficient if they retained their contribution before it was mixed with others. This is undetectable after the fact.

Controles: [SC-12 · Cryptographic Key Establishment and Management](../../controles/SC/SC-12/README.md), [PE-03 · Physical Access Control](../../controles/PE/PE-03/README.md), [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md), [AU-02 · Event Logging](../../controles/AU/AU-02/README.md)

### T-ZKP-003 · Verification Key Substitution Attack

An attacker who can replace the verification key used by a verifier (on-chain smart contract or off-chain service) with a key for which they hold the corresponding proving key can forge arbitrary proofs accepted as valid. Attack vectors: mutable verification key storage in smart contract; compromised key distribution channel; supply chain attack on verifier library; governance attack on upgradeable verifier contract. Enables complete system compromise — attacker can prove any statement is true.

Controles: [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md), [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md), [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md)

### T-ZKP-004 · Proving Infrastructure Compromise and Key Extraction

GPU/FPGA prover clusters are high-value targets holding proving keys (large public parameters) and potentially sensitive witness data (private inputs). Compromise of prover infrastructure could enable: extraction of proving keys to compute proofs externally; privacy breach of witness data for private transaction provers; denial of service (ZK-rollup halts if provers are unavailable); or insertion of malicious proofs that exhaust on-chain gas or exploit verifier edge cases.

Controles: [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md), [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md)

### T-ZKP-005 · ZK-Rollup Sequencer Censorship and Data Withholding

Centralised ZK-rollup sequencers (zkSync Era, StarkNet, Scroll as of 2025) can censor transactions by refusing to include them in batches, or withhold compressed transaction data needed for state reconstruction. Data withholding in validium mode (where data is not posted to L1) can make user funds permanently inaccessible. Censorship resistance requires forced inclusion mechanisms and data availability proofs or commitments.

Controles: [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md), [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md)

### T-ZKP-006 · Privacy Compromise via Metadata Analysis

Even with cryptographically perfect ZK privacy, metadata can de-anonymise users: timing correlation between shielded pool entries and exits, IP address logging by nodes, denomination pattern analysis (unique amounts identify specific users), graph analysis of nullifier-to-commitment patterns, and note linkage through timing. Tornado Cash OFAC designation and Samourai Wallet prosecution demonstrate regulatory risk of privacy tools. Compliance mode design (viewing keys, regulatory disclosures) must be incorporated into architecture from the outset.

Controles: [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md), [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md)

### T-ZKP-007 · ZK Credential Forgery and Revocation Bypass

ZK-based identity credentials (W3C Verifiable Credentials with ZK extensions, BBS+ signatures) must have robust revocation mechanisms. An attacker who forges a ZK credential (e.g., proving KYC completion without actually passing KYC) can access services fraudulently. Revocation bypass — using a revoked credential whose revocation has not been reflected in the ZK revocation registry — is a practical risk in systems with delayed revocation propagation. Nullifier-based revocation schemes must account for nullifier privacy vs. revocation latency tradeoffs.

Controles: [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md), [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md), [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md), [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md)

### T-ZKP-008 · GDPR Right to Erasure vs. On-Chain ZK Commitment Immutability

ZK commitments posted on public blockchains are immutable — they cannot be erased. If private witness data (containing personal data subject to GDPR Art. 17 right to erasure) is linked to on-chain commitments, a DSAR could require disclosure of witness data, compromising other parties' privacy. Alternatively, the organisation holding witness data must demonstrate that on-chain commitments do not constitute personal data. EU Data Strategy and EDPB guidance on blockchain and GDPR remains unsettled. Design must ensure personal data appears only in off-chain witness files, not in public circuit inputs or on-chain commitments.

Controles: [PT-02 · Authority to Process Personally Identifiable Information](../../controles/PT/PT-02/README.md), [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md), [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md), [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md)

### T-ZKP-009 · Quantum Vulnerability of SNARK-Based Systems

ZK-SNARKs (Groth16, PLONK) rely on elliptic curve pairings (BLS12-381, BN254) that are broken by Shor's algorithm on a sufficiently powerful quantum computer. Unlike classical digital signatures where the exposed data is limited to the public key, a broken SNARK pairing could allow an attacker to forge proofs for the entire system, retroactively invalidating the soundness of all historical proofs. ZK-STARKs (hash-based) are quantum-resistant but produce larger proofs. Hybrid SNARK/STARK architectures and post-quantum curve research (Bandersnatch, Jubjub upgrades) are active mitigations.

Controles: [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md), [SA-15 · Development Process, Standards, and Tools](../../controles/SA/SA-15/README.md), [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md), [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md)

### T-ZKP-010 · Proof Generation Denial of Service

ZK proof generation is computationally intensive. An attacker submitting a large volume of proof generation requests (or crafting adversarially complex witness inputs that maximise prover computation) can exhaust proving infrastructure capacity, causing ZK-rollup transaction processing to halt or ZK application response times to degrade. This is particularly impactful for ZK-rollups where proof generation delay directly blocks transaction finality. Mitigations: resource quotas per proof request, job authentication, circuit complexity limits, prover cluster auto-scaling, and fallback modes when proving capacity is exhausted.

Controles: [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md), [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md), [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md), [CP-09 · System Backup](../../controles/CP/CP-09/README.md)

## Controles asociados

| Control | Énfasis | Alcance |
|---|---|---|
| [SC-12 · Cryptographic Key Establishment and Management](../../controles/SC/SC-12/README.md) | critical |  |
| [SC-13 · Cryptographic Protection](../../controles/SC/SC-13/README.md) | critical |  |
| [SA-11 · Developer Testing and Evaluation](../../controles/SA/SA-11/README.md) | critical |  |
| [CA-08 · Penetration Testing](../../controles/CA/CA-08/README.md) | critical |  |
| [SI-10 · Information Input Validation](../../controles/SI/SI-10/README.md) | critical |  |
| [AC-03 · Access Enforcement](../../controles/AC/AC-03/README.md) | critical |  |
| [AC-06 · Least Privilege](../../controles/AC/AC-06/README.md) | critical |  |
| [SC-28 · Protection of Information at Rest](../../controles/SC/SC-28/README.md) | critical |  |
| [AU-02 · Event Logging](../../controles/AU/AU-02/README.md) | critical |  |
| [CA-07 · Continuous Monitoring](../../controles/CA/CA-07/README.md) | critical |  |
| [SC-07 · Boundary Protection](../../controles/SC/SC-07/README.md) | important |  |
| [SC-08 · Transmission Confidentiality and Integrity](../../controles/SC/SC-08/README.md) | important |  |
| [AC-04 · Information Flow Enforcement](../../controles/AC/AC-04/README.md) | important |  |
| [AC-05 · Separation of Duties](../../controles/AC/AC-05/README.md) | important |  |
| [CM-03 · Configuration Change Control](../../controles/CM/CM-03/README.md) | important |  |
| [CM-08 · System Component Inventory](../../controles/CM/CM-08/README.md) | important |  |
| [IR-04 · Incident Handling](../../controles/IR/IR-04/README.md) | important |  |
| [RA-03 · Risk Assessment](../../controles/RA/RA-03/README.md) | important |  |
| [SA-15 · Development Process, Standards, and Tools](../../controles/SA/SA-15/README.md) | important |  |
| [SA-17 · Developer Security and Privacy Architecture and Design](../../controles/SA/SA-17/README.md) | important |  |
| [PE-03 · Physical Access Control](../../controles/PE/PE-03/README.md) | important |  |
| [AU-09 · Protection of Audit Information](../../controles/AU/AU-09/README.md) | important |  |
| [AU-03 · Content of Audit Records](../../controles/AU/AU-03/README.md) | standard |  |
| [CM-02 · Baseline Configuration](../../controles/CM/CM-02/README.md) | standard |  |
| [CM-07 · Least Functionality](../../controles/CM/CM-07/README.md) | standard |  |
| [PM-09 · Risk Management Strategy](../../controles/PM/PM-09/README.md) | standard |  |
| [SA-04 · Acquisition Process](../../controles/SA/SA-04/README.md) | standard |  |
| [SR-03 · Supply Chain Controls and Processes](../../controles/SR/SR-03/README.md) | standard |  |
| [RA-05 · Vulnerability Monitoring and Scanning](../../controles/RA/RA-05/README.md) | standard |  |
| [PT-02 · Authority to Process Personally Identifiable Information](../../controles/PT/PT-02/README.md) | standard |  |
| [SI-07 · Software, Firmware, and Information Integrity](../../controles/SI/SI-07/README.md) | standard |  |
| [CP-09 · System Backup](../../controles/CP/CP-09/README.md) | standard |  |

## Ejemplos de implementación (original en inglés)

### Enterprise Deployments

- JPMorgan Onyx / Project Guardian (MAS Singapore): ZK proofs for interbank FX settlement privacy — proving FX netting positions to a settlement agent without disclosing individual trade details to other banks. Uses Groth16 SNARKs on a permissioned Ethereum derivative. Settlement finality within 4 hours vs. T+2 traditional.
- Polygon zkEVM: EVM-compatible ZK-rollup processing 2,000+ TPS with sub-cent transaction fees. PLONK-based proof system with recursive aggregation. Powers several institutional tokenised asset platforms seeking Ethereum security with L2 cost efficiency.
- StarkNet / StarkEx: STARK-based rollup processing 9,000 TPS (StarkEx in validium mode). dYdX v4 and Sorare use StarkEx. No trusted setup required — pure cryptographic security. Proof generation via SHARP (SHARed Prover) reduces proving costs through batching across multiple applications.
- Aztec Protocol: Privacy-first ZK-rollup with confidential smart contracts. Account abstraction native. Private DeFi applications: confidential AMM swaps, private lending. Uses PLONK + custom UltraPLONK proving system. Enterprise adoption for confidential treasury management and private institutional transfers.
- Zcash Sapling / Orchard: Production ZK privacy for payments. Sapling uses Groth16 over BLS12-381 curve. Orchard uses Halo2 (no trusted setup, recursive proofs). Used by financial institutions in jurisdictions allowing privacy coins with Travel Rule compliance (TRISA-compliant shielded transactions under development).

### Compliance Use Cases

- Proof of Solvency (exchanges): Binance, Kraken, and OKX publish Merkle-tree-based proof of reserves. Next generation uses ZK proofs to prove total user liabilities <= total reserves without revealing individual user balances or reserve wallet addresses. KPMG and Mazars developing ZK-audited reserve attestation standards.
- Tax Reporting with Privacy (HMRC/IRS): ZK proofs allowing taxpayers to submit cryptographically verifiable tax computations derived from private transaction history without disclosing the full blockchain address history to tax authorities. R3 and EMURGO have published proof-of-concept implementations for CBDC tax reporting.
- Sanctions Screening (OFAC compliance): ZK credential allowing a financial institution to prove a counterparty cleared sanctions screening at a regulated institution without revealing which institution performed the check or the counterparty's identity. Parallel to EU AML Package privacy exemptions for law enforcement disclosure.
- KYC Selective Disclosure: W3C Verifiable Credentials with ZK extensions (BBS+ signatures, ZK-VC). User proves 'I am over 18 and a UK resident who passed AML checks' without revealing date of birth, address, or the KYC provider. Reusable across multiple services. GDPR-compliant: personal data stays in the user's wallet, not on-chain.

### Trusted Setup Ceremonies

- Zcash Powers of Tau (2017–2022): 87 participants across 6 rounds. Participants used air-gapped hardware including custom-built computers destroyed after use, live CDs booted from verified media, and physical entropy sources (dice, cosmic ray detectors). Ceremony transcript published and independently verified.
- Hermez Network Ceremony (2021): 1,176 participants. First ceremony using a browser-based contribution tool enabling mass participation. All contributions verifiable on-chain. Demonstrates scalable ceremony logistics for application-specific circuit ceremonies.
- Ethereum KZG Ceremony (2023): 141,416 participants — largest cryptographic ceremony in history. Used for EIP-4844 (proto-danksharding) trusted setup. Browser-based participation via ceremony.ethereum.eth.limo. Quasi-universal setup — if any single participant was honest and destroyed their contribution, the resulting reference string is secure.

### Developing Areas

- ZK-powered compliance and regulatory reporting is emerging as one of the highest-value enterprise applications of zero-knowledge proofs. Financial institutions are exploring selective disclosure of transaction data to regulators — proving AML compliance, sanctions clearance, and capital adequacy without revealing counterparty identities, trade details, or proprietary strategy. Chainalysis and Elliptic are investigating ZK-based AML proofs that would allow exchanges to demonstrate their entire transaction graph is sanctions-clean without exposing the graph itself to the regulator. The fundamental tension is between financial transparency (regulators need assurance) and commercial privacy (firms need confidentiality): ZK proofs offer a mathematical resolution, but regulatory acceptance remains uneven. The EU’s AML Package (Regulation 2024/1624) and FATF’s 2025 updated guidance on privacy-enhancing technologies both acknowledge ZK proofs as a potential compliance mechanism, though neither yet provides a definitive approval framework. Organisations building ZK compliance systems must design for regulatory evolution — the proof statements accepted today may need to be extended as supervisors’ technical sophistication grows and disclosure expectations shift.
- Post-quantum ZK proof systems represent a critical migration challenge for SNARK-based deployments. ZK-STARKs are already post-quantum secure by construction (relying on collision-resistant hash functions rather than elliptic curve pairings), but their larger proof sizes (typically 50–200 KB vs. 128 bytes for Groth16) and higher on-chain verification costs make them unsuitable for some latency- and cost-sensitive applications. Lattice-based SNARK research — including lattice-based polynomial commitments and the Brakedown proof system from academic groups — aims to deliver SNARK-like succinctness with post-quantum security, but these constructions remain pre-production with significant performance gaps. The NIST Post-Quantum Cryptography standardisation (FIPS 203–205, finalised 2024) does not directly address ZK proof systems, leaving a guidance vacuum for organisations that need to plan SNARK-to-STARK or SNARK-to-lattice migration paths. Recursive STARK composition (as used by StarkNet’s SHARP prover) maintains post-quantum security throughout the recursion chain, making it the safest current choice for new deployments with long-lived security requirements. See SP-040 Post-Quantum Cryptography for algorithm-level guidance on migration planning and crypto-agility architecture.
- Hardware acceleration and proving-as-a-service are transforming ZK proof generation from a software engineering problem into an infrastructure market. Dedicated ZK ASIC development by Ingonyama (ICICLE framework), Cysic, and Accseal targets order-of-magnitude speedups over GPU-based provers, with early benchmarks showing 10–100x improvements for specific circuit types (MSM, NTT operations). GPU prover clusters — often running on NVIDIA A100/H100 infrastructure — are already production-critical for ZK-rollups: zkSync Era and Polygon zkEVM rely on specialised GPU prover services for their block production cadence. The proving-as-a-service market is emerging rapidly, with =nil; Foundation’s Proof Market, Aligned Layer, and Gevulot offering decentralised proving networks where proof generation is outsourced to competitive provers. However, this creates a centralisation risk: if proving becomes concentrated in a small number of infrastructure providers (analogous to cloud computing’s oligopoly), ZK-rollup liveness depends on those providers’ availability and integrity. Organisations consuming proving services must evaluate provider diversity, geographic distribution, fallback proving capacity, and the trust assumptions introduced when witness data (potentially containing private inputs) is sent to a third-party prover.
- Client-side proving on mobile and edge devices is an active frontier that would enable privacy-preserving identity verification, credential presentation, and transaction signing without requiring server-side prover infrastructure. WebAssembly (WASM)-based provers — including SnarkJS, Circom WASM targets, and Halo2 WASM builds — can now generate simple ZK proofs on modern smartphones in 2–10 seconds, enabling use cases such as proving age-over-18 from a government credential without revealing date of birth, or proving membership in a KYC-verified set without contacting the KYC provider. Latency and battery constraints remain significant: complex circuits (those with millions of constraints) can take 30+ seconds and consume substantial battery on mobile, making UX design critical for adoption. The Semaphore protocol and Zupass (developed for Zuzalu) demonstrate production client-side proving for anonymous group membership and event ticketing. Offline ZK proof generation — creating proofs without network connectivity and submitting them later — is particularly valuable for humanitarian and financial inclusion applications where connectivity is intermittent. Security architecture for client-side proving must address witness data protection on the device (preventing extraction of private inputs via malware or side-channel attacks), secure circuit distribution (ensuring the user’s device runs the correct circuit), and proof freshness (preventing replay of stale proofs).
- Formal verification of ZK circuits is becoming a critical security requirement as ZK systems move from research prototypes to production infrastructure managing billions of dollars in value. Circuit bugs are catastrophic security failures: the 2022 Hermez double-spending vulnerability (an under-constrained circuit allowing duplicate nullifiers) and the 2019 Zcash Sapling counterfeiting bug (a missing validation in the JoinSplit circuit that could have allowed unlimited token creation, discovered internally before exploitation) demonstrate that circuit correctness cannot be established by testing alone. Emerging formal verification tools include Ecne (automated constraint verification for Circom circuits), StarkWare’s Lean-based formal verification of Cairo programs, and Veridise’s Picus tool for detecting under-constrained signals. Circuit auditing methodology is maturing but remains far less standardised than smart contract auditing: there is no equivalent of the Ethereum Foundation’s audit standards or the OWASP Smart Contract Top 10 for ZK circuits. The 0xPARC ZK Bug Tracker catalogues known circuit vulnerabilities and provides a taxonomy (under-constrained, over-constrained, witness computation errors, trusted setup flaws), but the field lacks standardised circuit testing frameworks, coverage metrics, and certification pathways. Organisations deploying ZK systems in regulated environments should mandate independent circuit audits by ZK specialist firms (Trail of Bits, Zellic, Veridise), require formal verification of critical constraint systems, and maintain a circuit vulnerability disclosure and patching process analogous to smart contract bug bounty programmes.

## Patrones relacionados

- [SP-019 · Intercambio seguro de archivos](../SP-019/README.md) · 
- [SP-040 · Criptografía poscuántica](../SP-040/README.md) · 
- [SP-051 · Seguridad de activos tokenizados](../SP-051/README.md) · 
- [SP-052 · Identidad descentralizada y credenciales verificables](../SP-052/README.md) · 

## Referencias originales

- [ZKProof Community Reference — Security and Soundness](https://docs.zkproof.org/) — Community standard for ZK proof system security analysis. Defines soundness, zero-knowledge, completeness properties. Reference for circuit audit methodology and trusted setup security requirements.
- [NIST SP 800-57 Part 1 Rev. 6 — Key Management (Draft)](https://csrc.nist.gov/pubs/sp/800/57/pt1/r6/ipd) — Cryptographic key lifecycle management. Applies to ZK proving keys and verification keys. Post-quantum algorithm guidance relevant to SNARK vs. STARK selection decision.
- [Groth16: On the Size of Pairing-based Non-interactive Arguments (Groth, 2016)](https://eprint.iacr.org/2016/260) — Foundational paper for the most widely deployed ZK-SNARK construction. Security proof requires trusted setup. Verification: 3 pairings (constant). Proof size: 128 bytes. Basis for Zcash Sapling, Hermez v1, Polygon Hermez.
- [PLONK: Permutations over Lagrange-bases for Oecumenical Noninteractive arguments of Knowledge](https://eprint.iacr.org/2019/953) — Universal and updatable trusted setup (one ceremony supports all circuits up to bounded size). Basis for Aztec, Polygon zkEVM (modified PLONK), Scroll. Allows circuit updates without new ceremony.
- [Scalable, transparent, and post-quantum secure computational integrity (STARKs, Ben-Sasson et al.)](https://eprint.iacr.org/2018/046) — Foundational STARK paper. No trusted setup. Post-quantum secure (based on collision-resistant hash functions). Larger proof sizes than SNARKs (~100x) but simpler verifier. Basis for StarkNet, StarkEx, Polygon Miden.
- [Ethereum KZG Ceremony — Powers of Tau](https://ceremony.ethereum.eth.limo/) — 141,416 participant ceremony for EIP-4844. Largest cryptographic ceremony in history. Demonstrates mass-participation ceremony security properties and transcript verification methodology.
- [Aztec Protocol — Private DeFi and Confidential Smart Contracts](https://aztec.network/) — Production ZK-rollup with native privacy. PLONK-based proving system. Noir programming language for private circuit development. Reference architecture for confidential smart contract applications.
- [Circomspect — Static Analyser for Circom Circuits](https://github.com/trailofbits/circomspect) — Trail of Bits static analysis tool for Circom ZK circuits. Detects under-constrained signals, unused outputs, and signal shadowing. Essential component of ZK circuit security review pipeline.
- [FATF Guidance on Virtual Assets — Privacy-Enhancing Technologies](https://www.fatf-gafi.org/en/topics/virtual-assets.html) — FATF guidance on Travel Rule compliance and privacy coin risks. Defines expectations for VASPs handling shielded transactions. Relevant to ZK compliance application design and regulatory acceptance.
- [ZK Bug Tracker — Known Circuit Vulnerabilities](https://github.com/0xPARC/zk-bug-tracker) — Community-maintained registry of ZK circuit bugs, categorised by vulnerability type (under-constrained, soundness, completeness). Essential reference for circuit audit methodology.

## Extensión interna ATLAS

Sin correspondencia de dominio derivada del modelo L2.

Fuente: [Open Security Architecture](https://www.opensecurityarchitecture.org/patterns/sp-053/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Traducción parcial de títulos y taxonomía; texto técnico original identificado en inglés. No equivale a requisito corporativo aprobado.
