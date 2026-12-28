# XRPL transaction-index replay contract R001

Status: public synthetic research implementation.
Issue: #144 — issuer-exact transaction-index replay and cross-venue liquidity qualification.
Capability class: OFFLINE_SYNTHETIC_FUNCTION.
Publication classes: PUBLIC_ORIGINAL and PUBLIC_PROTOCOL.

## Purpose

The recovered investigation identified several failure modes that must be made deterministic before any historical result is called reproducible:

- joining issued assets by ticker instead of the full currency-plus-issuer identity;
- reconstructing state at ledger close instead of the transaction index;
- counting a Batch parent, child, or venue effect more than once;
- treating outer account, sponsor, BatchSigner, inner executor, and raw transaction account as one identity;
- treating a deleted Offer as an executed fill;
- converting incomplete source coverage into a negative finding.

This R001 contract turns those rules into a small, offline, public-only fixture boundary. It uses fictional sim identifiers and never queries XRPL, stores keys, signs, submits, trades, attributes people, or claims live monitoring.

## Contract

A replay candidate declares:

1. exact AssetIdentity values;
2. one validated XRPL ledger and transaction index;
3. a synthetic source boundary with an explicit completeness flag;
4. typed Batch-family roles;
5. delivered amounts;
6. signed venue deltas keyed by transaction, venue, and exact asset.

A candidate is REPLAYABLE only if:

- all candidates use the same validated ledger;
- the requested target ledger, when supplied, matches;
- transaction hashes are unique;
- source coverage is complete;
- every candidate uses exactly the expected asset identities;
- delivered amounts contain those exact identities;
- venue effects are not duplicated.

Otherwise the result is REJECTED or EVIDENCE_GAP, not a promoted finding.

## Offer rule

Deletion is not a fill. The classifier returns UNKNOWN_DELETION unless a complete source and a positive delivered balance delta establish a fill, or an explicit disposition identifies a cancellation, expiration, or unfunded removal. Incomplete source returns EVIDENCE_GAP.

## Role rule

Batch roles are preserved as typed fields even when two fields contain the same synthetic value. The contract never infers common beneficial ownership, signing authority, intent, or coordination from role equality.

## Deterministic accounting rule

Amounts are decimal strings parsed with Decimal; no binary floating-point arithmetic is used. Venue totals are keyed by (venue, exact asset) and each transaction/venue/asset effect may appear once. This is a fixture contract, not an XRPL decoder or consensus proof.

## Negative controls

The test suite includes:

- same ticker with a different issuer;
- incomplete source coverage;
- duplicate transaction hash;
- mixed validated ledgers;
- typed role preservation;
- deleted Offer with no fill proof;
- cancelled Offer;
- incomplete deleted-Offer source;
- positive delivered amount without a proven balance delta.

## Reproduction

From the repository root:

    python -m unittest tests.test_xrpl_replay_contract -v

The repository-wide suite remains the acceptance gate. A passing synthetic test demonstrates only this bounded offline contract; it does not reproduce the local investigation corpus or establish a live ledger result.

## Boundaries

This implementation is not:

- a live XRPL RPC client or ledger crawler;
- an issued-asset balance indexer;
- a wallet, signer, trading engine, or execution policy;
- a controller/identity attribution system;
- proof of market value, profit, fraud, MEV, or common control;
- a replacement for independent public-ledger reproduction.

The next research layer should instantiate public, source-pinned fixtures from at least two XRPL providers without adding credentials or automatic background polling.
