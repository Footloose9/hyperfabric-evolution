# Cosign SPDX priority-component provenance review — R011

**Repository:** `Footloose9/hyperfabric-evolution`  
**Review date:** 2026-12-23 UTC  
**Parent:** [R010](AI_UPSTREAM_COSIGN_PRIORITY_COMPONENTS_R010.md)  
**Machine-readable record:** [ai_upstream_cosign_priority_components_r011.json](ai_upstream_cosign_priority_components_r011.json)

## Result

R011 records exact public provenance and root-rights evidence for the next two priority components selected from the Cosign v3.1.7 SPDX SBOM:

- `github.com/go-openapi/runtime v0.33.6`
- `github.com/sigstore/rekor v1.6.6`

Both remain **PENDING**. No source was imported, no dependency was installed, and no service or candidate runtime was executed.

## SBOM crosswalk

The reviewed artifact is `cosign-linux-amd64_3.1.7_linux_amd64.sbom.json`, SHA-256 `3e66ad087f423164061ff03f85284591c7594ab2f5b610661f84fd111e2fc469`, generated as SPDX-2.3 by Syft 1.57.1.

| Package | SBOM priority | Declared | Concluded | Download location | Disposition |
| --- | ---: | --- | --- | --- | --- |
| `github.com/go-openapi/runtime` v0.33.6 | 8 | NOASSERTION | Apache-2.0 AND MIT | NOASSERTION | PENDING |
| `github.com/sigstore/rekor` v1.6.6 | 9 | NOASSERTION | Apache-2.0 AND BSD-3-Clause | NOASSERTION | PENDING |

## Exact release evidence

### go-openapi/runtime v0.33.6

- Annotated tag object: `416ddcb72788009961e36e1dfb1085378b942376`; tagger `bot-go-openapi`; tag date 2026-12-07T08:17:29Z.
- Tag target and exact commit: `750da6d608447c63cd085133db4cf6cddc307472`, dated 2026-12-07T08:16:34Z.
- GitHub reports the annotated tag and commit signatures as `verified=true, reason=valid`.
- Root files: LICENSE `d645695673349e3947e8e5ae42332d0ac3164cd7`; NOTICE `b9153aae9ebbe401f6b947ed7db0eb6c1ea90464`; README `270200eaa3bd74223d7e6c514da798ea8f1fa93b`; go.mod `ae8f9532af6b03858566536edfba37e05ca313a8`.
- The root license is Apache-2.0. NOTICE identifies the Apache-2.0 project and includes an MIT notice for Naoya Inada. The module declares Go 1.26.0.
- Assessment: the root evidence is consistent with the SBOM’s Apache-2.0 AND MIT conclusion, but package-level `licenseDeclared=NOASSERTION` and the full dependency closure remain unresolved.

### sigstore/rekor v1.6.6

- Annotated tag object: `0e64c011a57f06cabd005c16bf4dd4c4d78616ea`; tagger Bob Callaway; tag date 2026-12-14T22:17:05Z.
- Tag target and exact commit: `441aff9a872df6204ebf5fa905ee440bad0fcfee`, dated 2026-12-14T16:35:00Z.
- GitHub reports the annotated release tag as unsigned. The target commit is reported `verified=true, reason=valid`.
- Root files: LICENSE `d645695673349e3947e8e5ae42332d0ac3164cd7`; COPYRIGHT.txt `7a01c84986423e740cae3be6db386f27a0347a25`; README `83478fc485c136ef5a75be85dbad7b0ddcbb20a3`; go.mod `19481a551cbcf5422939705591e62a1e89dfb300`.
- The root license and copyright notice are Apache-2.0. No root NOTICE file was present in the reviewed tree. The module declares Go 1.27.
- Assessment: the SBOM’s BSD-3-Clause conclusion was not mapped to a specific root artifact in this gate. It may be transitive or embedded, but that is an unresolved rights question.

## Qualification boundary

The source/tag and root-rights observations are durable evidence, not adoption approval. The recorded disposition for both packages is:

- `decision_status`: **PENDING**
- `proposed_mechanism`: **LINK_SPEC**
- `import_or_runtime_action`: **NONE**
- `rights_resolution`: **INCOMPLETE_NOT_CLEARED**

The next review gate is the exact source/rights review for `k8s.io/apimachinery v0.36.2` and `k8s.io/client-go v0.36.2`.

## Reproducibility and limits

This review used GitHub REST metadata and exact tagged-commit file reads. It did not install, build, execute, sign, submit, or enable any upstream component. GitHub’s verification fields are recorded as returned; they are not treated as an independent cryptographic re-verification. This R011 review does not resolve all SBOM LicenseRefs, direct/transitive dependency rights, or compatibility/resource gates.
