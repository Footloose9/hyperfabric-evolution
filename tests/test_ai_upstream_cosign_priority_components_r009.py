"""Offline integrity checks for the Cosign priority-component provenance review R009."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_priority_components_r009.json"


class TestCosignPriorityComponentsR009(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_schema_and_scope_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R009_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        self.assertEqual(
            self.record["parent_review"]["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R008_V1",
        )

    def test_exact_upstream_identities_are_present(self):
        packages = {item["name"]: item for item in self.record["packages"]}
        self.assertEqual(
            set(packages),
            {
                "github.com/open-policy-agent/opa",
                "github.com/sigstore/rekor-tiles/v2",
            },
        )
        opa = packages["github.com/open-policy-agent/opa"]["upstream"]
        self.assertEqual(
            opa["exact_commit_sha"],
            "b2c26708e9d55645d7f837db495031f7e4152594",
        )
        self.assertEqual(opa["tag_ref"], "refs/tags/v1.20.2")
        self.assertEqual(opa["github_commit_verification"]["reason"], "unsigned")
        self.assertEqual(opa["root_license"], "Apache-2.0")
        self.assertFalse(opa["root_notice"]["observed"])
        self.assertFalse(opa["root_copyright"]["observed"])

        tiles = packages["github.com/sigstore/rekor-tiles/v2"]["upstream"]
        self.assertEqual(
            tiles["exact_commit_sha"],
            "cd757451195c1c9b67fc716e6e71905ceb939145",
        )
        self.assertEqual(tiles["annotated_tag_sha"], "939d0d9bd3ade80a90cefbe9804b0b6a7102c045")
        self.assertEqual(tiles["tag_ref"], "refs/tags/v2.4.11")
        self.assertEqual(tiles["github_tag_verification"]["reason"], "unsigned")
        self.assertTrue(tiles["github_commit_verification"]["verified"])
        self.assertEqual(tiles["github_commit_verification"]["reason"], "valid")
        self.assertEqual(tiles["root_license"], "Apache-2.0")
        self.assertTrue(tiles["root_copyright"]["observed"])
        self.assertFalse(tiles["root_notice"]["observed"])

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
