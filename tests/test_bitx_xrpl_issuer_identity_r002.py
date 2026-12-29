"""Offline XRPL issuer-identity falsifiers; no RPC or wallet behavior."""
import json
from pathlib import Path
import unittest

from hyperfabric_public.xrpl_conformance import (
    ClaimedEffect,
    SyntheticObservation,
    SyntheticSource,
    TypedAsset,
    evaluate_synthetic_observation,
)

FIXTURE = Path(__file__).parents[1] / "docs" / "bitx_xrpl_issuer_identity_r002.json"


def key(network, asset):
    return (
        network,
        asset["kind"],
        asset.get("currency"),
        asset.get("issuer"),
        asset.get("mpt_issuance_id"),
    )


def source():
    return SyntheticSource(
        network="xrpl:synthetic",
        rpc_method="account_tx",
        validated=True,
        ledger_index=101,
        ledger_hash="A" * 64,
        capture_utc="2026-12-28T10:00:00Z",
        raw_content_sha256="B" * 64,
        pagination_complete=True,
        source_agreement="AGREES",
    )


def decide(asset):
    return evaluate_synthetic_observation(SyntheticObservation(
        source=source(),
        asset=TypedAsset(
            asset["kind"],
            currency=asset.get("currency"),
            issuer=asset.get("issuer"),
            mpt_issuance_id=asset.get("mpt_issuance_id"),
        ),
        transaction_type="Payment",
        transaction_result="tesSUCCESS",
        effect=ClaimedEffect("payment_delivered", "1", True),
    ))


class BitxXrplIssuerIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_fixture_is_synthetic_and_source_qualified(self):
        self.assertEqual(self.fixture["status"], "PUBLIC_SYNTHETIC")
        self.assertEqual(self.fixture["source"]["network"], "xrpl:synthetic")
        self.assertEqual(self.fixture["source"]["source_kind"], "synthetic-fixture")
        self.assertEqual(self.fixture["source"]["completeness"], "COMPLETE")

    def test_same_currency_different_issuers_are_not_equivalent(self):
        item = self.fixture["cases"][0]
        self.assertEqual(item["asset_a"]["display"], item["asset_b"]["display"])
        self.assertNotEqual(
            key(item["network_a"], item["asset_a"]),
            key(item["network_b"], item["asset_b"]),
        )
        self.assertEqual(item["expected"], "REJECT_NON_EQUIVALENT")

    def test_same_issuer_different_currencies_are_not_equivalent(self):
        item = self.fixture["cases"][1]
        self.assertEqual(item["asset_a"]["issuer"], item["asset_b"]["issuer"])
        self.assertNotEqual(
            key(item["network_a"], item["asset_a"]),
            key(item["network_b"], item["asset_b"]),
        )
        self.assertEqual(item["expected"], "REJECT_NON_EQUIVALENT")

    def test_contradictory_native_and_issued_forms_are_refused(self):
        for item in self.fixture["cases"][2:4]:
            with self.subTest(case=item["id"]):
                result = decide(item["asset"])
                self.assertEqual(result.disposition, "REFUSE")
                self.assertEqual(item["expected"], "REFUSE_CONTRADICTORY_IDENTITY")

    def test_same_display_across_networks_is_not_equivalent(self):
        item = self.fixture["cases"][4]
        self.assertEqual(item["asset_a"]["display"], item["asset_b"]["display"])
        self.assertNotEqual(item["network_a"], item["network_b"])
        self.assertNotEqual(
            key(item["network_a"], item["asset_a"]),
            key(item["network_b"], item["asset_b"]),
        )
        self.assertEqual(item["expected"], "REJECT_NON_EQUIVALENT")

    def test_fixture_contains_no_credentials_or_live_material(self):
        raw = FIXTURE.read_text(encoding="utf-8").lower()
        for marker in ("-----begin", '"private_key":', '"seed":', '"mnemonic":', "rpc://", "http://"):
            self.assertNotIn(marker, raw)


if __name__ == "__main__":
    unittest.main()
