# Integrated Synthetic Route Assessment R001

Status: design and test artifact; synthetic-only.

## Purpose

This artifact composes three already-bounded contracts:

1. CrossChainRoute validates ordered, contiguous route legs and preserves each
   ledger or service domain.
2. ConservationRegister evaluates same-asset input/output/fee equations
   without treating different assets as interchangeable.
3. ConversionRegister evaluates explicit cross-asset assertions against
   service receipts, retaining settlement and receipt failures.

assess_route returns the component states together with a bounded overall
status. It does not crawl a chain, create evidence, infer an actor, or sign or
submit a transaction.

## Status semantics

- PASS_SYNTHETIC_ONLY: selected components are internally consistent, but the
  fixture is not a live-ledger verification.
- MISMATCH: a selected conservation equation or service receipt contradicts
  the assertion.
- INCONCLUSIVE: a selected route or component is hypothesis-only, incomplete,
  unresolved, or otherwise not sufficient for a pass.

The result intentionally keeps route-leg, conservation, and conversion states
separate. A single aggregate status is a routing aid, not a confidence score
and not an attribution conclusion.

## Evernode-style dogfood

The test fixture models:

Xahau account -> XAH Teleport service -> XRPL settlement -> NEAR Intents service -> Solana destination

It verifies that:

- XAH conservation is evaluated separately from XRP-to-SOL conversion;
- XRP and SOL require an explicit conversion assertion and service receipt;
- a pending or contradictory receipt cannot be promoted to a pass;
- a hypothesis-only route remains inconclusive;
- unknown component keys fail closed.

This is a synthetic contract test informed by the Evernode trace dossier. It
does not claim that the reported public route, amounts, order IDs, solver
receipts, or Solana signatures have been independently verified by this code.

## Next implementation boundary

A future adapter may populate these contracts from pinned public evidence.
That adapter must preserve exact asset identities, source locators, finality,
completeness, correlation, and unresolved states. Live ingestion and actor
attribution remain outside this artifact.
