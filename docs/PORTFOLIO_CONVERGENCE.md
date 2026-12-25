# Portfolio convergence: upstream reconciliation R1

Observation date: 2026-12-21 (US Eastern). This is a bounded public portfolio census and a proposed allocation of qualification responsibility, not a software import, license clearance, or production-readiness claim.

The existing [upstream reuse policy](UPSTREAM_REUSE_POLICY.md) remains normative. The [research portfolio coverage](RESEARCH_PORTFOLIO_COVERAGE.md) record describes research coverage; this [machine-readable crosswalk](portfolio_upstream_crosswalk.json) links its relevant source catalogs and external identities at exact observed revisions. Source catalogs remain authoritative for their own dispositions and evidence. Update original evidence first; regenerate or reconcile this derived crosswalk when identities, pins, or decisions change.

## Census

| Public repository | Tracked blobs | Gitlinks | Relationship and responsibility |
| --- | ---: | ---: | --- |
| hyperfabric-evolution | 142 | 0 | Original; shared contracts, architecture, interoperability and portfolio coordination. |
| agent-conformance-lab | 171 | 0 | Original; independent benchmark/adaptor and upstream behavioral qualification, scoped tests and patch evidence. |
| acpx | 681 | 0 | Fork of openclaw/acpx; upstream contribution and synchronization workspace, not an independent package distribution. |
| pro-se-legal-assistant | 41 | 0 | Original; legal-domain prior art and qualified integration. Project license decision remains outstanding. |
| scientia-universalis | 36 | 0 | Original; scientific, mathematical and graph research reference qualification. |
| Total | 1,071 | 0 | Five non-truncated Git tree snapshots. |

The seven indexed source records yield **81 GitHub source occurrences, 78 distinct upstream identities and three repeated identities**. One occurrence is the ACPX fork/candidate workflow binding. The laboratory's own synthetic fixture and Scientia's six non-repository reference resources are outside the GitHub identity count. The lab has pinned scoped executions, historical patches, a locked development dependency manifest and synthetic adapters; these are not equivalent to every catalog entry having been installed or tested. The other catalogs are largely candidate/reference records, not an installed composite. Zero Gitlinks does not exclude vendored or independently copied files. This is not a full semantic duplicate or transitive dependency audit.

## Convergence decisions

| Source | Observed overlap/drift | Proposed single qualification lead |
| --- | --- | --- |
| A2A | Hyperfabric historic pin vs Lab pin, latter observed upstream head, 14 commits ahead. | Lab qualifies protocol/TCK behavior; Hyperfabric consumes supported contracts and evidence. |
| OpenClaw | Two Hyperfabric records (one unpinned); separate Lab historical patch. Default head 16,159 commits ahead of Hyperfabric historic pin in comparison. | Lab reconciles actual regression/patch intent against the current head; Hyperfabric consumes results. R018 remains unresolved by current-head equivalence. |
| NetworkX | Hyperfabric unpinned license hold vs Scientia reference pin; upstream 17 ahead. | Scientia evaluates graph functionality and exact artifact rights; Hyperfabric consumes a qualified graph contract; license hold stays. |
| ACPX | Historical census: four commits ahead and 89 behind on the observed fork main. Current upstream revalidation (2026-12-22) observes `openclaw/acpx` release head `219f35cfa63e2143f6133a2ba78f021376a260f8` (0.27.2), so the prior relationship is no longer treated as current. | Lab owns qualification evidence; fork remains a contribution/synchronization workspace. Re-derive any candidate against the current upstream head; R030 remains historical evidence, not replayed. |
| Eyecite | Legal research pin seven commits behind observed upstream head. | Pro Se owns citation parser qualification, not a new generic citation engine. |

Commit distance is not a defect, upgrade endorsement, or compatibility result. Related but distinct sources (e.g., A2A and its TCK; OpenTelemetry implementation and semantic conventions) must not be conflated.

## Coordinated upstream awareness

The crosswalk is the portfolio-level coordination record. Each source-owning repository remains authoritative for its own evidence, tests, rights decisions and qualification status; consuming repositories link to that evidence instead of copying an implementation or silently changing a pin. A new release, advisory, material license change or behavioral collision produces an explicit comparison entry and a proposed update. This checkpoint uses selective comparisons and does not install a new scheduler or background poller.

