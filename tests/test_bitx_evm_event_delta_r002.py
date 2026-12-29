"""Offline tests for the BITx EVM event-versus-balance contract."""

import json
from decimal import Decimal
from pathlib import Path
import unittest


FIXTURE = (
    Path(__file__).parents[1]
    / "docs"
    / "bitx_evm_event_delta_r002.json"
)


class BitxEvmEventDeltaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_fixture_is_public_synthetic_and_complete_at_source_envelope(self):
        self.assertEqual(self.case["status"], "PUBLIC_SYNTHETIC")
        self.assertEqual(self.case["source"]["chain_id"], 1)
        self.assertEqual(self.case["source"]["finality"], "FINALIZED")
        self.assertEqual(self.case["source"]["completeness"], "COMPLETE")

    def test_event_and_balance_deltas_reconcile_exactly(self):
        item = self.case["cases"][0]
        event = item["event"]
        balance = item["independently_observed_balance_delta"]
        self.assertEqual(item["assessment"], "RECONCILED_EVENT_AND_BALANCE")
        self.assertEqual(event["contract"], item["asset"]["contract"])
        self.assertEqual(
            int(event["amount_base_units"]),
            -int(balance["from_base_units"]),
        )
        self.assertEqual(
            int(event["amount_base_units"]),
            int(balance["to_base_units"]),
        )
        self.assertEqual(
            Decimal(event["amount_base_units"]) / Decimal(10 ** item["asset"]["decimals"]),
            Decimal("1.000000"),
        )

    def test_event_without_balance_delta_remains_an_evidence_gap(self):
        item = self.case["cases"][1]
        self.assertEqual(item["assessment"], "EVIDENCE_GAP_EVENT_ONLY")
        self.assertIsNotNone(item["event"])
        self.assertIsNone(item["independently_observed_balance_delta"])
        self.assertNotEqual(item["assessment"], "RECONCILED_EVENT_AND_BALANCE")

    def test_same_symbol_different_contract_is_not_equivalent(self):
        item = self.case["cases"][2]
        self.assertEqual(item["asset_a"]["symbol"], item["asset_b"]["symbol"])
        self.assertNotEqual(item["asset_a"]["contract"], item["asset_b"]["contract"])
        self.assertEqual(item["assessment"], "REJECTED_SAME_SYMBOL_NOT_IDENTITY")

    def test_fixture_contains_no_credentials_or_wallet_material(self):
        raw = FIXTURE.read_text(encoding="utf-8").lower()
        self.assertNotIn("-----begin", raw)
        self.assertNotIn('"private_key": "', raw)
        self.assertNotIn('"seed": "', raw)
        self.assertNotIn('"mnemonic": "', raw)


if __name__ == "__main__":
    unittest.main()
