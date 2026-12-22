# Cryptographic verification and security reuse: public source qualification R001

Initial research snapshot: **2026-11-23 UTC**; pinned-source revalidation: **2026-12-10 UTC**. Scope: [issue #39](https://github.com/Footloose9/hyperfabric-evolution/issues/39). **Documentation/reference only**: no code, vectors, packages, network clients, verification service, trust roots, keys, or credentials are imported or configured by this research note.

## Three source-pinned candidates (not adopted dependencies)

| Family | Exact upstream source and rights evidence | Maintenance evidence at snapshot | Bounded use and status |
| --- | --- | --- | --- |
| Test vectors | [C2SP/Wycheproof at `65ca494`](https://github.com/C2SP/wycheproof/tree/65ca494727a52944c204441c860b039e6786b99b), [root LICENSE](https://github.com/C2SP/wycheproof/blob/65ca494727a52944c204441c860b039e6786b99b/LICENSE) (Apache-2.0), [README](https://github.com/C2SP/wycheproof/blob/65ca494727a52944c204441c860b039e6786b99b/README.md) | Last observed upstream commit: 2026-11-11 UTC; this is not a release-security claim | **LINK/SPEC only; import HOLD** pending exact vector schema, dataset, attribution and integration review |
| Signing/provenance | [sigstore/cosign at `19c90f9`](https://github.com/sigstore/cosign/tree/19c90f91263701e6e3fb9f6e32ae1a8199712baf), [root LICENSE](https://github.com/sigstore/cosign/blob/19c90f91263701e6e3fb9f6e32ae1a8199712baf/LICENSE) (Apache-2.0), [root COPYRIGHT.txt](https://github.com/sigstore/cosign/blob/19c90f91263701e6e3fb9f6e32ae1a8199712baf/COPYRIGHT.txt), [README](https://github.com/sigstore/cosign/blob/19c90f91263701e6e3fb9f6e32ae1a8199712baf/README.md) | Last observed upstream commit: 2026-11-22 UTC; not a deployed verifier or release assurance | **LINK/SPEC only; dependency HOLD** pending identity policy, trusted-root, artifact and transitive-license review |
| Update metadata | [theupdateframework/python-tuf at `a027646`](https://github.com/theupdateframework/python-tuf/tree/a02764620b696a8ecb0d035dbf57b8a90e81a5dc), [Apache-2.0 LICENSE](https://github.com/theupdateframework/python-tuf/blob/a02764620b696a8ecb0d035dbf57b8a90e81a5dc/LICENSE), [MIT LICENSE-MIT](https://github.com/theupdateframework/python-tuf/blob/a02764620b696a8ecb0d035dbf57b8a90e81a5dc/LICENSE-MIT), [README](https://github.com/theupdateframework/python-tuf/blob/a02764620b696a8ecb0d035dbf57b8a90e81a5dc/README.md) | Last observed upstream commit: 2026-11-20 UTC; not a release audit | **LINK/SPEC only; dependency HOLD** pending role/key policy, version pinning, metadata lifecycle and dependency/license review |

All three snapshots were read from their named public upstream repositories. Root license files were inspected and repository-root entries checked for NOTICE-like files; that limited check is **not** a recursive component/third-party or redistribution audit. Wycheproof and python-tuf have root Apache-2.0 texts; python-tuf additionally carries an MIT option; cosign has an Apache-2.0 root license and a copyright file. No source or vector content is copied here. Import or redistribution requires a separate file-by-file LICENSE/NOTICE, attribution and dependency review, even if GitHub metadata says Apache-2.0.

## What the sources support, and what they do not

- **Wycheproof:** the public README describes JSON cryptographic test vectors and schemas for probing implementation behavior against known failures. A vector pass is evidence only for the implemented algorithm, harness mapping and covered cases; it does not certify a cryptographic library, production key handling or resistance to unknown attacks. Source: [pinned README](https://github.com/C2SP/wycheproof/blob/65ca494727a52944c204441c860b039e6786b99b/README.md).
- **Cosign:** signing/verification workflows can bind an artifact signature to an expected certificate identity and issuer and use a bundle/transparency evidence. **Signature validity alone is not a judgment that a builder, source or artifact is safe.** Offline Sigstore verification also needs appropriate, maintained trusted roots. Source: [pinned README](https://github.com/sigstore/cosign/blob/19c90f91263701e6e3fb9f6e32ae1a8199712baf/README.md).
- **python-tuf:** the reference implementation documents signed update metadata and client APIs; the [The Update Framework Specification v1.0.37](https://github.com/theupdateframework/specification/blob/e2bc7d83d0740aaae8dd7133dd4f237ce3d86b16/tuf-spec.md) (TUF Working Group, pinned 2026-10-16 revision; [Community Specification License 1.0](https://github.com/theupdateframework/specification/blob/e2bc7d83d0740aaae8dd7133dd4f237ce3d86b16/LICENSE.md)) specifies role-specific rollback and expiration checks. This is **not** an installed updater or proof of a safe release pipeline. Trust bootstrap, delegated roles, freshness, clocks and rollback checks require separate qualification. Source: [pinned README](https://github.com/theupdateframework/python-tuf/blob/a02764620b696a8ecb0d035dbf57b8a90e81a5dc/README.md).

## Revalidated boundaries (2026-12-10 UTC)

- **Vector interpretation:** pin the vector file and corresponding schema before selecting a harness. Do not collapse policy-dependent acceptable outcomes into unconditional valid results or count skipped cases as passed. See the [pinned vector documentation](https://github.com/C2SP/wycheproof/blob/65ca494727a52944c204441c860b039e6786b99b/doc/files.md). This documentation can itself lag schemas; the selected vector/schema pair remains the integration authority.
- **Signature and identity:** a valid signature on the wrong artifact or under a different signer identity/issuer must not satisfy the intended verification policy. The trusted root, artifact identity and expected signer constraints are independent inputs, not facts inferred from the evidence being assessed. No Sigstore verification was executed.
- **Update roles:** do not treat every equal metadata version as a rollback. The pinned TUF specification distinguishes sequential root updates, older timestamp versions (rollback), equal timestamp versions (discard the new timestamp and end the refresh without error), and expiration against a fixed update-start time. A blanket monotonic-version predicate is not a TUF client.
- **Rights:** all eight previously linked README and root license/copyright files were reread at their original commits. No component import was qualified. TUF specification licensing is distinct from the python-tuf implementation licenses.

## Independently executed artifact-integrity control

On 2026-12-10 UTC, the exact public `SECURITY.md` bytes were obtained at [source commit `91f8243`](https://github.com/Footloose9/hyperfabric-evolution/blob/91f8243ebcb3744931c5e67a4770604565f7757c/SECURITY.md). A disposable Python standard-library process decoded the returned base64, recomputed the Git blob SHA-1 over its length-prefixed Git object bytes, and matched the independently reported Git blob ID. It then computed SHA-256 and repeated the comparison after flipping the first byte **in memory only**, preserving length. Both control assertions passed.

| Observation | Exact value |
| --- | --- |
| Byte length | 1136 |
| Git blob SHA-1 | `3ea0fe5abca577de223cd1987d0240caf77b6e01` |
| Original SHA-256 | `542189d743e4b7412262a0117e7ed89144217cbb7406274fa6d870856d9873c7` |
| Mutated SHA-256 | `98128724350611fb447cc549f7e347a23c77103dfe197394ecf8854525a183af` |

To reproduce offline after independently obtaining the exact pinned file as bytes `b`, use Python's `hashlib.sha256(b).hexdigest()` and compare it to the recorded expected digest. For the same-length mutation, use `bytes([b[0] ^ 1]) + b[1:]` and require inequality. This establishes the observed digest comparison only, not independent authorship, trusted signature, served deployment bytes, package provenance, permission or release readiness. Reuse the existing [release/promotion evidence contract](PUBLIC_RELEASE_PROMOTION.md) and [source-to-site procedure](SITE_PUBLISHING.md) for their separate evidence classes. No new verifier, cryptographic implementation or network service is introduced.

## Proposed fictional offline falsifiers (NOT executed as cryptographic verification)

| Hypothetical test | Expected limited verdict | Not established by that verdict |
| --- | --- | --- |
| A fictional byte artifact has an expected digest; flip one byte before comparison | **REFUSE** artifact integrity match | Signer identity or authorization |
| A locally fabricated signature-evidence record names signer `A`, while required identity is `B` | **REFUSE** asserted identity match (only after real trusted verification is designed) | Identity ownership, issuer trust or a real signature check |
| A fictional update metadata record rolls back from trusted version 5 to version 4 | **REFUSE** metadata freshness/rollback | Actual TUF implementation conformance |
| A fictional metadata record is expired at a specified test clock | **REFUSE** metadata freshness | Live clock trust or key compromise detection |
| No authenticated provenance, no trusted root or absent evidence | **UNQUALIFIED/HOLD**, not success | Authorization to execute, deploy or promote |

The cases in this table are **test designs**, not cryptographic verification results. The separate executed digest control above does not establish their other properties. No actual Cosign signatures, Wycheproof vectors, TUF metadata, private keys, persistent services or third-party datasets were generated or tested.

## Public research artifact verification checklist (advisory)

1. Pin the exact public upstream commit/version, record the original publisher, component paths and rights; preserve upstream license/notice requirements if material is later redistributed.
2. Specify the expected artifact digest, signer identity and issuer, authorized target, trust-root version, metadata expiry clock and rollback floor **before** evaluating an observation.
3. Use only fabricated or independently licensed test fixtures and a disposable, unprivileged offline environment; never substitute a synthetic signature claim for cryptographic verification.
4. Exercise one qualified positive case and altered-bytes, wrong-identity, expired-metadata, older-version and missing-source negatives. Distinguish test failures, REFUSE decisions and UNKNOWN/HOLD outcomes.
5. Preserve exact tool, source, fixture and test versions in an independently reviewable result. A bare hash provides integrity comparison, not authorship, rights, runtime safety or effect authorization.
6. Keep any proposed dependency **PENDING** until component-level licensing, NOTICE, CVE/advisory, transitive dependencies, maintainers, offline behavior, resource costs and independent negative tests have been reviewed.
7. Require a separately authorized publication/release decision. A candidate listing, a passing local test, an unchanged upstream repository or a GitHub check does not authorize adoption or deployment.

**Next review trigger:** a relevant upstream release, license/NOTICE change, vulnerability advisory or proposed concrete public use case. Re-pin sources and review exact components at that time. The present decision for all three candidates is **PENDING**, not ADOPTED or REJECTED; there is no adoption decision date or adoption receipt. No upstream code reuse, copied notices or binary dependencies are part of this document.


---

## R002 public upstream revalidation and expanded candidate inventory

Observation date: **2026-12-19 UTC**. This addendum extends the R001 note without changing its prior findings. It is a public metadata and source-link review only. No upstream code, package, vector, key, credential, signing operation, wallet operation, network client, or deployment behavior was imported or executed.

### Revalidated public candidates

The exact commit is pinned for reproducibility. “Active” describes the repository state observed at this review; it is not a security, quality, or release-readiness certification. A root license value is only an initial rights signal: component-level, transitive, NOTICE, attribution, and redistribution review remains required before reuse.

| Family | Upstream and exact observed ref | Root rights metadata | Observed state | Bounded research objective |
| --- | --- | --- | --- | --- |
| Test vectors | [C2SP/Wycheproof](https://github.com/C2SP/wycheproof/tree/cb2308fa39a7451e03405ef4796d62dc9924d82d) at `cb2308fa39a7451e03405ef4796d62dc9924d82d` | Apache-2.0 | Active | Compare public vector schemas and define fabricated-only harness negatives; no vector import |
| Signing and provenance | [sigstore/cosign](https://github.com/sigstore/cosign/tree/7916e3d32e2d64891ebdac3238a2faf4bf938e3d) at `7916e3d32e2d64891ebdac3238a2faf4bf938e3d` | Apache-2.0 | Active | Study identity/issuer and artifact-binding boundaries; no verifier, key, or trust-root adoption |
| Build provenance | [slsa-framework/slsa-github-generator](https://github.com/slsa-framework/slsa-github-generator/tree/0e6b7f6378de8afbc8b31f7f6f820efc6d186552) at `0e6b7f6378de8afbc8b31f7f6f820efc6d186552` | Apache-2.0 | **Archived** | Preserve as historical provenance reference; do not treat archived status as current maintenance |
| Supply-chain provenance | [in-toto/in-toto](https://github.com/in-toto/in-toto/tree/e352b43ad7cb8915d84c36d791aa61346152a0a3) at `e352b43ad7cb8915d84c36d791aa61346152a0a3` | **NOASSERTION** | Active | Compare layout/attestation concepts only; rights remain **HOLD** pending component review |
| Update trust | [theupdateframework/python-tuf](https://github.com/theupdateframework/python-tuf/tree/ce26d244cc94e419ab758740064227daa7a918fb) at `ce26d244cc94e419ab758740064227daa7a918fb` | Apache-2.0 | Active | Study rollback, expiry, delegation, and metadata lifecycle boundaries; no updater or dependency |
| Ecosystem checks | [ossf/scorecard](https://github.com/ossf/scorecard/tree/315fcf486ec33d15721263037cf7d5394251e386) at `315fcf486ec33d15721263037cf7d5394251e386` | Apache-2.0 | Active | Map public repository-hardening signals to research evidence; no score is treated as authorization |
| Vulnerability scanning | [google/osv-scanner](https://github.com/google/osv-scanner/tree/ba1da187727297dcc4646fdc46fb7bdcfb5015f0) at `ba1da187727297dcc4646fdc46fb7bdcfb5015f0` | Apache-2.0 | Active | Compare advisory/inventory concepts; no scanner execution or dependency installation |
| Secret-pattern scanning | [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks/tree/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c) at `5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c` | MIT | Active | Document pattern-scan limits and false negatives; a clean scan is not proof of no secret |
| SBOM generation | [anchore/syft](https://github.com/anchore/syft/tree/a18f5fe899ca317190cb329d3608e7d152de90bd) at `a18f5fe899ca317190cb329d3608e7d152de90bd` | Apache-2.0 | Active | Compare inventory evidence and incompleteness boundaries; no SBOM generator is added |
| Cryptographic primitives | [jedisct1/libsodium](https://github.com/jedisct1/libsodium/tree/e3b55fb942215e98cb8b07bc9725fc40eef444d9) at `e3b55fb942215e98cb8b07bc9725fc40eef444d9` | **NOASSERTION** | Active | Reference public primitive documentation only; rights and implementation reuse remain **HOLD** |
| Elliptic-curve primitives | [bitcoin-core/secp256k1](https://github.com/bitcoin-core/secp256k1/tree/813a75ea98aa5fde3956951114bdab0000e7d66d) at `813a75ea98aa5fde3956951114bdab0000e7d66d` | MIT | Active | Reference public primitive boundaries only; no signing path, wallet change, or code import |

The “NOASSERTION” entries are intentionally retained as candidates with unresolved rights, not as approved sources. The archived SLSA generator is retained for historical comparison only. These observations are repository metadata and source-pinning records; they do not establish authorship, authenticity, security, availability, or permission to redistribute.

### Evidence boundary matrix

| Property | A bounded observation can establish | It cannot establish |
| --- | --- | --- |
| Integrity | Bytes or a Git object match a recorded digest at a stated observation | Who authored the bytes, whether they are safe, or whether they are authorized |
| Authenticity | A properly verified signature could bind bytes to a verified signing identity under an explicitly chosen trust policy | That the signer, builder, source, or artifact is trustworthy |
| Identity | A verification policy can require a named identity and issuer | Ownership, legal authority, or correctness of the identity claim |
| Availability | A source was reachable and readable at the observation time | Future availability, continuity, or freedom from outage/censorship |
| Execution authority | A separately authorized policy can permit a bounded action | Any authority inferred from a hash, signature, GitHub check, repository status, or candidate listing |

### Fabricated-only negative controls

These remain test designs, not executed cryptographic verification:

| Fixture | Expected bounded result | Explicit limitation |
| --- | --- | --- |
| Alter one byte after recording an expected digest | `INTEGRITY_FAILURE` / refuse match | Does not identify the author or signer |
| Synthetic signer A presented where policy requires signer B | `AUTHENTICITY_OR_IDENTITY_FAILURE` / refuse claim | Does not prove real key ownership or issuer trust |
| Source commit and claimed digest disagree | `PROVENANCE_CONFLICT` / hold | Does not resolve which source is authoritative |
| Release metadata is older than the trusted floor or expired at the test clock | `STALE_METADATA` / refuse or hold | Does not prove implementation conformance |
| No provenance, trust root, or authenticated source is available | `UNKNOWN/HOLD` | Absence of evidence is not evidence of authorization |
| Inventory omits a known synthetic component | `INVENTORY_INCOMPLETE` | A complete-looking inventory is not proof of absence |
| Pattern scanner misses a deliberately non-pattern synthetic secret | `SCAN_LIMITATION` | A clean pattern scan is not proof that no secret exists |

### Reproducibility and reuse disposition

- Re-run this inventory by fetching each named public repository, resolving the pinned commit, recording the observation date, and separately inspecting the root license/NOTICE evidence and relevant component paths.
- Keep every candidate in **LINK/SPEC ONLY** or **HOLD** status until a concrete public use case supplies the exact files, interfaces, rights, attribution, transitive dependencies, maintenance plan, offline behavior, and independently reviewable negative tests.
- Prefer standards, thin interfaces, public test vectors, and upstream fixes over vendoring cryptographic implementations.
- No package installation, source import, dependency change, signing operation, wallet change, credential use, privileged action, automated promotion, or deployment is part of this addendum.

**R002 disposition:** expanded public research inventory recorded; **nothing adopted**. The next gate is a separate, narrowly scoped review of one concrete public interface or fixture family, with rights and failure behavior recorded before any code reuse is proposed.
