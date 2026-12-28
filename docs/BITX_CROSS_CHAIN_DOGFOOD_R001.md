# BITx Cross-Chain Dogfooding Contract R001

Status: research preview; synthetic/read-only only  
Date: 2026-12-28  
Parent investigation: BITx/XRPL threat evaluation

## Purpose

This contract extends the public-safe BITx/XRPL investigation methodology to other public ledgers without flattening chain-specific semantics. It is a qualification boundary for future adapters and fixtures, not a live monitor, wallet, signer, trading system, attribution engine, or cross-chain bridge.

The immediate goal is to dogfood the same evidence discipline across multiple chains:

1. identify the exact ledger object;
2. preserve source bytes and finality context;
3. normalize only the facts that are semantically comparable;
4. keep chain-specific mechanics in isolated adapters;
5. record evidence gaps and falsifiers instead of filling them with labels, timing, or topology.

## Publication boundary

Allowed:

- private-origin research that is explicitly based on public blockchain or protocol data and was intended for public release;
- exact public transaction identifiers and account addresses when necessary for independent reproduction;
- public protocol documentation and independently reproducible observations;
- synthetic fixtures that are clearly labeled synthetic;
- deterministic parsers, validators, and negative tests;
- aggregate graph statements supported by cited public observations.

Still excluded from this public repository:

- credentials, signing material, private access tokens, or wallet automation;
- internal filesystem paths and private operational configuration;
- raw roster-style dossiers or personal labels detached from evidence;
- unsupported identity, intent, criminality, or common-control claims;
- live polling, automatic alerting, trading, or bridge execution;
- treating a ticker, address label, timestamp, or shared venue as proof of equivalence or control.

Private research is therefore not withheld merely because it was conducted privately. It is published after converting it into source-linked, claim-bounded, reproducible public research.

## Common evidence envelope

Every adapter SHOULD emit a source-qualified observation with:

- network: exact network or chain identifier;
- source: public endpoint, archive, or protocol document;
- source_cutoff: immutable retrieval date/time where relevant;
- finality: chain-specific finality or confirmation state;
- object_id: exact transaction/block/event identifier;
- asset_ref: exact asset identity, never ticker-only;
- event_type: chain-native event classification;
- observed_fields: fields actually present in source data;
- completeness: complete, partial, or unknown;
- claim_class: observed, derived, synthetic, or rejected;
- falsifiers: observations that would disprove the proposed interpretation.

A normalized edge is valid only when both endpoint observations are independently qualified. A graph edge is not evidence of intent, control, causation, or economic profit by itself.

## Chain-specific minimum contracts

| Chain family | Exact identity and source facts | Semantics that must not be imported from XRPL |
|---|---|---|
| XRPL | network; ledger index/hash; transaction hash/index; account; currency plus issuer; AffectedNodes; meta.delivered_amount; AMM/Offer/TrustSet/Batch fields; amendment context | Batch parent/child, Tickets, Offers, trust lines, AMM effects, and delivered amounts are XRPL-specific |
| Xahau | network/ledger identity; transaction hash; account; native/token identifier; hook and emitted-event fields; finality | Hooks and emitted events are not XRPL Batch or AffectedNodes equivalents; protocol compatibility must be demonstrated per field |
| EVM | chain ID; block number/hash; transaction hash/index; sender/recipient; contract address; logs; traces where available; ERC-20 contract; approval/spender; receipt status | Logs are not a universal balance delta; ordering, traces, finality, reorg state, and token decimals require EVM-specific handling |
| Bitcoin | network; block hash/height; txid; input outpoints; output script and value; fee; confirmation count; replaceability where available | UTXO ownership and value flow are not account balances, trust lines, AMM reserves, or ERC-20 transfers |
| Solana | cluster; slot/blockhash; signature; account keys; program ID; instruction and inner-instruction data; mint; token-account deltas; commitment | Program instructions and inner instructions are not EVM logs or XRPL metadata; slot/commitment cannot be relabeled as generic finality |
| Cosmos/IBC | chain ID; height/hash; tx hash; message type; module/event attributes; denom and IBC trace; port/channel/sequence; acknowledgement/timeout; finalized height | IBC packet lifecycle is not a native transfer, and a denom trace is not an issuer identity or ticker identity |
| Other chains | exact protocol-native identity and a written adapter contract before inclusion | No adapter may inherit XRPL assumptions by analogy |

