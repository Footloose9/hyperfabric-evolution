# Cosign SPDX priority-component provenance review — R013

**Repository:** `Footloose9/hyperfabric-evolution`  
**Review date:** 2026-12-23 UTC  
**Parent:** [R012](AI_UPSTREAM_COSIGN_PRIORITY_COMPONENTS_R012.md)  
**Machine-readable record:** [ai_upstream_cosign_priority_components_r013.json](ai_upstream_cosign_priority_components_r013.json)

## Result

R013 records exact public provenance and root-rights evidence for the final named component in the Cosign v3.1.7 SPDX priority list:

- `k8s.io/utils v0.0.0-20260210185600-b8788abfbbc2` — priority 12

The component remains **PENDING**. No source was imported, no dependency was installed, and no service or candidate runtime was executed.

## SBOM crosswalk

The reviewed artifact is `cosign-linux-amd64_3.1.7_linux_amd64.sbom.json`, SHA-256 `3e66ad087f423164061ff03f85284591c7594ab2f5b610661f84fd111e2fc469`, generated as SPDX-2.3 by Syft 1.57.1.

| Package | SBOM priority | Declared | Concluded | Download location | Disposition |
| --- | ---: | --- | --- | --- | --- |
| `k8s.io/utils` v0.0.0-20260210185600-b8788abfbbc2 | 12 | NOASSERTION | Apache-2.0 AND BSD-3-Clause | NOASSERTION | PENDING |

## Exact source evidence

- Repository: `https://github.com/kubernetes/utils`.
- The Go pseudo-version identifies commit prefix `b8788abfbbc2`; the exact commit is `b8788abfbbc27cab6c8732274b5c2ae213868854`.
- Commit date: 2026-02-10T18:56:00Z; author `Kubernetes Prow Robot`; message `Merge pull request #343 from dims/add-dump-package — Add dump package from k8s.io/apimachinery`.
- GitHub reports commit verification as `verified=true, reason=valid`, verified at 2026-02-10T18:56:01Z.
- This dependency version is commit-derived; no release tag was used for the exact source reference.
- Exact root blobs: LICENSE `d645695673349e3947e8e5ae42332d0ac3164cd7`; README `bbd64b01aca3cd62a3d982b029b61415863e8cfd`; go.mod `29ee77db92bd3daeb15c801c80bd370b11c815d2`; go.sum `6b8e4dbd38dc9839642ddc40338396d86540b17d`.
- The root license is Apache-2.0. No root NOTICE or separate COPYRIGHT file was observed. go.mod declares `module k8s.io/utils`, Go 1.23, and an indirect `github.com/go-logr/logr v1.2.0` requirement.
- Assessment: the SBOM BSD-3-Clause conclusion was not mapped to a specific root artifact in this gate and remains unresolved.

## Qualification boundary

The source and root-rights observations are durable evidence, not adoption approval. The recorded disposition is:

- `decision_status`: **PENDING**
- `proposed_mechanism`: **LINK_SPEC**
- `import_or_runtime_action`: **NONE**
- `rights_resolution`: **INCOMPLETE_NOT_CLEARED**

R013 completes the exact-source review of the twelve packages named in the R007 priority list. It does not resolve all LicenseRefs, direct/transitive dependency rights, security, compatibility, resource or production gates. The next step is reconciliation of the complete priority set before any adoption decision.

## Reproducibility and limits

This review used GitHub REST metadata and exact commit file reads. It did not install, build, execute, sign, submit, or enable any upstream component. GitHub's verification field is recorded as returned; it is not treated as independent cryptographic re-verification.
