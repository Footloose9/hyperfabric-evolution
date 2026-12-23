# Sigstore Cosign v3.1.7 release-artifact rights review (R004)

**Status:** source-only release-artifact review recorded; the Hyperfabric candidate remains **PENDING**.  
**Observed:** 2026-12-23 UTC  
**Candidate:** sigstore-cosign from the R002 AI upstream supplement  
**Review boundary:** public GitHub metadata and source files only. No binary, package, source archive, installation, execution, dependency resolution, or runtime adoption was performed.

## Decision

Cosign remains a LINK_SPEC candidate only. The review establishes useful release and root-license provenance, but it does **not** clear component-license, distribution-notice, transitive-rights, security, compatibility, or resource gates.

No Cosign code, release artifact, dependency, key, service, credential, or background process was added to Hyperfabric Evolution.

## Exact upstream identity

| Field | Observed value |
| --- | --- |
| Repository | [sigstore/cosign](https://github.com/sigstore/cosign) |
| Release | [v3.1.7](https://github.com/sigstore/cosign/releases/tag/v3.1.7) |
| Release ID | 486746755 |
| Release state | immutable; published 2026-12-17T18:32:50Z |
| Annotated tag object | f45ba0e796bc66c5674e7195a099ec9cde2dae3a |
| Tagged commit | b885999ed48e497e2d8992e9bb89a3b69eedf687 |
| Tag verification | GitHub API reports verified=true, reason valid; no independent signature re-verification was performed |
| Release purpose | ECDSA P-384 support, with related Sigstore/Rekor verification changes described in the release notes |

The release metadata reports 83 uploaded assets. The following asset metadata was recorded without downloading or executing the artifacts:

| Asset | Size | GitHub-reported SHA-256 |
| --- | ---: | --- |
| cosign-linux-amd64 | 147,611,357 bytes | 51c91de4d1a42872db0067b48518175e8cb08f6c1d53c21bdc8cb1c552f53afe |
| cosign-linux-amd64.sigstore.json | 6,228 bytes | 4780d395b5365d9ce41aab3ffea7d6047ff6d6ff965c8cf5d986076685b3ad44 |
| cosign-linux-amd64_3.1.7_linux_amd64.sbom.json | 442,898 bytes | 3e66ad087f423164061ff03f85284591c7594ab2f5b610661f84fd111e2fc469 |
| cosign_checksums.txt | 3,908 bytes | a993a0ba9c9b2a0dbf20eef97d5a1cd29b969e606c9ba6488ba568025b553a61 |
| cosign_checksums.txt.sigstore.json | 6,373 bytes | 84315d6d9be1da6265460937f8c72dbc53f8dae18295859848015999bb3d0fd3 |
| release-cosign.pub | 178 bytes | f4cea466e5e887a45da5031757fa1d32655d83420639dc1758749b744179f126 |

The presence of a .sigstore.json bundle, checksum file, SBOM, and public release key is an observed release-layout fact. Their contents, subject identities, certificate chains, transparency-log entries, SBOM completeness, and cryptographic relationships were not independently verified in this review.

## Source and license observations

The following files were read at the exact v3.1.7 tag:

| Path | Blob |
| --- | --- |
| LICENSE | 261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64 |
| COPYRIGHT.txt | 7a01c84986423e740cae3be6db386f27a0347a25 |
| go.mod | 65bc9d3a3004bfb777225f63a56bb16ec275ed29 |
| go.sum | c438d4bdab3ffc537878ed61577ee7a4fef9ffdb |
| README.md | 293d76bc813a579636e1030575ce604959b17615 |

The tag-root directory listing contains LICENSE, COPYRIGHT.txt, go.mod, go.sum, and README.md, but no root NOTICE file. That is only a root-listing observation; it does not establish that no dependency, package, container, installer, or release distribution carries additional notices.

The observed root license is Apache License 2.0. In practical terms for any future redistribution or derivative work, the license requires preserving the license and applicable copyright, patent, trademark, and attribution notices, marking modified files, and preserving readable NOTICE attributions if the distributed Work includes a NOTICE file. Apache 2.0 does not itself grant permission to use project trademarks beyond reasonable description of origin. These are observations about the upstream root license, not a completed rights opinion for the full release.

## Dependency and distribution scope

go.mod identifies module github.com/sigstore/cosign/v3, requires Go 1.27.3, contains 60 direct requirements, and contains a separate indirect-requirement block. The direct set spans, among other areas:

- Sigstore, Rekor, Rekor Tiles, in-toto, TUF, transparency, and timestamp components;
- OCI/container registries and multiple cloud credential/KMS providers;
- AWS, Azure, Google, Kubernetes, PKCS#11, SPIFFE and related identity/security libraries;
- policy, serialization, CLI, and API client libraries.

go.sum provides Go module integrity entries; it is not a substitute for component license, notice, security, or redistribution review. The root Apache-2.0 observation cannot be propagated automatically to those separately authored components.

## Gates not cleared

The following remain unresolved and deliberately keep the candidate PENDING:

1. Component-level license and attribution review for the direct requirements.
2. Transitive dependency license and notice review.
3. Release/package/container distribution notices and any generated or bundled third-party attribution.
4. Independent parsing and verification of the selected checksum, Sigstore bundle, SBOM, and release-key relationships.
5. Security/advisory review for the exact release and its dependency graph.
6. Compatibility and resource-budget review for Hyperfabric's public, deterministic, read-only scope.
7. A bounded negative-control design showing that wrong digests, identities, issuers, stale transparency data, missing provenance, and incomplete SBOM data remain rejected or explicitly unknown.

## Appropriate destination

The evidence belongs in Hyperfabric's public upstream-governance record as a dated rights review. It does not justify importing Cosign, adding a Go dependency, adding a service, storing a key, or making a cryptographic-adoption claim.

The candidate record therefore remains:

- decision_status: PENDING
- proposed_mechanism: LINK_SPEC
- import_or_runtime_action: NONE
- rights_resolution: INCOMPLETE_NOT_CLEARED

## Next gate

If the maintainers choose to continue, the next bounded step is a text-only review of the selected release's checksum/SBOM/signature metadata and then a separately pinned component/transitive-rights matrix. That work must preserve the no-install/no-execution boundary and must not promote the candidate unless the evidence explicitly clears the necessary gates.
