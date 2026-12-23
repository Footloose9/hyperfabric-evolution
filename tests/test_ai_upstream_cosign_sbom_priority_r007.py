"""Offline integrity checks for the Cosign SPDX SBOM priority matrix."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs" / "ai_upstream_cosign_sbom_priority_r007.json"
EXPECTED_UNMATCHED = {
    "github.com/depcheck-test/depcheck-test",
    "github.com/eclipse-keypoint/crypto11",
    "github.com/go-piv/piv-go/v2",
    "github.com/kelseyhightower/envconfig",
    "github.com/manifoldco/promptui",
    "github.com/miekg/pkcs11",
    "github.com/stretchr/testify",
}
EXPECTED_PRIORITY = {
    "github.com/cyberphone/json-canonicalization",
    "github.com/google/go-github/v88",
    "github.com/open-policy-agent/opa",
    "github.com/sigstore/rekor-tiles/v2",
    "github.com/theupdateframework/go-tuf/v2",
    "gitlab.com/gitlab-org/api/client-go/v3",
    "github.com/go-jose/go-jose/v4",
    "github.com/go-openapi/runtime",
    "github.com/sigstore/rekor",
    "k8s.io/apimachinery",
    "k8s.io/client-go",
    "k8s.io/utils",
}


class TestCosignSbomPriorityMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_sbom_and_crosswalk_counts_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_COSIGN_SBOM_PRIORITY_R007_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        self.assertEqual(self.record["sbom"]["package_count"], 259)
        self.assertEqual(self.record["crosswalk"]["direct_requirement_count"], 60)
        self.assertEqual(
            self.record["crosswalk"]["matched_direct_requirement_package_count"],
            55,
        )
        self.assertEqual(
            set(self.record["crosswalk"]["direct_requirements_not_matched"]),
            EXPECTED_UNMATCHED,
        )

    def test_rights_triage_preserves_unresolved_states(self):
        triage = self.record["rights_triage"]
        self.assertEqual(
            triage["license_declared_counts"],
            {"NOASSERTION": 258, "BSD-3-Clause": 1},
        )
        self.assertEqual(triage["download_location_noassertion"], 259)
        self.assertEqual(triage["license_ref_concluded_count"], 16)
        self.assertEqual(triage["mixed_concluded_count"], 37)
        self.assertIn("not a legal-risk score", triage["score_definition"]["interpretation"])

    def test_priority_set_is_direct_and_unresolved(self):
        packages = self.record["priority_packages"]
        self.assertEqual({item["name"] for item in packages}, EXPECTED_PRIORITY)
        self.assertEqual(len(packages), 12)
        for item in packages:
            with self.subTest(package=item["name"]):
                self.assertTrue(item["direct"])
                self.assertEqual(item["license_declared"], "NOASSERTION")
                self.assertEqual(item["download_location"], "NOASSERTION")
                self.assertGreater(item["triage_score"], 0)

    def test_candidate_remains_pending(self):
        self.assertEqual(self.record["decision_status"], "PENDING")
        self.assertEqual(self.record["proposed_mechanism"], "LINK_SPEC")
        self.assertEqual(self.record["import_or_runtime_action"], "NONE")
        self.assertEqual(self.record["rights_resolution"], "INCOMPLETE_NOT_CLEARED")


if __name__ == "__main__":
    unittest.main()
