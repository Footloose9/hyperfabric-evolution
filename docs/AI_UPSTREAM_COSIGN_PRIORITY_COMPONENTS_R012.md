# Cosign SPDX priority-component provenance review — R012

**Repository:** `Footloose9/hyperfabric-evolution`  
**Review date:** 2026-12-23 UTC  
**Parent:** [R011](AI_UPSTREAM_COSIGN_PRIORITY_COMPONENTS_R011.md)  
**Machine-readable record:** [ai_upstream_cosign_priority_components_r012.json](ai_upstream_cosign_priority_components_r012.json)

## Result

R012 records exact public provenance and root-rights evidence for the next two Kubernetes components selected from the Cosign v3.1.7 SPDX SBOM:

- `k8s.io/apimachinery v0.36.2` — priority 10
- `k8s.io/client-go v0.36.2` — priority 11

Both remain **PENDING**. No source was imported, no dependency was installed, and no service or candidate runtime was executed.

## SBOM crosswalk

The reviewed artifact is `cosign-linux-amd64_3.1.7_linux_amd64.sbom.json`, SHA-256 `3e66ad087f423164061ff03f85284591c7594ab2f5b610661f84fd111e2fc469`, generated as SPDX-2.3 by Syft 1.57.1.

| Package | SBOM priority | Declared | Concluded | Download location | Disposition |
| --- | ---: | --- | --- | --- | --- |
| `k8s.io/apimachinery` v0.36.2 | 10 | NOASSERTION | Apache-2.0 AND BSD-3-Clause | NOASSERTION | PENDING |
| `k8s.io/client-go` v0.36.2 | 11 | NOASSERTION | Apache-2.0 AND BSD-3-Clause AND MIT | NOASSERTION | PENDING |

## Exact release evidence

### k8s.io/apimachinery v0.36.2

- Annotated tag object: `a7f2bdc50d77bea617df9fa69297a3db1d803b68`; tagger `Kubernetes Publisher`; tag date 2026-06-11T18:09:07Z.
- Tag target and exact commit: `ae3f98eb01e4bebb7d90db742081949c5c4b1ef7`, dated 2026-06-12T12:17:04Z; commit message `Update dependencies to v0.36.2 tag`.
- GitHub reports the annotated tag and target commit as `verified=false, reason=unsigned`.
- Root files: LICENSE `d645695673349e3947e8e5ae42332d0ac3164cd7`; README `420e9fda12456ba78cbbc0904503404a8923103a`; go.mod `1bdbf8b9bee5b700230a20f93a9491db7f830828`; go.sum `6a0808e123f7c809e6e2d7afe652655c85c1ce8d`.
- The root license is Apache-2.0. No root NOTICE or separate COPYRIGHT file was observed. The module declares Go 1.26.0.
- Assessment: the SBOM BSD-3-Clause conclusion was not mapped to a specific root artifact in this gate and remains unresolved.

### k8s.io/client-go v0.36.2

- Annotated tag object: `68a0cbed531a3ca83e1c898d5828a8a3c19615ce`; tagger `Kubernetes Publisher`; tag date 2026-06-11T18:09:07Z.
- Tag target and exact commit: `877f5359348b5df85619f2aa379abc5bd74bca2d`, dated 2026-06-12T13:09:41Z; commit message `Update dependencies to v0.36.2 tag`.
- GitHub reports the annotated tag and target commit as `verified=false, reason=unsigned`.
- Root files: LICENSE `d645695673349e3947e8e5ae42332d0ac3164cd7`; CHANGELOG `f342db1911a30acf32ee20ed955c379794d04f4c`; README `25d581a8e12c3baf4f5d8a8e4c049e9914b4add8`; go.mod `de7a7322febf95b9487e92bdd4ddbccea0d37924`; go.sum `274c1afa404f988f5b4419dcbf346c583310b337`.
- The root license is Apache-2.0. No root NOTICE or separate COPYRIGHT file was observed. The module declares Go 1.26.0.
- Assessment: the SBOM BSD-3-Clause and MIT conclusions were not mapped to specific root artifacts in this gate and remain unresolved.

## Qualification boundary

The source/tag and root-rights observations are durable evidence, not adoption approval. The recorded disposition for both packages is:

- `decision_status`: **PENDING**
- `proposed_mechanism`: **LINK_SPEC**
- `import_or_runtime_action`: **NONE**
- `rights_resolution`: **INCOMPLETE_NOT_CLEARED**

The next review gate is the exact source/rights review for `k8s.io/utils v0.0.0-20260210185600-b8788abfbbc2`, followed by reconciliation of the remaining priority list against the full dependency-rights closure.

## Reproducibility and limits

This review used GitHub REST metadata and exact tagged-commit file reads. It did not install, build, execute, sign, submit, or enable any upstream component. GitHub’s verification fields are recorded as returned; they are not treated as an independent cryptographic re-verification. This R012 review does not resolve all SBOM LicenseRefs, direct/transitive dependency rights, or compatibility/resource gates.
