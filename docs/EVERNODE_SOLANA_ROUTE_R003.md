# Evernode to Solana Route via NEAR Intents — R003

Status: public cross-chain route model; service-level attribution pending
Parent dossier: [EVERNODE_HOST_EXPLOIT_R001](EVERNODE_HOST_EXPLOIT_R001.md)
Trace supplement: [EVERNODE_HOST_TRACE_R002](EVERNODE_HOST_TRACE_R002.md)

## Short answer

Yes, the public trace reports that the first-wave proceeds reached Solana through NEAR Intents. The technically precise description is not simply “the funds moved to the NEAR blockchain.” The reported path is:

Xahau stolen XAH and EVR → XAH Teleport bridge → XRP Ledger → XRP conversion → NEAR Intents cross-chain swaps → SOL delivered on Solana.

NEAR Intents is a cross-chain intent/swap service in which solvers and bridge infrastructure fulfill a user's requested source/destination outcome. NEAR's public materials describe it as connecting assets and chains, including cross-chain swaps and bridging. That establishes the service-layer semantics, not the specific solver, order, bridge route, or NEAR-chain settlement for this incident.

## Reported route

| Stage | Network or service layer | Reported observation | Evidence status |
|---|---|---|---|
| 1 | Xahau | A first-wave host account lost approximately 530,000 XAH and 62,835 EVR | public trace; exact object replay pending |
| 2 | Xahau → XRPL | Approximately 849,001 XAH crossed XAH Teleport through two collector accounts | public trace; bridge-object reconciliation pending |
| 3 | XRPL | The bridged value was sold for approximately 32,199.39–32,199.40 XRP | public trace; trade/payment replay pending |
| 4 | NEAR Intents | The XRP was reportedly routed through 17 swaps | public trace; NEAR order/solver records unavailable |
| 5 | Solana | Approximately 411.017–411.02 SOL arrived in four destination wallets from one Solana sender | public trace; Solana signature set pending |
| 6 | Solana downstream | The four wallets sent funds onward to 23 addresses; five apparent round trips left approximately 410.96 SOL net | public trace; intent-purpose interpretation unresolved |

## Why the distinction matters

NEAR Intents is a mediation and execution layer, not necessarily the destination ledger. Hyperfabric must not collapse the following into a single “bridge transaction”:

- the Xahau payment into XAH Teleport;
- the XRPL credit or bridge settlement;
- the XRPL DEX or conversion payments;
- the NEAR Intents order and solver fulfillment records;
- the Solana settlement signatures;
- later Solana transfers.

The route should be represented as a chain of typed edges. Each edge gets its own network, asset, transaction identifier, timestamp or ledger position, counterparty role, and evidence status.

## Public route nodes reported by the trace

The following are public route nodes, not a victim roster and not an attribution finding:

| XRPL cash-out wallet | Reported XRP out | Reported swaps | Reported Solana destination |
|---|---:|---:|---|
| rPbeDNTPh4g2UhLqKP71a9UHjhCbRJRtWq | 7,099.99 | 6 | EzgjBamvnsm9BJrQT5BFRcChsCqUcZDd7cX7sdtad15L |
| rvyDE7JniqvqmAJxbidxJ2dwtyLMAGZdy | 6,370.03 | 6 | ESAfXpNs5cmAndwRXM6r4FVA3Q5sdN8NkTN2642fMR54 |
| rHMaAzDEkwaDjjoWHQ2aHMSxLa3yLU3k9z | 4,560.63 | 3 | HBrfJy9dKGhw3JAFUyCMQJUYarbFa7xupamqba6f97RW |
| rhQHRDnuY2w24Gpfj3Cd4UZTJUxBrFayYz | 14,168.75 | 2 | 2MvedfmXiKJzuSn8e7FXQnn6A5jHxaEqJW1XmD5ZjwPi |

The trace identifies one Solana sender for all 17 inbound transfers: 6tckHFBpiJ8YgYN8FUskvtvTpXQZ55g5LHeo1kvELoDQ. This is a public route observation only. It does not establish who controls the address or why the downstream round trips occurred.

## Hyperfabric evidence graph

Represent the route as:

1. Xahau HostAccount —[stolen_asset]→ Xahau CollectorAccount.
2. Xahau CollectorAccount —[XAH_Teleport_deposit]→ XRPL BridgeSettlement.
3. XRPL BridgeSettlement —[asset_conversion]→ XRPL CashoutWallet.
4. XRPL CashoutWallet —[NEAR_INTENTS_ORDER, service-layer edge]→ Solana SettlementWallet.
5. Solana SettlementWallet —[SOL_transfer]→ Solana RouteNode.
6. Solana RouteNode —[downstream_hop or round_trip]→ Solana SubsequentNode.

Required edge types:

- BridgeTransfer
- AssetConversion
- IntentOrder
- SolverSettlement
- DestinationChainTransfer
- DownstreamHop
- RoundTripCandidate
- EvidenceGap

## Evidence gaps

The public route analysis does not provide enough information to independently prove the exact cross-chain swap relationship for every XRP payment. The trace itself states that NEAR Intents service records would be needed. The missing evidence includes:

- NEAR Intents order IDs or solver receipts;
- the exact XRP payment-to-order mapping;
- the exact Solana transaction signatures for all 17 settlements;
- the bridge or solver route selected for each order;
- fees, spread, and delivered SOL for each order;
- whether any NEAR-chain account or contract was used as an intermediate settlement layer;
- the service records needed to distinguish automated routing from deliberate obfuscation in later Solana movements.

## Integration rule

Hyperfabric should publish the route as a cross-chain trace hypothesis with independently replayable ledger legs. It should not call this a NEAR blockchain transfer unless a primary NEAR ledger object or service record demonstrates that claim. The current qualified wording is: “The first-wave proceeds were reportedly converted on XRPL and routed through 17 NEAR Intents cross-chain swaps, resulting in approximately 411 SOL delivered on Solana.”
