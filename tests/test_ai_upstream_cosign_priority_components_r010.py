"""Offline integrity checks for the Cosign priority-component provenance review R010."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_priority_components_r010.json"


class TestCosignPriorityComponentsR010(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_schema_and_scope_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R010_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        self.assertEqual(
            self.record["parent_review"]["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R009_V1",
        )

    def test_exact_upstream_identities_are_present(self):
        packages = {item["name"]: item for item in self.record["packages"]}
        self.assertEqual(
            set(packages),
            {
                "gitlab.com/gitlab-org/api/client-go/v3",
                "github.com/go-jose/go-jose/v4",
            },
        )
        gitlab = packages["gitlab.com/gitlab-org/api/client-go/v3"]["upstream"]
        self.assertEqual(
            gitlab["exact_commit_sha"],
            "e1740dc4be2b9a568c05a669ac53c8eafd56376e",
        )
        self.assertTrue(gitlab["tag_protected"])
        self.assertFalse(gitlab["gitlab_commit_signature"]["found"])
        self.assertEqual(gitlab["root_license"], "Apache-2.0")
        self.assertFalse(gitlab["root_notice"]["observed"])
        self.assertFalse(gitlab["root_copyright"]["observed"])

        jose = packages["github.com/go-jose/go-jose/v4"]["upstream"]
        self.assertEqual(
            jose["exact_commit_sha"],
            "3c8a86c0b60170109f319d96b05da1e77cc8dbb4",
        )
        self.assertEqual(jose["tag_ref"], "refs/tags/v4.1.9")
        self.assertTrue(jose["github_commit_verification"]["verified"])
        self.assertEqual(jose["github_commit_verification"]["reason"], "valid")
        self.assertEqual(jose["root_license"], "Apache-2.0")
        self.assertFalse(jose["root_notice"]["observed"])
        self.assertFalse(jose["root_copyright"]["observed"])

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
