"""Offline integrity checks for the AI upstream choice identity reconciliation R018."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_choice_identity_reconciliation_r018.json"


class TestAiUpstreamChoiceIdentityReconciliationR018(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_distinct_scopes_are_pinned(self):
        reconciliation = self.record["identity_reconciliation"]
        self.assertEqual(reconciliation["rara_count"], 9)
        self.assertEqual(reconciliation["external_catalog_count"], 11)
        self.assertEqual(reconciliation["status"], "RESOLVED_DISTINCT_SCOPES")
        self.assertEqual(reconciliation["identity_overlap"], "NONE_ESTABLISHED")
        self.assertEqual(len(self.record["rara_choice_candidates"]), 9)
        self.assertEqual(len(self.record["current_external_upstream_catalog"]["candidate_ids"]), 11)

    def test_all_historical_dispositions_are_non_restorative(self):
        candidates = self.record["rara_choice_candidates"]
        for item in candidates:
            with self.subTest(branch=item["branch"]):
                self.assertNotEqual(item["disposition"], "DIRECT_RESTORATION")
                self.assertNotEqual(item["disposition"], "ADOPTED")
        decisions = self.record["decisions"]
        self.assertFalse(decisions["historical_branch_restoration_authorized"])
        self.assertFalse(decisions["external_candidate_adoption_authorized"])
        self.assertTrue(decisions["current_main_preferred"])

    def test_provenance_boundary_is_preserved(self):
        source = self.record["source_dossier"]
        self.assertTrue(source["path"].endswith("20261222-CURRENT_MAIN_QUALIFICATION_HYPERFABRIC_CHOICE_RECONCILIATION.md"))
        self.assertEqual(source["historical_qualification_point"], "12afb02def688e0b98a69fee137c89989ebdd39b")
        self.assertTrue(self.record["qualification_boundary"].startswith("Historical candidate preservation"))


if __name__ == "__main__":
    unittest.main()
