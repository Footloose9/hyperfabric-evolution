# BITx threat watch specification — public bounded R001

Status: proposed public research protocol.
Capability class: RESEARCH_DOC_ONLY.
Deployment claim: none. This file does not create a background poller, crawler, alerting service, wallet, signer, trading engine, or automatic intervention.

## Purpose

Preserve the substance of the earlier XRPL/BITx threat watches in a reproducible form. The watch is an evidence-collection and abstention protocol, not an accusation engine.

## Watch dimensions

### Asset and issuer identity

For every issued asset record network, exact currency representation, issuer, trust-line orientation, validated ledger, source timestamp, issuer flags, signing-key state, and transfer-policy observations where relevant. Never join by ticker alone. Native XRP has no issuer.

### Venue and liquidity state

For each AMM or DEX venue record exact pair identities, AMM pseudoaccount and object type, reserves at the relevant ledger and transaction index, LP-token supply and fee, Offer evidence, source pagination, and whether the observation is historical, near-tip, stale, or unavailable.

Keep integration coverage, LP permanence, issuer authority, market depth, and operational status separate.

### Transaction-family mechanics

Record validated ledger index and hash, transaction hash and index, Batch parent and child, submitter/sponsor/fee-payer/signer roles, results, delivered metadata, AccountRoot/RippleState/AMM/Offer effects, asset conservation, native-XRP deltas, and whether ordered execution is established.

A deleted Offer is not automatically an executed fill. A metadata node order is not automatically a path execution trace.

### Typed account graph

Use typed edges: funded, fee-sponsored, signed, held-asset, created-venue, used-venue, maker-offer, and received-transfer. A funding edge, vanity label, shared venue, timing coincidence, or same ticker is not proof of common control. Public output must not publish raw account rosters or identity claims.

### Same-code rippling lane

Keep same-currency-code cross-issuer behavior separate. Require exact identities, trust-line flags, validated effects, a public protocol explanation, and a different-issuer control case. Do not bridge the rippling hypothesis into the November AMM/DEX event without independent evidence.

## Evidence packet

Each observation should include:

network
ledger_index
ledger_hash
transaction_hash(es)
transaction_index(es)
exact_asset_keys
source_endpoint_or_explorer
query_method
capture_utc
validated_status
pagination_complete
raw_content_digest_or_reproduction
observed_facts
derived_calculations
alternative_explanations
falsifier
evidence_class
review_status

Missing required fields downgrade the result to EVIDENCE_GAP or UNKNOWN.

## Alert labels

These are research triage labels, not guilt scores:

- INFO: source-qualified routine or low-significance change.
- REVIEW: reproducible material anomaly requiring human interpretation.
- EVIDENCE_GAP: source incomplete, stale, conflicting, or unavailable.
- HOLD_PUBLICATION: privacy, rights, attribution, or reproducibility gate unresolved.

No label authorizes a wallet block, public accusation, transaction signing, trade, takedown, or automated response.

## Required negative controls

Test ordinary cross-venue arbitrage; shallow-pool repricing; Offer cancellation, expiration, and unfunded removal; successful versus failed Batch children; stale or partial histories; wrong issuer with the same ticker; AMM-only, DEX-only, and mixed routes; provider disagreement; later similar transactions without causal bridges; and funding graphs that branch or reconverge without proving common control.

## Cadence and operational boundary

The public repository provides no deployed watch. A future implementation may be manual, opt-in and rate-limited, or an offline replay of captured public evidence. It must declare source limits, privacy, backoff, marker completion, deduplication, stale-data handling, and failure abstention. It must not use signing keys, submit transactions, move capital, or run an unreviewed background service.

## Recovered status

The earlier ChatGPT watch work covered these dimensions and separated historical backfill from near-tip observation. It was an external observer, not a 24/7 XRPL crawler or protected runtime. This specification is the durable public integration of that research concept; implementation remains a separate reviewable issue.
