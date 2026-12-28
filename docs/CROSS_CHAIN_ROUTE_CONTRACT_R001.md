# Synthetic Cross-Chain Route Contract — R001

Status: public research primitive; synthetic/read-only only
Related incident: Evernode host exploit, XAH Teleport, XRPL conversion, NEAR Intents, and Solana settlement

## Why this exists

The existing evidence graph deliberately keeps synthetic edges within one network. That is a useful safety boundary, but a cross-chain investigation also needs to represent an explicit route without pretending that unlike ledgers share transaction semantics.

This contract adds a separate route model. It represents each ledger or service leg as a typed assertion with explicit domains, finality, completeness, link type, and claim class.

## Example route

An Evernode-style route is represented as:

Xahau account → XAH Teleport service → XRPL settlement → NEAR Intents service → Solana destination

NEAR Intents is represented as a service domain. The model does not imply that the route settled on the NEAR blockchain unless a separate primary observation establishes that fact.

## Typed route legs

| Edge type | Meaning | What it does not prove by itself |
|---|---|---|
| bridge_transfer | Explicit bridge deposit or settlement leg | Common control, intent, or successful destination payout without endpoint evidence |
| asset_conversion | Native or issued asset conversion | Profit, motive, or equivalent asset identity across chains |
| intent_order | Order/request submitted to an intent service | Solver selection or successful fulfillment without service evidence |
| solver_settlement | Service-mediated fulfillment edge | Identity of the solver or user without authenticated records |
| destination_settlement | Delivery on the destination ledger | Causation from a source leg without a bridge/order link |
| downstream_hop | Later movement on the destination network | Laundering, criminal intent, or common control |
| correlation | Time/amount/topology relationship | A transfer or causal relationship |

## Safety rules

- Every endpoint has an explicit synthetic identifier, domain, and role.
- Ledger domains and service domains are distinct.
- Every leg declares source and target finality separately.
- Every leg declares source and target completeness separately.
- Derived and hypothetical legs require an explicit basis.
- Hypotheses require HYPOTHESIS_ONLY links.
- Correlated legs assess as CORRELATION_ONLY.
- Incomplete, unknown, unfinalized, or reorged legs assess as INCONCLUSIVE.
- Ordered paths are accepted only when the caller supplies contiguous legs.
- No route inference, RPC, wallet, signing, monitoring, or attribution occurs.

## Dogfooding sequence

1. Build a synthetic route fixture for each supported chain family.
2. Add a negative fixture for same-symbol/different-asset confusion.
3. Add a negative fixture for a service layer incorrectly labeled as a ledger.
4. Add incomplete and reorged endpoint cases.
5. Add bridge/order/settlement conservation checks when source fields exist.
6. Add one public read-only replay per chain only after source and finality contracts are pinned.
7. Keep live adapters separate from the synthetic contract and require bounded budgets.

## Broader repository improvements

The route contract identifies the next architectural priorities:

- unify source receipts, finality, completeness, and content hashes across adapters;
- add explicit asset identity objects for issued tokens, contract tokens, mints, MPTs, IBC denoms, and UTXOs;
- add bridge/service receipt types instead of treating every cross-chain relationship as a transaction;
- add conservation checks at each leg and across declared route segments;
- add provider disagreement and reorganization fixtures to every adapter;
- make cost, pagination, and truncation visible in every read-only query;
- preserve evidence gaps and contradictions as first-class records;
- keep anomaly metrics event-level and abstaining rather than turning them into person or wallet scores;
- require exact-head CI plus human source/licensing review before publication.

This is the preferred dogfooding pattern: one protocol-specific fixture or replay at a time, all feeding the same typed route and evidence discipline.
