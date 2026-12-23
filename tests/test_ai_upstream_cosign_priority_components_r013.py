"""Offline integrity checks for the Cosign priority-component provenance review R013."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_priority_components_r013.json"


class TestCosignPriorityComponentsR013(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_schema_and_scope_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R013_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        self.assertEqual(
            self.record["parent_review"]["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R012_V1",
        )

    def test_exact_upstream_identity_is_present(self):
        packages = {item["name"]: item for item in self.record["packages"]}
        self.assertEqual(set(packages), {"k8s.io/utils"})
        item = packages["k8s.io/utils"]
        self.assertEqual(item["sbom"]["priority_rank"], 12)
        self.assertEqual(item["sbom"]["license_declared"], "NOASSERTION")
        upstream = item["upstream"]
        self.assertEqual(
            upstream["exact_commit_sha"],
            "b8788abfbbc27cab6c8732274b5c2ae213868854",
        )
        self.assertIsNone(upstream["tag_ref"])
        self.assertEqual(upstream["tag_type"], "none")
        self.assertTrue(upstream["github_commit_verification"]["verified"])
        self.assertEqual(upstream["root_license_metadata"], "Apache-2.0")
        self.assertFalse(upstream["root_notice"]["observed"])
        self.assertFalse(upstream["root_copyright"]["observed"])

    def test_no_adoption_boundary_is_preserved(self):
        item = self.record["packages"][0]
        qualification = item["upstream"]["qualification"]
        self.assertEqual(qualification["decision_status"], "PENDING")
        self.assertEqual(qualification["proposed_mechanism"], "LINK_SPEC")
        self.assertEqual(qualification["import_or_runtime_action"], "NONE")
        self.assertEqual(qualification["rights_resolution"], "INCOMPLETE_NOT_CLEARED")
        conclusion = self.record["conclusion"]
        self.assertTrue(conclusion["exact_source_provenance_recorded"])
        self.assertTrue(conclusion["source_rights_partially_observed"])
        self.assertFalse(conclusion["unresolved_license_refs_cleared"])
        self.assertFalse(conclusion["dependency_adoption_authorized"])
        self.assertEqual(conclusion["candidate_status"], "PENDING")


if __name__ == "__main__":
    unittest.main()
