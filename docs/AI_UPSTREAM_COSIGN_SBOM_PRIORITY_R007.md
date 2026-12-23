# Cosign SPDX SBOM rights-priority matrix (R007)

**Status:** full-SBOM cross-reference recorded; the Cosign candidate remains **PENDING**.  
**Observed:** 2026-12-23 UTC  
**Inputs:** Cosign v3.1.7 Linux-amd64 SPDX SBOM and exact v3.1.7 go.mod  
**Boundary:** text-only parsing and deterministic cross-reference. No package installation, dependency resolution, compilation, execution, service startup, credential, key use, or runtime adoption occurred.

## Cross-reference result

The SPDX SBOM enumerates 259 package records. Cosign v3.1.7 go.mod contains 60 direct requirements. Matching by exact module name or module-prefix relationship:

- 55 direct requirement identities are represented in the SBOM package records.
- 7 direct requirements do not appear as package-name matches.
- This does not establish that the seven are unused or absent from the build; it only records that the selected SBOM package names did not match them under the stated rule.

The seven unmatched direct requirements are:

- github.com/depcheck-test/depcheck-test
- github.com/eclipse-keypoint/crypto11
- github.com/go-piv/piv-go/v2
- github.com/kelseyhightower/envconfig
- github.com/manifoldco/promptui
- github.com/miekg/pkcs11
- github.com/stretchr/testify

## Rights and notice triage

| Observation | Count |
| --- | ---: |
| SPDX packages | 259 |
| licenseDeclared = NOASSERTION | 258 |
| licenseDeclared = BSD-3-Clause | 1 |
| downloadLocation = NOASSERTION | 259 |
| licenseConcluded contains LicenseRef | 16 |
| licenseConcluded contains a mixed AND expression | 37 |

Every package therefore requires either source-backed rights resolution or an explicit decision that the package is outside the intended distribution scope. The SBOM's concluded expression is an inventory signal, not proof that all LicenseRef identifiers or bundled attributions have been resolved.

## Priority ordering

The following first-pass priority list is deterministic triage, not a legal-risk score. The ordering adds points for direct-go.mod representation, declared NOASSERTION, LicenseRef conclusions, and mixed expressions. It is intended to decide what to inspect next, not to promote or reject any component.

| Priority | Package | Direct | License conclusion | Download location |
| ---: | --- | --- | --- | --- |
| 1 | github.com/cyberphone/json-canonicalization v0.0.0-20241213102144-19d51d7fe467 | yes | Apache-2.0 + LicenseRef | NOASSERTION |
| 2 | github.com/google/go-github/v88 v88.0.0 | yes | BSD-3-Clause + 3 LicenseRefs | NOASSERTION |
| 3 | github.com/open-policy-agent/opa v1.20.2 | yes | Apache-2.0 + BSD-3-Clause + LicenseRef | NOASSERTION |
| 4 | github.com/sigstore/rekor-tiles/v2 v2.4.11 | yes | Apache-2.0 + LicenseRef | NOASSERTION |
| 5 | github.com/theupdateframework/go-tuf/v2 v2.6.0 | yes | Apache-2.0 + LicenseRef | NOASSERTION |
| 6 | gitlab.com/gitlab-org/api/client-go/v3 v3.13.0 | yes | Apache-2.0 + 6 LicenseRefs | NOASSERTION |
| 7 | github.com/go-jose/go-jose/v4 v4.1.9 | yes | Apache-2.0 + BSD-3-Clause | NOASSERTION |
| 8 | github.com/go-openapi/runtime v0.33.6 | yes | Apache-2.0 + MIT | NOASSERTION |
| 9 | github.com/sigstore/rekor v1.6.6 | yes | Apache-2.0 + BSD-3-Clause | NOASSERTION |
| 10 | k8s.io/apimachinery v0.36.2 | yes | Apache-2.0 + BSD-3-Clause | NOASSERTION |
| 11 | k8s.io/client-go v0.36.2 | yes | Apache-2.0 + BSD-3-Clause + MIT | NOASSERTION |
| 12 | k8s.io/utils v0.0.0-20260210185600-b8788abfbbc2 | yes | Apache-2.0 + BSD-3-Clause | NOASSERTION |

The first six deserve immediate source/notice review because they combine direct inclusion with unresolved LicenseRef conclusions. Kubernetes and API/OCI components follow because their package-level conclusions combine multiple licenses even when no LicenseRef appears.

## Exact input identity

- SBOM: cosign-linux-amd64_3.1.7_linux_amd64.sbom.json
- SBOM asset digest: sha256:3e66ad087f423164061ff03f85284591c7594ab2f5b610661f84fd111e2fc469
- SBOM format: SPDX-2.3
- SBOM generator: Anchore Syft 1.57.1
- Cosign release: v3.1.7
- Cosign tagged commit: b885999ed48e497e2d8992e9bb89a3b69eedf687
- Cosign go.mod blob: 65bc9d3a3004bfb777225f63a56bb16ec275ed29

## Qualification result

This matrix improves triage but does not clear rights:

- decision_status: PENDING
- proposed_mechanism: LINK_SPEC
- import_or_runtime_action: NONE
- rights_resolution: INCOMPLETE_NOT_CLEARED

The next bounded work item is exact source and notice review for the first six priority packages, beginning with cyberphone/json-canonicalization and go-github/v88. No package should be imported or executed based on this matrix.