## Dogfooding test families

Each chain adapter must eventually provide deterministic offline fixtures for:

- exact asset identity versus same-symbol collision;
- successful and failed transaction states;
- partial source coverage;
- reorganization or finality uncertainty where applicable;
- multi-step execution with explicit causal links;
- declared amount versus observed delivered amount;
- fee and conservation accounting;
- duplicate transaction/event identifiers;
- unsupported attribution and common-control hypotheses;
- cross-chain edge rejection when either endpoint is incomplete.

The first implementation stage is documentation plus synthetic fixtures. No live adapter is claimed by this contract.

## Cross-chain graph rules

A cross-chain graph MAY connect observations only when:

- each endpoint has an exact network-qualified identity;
- each side has an independently cited public source;
- the edge type is explicitly stated, such as bridge packet, message, deposit, withdrawal, or correlation;
- the protocol’s causal mechanism is known and source-backed;
- finality and source completeness are recorded for both endpoints.

The following are insufficient:

- matching ticker or token name;
- matching account text across chains;
- close timestamps;
- shared exchange or venue name;
- graph proximity;
- similar transaction shapes;
- an unexplained price or liquidity movement.

If the causal mechanism cannot be independently established, the edge is EVIDENCE_GAP, not a transfer or control edge.

## Status vocabulary

- REPLAYABLE: public source and deterministic fixture/parser support the claim.
- PUBLIC_PROTOCOL: protocol documentation supports the rule, but no transaction replay is asserted.
- PUBLIC_SYNTHETIC: fixture or graph is intentionally synthetic.
- EVIDENCE_GAP: relevant observation is incomplete or not independently reproducible.
- REJECTED: proposed inference fails an identity, completeness, causality, or attribution gate.
- HOLD: potentially useful material is not publishable under the repository boundary.

## Current dogfooding status

| Area | Status | Meaning |
|---|---|---|
| XRPL BITx evidence and Batch replay contract | REPLAYABLE / EVIDENCE_GAP by claim | Existing research is separated into observed mechanics, derived accounting, unresolved causation, and withheld material |
| Generic evidence envelope | PUBLIC_SYNTHETIC | Existing Hyperfabric primitives validate typed synthetic observations offline |
| Xahau adapter | PUBLIC_PROTOCOL | Contract only; no live adapter or transaction claim |
| EVM adapter | PUBLIC_PROTOCOL | Contract only; no live adapter or transaction claim |
| Bitcoin adapter | PUBLIC_PROTOCOL | Contract only; no live adapter or transaction claim |
| Solana adapter | PUBLIC_PROTOCOL | Contract only; no live adapter or transaction claim |
| Cosmos/IBC adapter | PUBLIC_PROTOCOL | Contract only; no live adapter or transaction claim |
| Cross-chain graph | PUBLIC_SYNTHETIC | Existing synthetic graph can be used for negative tests; no live bridge or cross-chain causation claim |

## Acceptance gates for future adapters

Before an adapter is treated as integrated:

1. protocol identity and finality rules are documented;
2. public source fields are mapped without lossy identity conversion;
3. offline positive and negative fixtures pass;
4. incomplete-source fixtures fail closed;
5. duplicate and reorg/finality cases are covered where applicable;
6. cross-chain edges require both independently qualified endpoints;
7. no credentials, wallet actions, pollers, or unsupported attribution are introduced;
8. exact-head CI passes;
9. maintainer review remains separate from automated test success.

## Next bounded work

The next safe increment is one small adapter contract or fixture family at a time, beginning with a synthetic EVM event-versus-balance-delta case and an XRPL same-symbol/different-issuer negative case. A later increment may add a public-source replay only after the exact source bytes, network, finality, and reproduction procedure are pinned.
