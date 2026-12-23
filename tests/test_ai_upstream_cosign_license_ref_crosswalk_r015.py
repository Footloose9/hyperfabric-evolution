"""Offline integrity checks for the Cosign LicenseRef crosswalk R015."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_license_ref_crosswalk_r015.json"


class TestCosignLicenseRefCrosswalkR015(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_scope_and_counts_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_LICENSE_REF_CROSSWALK_R015_V1",
        )
        self.assertEqual(self.record["priority_subset"]["package_count"], 12)
        self.assertEqual(self.record["priority_subset"]["packages_with_license_refs"], 6)
        self.assertEqual(self.record["priority_subset"]["license_ref_token_count"], 13)
        self.assertEqual(self.record["sbom"]["full_sbom_license_ref_concluded_count"], 16)
        self.assertEqual(self.record["sbom"]["full_sbom_mixed_concluded_count"], 37)

    def test_all_priority_rows_remain_open(self):
        packages = self.record["packages"]
        self.assertEqual(len(packages), 12)
        self.assertEqual([item["priority_rank"] for item in packages], list(range(1, 13)))
        for item in packages:
            with self.subTest(package=item["name"]):
                self.assertEqual(item["resolution_status"], "OPEN")
                self.assertEqual(item["decision_status"], "PENDING")
                self.assertEqual(item["proposed_mechanism"], "LINK_SPEC")
                self.assertEqual(item["import_or_runtime_action"], "NONE")
                self.assertEqual(item["rights_resolution"], "INCOMPLETE_NOT_CLEARED")
                self.assertGreaterEqual(len(item["unresolved_questions"]), 1)

    def test_known_license_ref_rows_are_present(self):
        packages = {item["name"]: item for item in self.record["packages"]}
        self.assertEqual(len(packages["github.com/cyberphone/json-canonicalization"]["license_refs"]), 1)
        self.assertEqual(len(packages["github.com/google/go-github/v88"]["license_refs"]), 3)
        self.assertEqual(len(packages["github.com/open-policy-agent/opa"]["license_refs"]), 1)
        self.assertEqual(len(packages["github.com/sigstore/rekor-tiles/v2"]["license_refs"]), 1)
        self.assertEqual(len(packages["github.com/theupdateframework/go-tuf/v2"]["license_refs"]), 1)
        self.assertEqual(len(packages["gitlab.com/gitlab-org/api/client-go/v3"]["license_refs"]), 6)

    def test_no_adoption_is_authorized(self):
        conclusion = self.record["conclusion"]
        self.assertTrue(conclusion["all_priority_packages_indexed"])
        self.assertFalse(conclusion["all_priority_packages_rights_cleared"])
        self.assertFalse(conclusion["license_refs_cleared"])
        self.assertFalse(conclusion["transitive_rights_cleared"])
        self.assertFalse(conclusion["dependency_adoption_authorized"])
        self.assertEqual(conclusion["candidate_status"], "PENDING")


if __name__ == "__main__":
    unittest.main()
