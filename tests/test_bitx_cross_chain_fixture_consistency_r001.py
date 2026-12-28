"""Cross-fixture evidence discipline checks; offline and chain-semantic preserving."""

import json
from pathlib import Path
import unittest


DOCS = Path(__file__).parents[1] / "docs"
FIXTURES = {
    "evm": DOCS / "bitx_evm_event_delta_r002.json",
    "cosmos": DOCS / "bitx_cosmos_ibc_denom_trace_r001.json",
    "xrpl": DOCS / "bitx_xrpl_issuer_identity_r002.json",
}


def xrpl_identity(network, asset):
    return (
        network,
        asset["kind"],
        asset.get("currency"),
        asset.get("issuer"),
        asset.get("mpt_issuance_id"),
    )


class BitxCrossChainFixtureConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = {
            name: json.loads(path.read_text(encoding="utf-8"))
            for name, path in FIXTURES.items()
        }

    def test_all_fixtures_share_public_synthetic_source_envelope(self):
        for name, fixture in self.fixtures.items():
            with self.subTest(fixture=name):
                self.assertEqual(fixture["status"], "PUBLIC_SYNTHETIC")
                source = fixture["source"]
                self.assertEqual(source["source_kind"], "synthetic-fixture")
                for field in ("network", "finality", "completeness"):
                    self.assertTrue(source.get(field), msg=f"{name} missing source.{field}")

    def test_case_claims_do_not_outgrow_fixture_status(self):
        for name in ("evm", "cosmos"):
            for case in self.fixtures[name]["cases"]:
                with self.subTest(fixture=name, case=case["id"]):
                    self.assertEqual(case["claim_class"], "PUBLIC_SYNTHETIC")
        # The XRPL fixture uses fixture-level status and expected dispositions
        # rather than duplicating claim_class on every case.

    def test_evm_identity_and_reconciliation_remain_chain_qualified(self):
        cases = {case["id"]: case for case in self.fixtures["evm"]["cases"]}
        reconciled = cases["reconciled_transfer"]
        self.assertEqual(
            reconciled["asset"]["network"],
            self.fixtures["evm"]["source"]["network"],
        )
        self.assertEqual(
            reconciled["event"]["contract"],
            reconciled["asset"]["contract"],
        )
        self.assertEqual(
            reconciled["assessment"],
            "RECONCILED_EVENT_AND_BALANCE",
        )
        self.assertEqual(
            cases["event_only_without_balance_reconciliation"]["assessment"],
            "EVIDENCE_GAP_EVENT_ONLY",
        )
        same_symbol = cases["same_symbol_different_contract"]
        self.assertNotEqual(
            same_symbol["asset_a"]["contract"],
            same_symbol["asset_b"]["contract"],
        )
        self.assertEqual(
            same_symbol["assessment"],
            "REJECTED_SAME_SYMBOL_NOT_IDENTITY",
        )

    def test_cosmos_identity_and_packet_evidence_remain_chain_qualified(self):
        cases = {case["id"]: case for case in self.fixtures["cosmos"]["cases"]}
        successful = cases["successful_ics20_transfer"]
        packet = successful["packet"]
        denom = successful["denom"]
        self.assertEqual(denom["origin_chain_id"], packet["source_chain_id"])
        self.assertEqual(denom["trace_path"], "transfer/channel-0/uatom")
        self.assertEqual(successful["acknowledgement"]["status"], "success")
        self.assertEqual(successful["assessment"], "REPLAYABLE_SYNTHETIC")

        expected_fail_closed = {
            "missing_acknowledgement": "EVIDENCE_GAP_MISSING_ACK",
            "unknown_counterparty_chain": "REJECTED_UNKNOWN_COUNTERPARTY",
            "incomplete_historical_event_data": "EVIDENCE_GAP_INCOMPLETE_HISTORY",
            "same_display_denom_different_origin": "REJECTED_SAME_DISPLAY_NOT_IDENTITY",
        }
        for case_id, assessment in expected_fail_closed.items():
            with self.subTest(case=case_id):
                self.assertEqual(cases[case_id]["assessment"], assessment)

        same_display = cases["same_display_denom_different_origin"]
        self.assertEqual(
            same_display["denom_a"]["display_denom"],
            same_display["denom_b"]["display_denom"],
        )
        self.assertNotEqual(
            (same_display["denom_a"]["origin_chain_id"],
             same_display["denom_a"]["trace_path"],
             same_display["denom_a"]["trace_hash"]),
            (same_display["denom_b"]["origin_chain_id"],
             same_display["denom_b"]["trace_path"],
             same_display["denom_b"]["trace_hash"]),
        )

    def test_xrpl_identity_requires_network_currency_and_issuer(self):
        cases = {case["id"]: case for case in self.fixtures["xrpl"]["cases"]}
        same_currency = cases["same_currency_different_issuer"]
        self.assertNotEqual(
            xrpl_identity(same_currency["network_a"], same_currency["asset_a"]),
            xrpl_identity(same_currency["network_b"], same_currency["asset_b"]),
        )
        self.assertEqual(same_currency["expected"], "REJECT_NON_EQUIVALENT")

        same_network_display = cases["same_display_cross_network"]
        self.assertNotEqual(
            xrpl_identity(
                same_network_display["network_a"],
                same_network_display["asset_a"],
            ),
            xrpl_identity(
                same_network_display["network_b"],
                same_network_display["asset_b"],
            ),
        )
        self.assertEqual(same_network_display["expected"], "REJECT_NON_EQUIVALENT")

        for case_id in ("issued_xrp_reserved", "native_xrp_with_issuer"):
            with self.subTest(case=case_id):
                self.assertEqual(
                    cases[case_id]["expected"],
                    "REFUSE_CONTRADICTORY_IDENTITY",
                )

    def test_negative_and_incomplete_evidence_stays_fail_closed(self):
        assessments = {
            case["assessment"]
            for fixture in self.fixtures.values()
            for case in fixture["cases"]
            if "assessment" in case
        }
        expected = {
            "EVIDENCE_GAP_EVENT_ONLY",
            "EVIDENCE_GAP_MISSING_ACK",
            "EVIDENCE_GAP_INCOMPLETE_HISTORY",
            "REJECTED_UNKNOWN_COUNTERPARTY",
            "REJECTED_SAME_SYMBOL_NOT_IDENTITY",
            "REJECTED_SAME_DISPLAY_NOT_IDENTITY",
        }
        self.assertTrue(expected.issubset(assessments))
        xrpl_expected = {
            case["expected"]
            for case in self.fixtures["xrpl"]["cases"]
        }
        self.assertIn("REJECT_NON_EQUIVALENT", xrpl_expected)
        self.assertIn("REFUSE_CONTRADICTORY_IDENTITY", xrpl_expected)

    def test_fixtures_contain_no_credentials_or_live_rpc_material(self):
        markers = (
            "-----begin",
            '"private_key"',
            '"seed"',
            '"mnemonic"',
            "rpc://",
            "http://",
        )
        for name, path in FIXTURES.items():
            raw = path.read_text(encoding="utf-8").lower()
            for marker in markers:
                with self.subTest(fixture=name, marker=marker):
                    self.assertNotIn(marker, raw)


if __name__ == "__main__":
    unittest.main()
