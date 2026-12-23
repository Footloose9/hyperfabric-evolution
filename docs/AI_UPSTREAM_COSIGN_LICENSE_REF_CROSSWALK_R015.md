# Cosign LicenseRef and mixed-expression crosswalk — R015

**Repository:** `Footloose9/hyperfabric-evolution`  
**Review date:** 2026-12-23 UTC  
**Parent:** [R014](AI_UPSTREAM_COSIGN_PRIORITY_RECONCILIATION_R014.md)  
**Machine-readable record:** [ai_upstream_cosign_license_ref_crosswalk_r015.json](ai_upstream_cosign_license_ref_crosswalk_r015.json)

## Result

R015 extracts the unresolved SPDX `LicenseRef-*` tokens and mixed-license questions from the complete twelve-package priority set. It is a rights-resolution worklist, not a license conclusion or adoption approval.

The full SBOM contains 16 concluded LicenseRef records and 37 mixed `AND` expressions. The twelve-package priority subset contains 13 LicenseRef tokens across six packages. The remaining priority packages have recognized SPDX terms that still require package/transitive mapping where those terms are not explained by the reviewed root file.

## Priority-subset crosswalk

| Rank | Package | LicenseRef count | LicenseRef tokens | Root license | Resolution |
| ---: | --- | ---: | --- | --- | --- |
| 1 | `github.com/cyberphone/json-canonicalization` | 1 | LicenseRef-af99833f38f9849acc41e2ca1de50a3cb266e712713efa6f377bae4befb16482 | Apache-2.0 | OPEN |
| 2 | `github.com/google/go-github/v88` | 3 | LicenseRef-599d2ea023572aef0129ce460657be6a632d6533c41d9a3c358b4fb86be0b05c<br>LicenseRef-d90552fb690177a30e98c9fd343f2f9eaa4ea7305558ac992b8da652812ac6b8<br>LicenseRef-e5ca5674485514ab2d40b1f390c0b408f1ddb17ec903a3a75e001a108756589c | BSD-3-Clause | OPEN |
| 3 | `github.com/open-policy-agent/opa` | 1 | LicenseRef-d64678da511cc3c76e1b20cd7074c102a62de0685d486eba144e3ff7b3ee60f3 | Apache-2.0 | OPEN |
| 4 | `github.com/sigstore/rekor-tiles/v2` | 1 | LicenseRef-cd0f83aaa808006ab03665fbdcde7d3baf51168d3bfcb3f9f0239b3e307d1c31 | Apache-2.0 | OPEN |
| 5 | `github.com/theupdateframework/go-tuf/v2` | 1 | LicenseRef-86ce5e2bb72f603a8849e085524022bdac6668df4f0baca507033610237365f3 | Apache-2.0 | OPEN |
| 6 | `gitlab.com/gitlab-org/api/client-go/v3` | 6 | LicenseRef-188cc0c81baf783982b041dd136af3067ff9b82abe8a1a743c771b5128ba4a07<br>LicenseRef-6b7630a5fd288f5edc6fb36c07d6c018c48c615b96d3b29a4e9a1af65ba0aad8<br>LicenseRef-9b53bf4648af7e25ccd8c3bd51f1ef560dd4bd1c4ba5d1cabb1fc5ff4c0e575d<br>LicenseRef-a3b549bce836e34bdc382973881b21e6b90dcf3367ba16c8f7afb85fabae3bcd<br>LicenseRef-b31968430cc286d4ec10daab8e0958614debbadc40d76969f0988bf0c141655e<br>LicenseRef-cc25584fadcb937c6b6235c3f34b7b54be7f8e10c75e799d4a77136851d858d9 | Apache-2.0 | OPEN |
| 7 | `github.com/go-jose/go-jose/v4` | — | — | Apache-2.0 | OPEN |
| 8 | `github.com/go-openapi/runtime` | — | — | Apache-2.0 | OPEN |
| 9 | `github.com/sigstore/rekor` | — | — | Apache-2.0 | OPEN |
| 10 | `k8s.io/apimachinery` | — | — | Apache-2.0 | OPEN |
| 11 | `k8s.io/client-go` | — | — | Apache-2.0 | OPEN |
| 12 | `k8s.io/utils` | — | — | Apache-2.0 | OPEN |

## Required resolution

Each open row requires the following evidence before any dependency-adoption decision:

1. Map each `LicenseRef` to the exact component, source text and notice/attribution obligation that generated it.
2. Explain every mixed expression against the exact package, source tree and dependency relationship.
3. Resolve the direct/transitive dependency closure and redistribution/attribution requirements.
4. Keep legal/rights analysis separate from security, compatibility, resource and production qualification.
5. Keep the candidate pending; do not install, execute, enable or authorize a dependency while a required gate is incomplete.

## Maintainer boundary

R015 establishes that the source reviews are sufficient to identify the remaining rights work, not sufficient to clear it. All twelve priority packages and the Cosign candidate remain `PENDING` with `LINK_SPEC`, `NONE`, and `INCOMPLETE_NOT_CLEARED`.

R015 does not infer that a LicenseRef is permissive or restrictive, does not substitute a root LICENSE for a complete dependency-rights closure, and does not provide legal advice.

## Reproducibility and limits

This crosswalk is generated from the durable R007 SBOM-priority record and R014 source-reconciliation record. It does not independently re-run Syft or re-interpret upstream license text. GitHub verification fields remain recorded as returned in the underlying records.
