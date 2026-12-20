# GunpowderPlot token — historical migration record

Status: historical public record; not an active discovery endpoint
Migration date: 2026-12-20

This record preserves the material identity information from the retired public repositories:

- https://github.com/Footloose9/GuyFawkesGunpowderPlot
- https://github.com/Footloose9/footloose9.github.io

The repositories contained no application implementation, tests, ledger adapter, or substantive research engine. Their original content consisted primarily of an XRPL metadata file, brief project text, and PNG assets.

## Preserved token identity

The original .well-known/xrp-ledger.toml in both repositories was byte-identical:

- blob SHA: c31b98d7e30c7f2a09e6e1ed0ad1200d144a901d
- size: 623 bytes
- original modification date: 2025-09-19
- issuer/account: rDfAMLUg5HxxwGHgsjzguMtawiZRTwGGX6
- currency name: GunpowderPlot
- display decimals: 2
- currency code: 47756e706f77646572506c6f7400000000000000
- stated purpose: XRPL-issued token for demonstration and education

The exact original text was:

~~~toml
# xrp-ledger.toml for XRPL token verification
# Hosted at https://footloose9.github.io/.well-known/xrp-ledger.toml

[METADATA]
modified = 2025-09-19
issuer = "rDfAMLUg5HxxwGHgsjzguMtawiZRTwGGX6"

[[CURRENCIES]]
# XRPL requires hex for names longer than 3 chars
code = "47756e706f77646572506c6f7400000000000000"
issuer = "rDfAMLUg5HxxwGHgsjzguMtawiZRTwGGX6"
display_decimals = 2
name = "GunpowderPlot"
desc = "GunpowderPlot — an XRPL-issued token for demonstration and education."
icon = "https://footloose9.github.io/logo.png"

[[ACCOUNTS]]
address = "rDfAMLUg5HxxwGHgsjzguMtawiZRTwGGX6"
desc = "Official Issuer Account"
~~~

## Source inventory

Before the recent conformance-maintenance additions, the site repository contained:

- .well-known/.nojekyll;
- .well-known/logo.png, 1,506,492 bytes, blob SHA 83870a217631211fc3557731e08800a2416f5b43;
- the 623-byte token metadata file above.

Before the recent conformance-maintenance additions, the Guy Fawkes repository contained:

- README.md, 47 bytes, containing # GuyFawkesGunpowderPlot and Remember, remember...;
- the same token metadata file;
- file_00000000a61c6246bb83a01929ebad68.png, 1,584,211 bytes, blob SHA 671500581bcd9878818e1f26977cc1e5cae07856.

The PNG assets are not copied here because their provenance and intended canonical use were not independently established. Their exact Git object fingerprints are retained for historical identification.

## Boundary and currentness

This migration preserves historical identity evidence. It does not:

- certify current issuer control or token status;
- create or re-create an active XRPL discovery endpoint;
- assert that the old icon URL remains valid;
- import a wallet, signing path, dependency, or live ledger behavior;
- make the historical repositories canonical;
- imply that the token metadata is a current Hyperfabric release declaration.

The original metadata points to https://footloose9.github.io/logo.png, while the retired site tree contained .well-known/logo.png; that path discrepancy is retained as an unresolved historical limitation rather than silently corrected.

If current public token metadata is required, it should be introduced separately through a reviewed Hyperfabric token-registry decision with current ledger evidence and an explicitly maintained asset path.
