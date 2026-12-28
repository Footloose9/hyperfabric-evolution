# BITx EVM Event-versus-Balance Delta R002

Status: public synthetic fixture contract; no live EVM adapter

## Purpose

This fixture family tests a specific cross-chain dogfooding boundary: an ERC-20
`Transfer` log is an event observation, not automatically a proof of the
account balance delta that occurred. Hyperfabric records the token contract,
chain ID, transaction receipt, event amount, and independently observed balance
deltas as separate fields.

## Cases

- `reconciled_transfer`: the exact ERC-20 event amount equals the sender
  decrease and receiver increase in base units.
- `event_only_without_balance_reconciliation`: the event is retained, but the
  result is `EVIDENCE_GAP_EVENT_ONLY`; no balance conclusion is promoted.
- `same_symbol_different_contract`: two assets display `USDC) but have
  different contract identities and are explicitly non-equivalent.

## Rules exercised

1. Chain identity uses EIP-155 chain ID plus the exact contract address.
2. Event amounts remain integer base-unit strings until decimal presentation.
3. A reconciled event/balance pair may be assessed as a synthetic internal pass.
4. An event without independent balance reconciliation remains an evidence gap.
5. Matching symbols, decimals, or transaction shapes do not establish asset
   identity.
6. Receipt success and finality do not prove ownership, intent, attribution, or
   cross-chain causation.

This artifact performs no RPC calls, wallet operations, signing, submission,
polling, trading, bridge execution, or attribution.
