# BITx Cosmos/IBC Denom-Trace and Packet Evidence R001

Status: public synthetic fixture contract; no live Cosmos or IBC adapter

## Purpose

This fixture family advances issue #21 with a bounded, offline contract for
Cosmos/IBC evidence. It keeps chain identity, denom provenance, packet
lifecycle, acknowledgement, timeout, and source completeness separate.

The fixture is intentionally synthetic. Every transaction hash, height, chain
identifier, denom hash, and account-independent event reference is a `sim:`
or otherwise synthetic value. It does not replay a public chain, call an RPC,
claim a bridge transfer occurred, or establish an asset identity across real
networks.

## Protocol boundary

The contract is informed by:

- [ICS-20 fungible-token transfer specification](https://github.com/cosmos/ibc/blob/main/spec/app/ics-020-fungible-token-transfer/README.md);
- [IBC channel and packet semantics](https://github.com/cosmos/ibc/blob/main/spec/core/ics-004-channel-and-packet-semantics/README.md).

ICS-20 is an application-layer transfer protocol over core IBC packet
semantics. Cosmos SDK implementation details are not silently treated as
universal IBC behavior. This fixture does not implement a light client,
relayer, packet verification, proof verification, or chain-specific module.

## Cases

- `successful_ics20_transfer`: exact source/destination chain IDs, port/channel
  path, packet sequence, denom trace, and successful acknowledgement are
  present; the result remains a synthetic replay classification.
- `missing_acknowledgement`: a send packet exists without a successful
  acknowledgement; the transfer is an `EVIDENCE_GAP`, not a completed transfer.
- `unknown_counterparty_chain`: the declared counterparty is not the packet
  destination; the relation is rejected rather than guessed from channel names.
- `incomplete_historical_event_data`: missing source height, transaction hash,
  timeout, and trace hash keep the result incomplete even though a receive-side
  event and acknowledgement are present.
- `same_display_denom_different_origin`: identical display strings with
  different trace paths and origin chains are explicitly non-equivalent.

## Rules exercised

1. A denom trace is provenance data, not a ticker or universal issuer identity.
2. Packet sequence, port, channel, source/destination chain, and acknowledgement
   are separate fields; none can substitute for another.
3. A successful acknowledgement does not repair missing source history.
4. Missing or conflicting counterparty evidence fails closed.
5. A same-symbol or same-display denomination with a different origin or trace
   is not the same asset.
6. No cross-chain edge is promoted from timing, amount, channel labels, or
   graph proximity alone.

## Deterministic verification

Run:

```sh
python3 -B -m unittest tests/test_bitx_cosmos_ibc_denom_trace_r001.py -v
```

This test is offline and standard-library-only. It checks the positive case,
three evidence/rejection controls, exact trace identity, and the absence of
credentials or live-provider material. It does not qualify any real chain,
provider, relayer, bridge, or asset.

## Integration boundary

This is a synthetic/read-only dogfooding increment. No RPC calls, wallet
operations, signing, submission, polling, trading, bridge execution,
dependency, credential, or attribution behavior is introduced. A future live
adapter requires separately pinned source bytes, chain/version identity,
finality rules, pagination/completeness evidence, provider/privacy review, and
independent acceptance.
