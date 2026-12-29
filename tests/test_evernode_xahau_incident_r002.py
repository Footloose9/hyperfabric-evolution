import json
from pathlib import Path

FIXTURE = Path(__file__).parents[1] / "tests" / "fixtures" / "evernode_xahau_incident_r002.json"


def load_case():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_source_capture_does_not_promote_mirrors():
    case = load_case()
    assert case["schema_version"] == "hyperfabric.evernode_xahau_source_capture.v1"
    assert case["status"] == "source_capture_only"
    assert case["captured_utc"] == "2026-12-28"
    assert all(item["evidence_class"] == "REPORTED_NOT_CANONICAL" for item in case["sources"])
    assert not any(item["evidence_class"] == "LEDGER-DERIVED FACT" for item in case["sources"])


def test_evernode_status_identity_is_pinned_but_canonical_fetch_is_not_claimed():
    source = next(item for item in load_case()["sources"] if item["id"] == "S1")
    assert source["status_id"] == "2135881161935364138"
    assert source["mirror_url"].endswith(source["status_id"])
    assert source["inferred_canonical_url"] == (
        "https://x.com/EvernodeXRPL/status/2135881161935364138"
    )
    assert "not directly retrievable" in source["limit"]


def test_xahau_statement_requires_exact_permalink():
    source = next(item for item in load_case()["sources"] if item["id"] == "S2")
    assert source["account"] == "@XahauNetwork"
    assert source["published_date"] == "2026-12-24"
    assert "exact status ID" not in source
    assert "canonical permalink" in source["limit"]


def test_ledger_candidates_are_not_anchors():
    case = load_case()
    assert case["ledger_anchors"] == []
    candidate = case["unvalidated_candidates"][0]
    assert candidate["status"] == "CANDIDATE_NOT_VALIDATED"
    assert len(candidate["transaction_hash"]) == 64
    assert "proof of transfer" in candidate["prohibited_use"]


def test_fixture_contains_no_wallet_material():
    raw = FIXTURE.read_text(encoding="utf-8").lower()
    assert "-----begin" not in raw
    assert '"private_key": "' not in raw
    assert '"seed": "' not in raw