The current ownership map is:

- Agent Conformance Lab: behavioral qualification, scoped benchmark execution and patch/regression evidence.
- ACPX fork: contribution and synchronization workspace for openclaw/acpx; it is not treated as a second product implementation.
- Hyperfabric Evolution: cross-repository index, shared contracts and consumer coordination.
- Scientia Universalis: scientific, mathematical and graph-source qualification.
- Pro Se Legal Assistant: legal-domain source and integration qualification.

The active follow-up qualification gate is [Agent Conformance Lab issue #62](https://github.com/Footloose9/agent-conformance-lab/issues/62). The two Hyperfabric documentation files in this PR are the derived index and decision record. They are intentionally not a replacement for the source catalogs in the owning repositories. The corresponding owner records are [Agent Conformance Lab PR #64](https://github.com/Footloose9/agent-conformance-lab/pull/64) and [ACPX PR #8](https://github.com/Footloose9/acpx/pull/8).


### ACPX current upstream revalidation

On 2026-12-22 UTC, the upstream `openclaw/acpx` `main` was observed at exact commit `219f35cfa63e2143f6133a2ba78f021376a260f8`, the signature-verified `0.27.2` release. The release changes the package version from `0.27.1` to `0.27.2` and records fixes for embedded-turn session isolation, tool-call ID preservation, and impossible-date rejection in `sessions prune`.

The earlier four-ahead/89-behind comparison, candidate `52ecc50e7541ca1a016fdcce30ff6139673fba6d`, and parent `489a204f60bfb509df12079ab951cb141cca84a9` remain historical evidence. ACPX main now contains only the documentation synchronization records, with current head `dc7e6f4ba912145f010368f5613a244d67fa1e72`; no upstream code, dependency, package, release artifact, credential, or runtime behavior was adopted. Any future candidate must be re-derived against `219f35cfa63e2143f6133a2ba78f021376a260f8` and pass the existing compatibility and rights gates.

## ACPX: concrete patch collision

The fork main's own commits are governance changes, not a demonstrated independent production implementation. The candidate at `52ecc50e7541ca1a016fdcce30ff6139673fba6d` incorporates the upstream parent `489a204f60bfb509df12079ab951cb141cca84a9`; the selected scoped suite in [Lab PR #59](https://github.com/Footloose9/agent-conformance-lab/pull/59) passed 60 tests. This does not qualify release, Pages, or nightly workflow exposure.

R029 and R030 historical patch artifacts in the Lab touch the same 13 paths at their historical base. Read original Git blob bytes (not CRLF-transformed working-tree copies), and check both forward and reverse using `git apply --check` and `git apply --reverse --check` against a clean candidate. Both directions failed for both patches, and the candidate remained clean.

The semantic reconciliation is now stronger than textual applicability:

- Upstream commit `a8f638a10014787c058e63376a65829e53e6d12e` (fix(cli): normalize a padded model selector where the model metadata lives) is an ancestor of candidate parent `489a204f60bfb509df12079ab951cb141cca84a9`.
- The current upstream source contains the same model-selector normalization path and regression coverage for both idle and active queue owners whose stored catalog is absent.
- The candidate's corresponding source and test blobs match the upstream source at the observed candidate revision.
- Therefore R029's intended behavior is **UPSTREAM_RESOLVED_AND_PRESENT** for the candidate; replaying R029 would duplicate an existing fix.
- R030 is a distinct historical transport encoding (`set_cli_config_option`) but no separate failing behavior was demonstrated after the upstream fix. It remains **HISTORICAL_ALTERNATIVE**, preserved but not replayed.

The Lab should continue to retain both artifacts and run a purpose-built regression only if a new current-head failure appears. Do not automatically merge fork main or publish the upstream package identity. The crosswalk records exact artifacts, bindings, commit ancestry and test evidence. OpenClaw's R018 remains a separate unresolved comparison.


### Current A2A and OpenClaw follow-up

A2A's Lab source-registry pin `bdd9c9edfaeb11c33714fee059bd73c65ddda4d9` is the current A2A main head observed in this continuation and is 14 commits beyond Hyperfabric's historical pin. The A2A TCK remains at `5e6f37c2d38eb3d7684686243c34d365c83df49b`. The Lab remains the qualification owner; no protocol or TCK result is promoted here because no new run was executed.

OpenClaw's current main moved to `902de7fd0ef2a322d75b76461952b003ccc05ee`. The R018 artifact is pinned to historical base `cf5cf7a8c609d8b26bd81495634eda973a2e4742`; GitHub compares the current head as 17,266 commits ahead. Current source inspection of the three R018 paths did not find the patch's `silentPendingProviders` or silent-expiry marker pattern. An adapted current-head Vitest probe now reproduces two failures: both tests show `setPending(..., true)` still exposes `catalog.pendingProviders`. This is a negative result for the historical R018 intent, not a proposed fix. The current-architecture candidate is staged in [Agent Conformance Lab PR #63](https://github.com/Footloose9/agent-conformance-lab/pull/63): it separates expiry-triggered acquisition from interactive pending status, retains failure scope across partial publication, carries two current-head regression tests, and passed a focused 5/5 adversarial probe after the uncorrected snapshot failed 2/2 background assertions. Lab PR #63 is merged; upstream acceptance, production deployment and live-provider integration remain unestablished.
## Work selection and promotion

1. Existing behavioral evidence and actionable shared collisions take priority over adding another source or repository. ACPX intent reconciliation is first; A2A protocol qualification and then OpenClaw scoped intent follow. NetworkX and Eyecite rights/fit checks are bounded parallelizable research, not implicit adoption.
2. Prefer a published dependency when it satisfies the required capability, then a thin provider-neutral adapter; upstream a minimal fix when practical. Retain a fork only for contribution/necessary divergence. Import/vendoring or true synthesis of multiple implementations requires explicit demonstrated unmet capability, rights for exact artifacts and transitive components, attribution, security and compatibility evidence, and measurable benefit.
3. Keep one qualification lead per shared upstream capability, with consuming repositories referencing evidence and stable contracts rather than duplicating implementations. An indexed reference is not a dependency.
4. React to upstream releases, fixes, relevant advisories or material changes as described in the existing policy; compare against historical and active pins, qualify changes, and record a proposed update rather than moving every pin automatically. Use existing repo workflows/Dependabot where applicable. This checkpoint establishes seven selective comparisons, including the current A2A and OpenClaw heads, not a running new monitor.
5. Retain historical evidence; no source deletion, blanket merge, import, runtime change or implied rights clearance. Use scoped PRs and existing tests for future changes.

Unexamined private/local repositories and remaining upstreams require separate evidenced reconciliation. No other repository was modified by this checkpoint.


## Federated engineering operating policy

Scope: Agent Conformance Lab, ACPX, Hyperfabric Evolution, Pro Se Legal Assistant, Scientia Universalis and RaRa (post-submission development). Private operating-system authority and attestation requirements do not apply. Preserve competition submission branches.

## Operating cycle

Discover, develop, test, integrate, activate, reconcile. Evidence retention and archaeology support this cycle; they are not additional approval gates. Use ordinary repository permissions, existing GitHub-hosted execution and review. No local inference or credential changes. Maintain independent productive work when another change fails. Merge qualified changes after adversarial review; do not treat absent checks as passing.

## Priorities

1. Complete C017 activation: independent evidence ledger, selective restoration, successful candidate qualification and destination review.
2. Federate RaRa across all six repositories using existing native tools; reuse unchanged results and reconcile historical candidates before replay.
3. Develop substantive source changes and tests concurrently: ACL interoperability and benchmarks; ACPX upstream reliability; Hyperfabric deterministic mechanics; Pro Se jurisdiction-aware evidence; Scientia structural falsification; RaRa archaeology and restoration.
4. Improve efficiency and provenance through actual use. Advisory results are not completed engineering.

## Acceptance

Use revision-bound native tests, ordinary diff review and readback of actual integration. Retain failures without promoting partial restoration as completed work. Publish evidence independently of engineering heads. Use destination-local authority or the existing authorized GitHub connector; do not assume cross-repository token scope. Avoid redundant qualification and new orchestration where incumbent functionality suffices.
