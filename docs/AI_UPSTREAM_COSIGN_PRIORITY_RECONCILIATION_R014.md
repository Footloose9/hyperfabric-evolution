# Cosign SPDX priority reconciliation — R014

**Repository:** `Footloose9/hyperfabric-evolution`  
**Review date:** 2026-12-23 UTC  
**Parent:** [R007](AI_UPSTREAM_COSIGN_SBOM_PRIORITY_R007.md)  
**Machine-readable record:** [ai_upstream_cosign_priority_reconciliation_r014.json](ai_upstream_cosign_priority_reconciliation_r014.json)

## Result

R014 reconciles all twelve packages in the R007 priority list against the source-review records completed in R006 and R008-R013. Every package now has an exact source/commit record and root-license observation. None is cleared for adoption.

All twelve package records remain `PENDING` with `LINK_SPEC`, `NONE`, and `INCOMPLETE_NOT_CLEARED`. The Cosign candidate remains pending as well.

## Complete crosswalk

The source of priority, version, SBOM license fields and triage score is the R007 record. The review column links the exact source/root-rights record.

| Rank | Package | Version | Triage score | Evidence | Root license observed | Disposition |
| ---: | --- | --- | ---: | --- | --- | --- |
| 1 | `github.com/cyberphone/json-canonicalization` | `v0.0.0-20241213102144-19d51d7fe467` | 19 | R008 | Apache-2.0 | PENDING |
| 2 | `github.com/google/go-github/v88` | `v88.0.0` | 19 | R008 | BSD-3-Clause | PENDING |
| 3 | `github.com/open-policy-agent/opa` | `v1.20.2` | 19 | R009 | Apache-2.0 | PENDING |
| 4 | `github.com/sigstore/rekor-tiles/v2` | `v2.4.11` | 19 | R009 | Apache-2.0 | PENDING |
| 5 | `github.com/theupdateframework/go-tuf/v2` | `v2.6.0` | 19 | R006 | Apache-2.0 | PENDING |
| 6 | `gitlab.com/gitlab-org/api/client-go/v3` | `v3.13.0` | 19 | R010 | Apache-2.0 | PENDING |
| 7 | `github.com/go-jose/go-jose/v4` | `v4.1.9` | 16 | R010 | Apache-2.0 | PENDING |
| 8 | `github.com/go-openapi/runtime` | `v0.33.6` | 16 | R011 | Apache-2.0 | PENDING |
| 9 | `github.com/sigstore/rekor` | `v1.6.6` | 16 | R011 | Apache-2.0 | PENDING |
| 10 | `k8s.io/apimachinery` | `v0.36.2` | 16 | R012 | Apache-2.0 | PENDING |
| 11 | `k8s.io/client-go` | `v0.36.2` | 16 | R012 | Apache-2.0 | PENDING |
| 12 | `k8s.io/utils` | `v0.0.0-20260210185600-b8788abfbbc2` | 16 | R013 | Apache-2.0 | PENDING |

## What is established

- The twelve priority identities and versions are bound to the R007 SPDX record.
- Each package has an exact commit or commit-derived source reference in R006 or R008-R013.
- Each package has a root-license observation; all twelve observed roots are Apache-2.0 except go-github v88, which records BSD-3-Clause.
- R006 and R008-R013 are documentation-only source reviews. No upstream package was installed, imported, built, executed or enabled.

## What is not established

- Package-level `licenseDeclared=NOASSERTION` values have not been converted into complete rights clearances.
- SPDX `LicenseRef` identifiers, mixed expressions and transitive dependency closures are not fully resolved.
- Root license observations do not establish permission to redistribute Cosign as an integrated candidate, and do not resolve all notice/attribution obligations.
- Security advisories, compatibility, resource requirements, production behavior and runtime qualification remain unreviewed or uncleared.
- No adoption, installation, execution, service enablement, credential use or contribution to Cosign itself is authorized by R014.

## Maintainer decision

Preserve the complete evidence chain and keep the candidate pending. The next substantive work is a targeted unresolved-rights crosswalk, followed by independent security, compatibility, resource and production gates. A source-pinned package is not an adopted package.

## Reproducibility and limits

This reconciliation is an index of existing records; it does not repeat their source inspections or independently re-verify GitHub signatures. GitHub verification fields remain recorded as returned. The work does not touch Clawmas, private software, credentials or unrelated repository state.
