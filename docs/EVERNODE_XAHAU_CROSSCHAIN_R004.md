# Evernode cross-chain validated anchors R004

**Status:** read-only cross-chain ledger evidence; bounded  
**Case:** December 2026 Evernode host-compromise and reported cash-out route  
**Parent record:** [R003](EVERNODE_XAHAU_INCIDENT_R003.md)  
**Captured:** 2026-12-28 UTC

R004 validates adjacent public ledger events on Xahau, the XRP Ledger, and Solana. It keeps ledger facts separate from the reported narrative that connects them. The three native assets are represented on three distinct networks; ticker similarity is not used as an identity shortcut.

## Validated anchors

| Network | Transaction/signature | Validated context | Exact native asset fact | Boundary |
|---|---|---|---|---|
| Xahau | 92523F10AC7FC2F5E21EABCF0C18A14F7E425F3CD6496707B9930992F253212E | Ledger 28014181; hash 1C5C5CCCE18BF7BED4998336EF36DA33264CEDE3CCCA814B9C1446C9B07F997B; tx index 29; tesSUCCESS | 1 XAH from rHEPZgmG9aTprSbMR444LD3n1uc16vMGcv to rTeLeproT3BVgjWoYrDYpKbBLXPaVMkge, destination tag 1797993500 | Establishes a successful Xahau payment and its memo fields; not why it was sent. |
| XRPL | 48DF0CECB32E30B0B3F79A303D46CE571EC222C0315832DBCA933EB5D3A94F51 | Ledger 109175190; hash 9DA70FE280EFB66DD6069B8712C7945DA267BF294065C2AEC743C680BECA5582; tx index 40; tesSUCCESS | 2,800 XRP from rHEPZgmG9aTprSbMR444LD3n1uc16vMGcv to rw3SZjQ5dYcuGtoD9KhAjSiae7yWB3jAMh; memo 844073446 | Establishes a successful XRPL payment; not that it is a bridge payout or incident proceeds. |
| Solana | 52ecFJYJEDMrPvNmDs4Wk8p6fZbNuaheBShMqbNt1Ggq1jPsaZwn21rajr72q8iuktEHguXKwqXuhiCp4UtpUrg1 | Finalized slot 484580142; block time 2026-12-22T11:16:50Z; no execution error | HBrfJy9dKGhw3JAFUyCMQJUYarbFa7xupamqba6f97RW increased by 14.522430022 SOL while 6tckHFBpiJ8YgYN8FUskvtvTpXQZ55g5LHeo1kvELoDQ decreased by the same amount; the transaction logs FinalizeTransferSol | Establishes one finalized Solana balance transition involving the cited accounts; not the complete 17-transfer set or common control. |

## Source methods

- Xahau: public JSON-RPC `tx` followed by `ledger` for ledger 28014181.
- XRPL: public JSON-RPC `tx` followed by `ledger` for ledger 109175190.
- Solana: public JSON-RPC `getTransaction` with `encoding: json`, `commitment: finalized`, and `maxSupportedTransactionVersion: 0`.
- All requests were read-only. No transaction was signed, submitted, or modified.

## Reported route versus reproduced facts

Secondary reporting describes the 1-XAH payment as a refund request, the XRPL payment as a cash-out, and the Solana activity as part of a NEAR Intents route. Those descriptions are retained as `REPORTED_NOT_CANONICAL` route context. The public ledger calls independently reproduce the transactions, but they do not by themselves prove:

- that the Xahau payment failed to bridge or that the XRPL payment was a bridge payout;
- that the XRPL payment and Solana transaction were linked through NEAR Intents;
- that the accounts had a common controller;
- that any account was controlled by an attacker;
- that any transaction represents the complete incident proceeds;
- that the underlying Xahau application or protocol was compromised.

## Asset and network separation

- XAH is native to Xahau in this record.
- XRP is native to the XRP Ledger in this record.
- SOL is native to Solana in this record.
- No issued-asset issuer is present for these three native-asset transfers.
- Amount equality, timing, graph proximity, or service naming does not establish cross-chain identity or control.

The next evidence gate is a reproducible service-level correlation using public route metadata, not an attribution inference from transaction proximity.
