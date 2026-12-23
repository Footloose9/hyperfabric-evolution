"""Offline integrity checks for the Cosign SBOM LicenseRef audit R016."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_sbom_license_ref_audit_r016.json"


class TestCosignSbomLicenseRefAuditR016(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_artifact_and_counts_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_SBOM_LICENSE_REF_AUDIT_R016_V1",
        )
        self.assertEqual(self.record["release_asset"]["asset_size_bytes"], 442898)
        self.assertEqual(self.record["findings"]["package_count"], 259)
        self.assertEqual(self.record["findings"]["has_extracted_licensing_infos_count"], 25)
        self.assertEqual(self.record["findings"]["priority_subset_license_ref_token_count"], 13)

    def test_priority_refs_are_not_resolved_by_the_sbom(self):
        refs = self.record["priority_subset_refs"]
        self.assertEqual(len(refs), 13)
        self.assertTrue(all(item["extracted_text"] == "NOASSERTION" for item in refs))
        self.assertTrue(all(item["extracted_text_length"] == 11 for item in refs))
        self.assertTrue(all(item["package_license_info_from_files"] is None for item in refs))

    def test_no_adoption_boundary_is_preserved(self):
        qualification = self.record["qualification"]
        self.assertEqual(qualification["decision_status"], "PENDING")
        self.assertEqual(qualification["proposed_mechanism"], "LINK_SPEC")
        self.assertEqual(qualification["import_or_runtime_action"], "NONE")
        self.assertEqual(qualification["rights_resolution"], "INCOMPLETE_NOT_CLEARED")
        self.assertFalse(qualification["license_refs_cleared"])
        self.assertFalse(qualification["dependency_adoption_authorized"])


if __name__ == "__main__":
    unittest.main()
