# Cross-Chain Asset Identity Contract — R001

Status: public research primitive; synthetic/read-only only
Related use: Evernode EVR/XAH/XRP/SOL and multi-chain dogfooding

## Purpose

An asset ticker is not an identity. Hyperfabric must preserve the network and the protocol-native identity of every asset before it can compare route legs or perform conservation checks.

The contract therefore distinguishes native assets, XRPL-family issued assets, MPT issuance identities, EVM contracts, Solana mints, Bitcoin outpoints, Cosmos denoms, and bridged representations.

## Identity rules

| Kind | Required identity | Explicit non-equivalence |
|---|---|---|
| native | network plus native identifier | XRP on XRPL is not XAH on Xahau; SOL is not a Solana token mint |
| issued | network, currency/display code, issuer | same ticker with a different issuer is a different asset |
| mpt | network plus MPT issuance identity | MPT identity is not issuer-plus-currency text |
| evm_contract | EIP-155 network plus contract identity | same symbol across contracts is not equivalent |
| solana_mint | Solana network plus mint identity | mint identity is not the token program or display symbol |
| bitcoin_utxo | Bitcoin network plus outpoint identity | UTXO value is not an account balance or token identity |
| cosmos_denom | Cosmos chain plus denom/trace identity | display denomination is not proof of cross-chain equivalence |
| bridged | destination representation plus explicit origin reference | wrapped representation is not automatically the origin asset |

## Evernode application

The Evernode route must preserve at least these distinct identities:

- XAH on Xahau;
- EVR issued by its exact Xahau issuer;
- XRP on XRPL;
- SOL on Solana;
- any downstream Solana mint or wrapped representation separately.

NEAR Intents is a service layer in the route, not an asset identity and not evidence of settlement on the NEAR blockchain.

## Safety properties

- Display symbols do not participate in canonical identity keys.
- Issuers, contracts, mints, denoms, and outpoints are mandatory where applicable.
- Native asset identifiers are checked against the network family in the teaching contract.
- Bridged representations carry explicit origin fields but are never collapsed into origin identity.
- The module proves only internal identity consistency; it does not prove issuance, existence, balances, ownership, bridge redemption, or finality.

## Dogfooding sequence

1. Use this identity contract in synthetic route fixtures.
2. Add same-symbol/different-issuer negative cases to each adapter.
3. Add wrapped/native and MPT/issued negative cases.
4. Require asset identity equality before conservation or cross-chain comparison.
5. Add live read-only identity observations only after source, finality, and issuer/contract/mint fields are independently qualified.
