# BITx / XRPL ChatGPT research recovery index R004

Status: public research assimilation index; not a forensic verdict, attribution finding, trading signal, or production watch.
Integration date: 28 December 2026.
Capability class: RESEARCH_DOC_ONLY.
Publication class: PUBLIC_ORIGINAL plus PUBLIC_PROTOCOL.

## Why this index exists

The initial R001/R002 recovery captured the primary BITx/DipKing liquidity-shock arithmetic, the September corpus, signer/conservation work, nine-sale route reconstruction, the separate rippling lane, and the bounded watch protocol. A second exhaustive ChatGPT/Library search found additional material that was distinct enough to preserve as its own recovery layer.

The search covered prior ChatGPT context and Library records for BITx, DipKing, XRPL watch automation, Batch and ALLORNOTHING, partial payments, AMM and DEX effects, Offers and deleted Offers, maker reconciliation, MEV/bot hypotheses, funding and rippling, issuer authority, LP locking, network graphs, mesh defense, adversarial review, and cross-chain dogfooding.

The Library search returned 99 matching records representing 19 unique artifact names after deduplication. Duplicate PDFs, Markdown exports, rendered previews, and repeated excerpts were treated as copies of source material, not separate findings.

## Recovered Batch layer

The additional Batch-defense research adds the following source-bound observations:

- Two distinct ALLORNOTHING Batch parents were reconstructed at validated ledger 108241726, with parent indices 102 and 116.
- The first parent contained TrustSet, Payment, and Payment children; the second contained OfferCreate and Payment children.
- All five examined children returned tesSUCCESS.
- The two outer parent fees were 66 and 60 drops, for 126 drops combined. Those fees remain separate from the child trading-account balance changes.
- Outer account, sponsor, BatchSigner, inner executor, and raw transaction account are distinct typed roles. Role equality or repeated sponsorship does not prove common beneficial ownership.
- The second preparatory OfferCreate used immediate-or-cancel and sell-designated flags. Declared limits and minimum fields are not substitute execution quantities.
- The first preparatory operation declared a larger SendMax than the actual XRP debit. Actual AccountRoot/RippleState deltas and delivered metadata govern accounting.
- Batch supplies atomic failure semantics and conditional execution coordination. The evidence does not establish that Batch was necessary for the shock, bypassed AMM reserve mathematics, or proves intent.

A historical owner-local R003 receipt reported 32 offline mathematical and graph-negative assertions and a Batch parent/child parser extension into the external daily watch. That receipt is preserved as historical evidence; it was not rerun in this recovery turn and is not represented as current CI.

## Recovered liquidity-defense layer

The additional defense work preserves two separate falsification results:

1. LP locking or blackholing prevents LP redemption by the holder; it does not prevent permissionless swaps against the AMM reserves. A locked pool can still suffer adverse reserve repricing.
2. A synthetic ten-token complete graph has 45 internal pair edges. One XRP bridge is a single cut dependency: removing it leaves 0/10 nodes reachable. Three independent XRP bridges retain 10/10 after one bridge fails.

The second result is entirely synthetic. It demonstrates topology resilience, not economic robustness. Connectivity, executable depth, quote liability, issuer quality, LP concentration, fee policy, correlated routes, and market-reference quality remain separate metrics.

The recovered candidate controls are:

- exact asset and issuer identity on every node and edge;
- signed source freshness and ledger-pin checks;
- quarantine of newly created underpriced pools for owned automation;
- worst-case quote liability and self-owned resting-order exposure;
- correlated-pool and single-bridge stress tests;
- graph cut-set sensitivity separate from LP permanence;
- human review and source-completeness gates for anomaly alerts.

No control in this document can halt third-party public-AMM trading or authorize signing.

## Recovered adversarial review

The adversarial review found the arithmetic internally consistent while identifying these remaining gates:

- arithmetic consistency is not raw-source authentication, independent consensus, attribution, profit, or victim-damage proof;
- BITx/DipKing liquidity repricing and reported same-code counterfeit/rippling exposure must remain separate investigations;
- seven deleted Offers remain unqualified; the bounded corpus contains 42 maker-reconciled Offer portions;
- complete public reproduction, privacy-safe maker-effect fixtures, adversarial QA, and legal/editorial review remain required before flagship publication;
- watch signals and tips must never be promoted automatically into accusations or confirmed ledger claims.

## Watch and deployment boundary

The recovered ChatGPT watch and local candidate are historical external/read-only work:

- the watch was scheduled observation with conditional alerting, not a 24/7 chain-ingestion service;
- the local candidate reported historical offline guardrail success and a bounded two-provider probe, but sampled account histories were incomplete;
- no wallet, signer, trade, capital movement, automatic intervention, or Root-native monitor is established by this material.

The durable public watch boundary remains [BITX_THREAT_WATCH_SPEC_R001.md](BITX_THREAT_WATCH_SPEC_R001.md).

## Cross-chain dogfooding status

Prior ChatGPT work proposed chain-specific adapters and a shared evidence graph for XRPL/Xahau, EVM, Bitcoin, Solana, Cosmos/IBC, Litecoin, and privacy chains. Existing Hyperfabric public code already contains synthetic chain-scoped evidence primitives and several chain-specific synthetic examples.

No live cross-chain threat monitor, bridge reconciler, EVM trace replay, Bitcoin attribution engine, Solana/Cosmos live adapter, or cross-chain identity inference was demonstrated. The correct dogfood rule is:

- reuse the evidence grades, source-completeness gates, typed edges, replay budgets, and abstention behavior;
- keep XRPL currency-plus-issuer, Batch, affected-node, and delivered-payment semantics XRPL-specific;
- use EVM contract/log/trace and proposer-order semantics only for EVM fixtures;
- use Bitcoin UTXO/outpoint/confirmation semantics only for Bitcoin fixtures;
- use Solana slot/instruction/program/mint semantics only for Solana fixtures;
- use Cosmos chain-id/denom/IBC packet/acknowledgement semantics only for Cosmos fixtures;
- require independently evidenced bridge records on both chains before creating a cross-chain edge;
- never infer equivalence from a ticker, address label, timestamp, or graph proximity.

The synthetic issuer-exact replay contract is being developed separately in [PR #220](https://github.com/Footloose9/hyperfabric-evolution/pull/220).

## Disposition

### Already assimilated

- primary incident arithmetic and public anchors;
- September Phase 3–8 corpus;
- R002 Batch/threat-vector synthesis;
- signer/authorization and conservation findings;
- nine-sale route reconstruction;
- separate funding/rippling lane;
- bounded watch specification;
- synthetic issuer-exact replay contract.

### Public-safe additions from R004

- Batch parent/child role and fee rules;
- partial-payment and OfferCreate accounting cautions;
- LP-lock versus swap falsification;
- synthetic mesh cut-set experiment;
- adversarial release gates;
- cross-chain dogfood boundary.

### Still source-bound or requiring reproduction

- raw local source hashes and scripts;
- individual account rosters and maker-effect records;
- the historical 32-assertion receipt;
- representative same-code rippling victim transactions;
- any beneficial-ownership, intent, profit, fraud, or damages conclusion.

## Next reproducible work

1. Re-run the Batch parent/child controls from public source bytes with amendment-matched context.
2. Compare the Batches against benign wallet/DEX Batch cohorts and sequential unbatched counterfactuals.
3. Add the synthetic mesh controls to chain-scoped cross-chain fixtures.
4. Reconstruct representative same-code/rippling transactions with exact issuer and NoRipple state.
5. Preserve all source disagreement or incomplete pagination as EVIDENCE_GAP.
