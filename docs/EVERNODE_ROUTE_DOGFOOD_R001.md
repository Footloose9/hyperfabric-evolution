# Evernode Route Dogfood Fixture — R001

Status: public synthetic fixture; no live ledger or service data
Dependencies: route, asset identity, conservation, conversion, and receipt contracts

## Purpose

This fixture composes the new Hyperfabric primitives into one bounded Evernode-style route:

Xahau account → XAH Teleport service → XRPL settlement → NEAR Intents service → Solana destination

## What it exercises

- distinct XAH, EVR, XRP, and SOL identities;
- contiguous ledger/service route domains;
- same-asset XAH bridge conservation;
- explicit XRP→SOL conversion;
- exact NEAR Intents receipt binding;
- pending receipt refusal;
- route reordering refusal;
- cross-asset conservation refusal.

## What it does not claim

The fixture is entirely synthetic. It does not replay the Evernode hashes, identify a real solver, prove NEAR-chain settlement, establish common control, or verify the reported 17 swaps.

Those claims require separately qualified Xahau, XRPL, NEAR Intents, and Solana observations.

## Promotion path

1. Replace synthetic source anchors with validated public ledger objects.
2. Attach exact XAH Teleport and XRPL settlement receipts.
3. Attach NEAR order/solver receipts where available.
4. Attach Solana signatures and delivery amounts.
5. Re-run conservation and conversion checks.
6. Preserve any unresolved leg as EVIDENCE_GAP or INCONCLUSIVE.
