"""Tests for the validated Evernode anchor contract."""

import copy
import json
from pathlib import Path
import unittest

from hyperfabric_public.evernode_anchor_contract import (
    from_r004_fixture,
    from_r005_slice_fixture,
)


FIXTURE = (
    Path(__file__).parents[1]
    / "tests"
    / "fixtures"
    / "evernode_xahau_crosschain_r004.json"
)
SLICE_FIXTURE = (
    Path(__file__).parents[1]
    / "tests"
    / "fixtures"
    / "evernode_solana_route_slice_r005.json"
)


class EvernodeAnchorContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        cls.anchor_set = from_r004_fixture(cls.fixture)
        cls.slice_fixture = json.loads(SLICE_FIXTURE.read_text(encoding="utf-8"))
        cls.slice_anchor_set = from_r005_slice_fixture(cls.slice_fixture)

    def test_anchor_set_preserves_three_exact_native_asset_identities(self):
        self.assertEqual(
            self.anchor_set.asset_keys,
            (
                "xahau:native:XAH",
                "xrpl:native:XRP",
                "solana:native:SOL",
            ),
        )
        self.assertEqual(len(set(self.anchor_set.asset_keys)), 3)

    def test_validated_finality_amounts_and_sources_are_retained(self):
        by_id = {item.anchor_id: item for item in self.anchor_set.anchors}
        self.assertEqual(by_id["XAH_REFUND_REQUEST"].finality, "VALIDATED")
        self.assertEqual(by_id["XRPL_CASH_OUT"].finality, "VALIDATED")
        self.assertEqual(by_id["SOLANA_FINALIZE_TRANSFER"].finality, "FINALIZED")
        self.assertEqual(by_id["XAH_REFUND_REQUEST"].amount.amount, "1")
        self.assertEqual(by_id["XRPL_CASH_OUT"].amount.amount, "2800")
        self.assertEqual(by_id["SOLANA_FINALIZE_TRANSFER"].amount.amount, "14.522430022")
        self.assertEqual(by_id["XRPL_CASH_OUT"].source_endpoint, "https://xrplcluster.com/")

    def test_reported_route_remains_unpromoted(self):
        self.assertEqual(self.anchor_set.route_context_class, "REPORTED_NOT_CANONICAL")
        self.assertEqual(self.anchor_set.route_link_status, "UNPROMOTED")
        self.assertIn("service-level linkage", self.anchor_set.route_context_limit)
        self.assertTrue(
            any(
                "NEAR Intents linkage" in item
                for item in self.anchor_set.prohibited_inferences
            )
        )

    def test_r005_slice_preserves_finalized_sol_transfers_exactly(self):
        by_id = {item.anchor_id: item for item in self.slice_anchor_set.anchors}
        self.assertEqual(len(by_id), 2)
        self.assertEqual(
            by_id["SOLANA_SLICE_01"].reference,
            "52ecFJYJEDMrPvNmDs4Wk8p6fZbNuaheBShMqbNt1Ggq1jPsaZwn21rajr72q8iuktEHguXKwqXuhiCpU4UtpUrg1",
        )
        self.assertEqual(
            by_id["SOLANA_SLICE_02"].reference,
            "4dXSKNcTf9BgBJqVUskBHfK6bhanop28XXqdvJn5UNrz99GYaUrfukr6ApapZsf9TZ1gyX88MiM1WzEoU7r3matr",
        )
        self.assertEqual(by_id["SOLANA_SLICE_01"].slot, 484580142)
        self.assertEqual(by_id["SOLANA_SLICE_02"].slot, 484532987)
        self.assertEqual(by_id["SOLANA_SLICE_01"].amount.amount, "14.522430022")
        self.assertEqual(by_id["SOLANA_SLICE_02"].amount.amount, "12.826772467")
        self.assertEqual(
            sum(float(item.amount.amount) for item in self.slice_anchor_set.anchors),
            27.349202489,
        )

    def test_r005_slice_keeps_reported_context_unpromoted(self):
        self.assertEqual(self.slice_anchor_set.route_context_class, "REPORTED_NOT_CANONICAL")
        self.assertEqual(self.slice_anchor_set.route_link_status, "UNPROMOTED")
        self.assertIn("Remaining transfers", self.slice_anchor_set.route_context_limit)
        self.assertTrue(
            any("NEAR Intents linkage" in item
                for item in self.slice_anchor_set.prohibited_inferences)
        )

    def test_r005_parser_refuses_lamport_mismatch(self):
        altered = copy.deepcopy(self.slice_fixture)
        altered["anchors"][0]["receiver_post_lamports"] = "14522430021"
        with self.assertRaisesRegex(ValueError, "do not reconcile"):
            from_r005_slice_fixture(altered)

    def test_r005_parser_refuses_promoted_context(self):
        altered = copy.deepcopy(self.slice_fixture)
        altered["reported_context"]["evidence_class"] = "SERVICE_RECEIPT"
        with self.assertRaisesRegex(ValueError, "cannot be promoted"):
            from_r005_slice_fixture(altered)

    def test_parser_refuses_promoted_route_context(self):
        altered = copy.deepcopy(self.fixture)
        altered["route_context"]["evidence_class"] = "SERVICE_RECEIPT"
        with self.assertRaisesRegex(ValueError, "route context"):
            from_r004_fixture(altered)

    def test_parser_refuses_identity_matrix_issuer(self):
        altered = copy.deepcopy(self.fixture)
        altered["network_asset_matrix"][0]["issuer"] = "sim:not-native"
        with self.assertRaisesRegex(ValueError, "native assets"):
            from_r004_fixture(altered)

    def test_parser_refuses_unfinalized_solana_anchor(self):
        altered = copy.deepcopy(self.fixture)
        altered["anchors"][2]["commitment"] = "confirmed"
        with self.assertRaisesRegex(ValueError, "Solana anchor"):
            from_r004_fixture(altered)

    def test_contract_contains_no_wallet_material(self):
        raw = FIXTURE.read_text(encoding="utf-8").lower()
        self.assertNotIn("-----begin", raw)
        self.assertNotIn('"private_key": "', raw)
        self.assertNotIn('"seed": "', raw)


if __name__ == "__main__":
    unittest.main()
