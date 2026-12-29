# BITx Cross-Chain Fixture Consistency R001

This contract checks the shared evidence discipline of the three public synthetic BITx fixture families without collapsing their chain-specific data models.

## Covered fixtures

- `docs/bitx_evm_event_delta_r002.json`: EVM event identity is qualified by network and contract, and event claims require an independently observed balance delta.
- `docs/bitx_cosmos_ibc_denom_trace_r001.json`: ICS-20 identity is qualified by the IBC denom trace, origin chain, and packet evidence; missing acknowledgements and incomplete history remain evidence gaps.
- `docs/bitx_xrpl_issuer_identity_r002.json`: issued XRPL assets are qualified by `(currency, issuer)), while native XRP has no issuer and contradictory forms are refused.

## Shared contract

The consistency test verifies that every fixture:

1. declares `PUBLIC_SYNTHETIC` status;
2. carries a synthetic source envelope with network, finality, and completeness metadata;
3. preserves chain-qualified identity rather than treating a display symbol as identity;
4. keeps insufficient, contradictory, or non-equivalent evidence fail-closed;
5. contains no credentials, signing material, wallet secrets, or live RPC material.

The test deliberately does not require identical case fields or assessment vocabularies. EVM event/balance reconciliation, Cosmos packet/acknowledgement evidence, and XRPL issuer identity remain separate semantics.

## Scope boundary

These are offline, deterministic teaching fixtures. They do not establish live ledger state, run an adapter, contact an RPC endpoint, relay a packet, sign or submit a transaction, access a wallet, or attribute data to an external provider.

Run the contract with:

```text
python3 -B -m unittest tests/test_bitx_cross_chain_fixture_consistency_r001.py -v
```

The official protocol references remain in the Cosmos/IBC fixture; this consistency contract adds only cross-fixture publication and evidence checks.
