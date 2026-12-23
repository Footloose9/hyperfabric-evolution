"""Offline integrity checks for the Cosign priority-component provenance review."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_priority_components_r008.json"


class TestCosignPriorityComponentsR008(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_schema_and_scope_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R008_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        self.assertEqual(
            self.record["parent_matrix"]["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_SBOM_PRIORITY_R007_V1",
        )
        self.assertEqual(self.record["parent_matrix"]["priority_scope"], "first two packages in the deterministic R007 priority order")

    def test_exact_upstream_identities_are_present(self):
        packages = {item["name"]: item for item in self.record["packages"]}
        self.assertEqual(
            set(packages),
            {
                "github.com/cyberphone/json-canonicalization",
                "github.com/google/go-github/v88",
            },
        )
        cyber = packages["github.com/cyberphone/json-canonicalization"]["upstream"]
        self.assertEqual(
            cyber["exact_commit_sha"],
            "19d51d7fe467d4706a3ff08adf8a748f29fc21e0",
        )
        self.assertEqual(cyber["github_commit_verification"]["reason"], "unsigned")
        self.assertEqual(cyber["root_license"], "Apache-2.0")
        self.assertFalse(cyber["root_notice"]["observed"])

        github = packages["github.com/google/go-github/v88"]["upstream"]
        self.assertEqual(
            github["exact_commit_sha"],
            "0766356912a34cc51a71f81b108c9e53bd9404d4",
        )
        self.assertEqual(github["tag_ref"], "refs/tags/v88.0.0")
        self.assertEqual(github["ref_object_type"], "commit")
        self.assertTrue(github["github_commit_verification"]["verified"])
        self.assertEqual(github["github_commit_verification"]["reason"], "valid")
        self.assertEqual(github["root_license"], "BSD-3-Clause")
        self.assertFalse(github["root_notice"]["observed"])

    def test_sbom_unresolved_rights_are_preserved(self):
        for item in self.record["packages"]:
            with self.subTest(package=item["name"]):
                self.assertTrue(item["sbom"]["direct"])
                self.assertEqual(item["sbom"]["license_declared"], "NOASSERTION")
                self.assertEqual(item["sbom"]["download_location"], "NOASSERTION")
                self.assertIn("LicenseRef-", item["sbom"]["license_concluded"])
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
