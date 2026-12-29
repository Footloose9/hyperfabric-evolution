# Evernode Solana route census R006

**Status:** complete reproduced address-window census  
**Case:** December 2026 Evernode-reported cross-chain route  
**Parent record:** [R005](EVERNODE_SOLANA_ROUTE_SLICE_R005.md)  
**Captured:** 2026-12-28 UTC

R006 independently reproduces all 17 transfers reported by the cited secondary incident reports, limited to the four cited Solana receiver addresses and the December 22, 2026 observation window. Each included transaction was retrieved from Solana JSON-RPC with `getTransaction`, `commitment: finalized`, `encoding: json`, and `maxSupportedTransactionVersion: 0`. Each response had no execution error and logged `FinalizeTransferSol`.

Solana's `finalized` commitment is the strongest standard RPC commitment and indicates the transaction reached the finalized state; the fixture records the RPC observations and does not treat finality as proof of incident attribution or cross-chain causality.

## Reproduced census

| Destination | Transfers | Lamport subtotal | SOL subtotal |
|---|---:|---:|---:|
| `EzgjBamvnsm9BJrQT5BFRcChsCqUcZDd7cX7sdtad15L` | 6 | 91,045,996,728 | 91.045996728 |
| `ESAfXpNs5cmAndwRXM6r4FVA3Q5sdN8NkTN2642fMR54` | 6 | 81,311,307,277 | 81.311307277 |
| `HBrfJy9dKGhw3JAFUyCMQJUYarbFa7xupamqba6f97RW` | 3 | 58,075,219,114 | 58.075219114 |
| `2MvedfmXiKJzuSn8e7FXQnn6A5jHxaEqJW1XmD5ZjwPi` | 2 | 180,583,986,989 | 180.583986989 |
| **Total** | **17** | **411,016,510,108** | **411.016510108** |

The exact total rounds to the cited report's **411.02 SOL**. R006 therefore upgrades the R005 two-transaction slice to a complete reproduced census for this defined four-address window. R005 remains in the history as the earlier partial record.

The fixture preserves each signature, receiver, finalized slot, block-time epoch, instruction marker, error value, and lamport delta. The regression test recomputes every receiver subtotal and the full total from the individual anchors.

## Evidence boundary

The ledger-derived facts are the finalized RPC observations and their arithmetic reconciliation. The following remain `REPORTED_NOT_CANONICAL`:

- the reported sender-account grouping;
- the incident narrative and attacker attribution;
- any claimed NEAR linkage;
- the relationship between the four receiver accounts;
- any route activity outside the four-address/time-window scope;
- the interpretation of the transfers as incident proceeds or a complete loss total.

R006 does not perform signing, submission, wallet operation, or any other state-changing action. It contains no private key or seed material.
