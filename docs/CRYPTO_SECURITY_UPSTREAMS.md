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


---

## R003 component-level and transitive rights review

Observation date: **2026-12-22 UTC**. This review resolves the next gate for the R002 inventory by inspecting each exact pinned Git tree for root license/copyright evidence, root `NOTICE`-like paths, package manifests, declared dependency counts, and explicit third-party or vendored paths. It is a source-rights inventory, not a legal opinion or a redistribution clearance.

### Exact-tree findings

| Candidate | Root and component evidence at the pinned ref | Declared dependency / bundled-content finding | Disposition |
| --- | --- | --- | --- |
| C2SP/Wycheproof | Root `LICENSE` is Apache-2.0; no root `NOTICE` path; no explicit third-party tree. | `go.mod`: 3 direct and 16 indirect entries. `composer.json` declares Apache-2.0 and only `ext-json`. | **LINK/SPEC ONLY**; no vector or source import. |
| sigstore/cosign | Root `LICENSE` is Apache-2.0 and `COPYRIGHT.txt` is present; no root `NOTICE` path. | `go.mod`: 55 direct and 235 indirect entries. | **LINK/SPEC ONLY**; no verifier, key, trust-root, or dependency adoption. |
| slsa-framework/slsa-github-generator | Root `LICENSE` is Apache-2.0; no root `NOTICE` path. | `go.mod`: 16 direct and 187 indirect entries; six npm development dependencies; two hash-pinned Python build/documentation dependencies. The exact tree contains `third_party/autogen` with its own Apache license and license templates for Apache, BSD, GPL-2, GPL-3, LGPL-2.1, MIT, and MPL-2.0. The repository is archived. | **HOLD for reuse**; historical comparison only. The nested license templates must not be collapsed into a single Apache classification if material is ever redistributed. |
| in-toto/in-toto | Root `LICENSE` and `debian/copyright` state Apache-2.0; no root `NOTICE` path. GitHub root metadata remains NOASSERTION. | Runtime requirements contain 5 direct packages; the pinned file resolves 4 additional transitive packages (9 pinned entries total). | **HOLD for reuse**; concepts may remain linked, but package/component rights and notices are not cleared. |
| theupdateframework/python-tuf | Root dual licensing is explicit: Apache-2.0 OR MIT via `LICENSE`, `LICENSE-MIT`, and `pyproject.toml`; no root `NOTICE` path. | Runtime requirements contain 2 direct packages and 3 pinned transitive packages; separate build, test, docs, and lint requirements add tools outside the runtime set. | **LINK/SPEC ONLY; dependency HOLD** pending package-level notice and transitive review. |
| ossf/scorecard | Root `LICENSE` is Apache-2.0; no root `NOTICE` path. | `go.mod`: 44 direct and 184 indirect entries. License-related test fixtures exist, but no production vendored component was treated as cleared. | **LINK/SPEC ONLY; dependency HOLD**. |
| google/osv-scanner | Root `LICENSE` is Apache-2.0; no root `NOTICE` path. | `go.mod`: 28 direct and 192 indirect entries. The exact tree contains a complete zlib source fixture with its own notice/license text and an internal third-party `ar` component with an MIT-style `COPYING`. | **HOLD for reuse** until nested notices and dependency licensing are preserved and reviewed. Scanner concepts remain reference-only. |
| gitleaks/gitleaks | Root `LICENSE` is MIT; no root `NOTICE` path or explicit vendored tree. | `go.mod`: 16 direct and 56 indirect entries. | **LINK/SPEC ONLY; dependency HOLD**. |
| anchore/syft | Root `LICENSE` is Apache-2.0 and `COPYRIGHT` is present; no root `NOTICE` path. | `go.mod`: 96 direct and 239 indirect entries. The exact tree contains extensive license, vendor, package-manager, and SPDX test fixtures; those fixtures are not evidence that all samples are production dependencies, but they prohibit a simplistic root-license-only redistribution assumption. | **HOLD for reuse**; no generator or fixture import. |
| jedisct1/libsodium | Root `LICENSE` contains ISC text; no root `NOTICE` path. GitHub root metadata remains NOASSERTION. | No package manifest or explicit vendored dependency directory was found at the exact root tree. | **HOLD for implementation reuse**; the root text narrows the issue but does not establish component-level or redistribution clearance for cryptographic implementation use. |
| bitcoin-core/secp256k1 | Root `COPYING` contains MIT text; no root `NOTICE` path or explicit vendored tree. | No package manifest establishing a transitive dependency set was found in the exact tree. | **LINK/SPEC ONLY**; no signing-path or source import. |

