# Cosign priority component provenance review (R008)

**Status:** exact source and root-rights evidence recorded for the first two R007 priority packages; the Cosign candidate remains **PENDING**.  
**Observed:** 2026-12-23 UTC  
**Parent record:** [R007 SPDX SBOM rights-priority matrix](AI_UPSTREAM_COSIGN_SBOM_PRIORITY_R007.md)  
**Boundary:** GitHub API source and metadata inspection only. No package installation, dependency resolution, compilation, execution, service startup, credential/key use, or independent signature/trust-root verification occurred.

## Scope

R007 identified the first six direct Cosign requirements whose SPDX records combine a direct dependency signal with unresolved `LicenseRef` conclusions. This work unit reviews the first two:

1. `github.com/cyberphone/json-canonicalization` `v0.0.0-20241213102144-19d51d7fe467`
2. `github.com/google/go-github/v88` `v88.0.0`

The machine-readable record preserves the exact package identity, upstream ref/commit, source blob IDs, root license observations, notice-file result, and unresolved-rights status.

## Findings

| Package | Exact upstream identity | Commit verification reported by GitHub | Root license | Root NOTICE observed | Result |
| --- | --- | --- | --- | --- | --- |
| `github.com/cyberphone/json-canonicalization` | pseudo-version → `19d51d7fe467d4706a3ff08adf8a748f29fc21e0` | unsigned | Apache-2.0 | no | PENDING |
| `github.com/google/go-github/v88` | lightweight `v88.0.0` → `0766356912a34cc51a71f81b108c9e53bd9404d4` | valid PGP, as reported by GitHub | BSD-3-Clause | no | PENDING |

“Root NOTICE observed: no” means no root `NOTICE` entry was present in the exact commit tree inspected. It does not establish that no downstream, dependency, or distribution notice obligations exist.

## 1. cyberphone/json-canonicalization

### Exact provenance

- Repository: <https://github.com/cyberphone/json-canonicalization>
- Package version: `v0.0.0-20241213102144-19d51d7fe467`
- Exact commit: `19d51d7fe467d4706a3ff08adf8a748f29fc21e0`
- Commit date: `2024-12-13T10:21:44Z`
- Commit message: `Update .project`
- GitHub commit verification: `verified=false`, reason `unsigned`
- The pseudo-version was resolved to the exact commit above; no release tag was used.

### Source and rights observations

- Root `LICENSE` blob: `591211595aaa8d4b842a3aff2fcf26e32dc7f747`
- Root `README.md` blob: `433c8062339013431c3bff15fd4f55ae8cabb11d`
- Go implementation guide `go/README.md` blob: `d00d441b46b6d37e3e85755a4d4960485405d817`
- Go source blobs:
  - `go/src/webpki.org/jsoncanonicalizer/jsoncanonicalizer.go`: `661f41055e4618c426c76595bba30d2463d8185b`
  - `go/src/webpki.org/jsoncanonicalizer/es6numfmt.go`: `92574a3f4f303a8f8a38b7e775dd46b60334f96b`
- The root license text identifies Apache License 2.0 and copyright to Anders Rundgren.
- The exact recursive tree contained root `LICENSE` and `README.md`, but no root `NOTICE`.
- The Go implementation uses a GOPATH-style source layout under `go/src/webpki.org/jsoncanonicalizer`; no root `go.mod` was observed.

### R007 crosswalk

- SPDX `licenseDeclared`: `NOASSERTION`
- SPDX `licenseConcluded`: Apache-2.0 plus `LicenseRef-af99833f38f9849acc41e2ca1de50a3cb266e712713efa6f377bae4befb16482`
- SPDX `downloadLocation`: `NOASSERTION`

The source license observation supports the Apache-2.0 portion, but this review does not resolve the SPDX `LicenseRef` or establish the full distribution-rights set.

## 2. google/go-github/v88

### Exact provenance

- Repository: <https://github.com/google/go-github>
- Package version: `v88.0.0`
- Tag ref: `refs/tags/v88.0.0`
- Ref object type: `commit` (lightweight tag)
- Exact commit: `0766356912a34cc51a71f81b108c9e53bd9404d4`
- Commit date: `2026-05-21T14:47:51Z`
- Commit message: `chore: Bump version of go-github to v88.0.0 (#4245)`
- GitHub commit verification: `verified=true`, reason `valid`; GitHub reports a PGP signature. This record does not independently verify that signature.

### Source and rights observations

- Root `LICENSE` blob: `28b6486f0b8eea5b7c5c36e90ce8becf23356596`
- Root `README.md` blob: `7d087afa462e34fc71f2eedc2d7fcbf9c67f691b`
- Root `go.mod` blob: `778fad6df2738b1c434fb72b47d68aaecb3925f0`
- Module path: `github.com/google/go-github/v88`
- Go directive: `1.25.0`
- Direct module requirements recorded in the exact `go.mod`:
  - `github.com/google/go-cmp v0.7.0`
  - `github.com/google/go-querystring v1.2.0`
- The root license text is the BSD 3-Clause license and the README states that the library is distributed under that license.
- The exact root contents contained `LICENSE`, `README.md`, and `go.mod`, but no root `NOTICE`.

### R007 crosswalk

- SPDX `licenseDeclared`: `NOASSERTION`
- SPDX `licenseConcluded`: BSD-3-Clause plus three `LicenseRef` identifiers:
  - `LicenseRef-599d2ea023572aef0129ce460657be6a632d6533c41d9a3c358b4fb86be0b05c`
  - `LicenseRef-d90552fb690177a30e98c9fd343f2f9eaa4ea7305558ac992b8da652812ac6b8`
  - `LicenseRef-e5ca5674485514ab2d40b1f390c0b408f1ddb17ec903a3a75e001a108756589c`
- SPDX `downloadLocation`: `NOASSERTION`

The source license observation supports the BSD-3-Clause portion, but this review does not resolve the three SPDX `LicenseRef` identifiers or establish the full dependency/distribution-rights set.

## Qualification and next gate

Both packages remain:

- `decision_status: PENDING`
- `proposed_mechanism: LINK_SPEC`
- `import_or_runtime_action: NONE`
- `rights_resolution: INCOMPLETE_NOT_CLEARED`

No source was imported, no package was installed or executed, and no Cosign runtime or release artifact was adopted. The next bounded gate is exact source, notice, and LicenseRef review for:

1. `github.com/open-policy-agent/opa` `v1.20.2`
2. `github.com/sigstore/rekor-tiles/v2` `v2.4.11`

