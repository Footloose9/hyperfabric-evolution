# Route Conservation Contract — R001

Status: public research primitive; synthetic/read-only only
Dependency: exact cross-chain asset identity

## Purpose

After an asset is identified exactly, Hyperfabric needs a deterministic way to test whether a route leg accounts for its input, output, and fee. This contract performs same-asset reconciliation only.

## Rule

For a complete, finalized leg:

`input = output + fee`

A mismatch is retained as MISMATCH. An incomplete, unknown, unfinalized, or reorganized leg is INCONCLUSIVE. It is never treated as zero or silently repaired.

## Boundaries

- Input, output, and fee must use the exact same canonical asset identity.
- Decimal strings are used instead of binary floating-point values.
- Fee assets are explicit and cannot differ from the conserved asset.
- Cross-asset conversion is refused and requires a separate conversion-rate or service-receipt contract.
- Conservation does not prove ownership, intent, attribution, bridge success, or finality.
- A passing synthetic reconciliation is not a live-ledger verification.

## Evernode application

The XAH Teleport and host-drain legs can use same-asset conservation where exact source and destination objects are available. The XAH-to-XRP conversion cannot be treated as same-asset conservation; it requires an explicit conversion assertion with source trade evidence, destination payment evidence, fees, and exchange-rate context.

Likewise, the XRP-to-SOL NEAR Intents route requires separate source payment, intent-order, solver-settlement, and Solana-delivery observations. A matching total alone is insufficient.

## Dogfooding sequence

1. Apply same-asset checks to Xahau host-drain and bridge legs.
2. Add explicit conversion assertions for XAH→XRP and XRP→SOL.
3. Attach service receipts where available.
4. Preserve mismatches and inconclusive legs in the evidence register.
5. Require all route-level accounting to identify every unresolved leg.
