# Evernode Solana route slice R005

**Status:** partial finalized Solana evidence; census incomplete  
**Case:** December 2026 Evernode-reported cross-chain route  
**Parent record:** [R004](EVERNODE_XAHAU_CROSSCHAIN_R004.md)  
**Captured:** 2026-12-28 UTC

R005 adds a second independently reproduced Solana transfer to the R004 slice. Both transactions invoke the same finalized-transfer program, include the cited sender account, and reconcile the sender and destination lamport balance deltas exactly.

## Reproduced slice

| Signature | Destination | Finalized slot/time | SOL delta |
|---|---|---|---:|
| 52ecFJYJEDMrPvNmDs4Wk8p6fZbNuaheBShMqbNt1Ggq1jPsaZwn21rajr72q8iuktEHguXKwqXuhiCpU4UtpUrg1 | HBrfJy9dKGhw3JAFUyCMQJUYarbFa7xupamqba6f97RW | 484580142 / 2026-12-22T11:16:50Z | 14.522430022 |
| 4dXSKNcTf9BgBJqVUskBHfK6bhanop28XXqdvJn5UNrz99GYaUrfukr6ApapZsf9TZ1gyX88MiM1WzEoU7r3matr | EzgjBamvnsm9BJrQT5BFRcChsCqUcZDd7cX7sdtad15L | 484532987 / 2026-12-22T08:26:44Z | 12.826772467 |
| **Reproduced slice total** | — | — | **27.349202489** |

Both calls used Solana JSON-RPC getTransaction with `encoding: json`, `commitment: finalized`, and `maxSupportedTransactionVersion: 0`. Both returned no execution error and logged `FinalizeTransferSol`.

## Coverage boundary

This is a validated two-transaction slice, not a complete route census. The secondary report describes 17 transfers totaling approximately 411.02 SOL, but R005 does not promote that aggregate because the remaining transactions and service-level relationships have not been independently reconciled from RPC data.

R005 therefore does not establish:

- that these two transfers are the only or first two route payments;
- that the remaining reported transfers share the same source or service path;
- that NEAR Intents linked the Xahau, XRPL, and Solana events;
- that the sender account was controlled by an attacker;
- that the transactions represent incident proceeds or a complete loss total.

The two balance-delta reconciliations are ledger-derived facts. The reported 17-transfer aggregate and route interpretation remain `REPORTED_NOT_CANONICAL`.
