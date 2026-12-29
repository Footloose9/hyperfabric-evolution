# BITx XRPL Same-Symbol / Different-Issuer Identity R002

Status: public synthetic fixture contract; no live XRPL adapter

## Purpose

This fixture family supplies the next bounded cross-chain identity control:
identical displayed currency text does not establish identical XRPL issued
assets. A classic issued asset is identified by its network, kind, currency,
and issuer together. Native XRP is a separate kind and has no issuer.

The fixture is entirely synthetic. Issuers, ledger values, and source hashes are
fictional `sim:` or dummy values. It does not validate an account checksum,
query a ledger, prove issuance, or infer ownership.

## Protocol boundary

The identity rule follows the [XRPL currency formats](https://xrpl.org/docs/references/protocol/data-types/currency-formats)
and the repository's restricted synthetic teaching contract in
[`xrpl_conformance.py`](../hyperfabric_public/xrpl_conformance.py).

The fixture keeps these distinctions explicit:

- `(USD, sim:issuer_alpha)` and `(USD, sim:issuer_beta)` are different
  issuances even though the display currency matches;
- `(USD, sim:issuer_alpha)` and `(EUR, sim:issuer_alpha)` are different
  currencies;
- native XRP cannot carry an issuer;
- an issued asset using the reserved native `XRP` currency is refused;
- the same display string on XRPL and Xahau is not one network-qualified asset.

## Cases

- `same_currency_different_issuer`: reject equivalence.
- `same_issuer_different_currency`: reject equivalence.
- `issued_xrp_reserved`: refuse contradictory issued/native identity.
- `native_xrp_with_issuer`: refuse an issuer on native XRP.
- `same_display_cross_network`: reject equivalence across network identity.

## Deterministic verification

Run:

```sh
python3 -B -m unittest tests/test_bitx_xrpl_issuer_identity_r002.py -v
```

The test is offline and standard-library-only. It checks network-qualified
identity tuples and exercises the existing synthetic conformance decision for
contradictory native/issued cases.

## Integration boundary

This is a synthetic/read-only dogfooding increment. No RPC calls, account
checksum validation, wallet operation, signing, submission, polling, trading,
dependency, credential, or attribution behavior is introduced. A future live
adapter requires separately pinned source bytes, network and amendment context,
provider/completeness evidence, and independent review.
