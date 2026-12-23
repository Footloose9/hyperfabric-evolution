"""Offline integrity checks for the Cosign provenance-core component matrix."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_core_components_r006.json"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
EXPECTED = {
    "sigstore-go",
    "sigstore",
    "rekor",
    "rekor-tiles",
    "in-toto-attestation",
    "in-toto-golang",
    "go-tuf",
    "go-securesystemslib",
    "timestamp-authority",
}


class TestCosignCoreComponentMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_scope_and_component_set_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_CORE_COMPONENTS_R006_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        self.assertEqual(self.record["scope"]["direct_component_count"], 9)
        self.assertEqual({item["id"] for item in self.record["components"]}, EXPECTED)

    def test_exact_commits_and_root_licenses_are_recorded(self):
        for item in self.record["components"]:
            with self.subTest(component=item["id"]):
                self.assertTrue(HEX40.fullmatch(item["commit_sha"]))
                self.assertTrue(HEX40.fullmatch(item["license_blob"]))
                self.assertTrue(HEX40.fullmatch(item["go_mod_blob"]))
                self.assertIn(item["license"], {"Apache-2.0", "MIT"})
                self.assertIn(item["tag_kind"], {"LIGHTWEIGHT_COMMIT_REF", "ANNOTATED_TAG"})
                if item["tag_kind"] == "ANNOTATED_TAG":
                    self.assertTrue(HEX40.fullmatch(item["tag_object_sha"]))
                else:
                    self.assertIsNone(item["tag_object_sha"])

    def test_notice_and_rights_boundaries_remain_explicit(self):
        tuf = next(item for item in self.record["components"] if item["id"] == "go-tuf")
        self.assertEqual(tuf["notice_root_listing"], "PRESENT")
        self.assertTrue(tuf["notice_blob"])
        for item in self.record["components"]:
            if item["id"] != "go-tuf":
                self.assertEqual(item["notice_root_listing"], "NOT_PRESENT")
        rights = self.record["rights_resolution"]
        self.assertEqual(rights["status"], "INCOMPLETE_NOT_CLEARED")
        self.assertEqual(rights["transitive_license_terms"], "NOT_REVIEWED")
        self.assertFalse(rights["independent_signature_verification"])

    def test_adoption_is_not_permitted_by_this_record(self):
        self.assertEqual(self.record["decision_status"], "PENDING")
        self.assertEqual(self.record["proposed_mechanism"], "LINK_SPEC")
        self.assertEqual(self.record["import_or_runtime_action"], "NONE")
        self.assertTrue(self.record["review_boundary"]["source_only"])
        self.assertFalse(self.record["review_boundary"]["package_installation"])
        self.assertFalse(self.record["review_boundary"]["execution"])


if __name__ == "__main__":
    unittest.main()
