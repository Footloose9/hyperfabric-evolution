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

The adapter performs no network I/O. It consumes the independently captured
R004 record so tests remain deterministic and reproducible.

## Critical boundary

The R004 fixture contains three ledger-derived facts and a reported narrative
connecting them. The adapter preserves that distinction:

- XAH, XRP, and SOL remain three different native asset identities;
- Xahau and XRPL anchors require validated tesSUCCESS records;
- the Solana anchor requires finalized commitment and no execution error;
- the reported route context must remain REPORTED_NOT_CANONICAL;
- the resulting route-link status is UNPROMOTED.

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
