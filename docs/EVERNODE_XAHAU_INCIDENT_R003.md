# Evernode/Xahau validated-ledger anchor R003

**Status:** read-only ledger validation; bounded evidence extension  
**Case:** December 2026 Evernode host-compromise and relaunch reports  
**Parent record:** [R002](EVERNODE_XAHAU_INCIDENT_R002.md)  
**Captured:** 2026-12-28 UTC

R003 independently validates the transaction hash retained as an unvalidated candidate in R002 through the public Xahau JSON-RPC endpoint. It promotes only the ledger facts returned by the node. It does not promote the transaction into an incident attribution, exploit, loss-accounting, or actor-identification claim.

## Validated ledger fact

| Field | Value | Evidence boundary |
|---|---|---|
| Network | Xahau | Derived from the Xahau public RPC endpoint and NetworkID 21337 in the transaction response. |
| Transaction hash | 565AFE4450A2F14E3492162D8BD91DD1335F1644FDE5477DCE8D5DF060741405 | Exact hash returned by tx. |
| Transaction type | Payment | Exact transaction field. |
| Sender | rHEPZgmG9aTprSbMR444LD3n1uc16vMGcv | Public ledger field; no controller or identity inference. |
| Destination | rTeLeproT3BVgjWoYrDYpKbBLXPaVMkge | Public ledger field; no service or ownership inference. |
| Amount | 454835.543132 XAH | Native Xahau amount returned as 454835543132 drops. |
| Destination tag | 0 | Exact transaction field. |
| Transaction result | tesSUCCESS | Exact metadata field. |
| Validated | true | Exact RPC response field. |
| Ledger index | 28013362 | Returned by tx and independently requested from ledger. |
| Ledger hash | 64A3F92A5C0FE02CCB579E7B625DC3BB1A08ECAA021417317EE8050107E4E8D0 | Returned by the ledger method for index 28013362. |
| Transaction index | 66 | Exact metadata field. |
| Ledger close time | 2026-12-23T01:36:41Z | Returned by the ledger header. |

## Reproduction requests

Both requests were read-only:

1. `tx` with the exact transaction hash and `binary: false` returned `validated: true`, `status: success`, `TransactionResult: tesSUCCESS`, `inLedger: 28013362`, and the payment fields above.
2. `ledger` with `ledger_index: 28013362`, `transactions: false`, and `binary: false` returned `validated: true`, `status: success`, and the exact ledger hash and close time above.

Reference documentation:

- [Xahau JSON-RPC request formatting](https://xahau.network/docs/features/http-websocket-apis/request-formatting-guide/)
- [Xahau public API transaction methods](https://xahau.network/docs/features/http-websocket-apis/public-api-methods/)
- [Xahau data types and validated-ledger semantics](https://xahau.network/docs/protocol-reference/data-types/)

## What this does not prove

The validated transaction proves that this payment was included in ledger 28013362 and succeeded under Xahau consensus validation. It does not, by itself, prove:

- that the sender controlled or obtained any Evernode host key;
- that the payment was produced by the reported exploit;
- that the sender is an attacker or that the destination is a particular organization;
- that the payment represents a loss, bridge failure, or incident proceeds;
- that any Xahau or XRPL protocol component was compromised;
- that other reported totals are complete or reconciled.

Those questions remain separate evidence claims and require their own source-pinned, reproducible records. No signing, submission, wallet operation, or private material was used.
