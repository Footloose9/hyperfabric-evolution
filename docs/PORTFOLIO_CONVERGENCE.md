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
| OpenClaw | Two Hyperfabric records (one unpinned); separate Lab historical patch. Default head 16,159 commits ahead of Hyperfabric historic pin in comparison. | Lab reconciles actual regression/patch intent; Hyperfabric consumes results. |
| NetworkX | Hyperfabric unpinned license hold vs Scientia reference pin; upstream 17 ahead. | Scientia evaluates graph functionality and exact artifact rights; Hyperfabric consumes a qualified graph contract; license hold stays. |
| ACPX | Actual fork; four commits ahead and 89 behind upstream on observed fork main, separate upgrade candidate matches observed upstream pin. | Lab qualifies behavior; fork holds proposed upstream contributions. Not two product implementations. |
| Eyecite | Legal research pin seven commits behind observed upstream head. | Pro Se owns citation parser qualification, not a new generic citation engine. |

Commit distance is not a defect, upgrade endorsement, or compatibility result. Related but distinct sources (e.g., A2A and its TCK; OpenTelemetry implementation and semantic conventions) must not be conflated.

## ACPX: concrete patch collision

The fork main's own commits are governance changes, not a demonstrated independent production implementation. The candidate at `52ecc50e7541ca1a016fdcce30ff6139673fba6d` incorporates the upstream parent `489a204f60bfb509df12079ab951cb141cca84a9`; the selected scoped suite in [Lab PR #59](https://github.com/Footloose9/agent-conformance-lab/pull/59) passed 60 tests. This does not qualify release, Pages, or nightly workflow exposure, nor substantiate older patch-specific regressions.

R029 and R030 historical patch artifacts in the Lab touch the same 13 paths at their historical base. Read original Git blob bytes (not CRLF-transformed working-tree copies), and check both forward and reverse using `git apply --check` and `git apply --reverse --check` against a clean candidate. Both directions failed for both patches. Candidate remained clean. This is evidence against blind replay, not proof that the intended fixes are missing or already present. Preserve both artifacts; reconstruct expected behavior, compare current code, and execute purpose-built regressions on the candidate before choosing whether to submit a minimal upstream fix. Do not automatically merge fork main or publish the upstream package identity. The crosswalk records exact artifacts, bindings and test exit status. OpenClaw's R018 remains a separate unresolved comparison.

## Work selection and promotion

1. Existing behavioral evidence and actionable shared collisions take priority over adding another source or repository. ACPX intent reconciliation is first; A2A protocol qualification and then OpenClaw scoped intent follow. NetworkX and Eyecite rights/fit checks are bounded parallelizable research, not implicit adoption.
2. Prefer a published dependency when it satisfies the required capability, then a thin provider-neutral adapter; upstream a minimal fix when practical. Retain a fork only for contribution/necessary divergence. Import/vendoring or true synthesis of multiple implementations requires explicit demonstrated unmet capability, rights for exact artifacts and transitive components, attribution, security and compatibility evidence, and measurable benefit.
3. Keep one qualification lead per shared upstream capability, with consuming repositories referencing evidence and stable contracts rather than duplicating implementations. An indexed reference is not a dependency.
4. React to upstream releases, fixes, relevant advisories or material changes as described in the existing policy; compare against historical and active pins, qualify changes, and record a proposed update rather than moving every pin automatically. Use existing repo workflows/Dependabot where applicable. This checkpoint establishes five selective comparisons, not a running new monitor.
5. Retain historical evidence; no source deletion, blanket merge, import, runtime change or implied rights clearance. Use scoped PRs and existing tests for future changes.

Unexamined private/local repositories and remaining upstreams require separate evidenced reconciliation. No other repository was modified by this checkpoint.
