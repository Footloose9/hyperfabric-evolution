"""Offline tests for the synthetic Cosmos/IBC denom-trace contract."""

import json
from pathlib import Path
import unittest


FIXTURE = (
    Path(__file__).parents[1]
    / "docs"
    / "bitx_cosmos_ibc_denom_trace_r001.json"
)


def assess_transfer(item):
    packet = item["packet"]
    if item["history_completeness"] != "COMPLETE":
        return "EVIDENCE_GAP_INCOMPLETE_HISTORY"
    if packet["declared_counterparty_chain_id"] != packet["destination_chain_id"]:
        return "REJECTED_UNKNOWN_COUNTERPARTY"
    acknowledgement = item.get("acknowledgement")
    if not acknowledgement or acknowledgement.get("status") != "success":
        return "EVIDENCE_GAP_MISSING_ACK"
    required = (
        packet.get("source_height"),
        packet.get("destination_height"),
        packet.get("source_tx_hash"),
        packet.get("packet_sequence"),
        item["denom"].get("trace_path"),
        item["denom"].get("trace_hash"),
    )
    if any(value in (None, "") for value in required):
        return "EVIDENCE_GAP_INCOMPLETE_HISTORY"
    return "REPLAYABLE_SYNTHETIC"


def same_denom_identity(left, right):
    return (
        left["origin_chain_id"] == right["origin_chain_id"]
        and left["trace_path"] == right["trace_path"]
        and left["trace_hash"] == right["trace_hash"]
        and left["base_denom"] == right["base_denom"]
    )


class BitxCosmosIbcDenomTraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_fixture_is_public_synthetic_and_offline(self):
        self.assertEqual(self.fixture["status"], "PUBLIC_SYNTHETIC")
        self.assertEqual(self.fixture["source"]["framework"], "IBC")
        self.assertEqual(self.fixture["source"]["application"], "ICS-20")
        self.assertEqual(self.fixture["source"]["source_kind"], "synthetic-fixture")
        self.assertTrue(all(ref.startswith("https://github.com/cosmos/") for ref in self.fixture["protocol_references"]))

    def test_successful_packet_and_denom_trace(self):
        item = self.fixture["cases"][0]
        self.assertEqual(assess_transfer(item), item["assessment"])
        self.assertEqual(item["packet"]["source_port"], "transfer")
        self.assertEqual(item["packet"]["destination_port"], "transfer")
        self.assertEqual(item["packet"]["source_channel"], "channel-0")
        self.assertEqual(item["denom"]["trace_path"], "transfer/channel-0/uatom")
        self.assertEqual(item["denom"]["origin_chain_id"], item["packet"]["source_chain_id"])
        self.assertEqual(item["acknowledgement"]["status"], "success")

    def test_missing_acknowledgement_is_an_evidence_gap(self):
        item = self.fixture["cases"][1]
        self.assertEqual(assess_transfer(item), item["assessment"])
        self.assertEqual(item["assessment"], "EVIDENCE_GAP_MISSING_ACK")
        self.assertIsNone(item["acknowledgement"])

    def test_unknown_counterparty_is_rejected(self):
        item = self.fixture["cases"][2]
        self.assertEqual(assess_transfer(item), item["assessment"])
        self.assertEqual(item["assessment"], "REJECTED_UNKNOWN_COUNTERPARTY")
        self.assertNotEqual(
            item["packet"]["declared_counterparty_chain_id"],
            item["packet"]["destination_chain_id"],
        )

    def test_incomplete_history_remains_incomplete(self):
        item = self.fixture["cases"][3]
        self.assertEqual(assess_transfer(item), item["assessment"])
        self.assertEqual(item["assessment"], "EVIDENCE_GAP_INCOMPLETE_HISTORY")
        self.assertEqual(item["history_completeness"], "PARTIAL")
        self.assertIsNone(item["packet"]["source_tx_hash"])

    def test_same_display_denom_is_not_identity(self):
        item = self.fixture["cases"][4]
        self.assertFalse(same_denom_identity(item["denom_a"], item["denom_b"]))
        self.assertEqual(item["assessment"], "REJECTED_SAME_DISPLAY_NOT_IDENTITY")
        self.assertEqual(item["denom_a"]["display_denom"], item["denom_b"]["display_denom"])
        self.assertNotEqual(item["denom_a"]["trace_path"], item["denom_b"]["trace_path"])
        self.assertNotEqual(item["denom_a"]["origin_chain_id"], item["denom_b"]["origin_chain_id"])

    def test_fixture_contains_no_credentials_or_live_material(self):
        raw = FIXTURE.read_text(encoding="utf-8").lower()
        for marker in ("-----begin", '"private_key":', '"mnemonic":', '"seed":', "rpc://", "http://"):
            self.assertNotIn(marker, raw)


if __name__ == "__main__":
    unittest.main()
