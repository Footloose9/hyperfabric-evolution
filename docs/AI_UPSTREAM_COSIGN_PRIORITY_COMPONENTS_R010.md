# Cosign priority component provenance review (R010)

**Status:** exact source and root-rights evidence recorded for the fifth and sixth R007 priority packages; the Cosign candidate remains **PENDING**.  
**Observed:** 2026-12-23 UTC  
**Parent record:** [R009 priority component provenance review](AI_UPSTREAM_COSIGN_PRIORITY_COMPONENTS_R009.md)  
**Boundary:** public upstream repository API inspection only. No package installation, dependency resolution, compilation, execution, service startup, credential/key use, or independent signature/trust-root verification occurred.

## Scope

This work unit reviews:

1. `gitlab.com/gitlab-org/api/client-go/v3` `v3.13.0`
2. `github.com/go-jose/go-jose/v4` `v4.1.9`

Both were direct requirements in the R007 Cosign SPDX priority matrix. The GitLab component was inspected through the official GitLab project/repository API; the go-jose component was inspected through the public GitHub API.

## Findings

| Package | Exact upstream identity | Verification evidence | Root rights files | Root NOTICE observed | Result |
| --- | --- | --- | --- | --- | --- |
| `gitlab.com/gitlab-org/api/client-go/v3` | protected tag `v3.13.0` → `e1740dc4be2b9a568c05a669ac53c8eafd56376e` | GitLab signature endpoint returned 404; no signature record found | Apache-2.0 LICENSE | no | PENDING |
| `github.com/go-jose/go-jose/v4` | `v4.1.9` → `3c8a86c0b60170109f319d96b05da1e77cc8dbb4` | valid PGP, as reported by GitHub | Apache-2.0 LICENSE | no | PENDING |

“No root NOTICE observed” means the exact root tree/API lookup had no root `NOTICE` entry. It does not establish that no dependency, bundled artifact, or downstream distribution notice obligations exist.

## 1. gitlab-org/api/client-go/v3

### Exact provenance

- Repository: <https://gitlab.com/gitlab-org/api/client-go>
- Tag: `v3.13.0`
- Tag protection: GitLab reported `protected=true`
- Exact commit: `e1740dc4be2b9a568c05a669ac53c8eafd56376e`
- Commit date: `2026-09-21T23:42:18Z`
- Commit message: `chore(release): 3.13.0 [skip ci]`
- GitLab commit-signature endpoint: HTTP 404, `Signature Not Found`; this records absence of a returned signature record, not an independent cryptographic conclusion.
- The GitLab tag API resolves the tag directly to the exact commit above.

### Source and rights observations

- Root `LICENSE` blob: `8dada3edaf50dbc082c9a125058f25def75e625a`
- LICENSE content SHA-256: `b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1`
- Root `README.md` blob: `98b09e022dcf403133eafc192b20ee1376f47612`
- README content SHA-256: `4b8a8c66608acb604c6a00e18adf897bb0c79eb46318f65f6865d005f796fbc4`
- Root `go.mod` blob: `ac767be9ea0a9ab0978a8dc7fd5ce16d214c2a2d`
- go.mod content SHA-256: `05d4e7363dcbfad86347e32032ceb8116f2a559d1dce11d502b4edbd827af477`
- Root `CHANGELOG.md` blob: `4461e020c671dc6fbde895643c0d33c277034bd4`
- The GitLab project metadata identifies the project license as Apache License 2.0.
- The exact API lookup returned 404 for root `NOTICE` and root `COPYRIGHT` at `v3.13.0`.
- Module path: `gitlab.com/gitlab-org/api/client-go/v3`
- Go directive: `1.26.0`
- Direct requirements include `go-querystring`, `go-cleanhttp`, `go-retryablehttp`, `testify`, `go.uber.org/mock`, `x/oauth2`, and `x/time`; indirect requirements include `go-cmp`, `yaml/v3`, and `x/sys`.
- The exact release metadata and changelog describe a `StatusCode` helper addition.

### R007 crosswalk

- SPDX `licenseDeclared`: `NOASSERTION`
- SPDX `licenseConcluded`: Apache-2.0 plus six `LicenseRef` identifiers
- SPDX `downloadLocation`: `NOASSERTION`

The root source and project metadata support the Apache-2.0 portion. This review does not resolve the six SPDX LicenseRef identifiers or the complete transitive distribution-rights set.

## 2. go-jose/go-jose/v4

### Exact provenance

- Repository: <https://github.com/go-jose/go-jose>
- Tag ref: `refs/tags/v4.1.9`
- Ref object type: `commit` (lightweight tag)
- Exact commit: `3c8a86c0b60170109f319d96b05da1e77cc8dbb4`
- Commit date: `2026-11-05T17:21:03Z`
- Commit message: `jwk: return ErrUnsupportedKeyType in more cases (#327)`
- GitHub commit verification: `verified=true`, reason `valid`; GitHub reports a PGP signature. This record does not independently verify that signature.

### Source and rights observations

- Root `LICENSE` blob: `d645695673349e3947e8e5ae42332d0ac3164cd7`
- Root `README.md` blob: `2cc047988f15c664defd11c2c07d7e4b1b2e7a93`
- Root `go.mod` blob: `6beaf0c0612ccf918ff3fedfef629456d763547f`
- Module path: `github.com/go-jose/go-jose/v4`
- Go directive: `1.24.0`
- The root LICENSE and README identify Apache-2.0.
- The exact root listing contained `LICENSE`, `README.md`, and `go.mod`, but no root `NOTICE` or separate root `COPYRIGHT`.
- The exact root `go.mod` has no `require` block.

### R007 crosswalk

- SPDX `licenseDeclared`: `NOASSERTION`
- SPDX `licenseConcluded`: Apache-2.0 AND BSD-3-Clause
- SPDX `downloadLocation`: `NOASSERTION`

The root source supports Apache-2.0, but this review does not resolve the SPDX BSD-3-Clause conclusion.

## Qualification and next gate

Both packages remain:

- `decision_status: PENDING`
- `proposed_mechanism: LINK_SPEC`
- `import_or_runtime_action: NONE`
- `rights_resolution: INCOMPLETE_NOT_CLEARED`

No source was imported, no package was installed or executed, and no Cosign runtime or release artifact was adopted. The next bounded gate is exact source, notice, COPYRIGHT and LicenseRef review for:

1. `github.com/go-openapi/runtime` `v0.33.6`
2. `github.com/sigstore/rekor` `v1.6.6`

