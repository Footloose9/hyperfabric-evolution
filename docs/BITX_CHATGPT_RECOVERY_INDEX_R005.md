# BITx/XRPL ChatGPT Recovery Index R005

Status: research preview; public-data recovery and assimilation index
Date: 2026-12-28
Parent: BITx/XRPL threat evaluation; R004 recovery index

## Purpose

This index records a third-pass recovery of prior ChatGPT and Library research relevant to the BITx/XRPL investigation. Private-origin research based on public blockchain and protocol data is included when it can be expressed as source-linked, claim-bounded public research.

This document does not claim that every historical result is current or independently rerun. Historical receipts remain historical until the exact source bytes, ledger context, and reproduction procedure are pinned again.

## Newly recovered research classes

### Personal XRPL Quant System R003

The recovered quant-system research contributes:

- paper-trading and deterministic replay boundaries rather than an execution oracle;
- exact asset identity as currency plus issuer;
- exact XRP drops and issued-asset arithmetic;
- protocol-exact requirements for funded CLOB liquidity, autobridging, transfer fees, trust-line state, amendment state, auction-slot fees, and AMM/CLOB interaction;
- differential testing against rippled as a protocol reference;
- version-pinned xrpl.js and independent xrpl-py comparison;
- selective reuse of Hummingbot, Atlas, P05, vectorbt, NautilusTrader, Freqtrade, LEAN, Backtrader, and CCXT as adapters or references;
- no signing, submission, capital movement, or wallet-secret access.

Disposition: PUBLIC_PROTOCOL plus HISTORICAL_REPORTED methodology. It strengthens the replay and dogfooding contract; it does not authorize live trading or wallet behavior.

### Core10 and Guy Fawkes AMM registries

Multiple versioned registry snapshots were recovered, including:

- guy_fawkes_openclaw_registry.xlsx;
- guy_fawkes_openclaw_registry(1).xlsx;
- guy_fawkes_openclaw_registry(3).xlsx;
- guy_fawkes_openclaw_registry(4).xlsx.

The snapshots contain historical exact currency/issuer identities, AMM/reserve observations, LP-holder and lock-status fields, issuer-authority fields, and Core10 pair coverage. Later snapshots report 28/28 core-pair coverage, with snapshot-specific counts such as 72 fully locked and 65 partially locked pools.

Disposition: reusable public-data schema and historical snapshot lineage. Currentness, ownership, control, and permanence remain snapshot-qualified and require independent replay.

### Phase 8, R017–R023B, and R030 cohorts

Recovered historical receipts report:

- 4,374 AMMs, 4,355 assets, 159 LP holders, and 89 historical pool creators in a Phase 8 census;
- 4,353 prior unique AMM accounts at ledger 106749908;
- 40-pool snapshot, 2,460 route replays, 45/45 Core10 pair associations, 236 historical AMM accounts, 155 LP positions, and a 293-node/722-edge graph;
- bounded cohorts containing 11 deposits, 6 withdrawals, 1 creation, and 1 vote;
- a separate bounded cohort reporting 63 wallet-originating transactions, 42 deposits, 16 withdrawals, 5 votes, and 58 exact LP mint/burn reconciliations.

Disposition: HISTORICAL_REPORTED. These are separate cohorts and must not be combined into one current census or promoted without scope-specific source replay.

### BitX mesh and routing observations

Earlier context reports that removing a BitX pool from Gallows halted observed mesh traffic and restoring it resumed traffic. BitX was described as a set of many small, highly connected, sometimes zero-fee pools. A separate historical observation reported a Match Stick AMM create/deposit sequence with 77,519,631 units in each event, while complete lifetime deposit history was not recovered.

Disposition: HYPOTHESIS and OBSERVED_EVENT, not proof of control, intent, manipulation, or a network-wide supernode. The required falsifier is controlled graph-cut and route-flow replay with unrelated-pool controls.

### Atlas normalization and exact-payment replay

Recovered context reports deterministic Atlas normalization, exact XRP/RLUSD/mXRP identities, AMM/Offer normalization fixes, a bounded ledger 107734681 observation, exact Payment playback, and an effect graph.

Disposition: reusable evidence-envelope and playback methodology. Public promotion requires re-pinning the exact transaction source and ledger context.

### ANON and MASK role-separation research

Recovered historical work includes an ANON AMMCreate record at ledger 91919148 and a role-separation finding distinguishing creator, issuer, AMM, and LP holder. Narrative funding figures were not accepted as actual creation funding. MASK ladder research recorded one partial fill and three canceled unfilled sells; profitability remained unproven.

Disposition: HISTORICAL_REPORTED examples for declared-versus-observed accounting, role separation, and cancellation handling.

### Rippling-drainer and bot-network research

The recovered material separates third-party reports about same-code/different-issuer assets and rippling from independently reproduced funding transfers. It requires exact issuer identity, pre-transaction NoRipple state, victim-level ledger deltas, and representative transaction replay before treating a drain claim as established.

Disposition: PUBLIC_PROTOCOL plus EVIDENCE_GAP. Funding edges do not establish ownership, signer control, intent, or crime.

## Integration into the investigation

The recovery is assimilated into the Hyperfabric investigation as follows:

| Recovery class | Integrated use |
|---|---|
| Quant System R003 | Protocol-exact replay requirements and differential-oracle roadmap |
| AMM registries | Historical topology/schema lineage and snapshot-qualified lock analysis |
| Phase 8/R017–R030 cohorts | Cohort-scoped evidence inventory and graph/replay provenance |
| BitX mesh observations | Controlled graph-cut hypothesis and falsifier design |
| Atlas replay | Exact identity, effect graph, and source-qualified playback |
| ANON/MASK | Role separation, declared-versus-observed accounting, and fill/cancel controls |
| Rippling research | Same-code issuer separation, NoRipple reconstruction, and attribution boundary |

## Claim classes

- PUBLIC_ORIGINAL: independently reproducible public-ledger observation.
- PUBLIC_PROTOCOL: official protocol rule or documented mechanism.
- PUBLIC_SYNTHETIC: deterministic fixture or graph test.
- HISTORICAL_REPORTED: prior bounded receipt not rerun in this pass.
- HYPOTHESIS: plausible interpretation requiring discriminating tests.
- EVIDENCE_GAP: source, completeness, or causation unresolved.
- HOLD: requires further source recovery or review before publication.

## Explicit non-claims

This recovery does not establish:

- a unified controller or common beneficial owner;
- criminal intent, theft, market manipulation, or damages;
- that all deleted Offers were executed;
- that gross XRP receipts equal profit;
- that BitX was a validator/orderer MEV event;
- that mesh centrality proves deliberate routing control;
- that historical registry lock status is current;
- that any live wallet, signer, trading, polling, or alerting capability exists.

## Next bounded implementation

The next repository increment should be one small deterministic fixture family at a time:

1. protocol-oracle fixture for declared versus delivered amounts;
2. same-symbol/different-issuer and NoRipple negative cases;
3. historical cohort schema with scope and source-cutoff fields;
4. controlled graph-cut synthetic test for BitX centrality;
5. exact-source replay for one Atlas/ANON/MASK case;
6. exact-head CI and contribution-integrity verification.