The dependency counts above are declarations in the exact manifests, not a legal determination. For the Go candidates alone, the manifests expose hundreds of direct and indirect module entries without a complete license/notice inventory in these repositories. Python pins identify exact package versions but do not by themselves supply every package’s complete attribution and redistribution record. No root `NOTICE` file was found in the eleven exact trees; nested license-bearing material nevertheless exists in the SLSA, OSV-Scanner, and Syft trees as described above.

### Transitive-rights decision

A complete redistribution audit is **not established for any candidate**. The review therefore separates two decisions:

1. **Documentation/reference decision:** the inventory may record exact public links, commits, root license evidence, nested license findings, and unresolved holds. No upstream code, package, vector, fixture, dependency, or notice is copied by this document.
2. **Reuse/redistribution decision:** **none approved**. Any future adoption requires a new component manifest, exact transitive dependency/license/NOTICE mapping, attribution bundle, vulnerability review, maintenance decision, and independently reviewable compatibility tests for the concrete files being used.

**R003 disposition:** the rights gate is complete as a decision and remains negative for code reuse. The appropriate action is to merge only the amended documentation record, keep every candidate in **LINK/SPEC ONLY** or **HOLD** status, and close the stale predecessor PR #161 as superseded. No candidate is adopted, and no license metadata is treated as permission to redistribute.



---

## R004 exact-revision upstream security catalog

