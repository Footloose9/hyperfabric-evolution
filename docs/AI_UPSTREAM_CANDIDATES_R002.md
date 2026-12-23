# AI, automation and supply-chain upstreams — R002 supplement

Scope: issue #33, public research only. Observed 2026-12-23 UTC. This supplement extends the existing five-entry seed with six additional public candidates. It does not modify the separate 18-source catalog, install packages, add dependencies, start services, access credentials, or claim adoption.

The six entries below are all PENDING. Each has decision_date_utc = null. Inclusion is not adoption. Root LICENSE observations are primary-source checks, but package/distribution notices, transitive terms, advisories, and resource budgets remain incomplete unless explicitly stated.

## Qualification matrix

| Candidate | Exact public source | Root license evidence | Reusable public behavior | Proposed mechanism | Decision |
|---|---|---|---|---|---|
| LangGraph | [main commit 2d0dc8c](https://github.com/langchain-ai/langgraph/commit/2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26) | [LICENSE](https://github.com/langchain-ai/langgraph/blob/2d0dc8c66c5b11e74e58dbe7fa01a09b28158d26/LICENSE), blob fc0602f | Graph/stateful workflow orchestration and checkpoint-oriented execution concepts | LINK_SPEC; adapter only after independent contract tests | PENDING |
| CrewAI | [main commit 787e766](https://github.com/crewAIInc/crewAI/commit/787e76622bab063a5aa1f1490ec91e5739ed1714) | [LICENSE](https://github.com/crewAIInc/crewAI/blob/787e76622bab063a5aa1f1490ec91e5739ed1714/LICENSE), blob a6ee255 | Role/task/crew orchestration concepts and explicit task failure boundaries | LINK_SPEC; no runtime import | PENDING |
| Temporal Python SDK | [main commit 93fc762](https://github.com/temporalio/sdk-python/commit/93fc7628e7dffbc14f5e97157a7af50a7bada570) | [LICENSE](https://github.com/temporalio/sdk-python/blob/93fc7628e7dffbc14f5e97157a7af50a7bada570/LICENSE), blob c7f1b9e | Durable workflow/activity separation and replay-oriented failure semantics | LINK_SPEC; sandboxed adapter only after server and replay review | PENDING |
| Sigstore Cosign | [main commit f3f035b](https://github.com/sigstore/cosign/commit/f3f035b91096657a55e06b250a0c60218b92c76d) | [LICENSE](https://github.com/sigstore/cosign/blob/f3f035b91096657a55e06b250a0c60218b92c76d/LICENSE), blob 261eeb9 | Artifact signature and identity/provenance verification concepts | LINK_SPEC; offline verifier contract before any tool use | PENDING |
| OSV-Scanner | [main commit 39c075a](https://github.com/google/osv-scanner/commit/39c075afd740cfff8a573a85e51547500e22147d) | [LICENSE](https://github.com/google/osv-scanner/blob/39c075afd740cfff8a573a85e51547500e22147d/LICENSE), blob d645695 | Vulnerability matching against declared dependency/artifact identities | LINK_SPEC; offline fixture or read-only adapter only | PENDING |
| CycloneDX Python library | [main commit 7228532](https://github.com/CycloneDX/cyclonedx-python-lib/commit/722853297a80233bb35fe0fb0c4c1ca0dde53cd3) | [LICENSE](https://github.com/CycloneDX/cyclonedx-python-lib/blob/722853297a80233bb35fe0fb0c4c1ca0dde53cd3/LICENSE), blob 261eeb9 | SBOM object and serialization concepts for declared components and dependencies | LINK_SPEC; synthetic schema/round-trip adapter only | PENDING |

The license blob identifiers are recorded to distinguish the fetched root file from GitHub's repository metadata. They do not clear package or transitive rights. CrewAI's root file contains MIT-form permission language but is not labeled with an SPDX identifier in the fetched text; the entry therefore remains PENDING.

## Candidate boundaries

### LangGraph

Potential value is a public state-graph and checkpoint vocabulary that may inform deterministic workflow contracts. It does not establish provider independence, correctness, durable execution, or safety for this repository.

Negative control: a duplicate or out-of-order checkpoint event must not be accepted as a new state transition. Expected disposition: explicit conflict or UNKNOWN, never silent mutation.

Alternatives for comparison only: Temporal, Prefect, and a repository-owned minimal state machine. No alternative is qualified here. Qualitative planning budget: medium; a useful comparison needs an independently authored state fixture and replay/resource measurements.

Rights and security gate: inspect package metadata, bundled notices, dependency tree, release provenance, advisory history, and state/checkpoint failure behavior before any adapter or dependency decision.

### CrewAI

Potential value is a public role/task orchestration vocabulary. It does not prove agent identity, tool authorization, model quality, or safe delegation.

Negative control: a task references an undeclared tool or an unavailable agent; the workflow must refuse or preserve an explicit failure rather than silently fall back.

Alternatives for comparison only: LangGraph, Temporal, and a neutral provider-agnostic task contract. Qualitative planning budget: medium; no provider calls are needed for the first offline comparison.

Rights and security gate: the root MIT-form file was read, but package and transitive rights, tool permission semantics, prompt-injection behavior, and release advisories remain unresolved.

### Temporal Python SDK

Potential value is the separation between deterministic workflow code and activities, plus replay/failure concepts. It requires a distinct server/test environment and must not be confused with a local scheduler.

Negative control: nondeterministic workflow branching or a changed replay history must fail visibly rather than produce a new accepted result.

Alternatives for comparison only: a local event log, Prefect, and Dagster. Qualitative planning budget: high; any executable adapter would require an isolated Temporal test server and explicit network/resource policy.

Rights and security gate: root MIT license observed; package, SDK dependencies, server compatibility, replay guarantees, and operational resource costs remain unreviewed.

### Sigstore Cosign

Potential value is public artifact-signature and identity/provenance verification behavior. A signature result cannot establish authority to deploy, sign ledgers, or modify external state.

Negative control: wrong artifact digest, wrong signer identity, wrong issuer, missing provenance, or stale transparency metadata must fail closed or remain UNKNOWN.

Alternatives for comparison only: in-toto, TUF, and a fabricated digest/signature verifier. Qualitative planning budget: medium; initial work should be offline and use fabricated artifacts only.

Rights and security gate: root Apache-2.0 license observed; component, release, identity-provider, transparency-log, dependency, and key-policy assumptions remain unqualified.

### OSV-Scanner

Potential value is matching declared dependency identities against a vulnerability database. A no-finding result is not proof that an artifact is safe, complete, current, or fit for production.

Negative control: an unknown package identity, malformed lockfile, stale database snapshot, or unsupported ecosystem must remain UNKNOWN/HOLD rather than become clean.

Alternatives for comparison only: OSV API specification, Syft/Grype, and Trivy. Qualitative planning budget: low-to-medium for a synthetic parser contract; real scanning requires separate database freshness and network policy.

Rights and security gate: root Apache-2.0 license observed; database terms, scanner dependencies, advisory freshness, ecosystem coverage, and false-negative behavior remain unreviewed.

### CycloneDX Python library

Potential value is a structured SBOM representation and serializer for declared components, versions, hashes, and dependency relations. An SBOM is an inventory/provenance artifact, not proof that a component is safe or licensed.

Negative control: missing component identity, invalid package URL, conflicting hash, or unsupported dependency relation must be rejected or marked incomplete.

Alternatives for comparison only: SPDX tooling and Syft. Qualitative planning budget: low-to-medium for a synthetic schema round trip; no package import is justified by this catalog.

Rights and security gate: root Apache-2.0 license observed; package extras, dependency terms, schema/version compatibility, and output completeness remain unreviewed.

## Common decision record

For all six entries:

- decision_status: PENDING;
- decision_date_utc: null;
- decision_reason: root-source behavior and license evidence are not sufficient to clear component, transitive, security, compatibility, resource, and independent-negative-test gates;
- proposed mechanism: LINK_SPEC;
- import_or_runtime_action: NONE;
- review_trigger: a new upstream release, relevant security advisory, material license/dependency change, or a manual review no later than 2027-02-01;
- trigger effect: starts review only; it does not authorize installation or change PENDING to ADOPTED.

## Reuse boundary

This supplement imports no code, data, dependency, package, build artifact, credential, or runtime result. It makes no performance, security, compatibility, legal-rights, or production-readiness claim. The next valid increment is a separate public-only negative-control fixture and, if still justified, a selected exact release-artifact rights review. No candidate should be installed or admitted as a dependency from this record alone.
