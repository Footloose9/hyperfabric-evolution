# Evernode Validated Anchor Contract R005

Status: public read-only evidence adapter; no route promotion

## Purpose

R005 converts the checked-in R004 public evidence fixture into typed
Hyperfabric objects:

- exact network-qualified native asset identities;
- validated or finalized ledger status;
- bounded amount objects;
- source endpoints and read-only methods;
- ledger index/hash or Solana slot references.

The adapter performs no network I/O. It consumes independently captured,
source-pinned records so tests remain deterministic and reproducible.

## Critical boundary

The adapter preserves the distinction between ledger-derived facts and a
reported narrative:

- XAH, XRP, and SOL remain three different native asset identities;
- Xahau and XRPL anchors require validated tesSUCCESS records;
- the R004 Solana anchor requires finalized commitment and no execution error;
- the R005 slice requires finalized Solana transactions, no execution error,
  and exact sender/receiver lamport reconciliation;
- reported route context must remain REPORTED_NOT_CANONICAL;
- resulting route-link status is UNPROMOTED.

The R005 slice currently contains two finalized transfers totaling
27.349202489 SOL. It is not a complete reconstruction of the reported
17-transfer, 411.02 SOL context. The adapter exposes those two records without
promoting the aggregate, a sender attribution, or a NEAR Intents relationship.

## Parser surface

- `from_r004_fixture` parses the three-network validated-anchor fixture.
- `from_r005_slice_fixture` parses the bounded two-transfer Solana slice.
- Both return the same typed `ValidatedAnchorSet` shape and preserve the
  unpromoted route boundary.

This adapter intentionally creates no bridge, intent, solver, conversion, or
attribution edge. A later service-receipt adapter must supply an explicit
receipt and exact source/destination identities before route conversion logic
can be evaluated.

## Public-ledger progression

This creates a controlled progression:

1. read-only public RPC output is captured in a source-pinned fixture;
2. the fixture is parsed into typed, exact identities and finality states;
3. same-asset conservation or cross-asset conversion is evaluated only when
   an explicit receipt exists;
4. unresolved service linkage remains a first-class gap.

The design therefore supports live public-ledger behavior while keeping
wallet custody, signing, submission, and attribution outside the repository
contract.
