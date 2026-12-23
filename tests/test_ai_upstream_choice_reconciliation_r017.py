"""Offline integrity checks for the AI upstream choice reconciliation R017."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_choice_reconciliation_r017.json"


class TestAiUpstreamChoiceReconciliationR017(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_catalog_count_discrepancy_is_preserved(self):
        counts = self.record["count_reconciliation"]
        self.assertEqual(counts["rara_reported_choice_candidates"], 9)
        self.assertEqual(counts["current_public_catalog_distinct_candidates"], 11)
        self.assertEqual(counts["status"], "NOT_MAPPED")

    def test_all_catalog_candidates_remain_pending(self):
        candidates = self.record["candidates"]
        self.assertEqual(len(candidates), 11)
        self.assertEqual(len({item["id"] for item in candidates}), 11)
        for item in candidates:
            with self.subTest(candidate=item["id"]):
                self.assertEqual(item["decision_status"], "PENDING")
                self.assertEqual(item["proposed_mechanism"], "LINK_SPEC")
                self.assertEqual(item["import_or_runtime_action"], "NONE")
                self.assertEqual(item["rights_resolution_status"], "INCOMPLETE_NOT_CLEARED")
                self.assertEqual(item["disposition"], "PENDING")
                self.assertGreaterEqual(len(item["next_evidence"]), 1)

    def test_semantic_tracks_and_no_adoption_boundary(self):
        self.assertGreaterEqual(len(self.record["semantic_tracks"]), 4)
        decision = self.record["portfolio_decision"]
        self.assertTrue(decision["all_pending"])
        self.assertTrue(decision["all_link_spec"])
        self.assertTrue(decision["all_no_import_or_runtime_action"])
        self.assertFalse(decision["adoption_authorized"])
        self.assertEqual(decision["rights_resolution"], "INCOMPLETE_NOT_CLEARED")


if __name__ == "__main__":
    unittest.main()
