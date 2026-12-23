# Cosign priority component provenance review (R009)

**Status:** exact source and root-rights evidence recorded for the third and fourth R007 priority packages; the Cosign candidate remains **PENDING**.  
**Observed:** 2026-12-23 UTC  
**Parent record:** [R008 priority component provenance review](AI_UPSTREAM_COSIGN_PRIORITY_COMPONENTS_R008.md)  
**Boundary:** GitHub API source and metadata inspection only. No package installation, dependency resolution, compilation, execution, service startup, credential/key use, or independent signature/trust-root verification occurred.

## Scope

This work unit reviews:

1. `github.com/open-policy-agent/opa` `v1.20.2`
2. `github.com/sigstore/rekor-tiles/v2` `v2.4.11`

Both were direct requirements with unresolved SPDX `LicenseRef` conclusions in the R007 Cosign SBOM matrix.

## Findings

| Package | Exact upstream identity | Commit/tag verification reported by GitHub | Root rights files | Root NOTICE observed | Result |
| --- | --- | --- | --- | --- | --- |
| `github.com/open-policy-agent/opa` | lightweight `v1.20.2` → `b2c26708e9d55645d7f837db495031f7e4152594` | commit unsigned | Apache-2.0 LICENSE | no | PENDING |
| `github.com/sigstore/rekor-tiles/v2` | annotated `v2.4.11` → `cd757451195c1c9b67fc716e6e71905ceb939145` | tag unsigned; commit valid PGP, as reported by GitHub | Apache-2.0 LICENSE + COPYRIGHT.txt | no | PENDING |

“No root NOTICE observed” means the exact recursive commit tree had no root `NOTICE` entry. It does not establish that no dependency, bundled artifact, or downstream distribution notice obligations exist.

## 1. open-policy-agent/opa

### Exact provenance

- Repository: <https://github.com/open-policy-agent/opa>
- Release ref: `refs/tags/v1.20.2`
- Ref object type: `commit` (lightweight tag)
- Exact commit: `b2c26708e9d55645d7f837db495031f7e4152594`
- Author date: `2026-09-03T18:19:38Z`
- Committer date: `2026-09-03T20:35:14Z`
- Commit message: `Prepare v1.20.2 release`
- GitHub commit verification: `verified=false`, reason `unsigned`

### Source and rights observations

- Root `LICENSE` blob: `8f71f43fee3f78649d238238cbde51e6d7055c82`
- Root `README.md` blob: `2bca946b9f9e6cc6696ce1c66c720f26861ea634`
- `CHANGELOG.md` blob: `0a8f848a79845b9027c0348db6a3dbe1b2bdaa41`
- Root `go.mod` blob: `aaea9c2662a46e113c407f79f2f2bc8e919d26f2`
- Module path: `github.com/open-policy-agent/opa`
- Go directive: `1.26.0`
- The root license text is Apache License 2.0.
- The exact v1.20.2 root listing contained `LICENSE`, `README.md`, and `go.mod`, but no root `NOTICE` or separate root `COPYRIGHT` file.
- The release changelog describes a parser bug fix and dependency updates.
- The module has a large direct and indirect dependency set; this review records representative identities but does not claim a complete dependency census.

### R007 crosswalk

- SPDX `licenseDeclared`: `NOASSERTION`
- SPDX `licenseConcluded`: Apache-2.0 + BSD-3-Clause + `LicenseRef-d64678da511cc3c76e1b20cd7074c102a62de0685d486eba144e3ff7b3ee60f3`
- SPDX `downloadLocation`: `NOASSERTION`

The root source supports the Apache-2.0 portion. This review does not resolve the SPDX BSD-3-Clause or LicenseRef portions, nor the full transitive distribution-rights set.

## 2. sigstore/rekor-tiles/v2

### Exact provenance

- Repository: <https://github.com/sigstore/rekor-tiles>
- Release ref: `refs/tags/v2.4.11`
- Annotated tag object: `939d0d9bd3ade80a90cefbe9804b0b6a7102c045`
- Tagger date: `2026-12-15T01:06:55Z`
- Tagged commit: `cd757451195c1c9b67fc716e6e71905ceb939145`
- Commit date: `2026-12-15T01:04:57Z`
- Commit message: `Build inclusion proofs from a shared tile cache (#1080)`
- GitHub tag verification: `verified=false`, reason `unsigned`
- GitHub commit verification: `verified=true`, reason `valid`; GitHub reports a PGP signature. This record does not independently verify that signature.

### Source and rights observations

- Root `LICENSE` blob: `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`
- Root `COPYRIGHT.txt` blob: `8bb896e7f90438122c7070680c43478732a93caa`
- Root `README.md` blob: `ddd22398e8fd297b3e7bbc84f97d54e47e98fbec`
- Root `go.mod` blob: `07f4197cff89c4ba757c8ec2265ba2d4e38c13ab`
- Module path: `github.com/sigstore/rekor-tiles/v2`
- Go directive: `1.27.3`
- The root license and `COPYRIGHT.txt` identify Apache License 2.0 treatment and Sigstore Authors copyright.
- The exact v2.4.11 root listing contained `LICENSE`, `COPYRIGHT.txt`, `README.md`, and `go.mod`, but no root `NOTICE`.
- The exact `go.mod` directly references the previously reviewed `github.com/cyberphone/json-canonicalization` pseudo-version, as well as Sigstore, transparency, cloud, and gRPC components. This is a provenance cross-reference, not an adoption decision.

### R007 crosswalk

- SPDX `licenseDeclared`: `NOASSERTION`
- SPDX `licenseConcluded`: Apache-2.0 + `LicenseRef-cd0f83aaa808006ab03665fbdcde7d3baf51168d3bfcb3f9f0239b3e307d1c31`
- SPDX `downloadLocation`: `NOASSERTION`

The root source supports the Apache-2.0 and attribution portions. This review does not resolve the SPDX LicenseRef or complete dependency/distribution-rights set.

## Qualification and next gate

Both packages remain:

- `decision_status: PENDING`
- `proposed_mechanism: LINK_SPEC`
- `import_or_runtime_action: NONE`
- `rights_resolution: INCOMPLETE_NOT_CLEARED`

No source was imported, no package was installed or executed, and no Cosign runtime or release artifact was adopted. The next bounded gate is exact source, notice, COPYRIGHT and LicenseRef review for:

1. `gitlab.com/gitlab-org/api/client-go/v3` `v3.13.0`
2. `github.com/go-jose/go-jose/v4` `v4.1.9`

