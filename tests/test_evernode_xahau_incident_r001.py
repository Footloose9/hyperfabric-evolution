import json
from pathlib import Path

FIXTURE = Path(__file__).parents[1] / "tests" / "fixtures" / "evernode_xahau_incident_r001.json"

def load_case():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))

def test_case_is_publicly_pinned_and_read_only():
    case = load_case()
    assert case["schema_version"] == "hyperfabric.evernode_xahau_incident.v1"
    assert case["status"] == "open_research"
    assert case["captured_utc"] == "2026-12-28"
    assert {network["id"] for network in case["networks"]} == {"xahau", "xrpl"}
    for observation in case["observations"]:
        assert observation["source_url"].startswith("https://")
        assert observation["evidence_class"] in {"SOURCE_REPRODUCED", "REPORTED_NOT_CANONICAL"}
        assert "statement" in observation and "limit" in observation

def test_source_findings_do_not_promote_hypotheses():
    case = load_case()
    observed = {item["id"] for item in case["observations"]}
    hypotheses = {item["id"] for item in case["hypotheses"]}
    assert observed.isdisjoint(hypotheses)
    assert all(item["status"] == "HYPOTHESIS" for item in case["hypotheses"])
    assert "source-code vulnerability implies successful exploitation" in case["prohibited_inferences"]

def test_cross_chain_and_asset_identity_remain_explicit():
    case = load_case()
    assert case["networks"][0]["id"] != case["networks"][1]["id"]
    assert "exact asset identity" in case["required_ledger_fields"]
    assert "ticker equality implies asset identity" in case["prohibited_inferences"]
    assert "Evernode application compromise implies Xahau validator or base-protocol compromise" in case["prohibited_inferences"]

def test_fixture_contains_no_wallet_material():
    raw = FIXTURE.read_text(encoding="utf-8").lower()
    assert "-----begin" not in raw
    assert "\"private_key\": \"" not in raw
    assert "\"seed\": \"" not in raw
