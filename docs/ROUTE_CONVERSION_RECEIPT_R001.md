# Conversion and Service Receipt Contract — R001

Status: public research primitive; synthetic/read-only only
Dependency: exact asset identity and same-asset conservation

## Purpose

Same-asset conservation is insufficient for XAH→XRP or XRP→SOL. Those legs require an explicit cross-asset conversion assertion and, when available, a service receipt binding the source and destination amounts.

## Contract

Every conversion must declare:

- exact source asset identity and amount;
- exact destination asset identity and amount;
- mechanism, such as DEX trade, intent swap, bridge conversion, or manual exchange;
- claim class and link type;
- source/destination completeness and finality;
- receipt reference where a service layer is involved;
- evidence basis for derived or hypothetical claims.

An effective rate is descriptive arithmetic only. It is not proof of a swap, user intent, solver identity, bridge success, or economic profit.

## Receipt rules

- A SERVICE_RECEIPT link must reference a receipt.
- Receipt source and destination assets and amounts must match the conversion exactly.
- PENDING, FAILED, UNKNOWN, partial, or incomplete receipts cannot produce a settled conversion finding.
- Correlated legs assess as CORRELATION_ONLY.
- Hypotheses require HYPOTHESIS_ONLY.
- Same-asset conversions are refused and must use conservation instead.

## Evernode application

The reported XRP-to-SOL route can be represented as:

XRPL XRP payment → NEAR Intents receipt → Solana SOL settlement

The receipt contract leaves room for the missing NEAR order IDs, solver receipts, selected bridge route, fees, and exact Solana signatures. A reported total of approximately 411 SOL is not accepted as proof of all 17 individual conversions.

Likewise, XAH→XRP requires source XAH evidence, destination XRP evidence, and an explicit DEX/bridge/conversion mechanism. It cannot be reconciled by same-asset conservation.

## Dogfooding sequence

1. Attach exact XAH/XRP/SOL identities.
2. Add source and destination ledger observations.
3. Bind any NEAR Intents or bridge receipt.
4. Compare exact amounts and receipt state.
5. Retain unresolved or mismatched legs for review.
6. Only then include the conversion in route-level accounting.
