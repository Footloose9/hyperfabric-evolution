"""Deterministic synthetic tests for exact cross-chain asset identity."""

import unittest

from hyperfabric_public.cross_chain_asset import AssetIdentity


class CrossChainAssetTests(unittest.TestCase):
    def test_native_assets_are_network_specific(self):
        xrp = AssetIdentity("xrpl:synthetic", "native", "XRP", display_symbol="XRP")
        xah = AssetIdentity("xahau:synthetic", "native", "XAH", display_symbol="XAH")
        self.assertNotEqual(xrp.key, xah.key)
        with self.assertRaises(ValueError):
            AssetIdentity("xahau:synthetic", "native", "XRP")

    def test_same_symbol_issued_assets_require_issuer_identity(self):
        first = AssetIdentity(
            "xrpl:synthetic", "issued", "EVR",
            issuer_or_contract="sim:issuer_a", display_symbol="EVR",
        )
        second = AssetIdentity(
            "xrpl:synthetic", "issued", "EVR",
            issuer_or_contract="sim:issuer_b", display_symbol="EVR",
        )
        self.assertNotEqual(first.key, second.key)
        self.assertFalse(first.same_identity(second))

    def test_display_symbol_is_not_identity(self):
        first = AssetIdentity(
            "xahau:synthetic", "issued", "EVR",
            issuer_or_contract="sim:issuer", display_symbol="EVR",
        )
        second = AssetIdentity(
            "xahau:synthetic", "issued", "EVR",
            issuer_or_contract="sim:issuer", display_symbol="Different label",
        )
        self.assertEqual(first.key, second.key)
        self.assertTrue(first.same_identity(second))

    def test_mpt_identity_is_not_currency_plus_issuer(self):
        item = AssetIdentity("xrpl:synthetic", "mpt", "sim:mpt_issuance")
        self.assertIn(":mpt:", item.key)
        with self.assertRaises(ValueError):
            AssetIdentity(
                "xrpl:synthetic", "mpt", "sim:mpt_issuance",
                issuer_or_contract="sim:issuer",
            )

    def test_evm_contract_is_chain_bound(self):
        item = AssetIdentity("eip155:synthetic", "evm_contract", "sim:erc20")
        self.assertEqual(item.key, "eip155:synthetic:evm_contract:sim:erc20")
        with self.assertRaises(ValueError):
            AssetIdentity("eip155:synthetic", "evm_contract", "sim:erc20",
                          issuer_or_contract="sim:issuer")

    def test_solana_mint_and_bitcoin_outpoint_are_distinct_kinds(self):
        mint = AssetIdentity("solana:synthetic", "solana_mint", "sim:mint")
        outpoint = AssetIdentity("bitcoin:synthetic", "bitcoin_utxo", "sim:outpoint")
        self.assertNotEqual(mint.key, outpoint.key)
        with self.assertRaises(ValueError):
            AssetIdentity("bitcoin:synthetic", "solana_mint", "sim:mint")

    def test_cosmos_denom_is_chain_bound(self):
        denom = AssetIdentity("cosmos:synthetic", "cosmos_denom", "sim:ibc_denom")
        self.assertIn(":cosmos_denom:", denom.key)
        with self.assertRaises(ValueError):
            AssetIdentity("xrpl:synthetic", "cosmos_denom", "sim:ibc_denom")

    def test_bridged_representation_is_not_origin_identity(self):
        origin = AssetIdentity(
            "xrpl:synthetic", "issued", "EVR",
            issuer_or_contract="sim:issuer",
        )
        wrapped = AssetIdentity(
            "solana:synthetic", "bridged", "sim:wrapped_evr",
            origin_network="xrpl:synthetic",
            origin_identifier="sim:evr_origin",
            display_symbol="EVR",
        )
        self.assertNotEqual(origin.key, wrapped.key)
        self.assertFalse(origin.same_identity(wrapped))
        with self.assertRaises(ValueError):
            AssetIdentity(
                "solana:synthetic", "bridged", "sim:wrapped_evr",
                origin_network="solana:synthetic",
                origin_identifier="sim:evr_origin",
            )

    def test_missing_or_real_like_identifiers_refused(self):
        with self.assertRaises(ValueError):
            AssetIdentity("xrpl:synthetic", "issued", "EVR")
        with self.assertRaises(ValueError):
            AssetIdentity("solana:synthetic", "solana_mint", "RealMintAddress")
        with self.assertRaises(ValueError):
            AssetIdentity("xrpl:synthetic", "unknown", "sim:asset")
        with self.assertRaises(ValueError):
            AssetIdentity("https://rpc.example", "native", "XRP")


if __name__ == "__main__":
    unittest.main()
