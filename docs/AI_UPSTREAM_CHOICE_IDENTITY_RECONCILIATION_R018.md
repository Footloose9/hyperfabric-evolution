# AI upstream choice identity reconciliation — R018

**Repository:** `Footloose9/hyperfabric-evolution`  
**Review date:** 2026-12-23 UTC  
**Parent:** [R017](AI_UPSTREAM_CHOICE_RECONCILIATION_R017.md)  
**Machine-readable record:** [ai_upstream_choice_identity_reconciliation_r018.json](ai_upstream_choice_identity_reconciliation_r018.json)

## Result

The original RaRa dossier resolves the apparent count discrepancy. The nine RaRa Hyperfabric choice candidates are historical branches in the preserved Hyperfabric checkout. The eleven current public catalog entries are external upstream projects. They are distinct scopes, not two incomplete enumerations of one candidate set.

R018 therefore changes the reconciliation status from R017's provisional `NOT_MAPPED` to `RESOLVED_DISTINCT_SCOPES`.

## Source boundary

- RaRa dossier: `C:\Users\iamhu\Documents\_RaRa_Dossiers\20261222-CURRENT_MAIN_QUALIFICATION_HYPERFABRIC_CHOICE_RECONCILIATION.md`.
- Historical qualification point: `12afb02def688e0b98a69fee137c89989ebdd39b`.
- Source dossier's live-head comparison: `0c9688f6ac6e65f2c4e7bba862105fce9815bb43`.
- The dossier expressly states that no historical branch was eligible for direct cherry-pick without new scoped requalification.

## Nine historical RaRa candidates

| Historical branch | Functional interpretation | Disposition |
| --- | --- | --- |
| `brainhub/observed/6511f538...` | 61-file historical portfolio snapshot; not a coherent change unit | Preserve historical evidence; no direct restoration |
| `research/github-main-observed` | Broad historical observation lineage; not a clean additive feature | Preserve observation lineage; no direct restoration |
| `docs/bitx-public-evidence-mev-research-20261120` | BITx/MEV research represented by current or evolved files | Retain current main; no patch |
| `docs/contributor-pr-workflow-20261120` | Historical governance wording | Review only if a present gap appears; no patch |
| `docs/public-multichain-explorer-wallet-research-20261120` | Explorer/wallet research represented in current architecture | Retain current main; no patch |
| `docs/reciprocal-priority-guidance-r001` | Large historical composite, not an atomic change | Preserve composite; no direct restoration |
| `feat/public-crosschain-research-portal-20261120` | Portal and contributor-guide work carried forward and evolved | Retain current main; no patch |
| `feat/xrpl-synthetic-typed-event-conformance-20261120` | Typed-event conformance already byte-identical to current main | Already assimilated; no patch |
| `research/upstream-leverage-20261120` | Source register already identical; leverage document evolved | Retain current main; no patch |

## Eleven current external catalog entries

The separate public upstream catalog contains: MCP Python SDK, OpenTelemetry Python, in-toto, A2A Protocol, OpenClaw, LangGraph, CrewAI, Temporal Python SDK, Sigstore Cosign, OSV-Scanner and CycloneDX Python library.

These remain governed by R017's independent pending-choice records. The historical branch dispositions do not adopt, reject or otherwise decide any external catalog entry.

## Maintainer decision

- Historical branch restoration: **not authorized**.
- Direct cherry-pick or composite transplant: **not justified**.
- Current main: **preferred baseline**.
- External upstream adoption: **not authorized**.
- Next action: identify a current function-specific gap and prepare a new narrow, source-bound proposal with normal tests and review.

## Limits

R018 uses the retained RaRa dossier and does not re-run the historical census or reopen Clawmas. The truncated branch label is preserved as reported; no missing suffix is inferred. The result distinguishes scopes and does not claim that thematic similarity establishes implementation equivalence.
