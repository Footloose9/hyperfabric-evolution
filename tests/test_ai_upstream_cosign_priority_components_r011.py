"""Offline integrity checks for the Cosign priority-component provenance review R011."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_priority_components_r011.json"


class TestCosignPriorityComponentsR011(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_schema_and_scope_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R011_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        self.assertEqual(
            self.record["parent_review"]["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_PRIORITY_COMPONENTS_R010_V1",
        )

    def test_exact_upstream_identities_are_present(self):
        packages = {item["name"]: item for item in self.record["packages"]}
        self.assertEqual(
            set(packages),
            {"github.com/go-openapi/runtime", "github.com/sigstore/rekor"},
        )
        runtime = packages["github.com/go-openapi/runtime"]["upstream"]
        self.assertEqual(runtime["exact_commit_sha"], "750da6d608447c63cd085133db4cf6cddc307472")
        self.assertEqual(runtime["tag_object_sha"], "416ddcb72788009961e36e1dfb1085378b942376")
        self.assertTrue(runtime["tag_verification"]["verified"])
        self.assertEqual(packages["github.com/go-openapi/runtime"]["sbom"]["priority_rank"], 8)
        self.assertEqual(runtime["root_license_metadata"], "Apache-2.0")
        self.assertEqual(runtime["root_files"][1]["path"], "NOTICE")

        rekor = packages["github.com/sigstore/rekor"]["upstream"]
        self.assertEqual(rekor["exact_commit_sha"], "441aff9a872df6204ebf5fa905ee440bad0fcfee")
        self.assertEqual(rekor["tag_object_sha"], "0e64c011a57f06cabd005c16bf4dd4c4d78616ea")
        self.assertFalse(rekor["tag_verification"]["verified"])
        self.assertEqual(packages["github.com/sigstore/rekor"]["sbom"]["priority_rank"], 9)
        self.assertEqual(rekor["tag_verification"]["reason"], "unsigned")
        self.assertEqual(rekor["root_license_metadata"], "Apache-2.0")
        self.assertEqual(rekor["root_files"][1]["path"], "COPYRIGHT.txt")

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
