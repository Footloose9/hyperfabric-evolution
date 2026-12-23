# Cosign provenance-core component rights matrix (R006)

**Status:** exact-source component matrix recorded; the Cosign candidate remains **PENDING**.  
**Observed:** 2026-12-23 UTC  
**Scope:** nine high-leverage direct provenance components from Cosign v3.1.7 go.mod  
**Boundary:** public GitHub refs, exact tagged commits, root license/notice files, and root go.mod metadata only. No package installation, dependency resolution, compilation, execution, service startup, or runtime adoption occurred.

## Purpose

R004 established Cosign's Apache-2.0 root license and broad dependency scope. R005 parsed the release SBOM and found 259 packages, with 258 declared licenses marked NOASSERTION. This matrix begins the component-level gate for the provenance core instead of treating Cosign's root license as a license for its dependencies.

The matrix records exact source identity and root-file observations. It is not a completed legal review, a transitive-rights clearance, or an independent signature-verification result.

## Exact component observations

| Component | Version | Tagged commit | Root license | Root NOTICE | Tag metadata |
| --- | --- | --- | --- | --- | --- |
| sigstore-go | v1.4.2 | f1f5c2e63eec509dfe6360b822e382352f2eb59b | Apache-2.0 | not present in root listing | lightweight ref; no tag-signature metadata |
| sigstore | v1.11.4 | 7ad6530c37d9ee23993421420cbcca659ecc9d45 | Apache-2.0 | not present in root listing | annotated tag; GitHub reports unsigned |
| rekor | v1.6.6 | 441aff9a872df6204ebf5fa905ee440bad0fcfee | Apache-2.0 | not present in root listing | annotated tag; GitHub reports unsigned |
| rekor-tiles/v2 | v2.4.11 | cd757451195c1c9b67fc716e6e71905ceb939145 | Apache-2.0 | not present in root listing | annotated tag; GitHub reports unsigned |
| in-toto/attestation | v1.2.0 | df02077bf97218a8860a5c534eff1f1381f56984 | Apache-2.0 | not present in root listing | lightweight ref; no tag-signature metadata |
| in-toto-golang | v0.11.0 | 36d782ffb2ca3adbffcdce1fd971c23319dd4469 | Apache-2.0 | not present in root listing | annotated tag; GitHub reports valid PGP |
| go-tuf/v2 | v2.6.0 | 04f3122f8e27b8a2f73c521c6f3ae2282a7c043a | Apache-2.0 | present | lightweight ref; no tag-signature metadata |
| go-securesystemslib | v0.11.1 | 662f0f738ddc65cf9543c3e90114bd6d95a7e361 | MIT | not present in root listing | annotated tag; GitHub reports valid PGP |
| timestamp-authority/v2 | v2.2.2 | d520dd5c62f43b82e13f8bd4030a4ffecc1296a7 | Apache-2.0 | not present in root listing | annotated tag; GitHub reports unsigned |

The tag-verification phrases above are limited to GitHub API observations. A lightweight tag ref does not expose an annotated tag signature in the inspected endpoint. A GitHub-reported valid signature is not independent cryptographic verification.

## Root-file hashes

| Component | LICENSE blob | NOTICE blob | COPYRIGHT blob | go.mod blob |
| --- | --- | --- | --- | --- |
| sigstore-go | 261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64 | — | 406ee260604fa2affeeef005e3fd806192bbccba | be18cf1bfc4249dfa2e918733ca6c8185186d64a |
| sigstore | d645695673349e3947e8e5ae42332d0ac3164cd7 | — | 7a01c84986423e740cae3be6db386f27a0347a25 | 1a9f4f1b05a71638cce94452c1c35ef01a8049eb |
| rekor | d645695673349e3947e8e5ae42332d0ac3164cd7 | — | 7a01c84986423e740cae3be6db386f27a0347a25 | 19481a551cbcf5422939705591e62a1e89dfb300 |
| rekor-tiles/v2 | 261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64 | — | 8bb896e7f90438122c7070680c43478732a93caa | 07f4197cff89c4ba757c8ec2265ba2d4e38c13ab |
| in-toto/attestation | 702a3365c0666d8dd0658820ebaa157e7c2f5c27 | — | — | fd986ee96de96046a4cda0734d3308fda3d0bbe6 |
| in-toto-golang | 963ee949e8e1083f7f12e685160267cae23a5ffa | — | — | 700a1b4259d1372545e44a717efb986a32ff607f |
| go-tuf/v2 | 85541be2e1b0499b2a6c30b745bc656a877d8b8f | 09005219963b2e486803bebc7e2df4618892bbdf | — | 0422c71866c71fcf70f3686893803daf56ae29d6 |
| go-securesystemslib | e51324f9b5b4d1ca99d9e19783806946c74593be | — | — | cb3e3e0883726f20c152207ecaeec60d388aa646 |
| timestamp-authority/v2 | f49a4e16e68b128803cc2dcea614603632b04eac | — | 5f2c003d6d169bf7351c8368da9172aa978e5e21 | 4f4b0df2d2b934a62809b27d802c7189eb864458 |

The absence of a root NOTICE in this table means only that the exact tag-root listing did not expose one. It does not establish that source subdirectories, generated distributions, containers, package managers, or transitive dependencies carry no notices.

## Rights findings

- Eight components show an Apache-2.0 root license; go-securesystemslib shows an MIT root license.
- go-tuf/v2 includes a root NOTICE file and therefore creates an explicit attribution-preservation question for any future distribution containing that Work.
- The matrix does not inspect every component's source headers, embedded notices, dependency graph, package distribution, or LicenseRef resolution.
- The tag-signature observations are provenance metadata, not a trust decision.
- No component is admitted, imported, installed, or executed by this record.

## Qualification result

The Cosign candidate remains:

- decision_status: PENDING
- proposed_mechanism: LINK_SPEC
- import_or_runtime_action: NONE
- rights_resolution: INCOMPLETE_NOT_CLEARED

The next bounded gate is to expand this matrix from the nine provenance-core direct components to the exact direct and transitive package records implicated by the 259-package SBOM, prioritizing packages with NOASSERTION, LicenseRef, mixed expressions, or distribution notices.
