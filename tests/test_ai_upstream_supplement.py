"""Offline integrity checks for the six-candidate AI upstream supplement."""
from copy import deepcopy
from datetime import date
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs" / "ai_upstream_candidates_r002.json"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
EXPECTED = {
    "langgraph",
    "crewai",
    "temporal-python-sdk",
    "sigstore-cosign",
    "osv-scanner",
    "cyclonedx-python-lib",
}
MECHANISMS = {"LINK_SPEC", "DEPENDENCY", "ADAPTER", "UPSTREAM_PR", "FORK", "HOLD"}


def pending_record_is_closed(item):
    """Test-local gate: no supplement mutation may promote adoption or clearance."""
    if not isinstance(item, dict):
        return False
    required = {
        "id", "name", "source", "reusable_public_behavior",
        "proposed_mechanism", "import_or_runtime_action",
        "synthetic_negative_control", "decision_status",
        "decision_reason", "decision_date_utc", "decision_evidence",
        "review_trigger", "rights_resolution",
    }
    if set(item) != required:
        return False
    source = item["source"]
    source_required = {
        "repository_url", "default_branch_ref", "exact_commit",
        "readme_url", "license_url", "license_observation",
    }
    if set(source) != source_required:
        return False
    if (
        not HEX40.fullmatch(source["exact_commit"])
        or source["default_branch_ref"] != "main"
        or not re.fullmatch(
            r"https://github[.]com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",
            source["repository_url"],
        )
    ):
        return False
    pinned = source["repository_url"] + "/blob/" + source["exact_commit"] + "/"
    if source["readme_url"] != pinned + "README.md" or source["license_url"] != pinned + "LICENSE":
        return False
    if not all(isinstance(value, str) and value.strip() for value in (
        item["name"],
        item["reusable_public_behavior"],
        item["synthetic_negative_control"],
        item["decision_reason"],
        source["license_observation"],
    )):
        return False
    if not item["synthetic_negative_control"].endswith("NOT EXECUTED."):
        return False
    if (
        item["proposed_mechanism"] not in MECHANISMS
        or item["import_or_runtime_action"] != "NONE"
        or item["decision_status"] != "PENDING"
        or item["decision_date_utc"] is not None
    ):
        return False
    evidence = item["decision_evidence"]
    if (
        not isinstance(evidence, list)
        or evidence[:2] != [source["readme_url"], source["license_url"]]
        or any(not isinstance(url, str) or not url.startswith(pinned) and url != evidence[2]
               for url in evidence)
        or len(evidence) != 3
    ):
        return False
    trigger = item["review_trigger"]
    if set(trigger) != {"kind", "on_events", "review_no_later_than_utc", "recheck"}:
        return False
    try:
        due = date.fromisoformat(trigger["review_no_later_than_utc"])
    except (TypeError, ValueError):
        return False
    if (
        due.isoformat() != trigger["review_no_later_than_utc"]
        or trigger["kind"] != "PUBLIC_RELEASE_OR_ADVISORY_OR_REVIEW_DATE"
        or not all(isinstance(value, str) and value.strip() for value in
                   trigger["on_events"] + trigger["recheck"])
    ):
        return False
    rights = item["rights_resolution"]
    return (
        set(rights) == {
            "status", "component_license_terms", "distribution_notice",
            "transitive_license_terms", "security_advisories", "resource_budget",
        }
        and rights["status"] == "INCOMPLETE_NOT_CLEARED"
        and all(value == "NOT_REVIEWED" for key, value in rights.items()
                if key != "status")
    )


class TestAiUpstreamSupplement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(CATALOG.read_text(encoding="utf-8"))

    def test_scope_and_source_document_are_pinned(self):
        self.assertEqual(
            self.record["schema"],
            "HYPERFABRIC_PUBLIC_AI_UPSTREAM_SUPPLEMENT_R002_V1",
        )
        self.assertEqual(self.record["observed_date_utc"], "2026-12-23")
        source = self.record["source_document"]
        self.assertEqual(source["path"], "docs/AI_UPSTREAM_CANDIDATES_R002.md")
        self.assertEqual(
            source["blob"],
            "6e38bc641953971e8edbd0d33d6700675ef9f825",
        )
        self.assertEqual(
            source["review_commit"],
            "0db4ab1dc6efd58a70522c22abafffce06b05d57",
        )

    def test_exactly_six_supplement_candidates_remain_pending(self):
        self.assertEqual({item["id"] for item in self.record["candidates"]}, EXPECTED)
        for item in self.record["candidates"]:
            with self.subTest(candidate=item["id"]):
                self.assertTrue(pending_record_is_closed(item))

    def test_evidence_links_are_pinned_to_each_candidate(self):
        for item in self.record["candidates"]:
            source = item["source"]
            pinned = source["repository_url"] + "/blob/" + source["exact_commit"] + "/"
            self.assertEqual(item["decision_evidence"][:2], [
                pinned + "README.md",
                pinned + "LICENSE",
            ])
            self.assertEqual(item["decision_evidence"][2], self.record["source_document"]["url"])

    def test_mutations_cannot_promote_adoption_or_rights(self):
        original = self.record["candidates"][0]
        mutations = [
            ("adoption", ("decision_status",), "ADOPTED"),
            ("decision-date", ("decision_date_utc",), "2026-12-23"),
            ("dependency-import", ("proposed_mechanism",), "DEPENDENCY"),
            ("runtime", ("import_or_runtime_action",), "INSTALL"),
            ("cleared-rights", ("rights_resolution", "status"), "CLEARED"),
            ("reviewed-components", ("rights_resolution", "component_license_terms"), "REVIEWED"),
            ("changed-source", ("source", "exact_commit",), "0" * 40),
            ("changed-license-link", ("source", "license_url"), "https://github.com/example/LICENSE"),
            ("invented-authority", ("authority",), True),
        ]
        for title, path, value in mutations:
            with self.subTest(mutation=title):
                changed = deepcopy(original)
                target = changed
                for segment in path[:-1]:
                    if segment not in target:
                        target = None
                        break
                    target = target[segment]
                if target is None:
                    self.assertFalse(pending_record_is_closed(changed))
                    continue
                target[path[-1]] = value
                self.assertFalse(pending_record_is_closed(changed))

    def test_review_trigger_does_not_change_decision(self):
        for item in self.record["candidates"]:
            changed = deepcopy(item)
            changed["review_trigger"]["on_events"].append("synthetic release observed")
            self.assertTrue(pending_record_is_closed(changed))
            self.assertEqual(changed["decision_status"], "PENDING")
            self.assertIsNone(changed["decision_date_utc"])


if __name__ == "__main__":
    unittest.main()