**Issue:** [#39](https://github.com/Footloose9/hyperfabric-evolution/issues/39)

**Evidence cutoff:** 2026-12-22 (America/New_York)

**Scope:** public-source research only; no dependency, vendoring, installation, signing, wallet, deployment, or scheduler change

**Classification:** `RESEARCH_DOC_ONLY`

This addendum records public upstream capabilities that may inform Hyperfabric's shared
technical contracts, deterministic execution, and cryptographic-security research. It is
an evidence index, not an approval to import code or adopt an external runtime.

Each entry is pinned to an exact public commit. Repository identity, the observed root
license file, and the public README at that commit were inspected through GitHub. A root
license observation is not a complete component-license or dependency review. Therefore
all code reuse remains **HOLD** unless a later review resolves the full rights and
maintenance gate.

### Pinned observations

| Candidate | Exact public revision | Observable role relevant to Hyperfabric | Rights evidence at that revision | Current disposition |
| --- | --- | --- | --- | --- |
| [C2SP Wycheproof](https://github.com/C2SP/wycheproof/tree/cb2308fa39a7451e03405ef4796d62dc9924d82d) | `cb2308fa39a7451e03405ef4796d62dc9924d82d` | Community-maintained JSON cryptographic test vectors for exercising valid and invalid inputs against a library API. | [LICENSE](https://github.com/C2SP/wycheproof/blob/cb2308fa39a7451e03405ef4796d62dc9924d82d/LICENSE), blob `7a4a3ea2424c09fbe48d455aed1eaa94d9124835`; Apache-2.0 text observed. | **PREFER LINK/REFERENCE.** No vectors copied here. |
| [Sigstore Cosign](https://github.com/sigstore/cosign/tree/f3f035b91096657a55e06b250a0c60218b92c76d) | `f3f035b91096657a55e06b250a0c60218b92c76d` | Artifact signing and verification concepts for OCI and related artifacts; useful for comparing identity, signature, and provenance contracts. | [LICENSE](https://github.com/sigstore/cosign/blob/f3f035b91096657a55e06b250a0c60218b92c76d/LICENSE), blob `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`; Apache-2.0 text observed. Root `NOTICE` was not found. | **HOLD FOR CODE.** Reference semantics only until component/dependency obligations and the trust boundary are reviewed. |
| [python-tuf](https://github.com/theupdateframework/python-tuf/tree/ce26d244cc94e419ab758740064227daa7a918fb) | `ce26d244cc94e419ab758740064227daa7a918fb` | TUF metadata and secure-update framework; relevant to deterministic retrieval, freshness, threshold authorization, and rollback resistance. | [LICENSE](https://github.com/theupdateframework/python-tuf/blob/ce26d244cc94e419ab758740064227daa7a918fb/LICENSE), blob `91e18a62b67551a4d427e2eaee0d33dcab94e141`; Apache-2.0 text observed. Root `NOTICE` was not found. | **PREFER SPECIFICATION LINK.** No update client, key, or network path is introduced. |
| [in-toto](https://github.com/in-toto/in-toto/tree/e352b43ad7cb8915d84c36d791aa61346152a0a3) | `e352b43ad7cb8915d84c36d791aa61346152a0a3` | Layout, functionary, link-metadata, and verification concepts for supply-chain evidence. | [LICENSE](https://github.com/in-toto/in-toto/blob/e352b43ad7cb8915d84c36d791aa61346152a0a3/LICENSE), blob `963ee949e8e1083f7f12e685160267cae23a5ffa`; Apache-2.0 grant observed. Root `NOTICE` was not found. | **PREFER SPECIFICATION LINK.** No attestation signer is created. |
| [OpenSSF Scorecard](https://github.com/ossf/scorecard/tree/c138c5e688a98b67da39a3bbd54c3289513d4f95) | `c138c5e688a98b67da39a3bbd54c3289513d4f95` | Repository-security posture checks and observable risk signals; useful as an external evidence source, not as a correctness proof. | [LICENSE](https://github.com/ossf/scorecard/blob/c138c5e688a98b67da39a3bbd54c3289513d4f95/LICENSE), blob `18f7f43fde86f7ef648559da1e3b2ba46c167f90`; Apache-2.0 text observed. Root `NOTICE` was not found. | **PREFER EXTERNAL OBSERVATION.** A score cannot establish authority, cryptographic currentness, or runtime safety. |
| [OSV-Scanner](https://github.com/google/osv-scanner/tree/1ee9155198d8701459969e99cf07c9520a7f2111) | `1ee9155198d8701459969e99cf07c9520a7f2111` | Dependency-to-vulnerability matching through OSV data and scanner interfaces. | [LICENSE](https://github.com/google/osv-scanner/blob/1ee9155198d8701459969e99cf07c9520a7f2111/LICENSE), blob `d645695673349e3947e8e5ae42332d0ac3164cd7`; Apache-2.0 text observed. Root `NOTICE` was not found. | **PREFER REPORT/LINK.** No scanner installation or automatic vulnerability assertion is authorized. |
| [Gitleaks](https://github.com/gitleaks/gitleaks/tree/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c) | `5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c` | Secret-pattern scanning for repository material. | [LICENSE](https://github.com/gitleaks/gitleaks/blob/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c/LICENSE), blob `3c270b36c539ca8fbc4cc1017d3cbb7be1e44bbc`; MIT text observed. Root `NOTICE` was not found. | **HOLD.** The pinned README states the project is feature-complete and future work is security patches; maintenance needs review. |
| [Syft](https://github.com/anchore/syft/tree/ce24ad3ac1e0b91f355d244b00e66d25d6b2c866) | `ce24ad3ac1e0b91f355d244b00e66d25d6b2c866` | SBOM generation from images, filesystems, and archives; relevant to reproducible dependency evidence. | [LICENSE](https://github.com/anchore/syft/blob/ce24ad3ac1e0b91f355d244b00e66d25d6b2c866/LICENSE), blob `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`; Apache-2.0 text observed. Root `NOTICE` was not found. | **HOLD FOR CODE.** Component and ecosystem license aggregation requires separate review. |
| [SLSA GitHub Generator](https://github.com/slsa-framework/slsa-github-generator/tree/0e6b7f6378de8afbc8b31f7f6f820efc6d186552) | `0e6b7f6378de8afbc8b31f7f6f820efc6d186552` | Historical GitHub provenance-generation workflow; useful for provenance shapes and migration boundaries. | [LICENSE](https://github.com/slsa-framework/slsa-github-generator/blob/0e6b7f6378de8afbc8b31f7f6f820efc6d186552/LICENSE), blob `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`; Apache-2.0 text observed. Root `NOTICE` was not found. | **HOLD / DO NOT ADOPT.** The pinned README states the project is archived and recommends newer GitHub paths. |
| [libsodium](https://github.com/jedisct1/libsodium/tree/0057d1cf87ef9249f609819e87d721abf12a438a) | `0057d1cf87ef9249f609819e87d721abf12a438a` | Cryptographic primitive library, recorded as a comparison point for narrowly scoped primitive contracts. | [LICENSE](https://github.com/jedisct1/libsodium/blob/0057d1cf87ef9249f609819e87d721abf12a438a/LICENSE), blob `95c22fbadfa457cd7898ebe96aaa05147589b655`; ISC text observed. | **REFERENCE ONLY.** No primitive is imported or connected to a signing path. |
| [libsecp256k1](https://github.com/bitcoin-core/secp256k1/tree/813a75ea98aa5fde3956951114bdab0000e7d66d) | `813a75ea98aa5fde3956951114bdab0000e7d66d` | Secp256k1 ECDSA and optional Schnorr library; its README warns that non-Bitcoin usage needs separate fit and interface review. | [COPYING](https://github.com/bitcoin-core/secp256k1/blob/813a75ea98aa5fde3956951114bdab0000e7d66d/COPYING), blob `4522a5990e2823f2be0db7efcbc4fca139c08025`; MIT grant observed. | **REFERENCE ONLY / HOLD FOR CODE.** Shared curves do not establish shared network or application semantics. |

### Evidence interpretation

These observations establish potentially useful public contracts or evidence shapes:

- valid and invalid cryptographic vectors can be deterministic test inputs;
- signatures, attestations, update metadata, and SBOMs are different evidence classes;
- repository posture and vulnerability scans are observations, not authority;
- an archived provenance generator is not equivalent to its recommended successor;
- shared cryptographic primitives do not establish shared network or application semantics.

They do **not** establish that any upstream is safe for Hyperfabric's workload, that any
artifact or signer is genuine, that a root license covers every transitive component, or
that a passing score/scan certifies deterministic execution.

### Fabricated-only negative controls

Any later executable qualification must use fabricated or independently licensed fixtures
and preserve these controls as failures or indeterminate results:

| Control | Expected result |
| --- | --- |
| Digest differs from the recorded subject | Reject; never silently substitute the artifact. |
| Signature is valid for a different subject | Reject subject binding. |
| Required provenance is absent | Indeterminate/reject; do not infer build origin. |
| Signer identity is absent, ambiguous, or outside the allow-list | Reject authorization; do not infer identity from a name. |
| Update metadata is stale, expired, rolled back, or below threshold | Reject freshness/authorization. |
| Network, chain, or domain binding is wrong or missing | Reject semantic equivalence. |
| Malformed key, signature, vector, or metadata field | Reject deterministically without weaker fallback. |
| A benign alternative explains an anomaly signal | Preserve as unresolved; do not label a person or system malicious. |

These are test-design requirements only. This addendum does not create keys, contact an
external signer, query a wallet, submit a transaction, or invoke a background service.

### Qualification checklist before any reuse

1. Re-fetch the exact tag or commit and record the artifact SHA.
2. Inspect root and per-directory licenses, NOTICE files, copyright notices, and transitive
   dependency obligations.
3. Compare the proposed interface with Hyperfabric's public-only data model and authority
   boundary; reject ambiguous identity or network joins.
4. Define deterministic positive, negative, missing-source, wrong-domain, and benign-
   alternative fixtures before implementation.
5. Bound network access, data volume, rate limits, CPU/RAM/disk cost, and failure behavior.
6. Review advisories, release/provenance model, maintainer status, and update path.
7. Prefer an upstream issue or thin interoperable contract over a fork or vendored copy.
8. Record the owner, review interval, rollback path, and exact consumers.
9. Keep `HOLD` when any gate is unresolved; do not convert uncertainty into approval.

**R004 disposition:** durable public-source catalog appended; no dependency, code, vector,
key, signer, wallet, or runtime adoption. The next qualified action should be selected
from a demonstrated Hyperfabric requirement and remain a separate, small reviewable change.

---

## R005 current-head revalidation

Observation date: 2026-12-27 UTC. This addendum preserves the earlier R001-R004 records and adds a current-head revalidation. It remains documentation/reference only: no upstream code, package, vector, key, credential, network client, signer, wallet path, service, scheduler, or deployment behavior was imported or executed.

The current-head values below were obtained from the public GitHub repository object, the first commit on the repository's default branch, and the exact root LICENSE path. The exact root NOTICE path was not returned in this bounded scan for these entries. That is not evidence that transitive dependencies or generated artifacts have no notices. No code-reuse or redistribution decision is made here.

| Candidate | Default branch and observed head | Rights observation | Maintenance observation | Current decision |
|---|---|---|---|---|
| [C2SP/Wycheproof](https://github.com/C2SP/wycheproof) | main; [cb2308fa39a7451e03405ef4796d62dc9924d82d](https://github.com/C2SP/wycheproof/commit/cb2308fa39a7451e03405ef4796d62dc9924d82d); 2026-12-14 | GitHub metadata Apache-2.0; [root LICENSE](https://github.com/C2SP/wycheproof/blob/cb2308fa39a7451e03405ef4796d62dc9924d82d/LICENSE) is Apache 2.0 | Active at the observation; latest commit updated the Go toolchain | PENDING; link/specification for fabricated offline crypto negative controls |
| [sigstore/cosign](https://github.com/sigstore/cosign) | main; [f3f035b91096657a55e06b250a0c60218b92c76d](https://github.com/sigstore/cosign/commit/f3f035b91096657a55e06b250a0c60218b92c76d); 2026-12-21 | GitHub metadata Apache-2.0; [root LICENSE](https://github.com/sigstore/cosign/blob/f3f035b91096657a55e06b250a0c60218b92c76d/LICENSE) is Apache 2.0 | Active at the observation; dependency maintenance commits present | PENDING; link/specification for artifact identity and provenance boundaries |
| [slsa-framework/slsa-github-generator](https://github.com/slsa-framework/slsa-github-generator) | main; [0e6b7f6378de8afbc8b31f7f6f820efc6d186552](https://github.com/slsa-framework/slsa-github-generator/commit/0e6b7f6378de8afbc8b31f7f6f820efc6d186552); 2026-12-02 | GitHub metadata Apache-2.0; [root LICENSE](https://github.com/slsa-framework/slsa-github-generator/blob/0e6b7f6378de8afbc8b31f7f6f820efc6d186552/LICENSE) is Apache 2.0 | Repository is archived; current compatibility cannot be assumed | HOLD; historical comparison only |
| [theupdateframework/python-tuf](https://github.com/theupdateframework/python-tuf) | develop; [ce26d244cc94e419ab758740064227daa7a918fb](https://github.com/theupdateframework/python-tuf/commit/ce26d244cc94e419ab758740064227daa7a918fb); 2026-12-16 | GitHub metadata Apache-2.0; [root LICENSE](https://github.com/theupdateframework/python-tuf/blob/ce26d244cc94e419ab758740064227daa7a918fb/LICENSE) is Apache 2.0 | Active at the observation; default branch is develop, not main | PENDING; link/specification for offline metadata and rollback fixtures |
| [in-toto/in-toto](https://github.com/in-toto/in-toto) | develop; [e352b43ad7cb8915d84c36d791aa61346152a0a3](https://github.com/in-toto/in-toto/commit/e352b43ad7cb8915d84c36d791aa61346152a0a3); 2026-08-27 | GitHub metadata reports NOASSERTION; [root LICENSE](https://github.com/in-toto/in-toto/blob/e352b43ad7cb8915d84c36d791aa61346152a0a3/LICENSE) contains Apache 2.0 terms. This discrepancy remains unresolved. | Active, but no newer default-branch commit was observed in this snapshot | HOLD; resolve component and transitive rights before reuse |
| [ossf/scorecard](https://github.com/ossf/scorecard) | main; [c8e32a17617919167120268f1f362f735c521cb3](https://github.com/ossf/scorecard/commit/c8e32a17617919167120268f1f362f735c521cb3); 2026-12-27 | GitHub metadata Apache-2.0; [root LICENSE](https://github.com/ossf/scorecard/blob/c8e32a17617919167120268f1f362f735c521cb3/LICENSE) is Apache 2.0 | Active at the observation; same-day maintenance commit observed | PENDING; external checklist/reference only, never a security certification |
| [google/osv-scanner](https://github.com/google/osv-scanner) | main; [39c075afd740cfff8a573a85e51547500e22147d](https://github.com/google/osv-scanner/commit/39c075afd740cfff8a573a85e51547500e22147d); 2026-12-23 | GitHub metadata Apache-2.0; [root LICENSE](https://github.com/google/osv-scanner/blob/39c075afd740cfff8a573a85e51547500e22147d/LICENSE) is Apache 2.0 | Active at the observation | PENDING; offline vulnerability-record matching reference only |
| [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) | master; [5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c](https://github.com/gitleaks/gitleaks/commit/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c); 2026-10-23 | GitHub metadata MIT; [root LICENSE](https://github.com/gitleaks/gitleaks/blob/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c/LICENSE) is MIT | Active, but the observed head predates this snapshot | PENDING; synthetic secret-pattern negative controls only |
| [anchore/syft](https://github.com/anchore/syft) | main; [34cc8f92b7eaca8d4c4fee1bb5245ea4445c549f](https://github.com/anchore/syft/commit/34cc8f92b7eaca8d4c4fee1bb5245ea4445c549f); 2026-12-25 | GitHub metadata Apache-2.0; [root LICENSE](https://github.com/anchore/syft/blob/34cc8f92b7eaca8d4c4fee1bb5245ea4445c549f/LICENSE) is Apache 2.0 | Active at the observation; dependency maintenance commit observed | PENDING; SBOM schema/reference only, not license clearance |

### Current disposition

The current-head revalidation changes no adoption status:

- SLSA GitHub Generator remains HOLD because it is archived.
- in-toto remains HOLD because GitHub metadata reports NOASSERTION despite Apache terms in the root LICENSE; that is a rights discrepancy, not permission.
- The other seven candidates remain PENDING. PENDING means “requires a named future review,” not approval.
- The exact source, component, transitive-license, notice, security-advisory, and maintenance gates remain separate.
- A signature, attestation, score, SBOM, scan, or test-vector result remains evidence of only the property it actually measures. None creates execution authority or proves safety.

The next permitted step is a separate, narrow qualification of one concrete public interface or fabricated fixture family with exact source files, rights mapping, failure behavior, and independently reviewable tests. No dependency or source import is part of this revalidation.

---

## R006 current-head revalidation — eleven public candidates

**Observation date:** 2026-12-28  
**Classification:** RESEARCH_DOC_ONLY  
**Scope:** public-source comparison only. No upstream code, package, vector, key, credential, signing operation, wallet operation, network client, or deployment behavior was imported or executed.

This section records the current default-branch head observed through the public GitHub API, the root license/copying file at that exact commit, and the public README. The source links are exact and reproducible. Repository metadata is a discovery signal, not complete legal clearance. All candidates remain PENDING or HOLD; none is adopted.

| Candidate | Exact current-head source and rights evidence | Observed purpose and maintenance boundary | Current disposition |
| --- | --- | --- | --- |
| C2SP/Wycheproof | [main @ cb2308fa](https://github.com/C2SP/wycheproof/tree/cb2308fa39a7451e03405ef4796d62dc9924d82d) · [LICENSE](https://github.com/C2SP/wycheproof/blob/cb2308fa39a7451e03405ef4796d62dc9924d82d/LICENSE) states Apache-2.0; GitHub metadata agrees. | JSON cryptographic test vectors and schemas for exercising implementation behavior against known attacks, specification inconsistencies, and bugs. A vector result is limited to the selected API, harness, algorithm, and covered cases. | PENDING; reference/link or fabricated offline fixture only. Verify vector/schema pairing and redistribution terms before copying anything. |
| Sigstore/Cosign | [main @ f3f035b9](https://github.com/sigstore/cosign/tree/f3f035b91096657a55e06b250a0c60218b92c76d) · [LICENSE](https://github.com/sigstore/cosign/blob/f3f035b91096657a55e06b250a0c60218b92c76d/LICENSE) states Apache-2.0; GitHub metadata agrees. | Artifact signing and verification for OCI and other artifacts, including keyless and KMS modes. Signature validity does not establish artifact safety, source honesty, or project approval. | PENDING; compare identity, issuer, artifact-binding, and failure semantics only. No signer, trust root, or key path is introduced. |
| SLSA GitHub Generator | [main @ 0e6b7f63](https://github.com/slsa-framework/slsa-github-generator/tree/0e6b7f6378de8afbc8b31f7f6f820efc6d186552) · [LICENSE](https://github.com/slsa-framework/slsa-github-generator/blob/0e6b7f6378de8afbc8b31f7f6f820efc6d186552/LICENSE) states Apache-2.0; GitHub metadata agrees. | The exact README says the project is archived and recommends GitHub artifact attestations, SLSA verifier/attester, and SLSA actions. | HOLD; historical comparison only. Do not create new workflow dependence on this archived repository. |
| in-toto/in-toto | [develop @ e352b43a](https://github.com/in-toto/in-toto/tree/e352b43ad7cb8915d84c36d791aa61346152a0a3) · [LICENSE](https://github.com/in-toto/in-toto/blob/e352b43ad7cb8915d84c36d791aa61346152a0a3/LICENSE) contains Apache-2.0 terms, while GitHub metadata reports NOASSERTION. | Layout and signed link metadata describe expected supply-chain steps, authorized functionaries, and verifiable evidence. | HOLD; the metadata/file discrepancy is unresolved rights evidence. Verify exact package contents, notices, dependencies, and signing failure behavior before reuse. |
| python-tuf | [develop @ ce26d244](https://github.com/theupdateframework/python-tuf/tree/ce26d244cc94e419ab758740064227daa7a918fb) · [LICENSE](https://github.com/theupdateframework/python-tuf/blob/ce26d244cc94e419ab758740064227daa7a918fb/LICENSE) states Apache-2.0; GitHub metadata agrees. | Python reference implementation for TUF secure content delivery and update metadata, including freshness, rollback, delegation, and threshold concepts. | PENDING; study through fabricated offline metadata cases. No updater, trust root, key material, or network fetch is introduced. |
| OpenSSF Scorecard | [main @ c8e32a17](https://github.com/ossf/scorecard/tree/c8e32a17617919167120268f1f362f735c521cb3) · [LICENSE](https://github.com/ossf/scorecard/blob/c8e32a17617919167120268f1f362f735c521cb3/LICENSE) states Apache-2.0; GitHub metadata agrees. | Public repository-security checks and reporting. A score is an observation about selected checks, not a merge, rights, identity, or security verdict. | PENDING; external comparison only. Verify check definitions, data freshness, and reproducibility for the exact subject commit. |
| Google OSV-Scanner | [main @ 39c075af](https://github.com/google/osv-scanner/tree/39c075afd740cfff8a573a85e51547500e22147d) · [LICENSE](https://github.com/google/osv-scanner/blob/39c075afd740cfff8a573a85e51547500e22147d/LICENSE) states Apache-2.0; GitHub metadata agrees. | Dependency/container vulnerability matching through OSV and OSV-Scalibr. Results depend on package identification, database coverage, version resolution, and availability. | PENDING; optional bounded read-only report only. A clean scan does not prove absence of vulnerabilities or authorize a release. |
| Gitleaks | [master @ 5f6ec56c](https://github.com/gitleaks/gitleaks/tree/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c) · [LICENSE](https://github.com/gitleaks/gitleaks/blob/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c/LICENSE) states MIT; GitHub metadata agrees. | Secret-pattern scanning; the exact README says the project is feature-complete and future releases are intended to be security patches, with Betterleaks named as the author's future focus. | PENDING / maintenance gate. Any later evaluation must use synthetic fixtures and preserve false-positive/false-negative limits. |
| Anchore Syft | [main @ 34cc8f92](https://github.com/anchore/syft/tree/34cc8f92b7eaca8d4c4fee1bb5245ea4445c549f) · [LICENSE](https://github.com/anchore/syft/blob/34cc8f92b7eaca8d4c4fee1bb5245ea4445c549f/LICENSE) states Apache-2.0; GitHub metadata agrees. | Generates SBOMs from container images and filesystems. An SBOM is an inventory observation, not an attestation of trust, safety, or complete licensing. | PENDING; compare schema/output against a synthetic inventory only. Verify generated-document and ecosystem terms before reuse. |
| Jedisct1/libsodium | [master @ 0057d1cf](https://github.com/jedisct1/libsodium/tree/0057d1cf87ef9249f609819e87d721abf12a438a) · [LICENSE](https://github.com/jedisct1/libsodium/blob/0057d1cf87ef9249f609819e87d721abf12a438a) contains ISC terms, while GitHub metadata reports NOASSERTION. | Portable cryptographic library for encryption, signatures, password hashing, and related primitives. | HOLD; high-risk rights and integration review. Root license text narrows the question but does not clear packages, components, build choices, or intended API use. |
| Bitcoin Core libsecp256k1 | [master @ b67248f3](https://github.com/bitcoin-core/secp256k1/tree/b67248f3fac5914eb4d8c065824a4752bcdf14fc) · [COPYING](https://github.com/bitcoin-core/secp256k1/blob/b67248f3fac5914eb4d8c065824a4752bcdf14fc/COPYING) states MIT; GitHub metadata agrees. | High-performance secp256k1 library; its README expressly warns that non-Bitcoin use may be less tested or less carefully designed. | HOLD for code; reference semantics only. No wallet, signing, key, or execution path is proposed. |

### R006 conclusions

- The eleven exact source heads above are reproducible public observations, not adoption decisions.
- The two NOASSERTION discrepancies are preserved as unresolved rights evidence rather than normalized into permission.
- The SLSA GitHub Generator is archived; its recommended successors require their own review and are not automatically substituted.
- Test vectors, signatures, attestations, update metadata, SBOMs, vulnerability scans, secret scans, repository scores, and primitive libraries measure different properties. None alone proves source honesty, artifact safety, complete rights, human identity, or execution authority.
- The next permitted action is a small fabricated fixture for one concrete requirement, with exact source/rights mapping and negative behavior. No package import, dependency change, workflow change, signer, wallet, network client, or deployment is part of R006.
