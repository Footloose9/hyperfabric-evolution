"""Offline integrity checks for the Cosign text-artifact metadata review."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_release_metadata_r005.json"


class TestCosignReleaseMetadataReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_scope_is_text_only_and_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_RELEASE_METADATA_R005_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        boundary = self.record["acquisition_boundary"]
        self.assertEqual(boundary["mode"], "TEXT_ONLY_PUBLIC_RELEASE_ASSETS")
        self.assertTrue(boundary["read_to_memory"])
        for key in (
            "persisted_upstream_assets",
            "binary_download",
            "installation",
            "execution",
            "dependency_resolution",
            "runtime_adoption",
        ):
            self.assertFalse(boundary[key])

    def test_checksum_and_sigstore_crosswalk_is_explicit(self):
        checksum = self.record["checksum_manifest"]
        self.assertEqual(checksum["non_empty_record_count"], 40)
        self.assertTrue(checksum["matches_release_api_digest"])
        bundle = self.record["sigstore_bundle"]
        self.assertEqual(bundle["media_type"], "application/vnd.dev.sigstore.bundle.v0.3+json")
        self.assertEqual(bundle["rekor_entry_count"], 1)
        self.assertEqual(bundle["entry_kind"], "hashedrekord")
        self.assertEqual(bundle["decoded_canonicalized_body_digest"], checksum["selected_record"].split("  ")[0].join(["sha256:", ""]))
        self.assertTrue(bundle["digest_matches_release_and_checksum"])
        self.assertTrue(bundle["inclusion_proof_present"])
        self.assertTrue(bundle["checkpoint_present"])
        self.assertTrue(bundle["inclusion_promise_present"])
        self.assertTrue(bundle["message_signature_present"])
        self.assertFalse(bundle["independent_cryptographic_verification"])

    def test_sbom_is_inventory_not_rights_clearance(self):
        sbom = self.record["sbom"]
        self.assertEqual(sbom["format"], "SPDX-2.3")
        self.assertEqual(sbom["package_count"], 259)
        self.assertEqual(sbom["license_declared_counts"], {"NOASSERTION": 258, "BSD-3-Clause": 1})
        self.assertEqual(sbom["download_location_counts"], {"NOASSERTION": 259})
        self.assertEqual(sbom["generating_tool"], "syft-1.57.1")
        self.assertFalse(sbom["rights_clearance"])

    def test_candidate_cannot_be_promoted_by_metadata_review(self):
        self.assertEqual(self.record["decision_status"], "PENDING")
        self.assertEqual(self.record["proposed_mechanism"], "LINK_SPEC")
        self.assertEqual(self.record["import_or_runtime_action"], "NONE")
        self.assertEqual(self.record["rights_resolution"], "INCOMPLETE_NOT_CLEARED")
        self.assertIn("no install or execution", self.record["next_gate"].lower())


if __name__ == "__main__":
    unittest.main()
