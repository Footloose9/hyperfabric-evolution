"""Offline integrity checks for the complete Cosign priority reconciliation R014."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_priority_reconciliation_r014.json"


class TestCosignPriorityReconciliationR014(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_complete_priority_set_is_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_RECONCILIATION_R014_V1",
        )
        packages = self.record["packages"]
        self.assertEqual(len(packages), 12)
        self.assertEqual([item["priority_rank"] for item in packages], list(range(1, 13)))
        self.assertEqual(len({item["name"] for item in packages}), 12)

    def test_all_packages_have_source_records_and_pending_gates(self):
        for item in self.record["packages"]:
            with self.subTest(package=item["name"]):
                self.assertTrue(item["qualification"]["source_provenance_recorded"])
                self.assertTrue(item["qualification"]["root_rights_observed"])
                self.assertEqual(item["qualification"]["decision_status"], "PENDING")
                self.assertEqual(item["qualification"]["proposed_mechanism"], "LINK_SPEC")
                self.assertEqual(item["qualification"]["import_or_runtime_action"], "NONE")
                self.assertEqual(item["qualification"]["rights_resolution"], "INCOMPLETE_NOT_CLEARED")
                self.assertFalse(item["qualification"]["package_rights_cleared"])
                self.assertFalse(item["qualification"]["transitive_rights_cleared"])

    def test_known_priority_boundaries_are_pinned(self):
        packages = {item["name"]: item for item in self.record["packages"]}
        self.assertEqual(packages["github.com/go-openapi/runtime"]["priority_rank"], 8)
        self.assertEqual(packages["github.com/sigstore/rekor"]["priority_rank"], 9)
        self.assertEqual(packages["k8s.io/apimachinery"]["priority_rank"], 10)
        self.assertEqual(packages["k8s.io/client-go"]["priority_rank"], 11)
        self.assertEqual(packages["k8s.io/utils"]["priority_rank"], 12)
        self.assertEqual(
            packages["github.com/theupdateframework/go-tuf/v2"]["evidence_record"]["review_id"],
            "R006",
        )

    def test_reconciliation_does_not_authorize_adoption(self):
        decision = self.record["reconciliation"]
        self.assertEqual(decision["priority_count"], 12)
        self.assertEqual(decision["exact_source_records"], 12)
        self.assertEqual(decision["root_license_records"], 12)
        self.assertEqual(decision["pending_count"], 12)
        self.assertFalse(decision["unresolved_license_refs_cleared"])
        self.assertFalse(decision["dependency_adoption_authorized"])
        self.assertEqual(decision["candidate_status"], "PENDING")


if __name__ == "__main__":
    unittest.main()
