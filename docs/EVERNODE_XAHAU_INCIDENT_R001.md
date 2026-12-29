# Evernode/Xahau host-compromise evidence record R001

**Status:** open research record; public-source and read-only  
**Case:** December 2026 Evernode host compromise and relaunch reports  
**Hyperfabric issue:** [#226](https://github.com/Footloose9/hyperfabric-evolution/issues/226)  
**Captured:** 2026-12-28 UTC

This record separates four different questions that must not be collapsed:

1. What the public Sashimono source code does.
2. What Evernode and third-party reports say happened.
3. What can be checked on Xahau and XRPL ledgers.
4. What remains unproven about exploitation, control, intent, and protocol impact.

It is not a wallet, signer, live monitor, victim database, attribution engine, or security verdict.

## Evidence classification

| ID | Claim | Class | Boundary |
|---|---|---|---|
| E1 | Sashimono `main` currently points to commit `2d346cee06a99b9cdf8e14c0c88b54dc3e31b7e6`, dated 2025-09-01. | SOURCE_REPRODUCED | Repository state is pinned to the cited commit; this does not establish deployed-host state. |
| E2 | At E1, `mb-xrpl/lib/sashi-cli.js` interpolates serialized lease data into a shell command passed to Node `child_process.exec()`. | SOURCE_REPRODUCED | This is a source-level command-construction observation, not proof that an exploit was executed. |
| E3 | At E1, `src/hp_manager.cpp` uses the image name in a command passed to `system()`; the image-prefix rejection block is commented out. | SOURCE_REPRODUCED | This is a source-level risk observation, not proof of a successful host escape. |
| E4 | Sashimono PR #445 proposed `execFile`, input validation, shell quoting, cleanup separation, and symlink-write hardening; GitHub records it as closed and unmerged. | SOURCE_REPRODUCED | The PR is evidence of a proposed remediation and its repository state, not an independent security audit. |
| E5 | Secondary reports describe malicious tenant/custom-image input, host-key exposure, subsequent registry-hook abuse, and a planned relaunch. | REPORTED_NOT_CANONICAL | These reports require direct canonical Evernode/Xahau post capture and ledger reproduction before promotion. |
| E6 | Xahau/XRPL protocol compromise, validator compromise, exact victim totals, exact wallet attribution, actor identity, and intent. | INCONCLUSIVE | None is established by E1–E5. |

## Pinned source artifacts

### Sashimono source

- Repository: [EvernodeXRPL/sashimono](https://github.com/EvernodeXRPL/sashimono)
- Pinned commit: [`2d346cee`](https://github.com/EvernodeXRPL/sashimono/commit/2d346cee06a99b9cdf8e14c0c88b54dc3e31b7e6)
- Message-board command boundary: [`mb-xrpl/lib/sashi-cli.js`](https://github.com/EvernodeXRPL/sashimono/blob/2d346cee06a99b9cdf8e14c0c88b54dc3e31b7e6/mb-xrpl/lib/sashi-cli.js)
- Agent command boundary: [`src/hp_manager.cpp`](https://github.com/EvernodeXRPL/sashimono/blob/2d346cee06a99b9cdf8e14c0c88b54dc3e31b7e6/src/hp_manager.cpp)
- Proposed remediation: [PR #445](https://github.com/EvernodeXRPL/sashimono/pull/445), **Prevent tenant input from running commands on the host**; opened 2026-12-23 and closed unmerged.

### Secondary incident reporting

These are discovery and corroboration sources, not canonical proof:

- [StalkChain technical timeline](https://stalkchain.com/news/evernode-xahau-host-exploit-2049-accounts-drained)
- [CoinMarketCap report](https://coinmarketcap.com/academy/article/evernode-relaunch-attacker-vote-drain-evr)
- [CryptoPotato update](https://cryptopotato.com/evernode-hack-update-developers-plan-new-network-and-evr-token/)
- [xrpl.to analysis](https://xrpl.to/learn/evernode-host-exploit-shutdown-validated-ledger-and-public-xrp-balance-report)

The canonical Evernode and Xahau status posts should be captured as direct permalinks before any reported loss totals, governance events, or recovery terms are treated as source-reproduced.

## Cross-chain interpretation

- **Xahau host account:** a public account used by an Evernode host. Exact account identity, transaction hashes, ledger index, validated status, and source capture must be recorded for any ledger claim.
- **XRPL matching account:** a separate XRPL account. A matching address string or shared derivation convention is not by itself proof of a valid signing relationship, common controller, or compromise.
- **EVR:** an issued asset and must be represented by its exact network, currency, and issuer. The ticker alone is insufficient.
- **XAH and XRP:** native assets on different networks; neither ticker nor apparent movement amount proves a bridge or common owner.
- **Registry Hooks/governance:** application-layer state on Xahau and must be analyzed separately from host command execution and base-protocol consensus.

This record intentionally leaves the key-derivation connection as a hypothesis until the exact Xahau/XRPL account-generation and signing path is source-verified and the relevant public ledger events are independently reproduced.

## Required falsifiers and controls

A future ledger analysis must test, at minimum:

1. A source-level command-injection path exists, but no corresponding successful host-key read or signed ledger event is found for a bounded host and time window.
2. A Xahau host account and an XRPL address match textually, but no valid key-path proof exists.
3. A public report gives a victim or loss total, but the cited ledger window is incomplete, unvalidated, or omits failed transactions.
4. A registry Hook transaction is visible, but the record cannot distinguish a successful state transition from a submitted or failed transaction.
5. A funding or exchange edge is visible, but it is not evidence of a common controller or intent.

Any unresolved source disagreement, incomplete pagination, stale report, or missing validated ledger anchor remains `INCONCLUSIVE`.

## Safety and publication boundary

Do not add seeds, private keys, credentials, host logs containing secrets, personal information, or unverified human identifications. Do not sign, submit, move funds, rekey accounts, or contact an exchange from this repository. Public account and transaction identifiers may be added later only with exact source URLs, capture time, network, validated ledger anchor, semantic role, and an explicit evidence class.

The repository remains a public research and testing project, not a live security service or forensic verdict engine.
