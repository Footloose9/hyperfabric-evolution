# AI upstream choice reconciliation — R017

**Repository:** `Footloose9/hyperfabric-evolution`  
**Review date:** 2026-12-23 UTC  
**Machine-readable record:** [ai_upstream_choice_reconciliation_r017.json](ai_upstream_choice_reconciliation_r017.json)

## Result

R017 reconciles the current public AI/automation candidate catalog by semantic role and likely destination. It does not convert a candidate into an approved dependency or runtime.

The current public records contain 11 distinct candidates: five in the seed catalog and six in the R002 supplement. The RaRa summary reports nine choice candidates. Those counts are preserved as a `NOT_MAPPED` discrepancy; no identity-level equivalence is inferred.

## Semantic crosswalk

| Candidate | Catalog source | Semantic role | Proposed destination | Decision |
| --- | --- | --- | --- | --- |
| `Model Context Protocol Python SDK` | Seed | agent/tool interoperability contract | Agent Conformance Lab; Hyperfabric public contract catalog | PENDING |
| `OpenTelemetry Python` | Seed | provider-neutral trace completeness and observability contracts | Agent Conformance Lab benchmark receipts; Hyperfabric observability research | PENDING |
| `in-toto` | Seed | signed-step provenance and evidence falsifiers | Hyperfabric provenance/SCM research | PENDING |
| `Agent2Agent (A2A) Protocol` | Seed | agent-to-agent protocol conformance and refusal tests | Agent Conformance Lab | PENDING |
| `OpenClaw` | Seed | agent/tool integration evidence and current-head qualification | Agent Conformance Lab; protected competition evidence boundary | PENDING |
| `LangGraph` | R002 | state-graph and checkpoint semantics | Agent Conformance Lab structural-state track | PENDING |
| `CrewAI` | R002 | role/task orchestration failure semantics | Agent Conformance Lab benchmarking/contract track | PENDING |
| `Temporal Python SDK` | R002 | durable workflow/activity and replay semantics | Agent Conformance Lab workflow reliability track | PENDING |
| `Sigstore Cosign` | R002 | artifact signature and provenance verification contract | Hyperfabric provenance/SCM research; no binary adoption | PENDING |
| `OSV-Scanner` | R002 | offline vulnerability matching against declared identities | Hyperfabric security research; fixture-only adapter if later qualified | PENDING |
| `CycloneDX Python library` | R002 | SBOM object and dependency serialization contract | Hyperfabric supply-chain evidence research; synthetic round-trip only | PENDING |

## Destination rules

- Agent/tool interoperability candidates belong first in Agent Conformance Lab contract and conformance work, with Hyperfabric retaining public evidence and source records.
- Workflow/state candidates belong first in the structural-state and workflow-reliability tracks, not as unqualified runtime dependencies.
- Observability candidates may inform provider-neutral benchmark receipts and trace-completeness contracts.
- Provenance/supply-chain candidates belong in Hyperfabric's evidence/SCM research and must remain fixture-only or link/spec until rights, security, compatibility and resource gates are separately qualified.
- OpenClaw remains subject to its existing protected competition boundary; this reconciliation does not access or alter Clawmas.

## Shared decision state

All 11 catalog candidates remain `PENDING` with `LINK_SPEC` and `import_or_runtime_action=NONE`. Their rights, distribution notices, transitive terms, security/advisory, compatibility, resource and bounded-negative-test gates remain incomplete unless the underlying record explicitly says otherwise.

Catalog inclusion, semantic role, or a proposed destination is not adoption authorization. No candidate was installed, imported, executed, enabled, or granted credentials.

## Next gate

First resolve the identity-level RaRa nine-versus-catalog-eleven mapping. Then select one bounded candidate at a time for exact current-release/distribution, transitive-rights, security, compatibility, resource and negative-test review. Preserve unknowns and use an upstream contribution only when the public behavior is independently useful and the destination is clear.

## Limits

R017 reconciles existing public catalog records and does not repeat their source inspections. It does not claim current security, performance, compatibility, production readiness or legal clearance.
