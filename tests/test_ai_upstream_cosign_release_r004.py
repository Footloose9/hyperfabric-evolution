"""Offline integrity checks for the Cosign release rights review."""
from datetime import date
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_release_r004.json"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^sha256:[0-9a-f]{64}$")


class TestCosignReleaseRightsReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_scope_and_release_identity_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_RELEASE_RIGHTS_R004_V1",
        )
        self.assertEqual(
            date.fromisoformat(self.record["observed_date_utc"]).isoformat(),
            "2026-12-23",
        )
        release = self.record["release"]
        self.assertEqual(release["tag"], "v3.1.7")
        self.assertEqual(release["release_id"], 486746755)
        self.assertTrue(release["immutable"])
        self.assertTrue(HEX40.fullmatch(release["tag_object_sha"]))
        self.assertTrue(HEX40.fullmatch(release["commit_sha"]))
        self.assertTrue(release["tag_verification"]["github_reported_verified"])
        self.assertFalse(release["tag_verification"]["independent_reverification"])
        self.assertEqual(release["release_asset_count"], 83)

    def test_selected_asset_metadata_is_complete(self):
        names = {asset["name"] for asset in self.record["release"]["assets"]}
        self.assertEqual(
            names,
            {
                "cosign-linux-amd64",
                "cosign-linux-amd64.sigstore.json",
                "cosign-linux-amd64_3.1.7_linux_amd64.sbom.json",
                "cosign_checksums.txt",
                "cosign_checksums.txt.sigstore.json",
                "release-cosign.pub",
            },
        )
        for asset in self.record["release"]["assets"]:
            self.assertIsInstance(asset["api_asset_id"], int)
            self.assertGreater(asset["size"], 0)
            self.assertTrue(SHA256.fullmatch(asset["digest"]))

    def test_source_provenance_and_root_license_are_pinned(self):
        expected = {
            "LICENSE": "261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64",
            "COPYRIGHT.txt": "7a01c84986423e740cae3be6db386f27a0347a25",
            "go.mod": "65bc9d3a3004bfb777225f63a56bb16ec275ed29",
            "go.sum": "c438d4bdab3ffc537878ed61577ee7a4fef9ffdb",
            "README.md": "293d76bc813a579636e1030575ce604959b17615",
        }
        observed = {item["path"]: item["blob"] for item in self.record["source_files"]}
        self.assertEqual(observed, expected)
        self.assertEqual(self.record["license_observation"]["root_license"], "Apache-2.0")
        self.assertEqual(
            self.record["license_observation"]["root_notice_listing"],
            "NOT_PRESENT_IN_TAG_ROOT_LISTING",
        )

    def test_pending_gate_cannot_be_promoted_by_this_record(self):
        self.assertEqual(self.record["decision_status"], "PENDING")
        self.assertEqual(self.record["proposed_mechanism"], "LINK_SPEC")
        self.assertEqual(self.record["import_or_runtime_action"], "NONE")
        rights = self.record["rights_resolution"]
        self.assertEqual(rights["status"], "INCOMPLETE_NOT_CLEARED")
        for key, value in rights.items():
            if key != "status":
                self.assertIn(value, {"NOT_REVIEWED", "NOT_INDEPENDENTLY_VERIFIED", "NOT_INDEPENDENTLY_PARSED"})
        self.assertIn("no install or execution", self.record["next_gate"].lower())

    def test_dependency_scope_is_not_misrepresented_as_cleared(self):
        dependency = self.record["dependency_observation"]
        self.assertEqual(dependency["direct_require_count"], 60)
        self.assertTrue(dependency["indirect_require_block_present"])
        self.assertEqual(
            self.record["review"]["boundary"],
            [
                "public GitHub metadata and exact-tag source files only",
                "no binary or package download",
                "no installation",
                "no execution",
                "no dependency resolution",
                "no runtime adoption",
            ],
        )


if __name__ == "__main__":
    unittest.main()
