"""Offline integrity checks for the Cosign priority-component provenance review R012."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_priority_components_r012.json"


class TestCosignPriorityComponentsR012(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_schema_and_scope_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R012_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        self.assertEqual(
            self.record["parent_review"]["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R011_V1",
        )

    def test_exact_upstream_identities_are_present(self):
        packages = {item["name"]: item for item in self.record["packages"]}
        self.assertEqual(
            set(packages),
            {"k8s.io/apimachinery", "k8s.io/client-go"},
        )
        apimachinery = packages["k8s.io/apimachinery"]
        self.assertEqual(apimachinery["sbom"]["priority_rank"], 10)
        upstream = apimachinery["upstream"]
        self.assertEqual(upstream["exact_commit_sha"], "ae3f98eb01e4bebb7d90db742081949c5c4b1ef7")
        self.assertEqual(upstream["tag_object_sha"], "a7f2bdc50d77bea617df9fa69297a3db1d803b68")
        self.assertFalse(upstream["tag_verification"]["verified"])
        self.assertFalse(upstream["github_commit_verification"]["verified"])
        self.assertEqual(upstream["root_license_metadata"], "Apache-2.0")
        self.assertFalse(upstream["root_notice"]["observed"])

        client_go = packages["k8s.io/client-go"]
        self.assertEqual(client_go["sbom"]["priority_rank"], 11)
        upstream = client_go["upstream"]
        self.assertEqual(upstream["exact_commit_sha"], "877f5359348b5df85619f2aa379abc5bd74bca2d")
        self.assertEqual(upstream["tag_object_sha"], "68a0cbed531a3ca83e1c898d5828a8a3c19615ce")
        self.assertFalse(upstream["tag_verification"]["verified"])
        self.assertFalse(upstream["github_commit_verification"]["verified"])
        self.assertEqual(upstream["root_license_metadata"], "Apache-2.0")
        self.assertFalse(upstream["root_notice"]["observed"])

    def test_sbom_unresolved_rights_are_preserved(self):
        for item in self.record["packages"]:
            with self.subTest(package=item["name"]):
                self.assertTrue(item["sbom"]["direct"])
                self.assertEqual(item["sbom"]["license_declared"], "NOASSERTION")
                self.assertEqual(item["sbom"]["download_location"], "NOASSERTION")
                self.assertIn("Apache-2.0", item["sbom"]["license_concluded"])
                self.assertEqual(item["upstream"]["qualification"]["decision_status"], "PENDING")
                self.assertEqual(item["upstream"]["qualification"]["proposed_mechanism"], "LINK_SPEC")
                self.assertEqual(item["upstream"]["qualification"]["import_or_runtime_action"], "NONE")
                self.assertEqual(item["upstream"]["qualification"]["rights_resolution"], "INCOMPLETE_NOT_CLEARED")

    def test_conclusion_keeps_no_adoption_boundary(self):
        conclusion = self.record["conclusion"]
        self.assertTrue(conclusion["exact_source_provenance_recorded"])
        self.assertTrue(conclusion["source_rights_partially_observed"])
        self.assertFalse(conclusion["unresolved_license_refs_cleared"])
        self.assertFalse(conclusion["dependency_adoption_authorized"])
        self.assertEqual(conclusion["candidate_status"], "PENDING")


if __name__ == "__main__":
    unittest.main()
