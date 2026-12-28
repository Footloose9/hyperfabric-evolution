import json
from pathlib import Path

FIXTURE = Path(__file__).parents[1] / "tests" / "fixtures" / "evernode_xahau_incident_r003.json"


def load_case():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_anchor_is_validated_and_exactly_pinned():
    case = load_case()
    anchor = case["ledger_anchor"]
    assert case["schema_version"] == "hyperfabric.evernode_xahau_ledger_anchor.v1"
    assert case["status"] == "validated_ledger_fact_only"
    assert anchor["evidence_class"] == "LEDGER-DERIVED FACT"
    assert anchor["network"] == "xahau"
    assert anchor["validated"] is True
    assert anchor["transaction_result"] == "tesSUCCESS"
    assert anchor["ledger_index"] == 28013362
    assert anchor["ledger_hash"] == "64A3F92A5C0FE02CCB579E7B625DC3BB1A08ECAA021417317EE8050107E4E8D0"
    assert anchor["transaction_index"] == 66


def test_asset_identity_and_payment_fields_are_explicit():
    anchor = load_case()["ledger_anchor"]
    assert anchor["amount"] == {
        "asset": "XAH",
        "asset_type": "native",
        "drops": "454835543132",
        "decimal": "454835.543132",
    }
    assert anchor["destination_tag"] == 0
    assert anchor["transaction_type"] == "Payment"


def test_rpc_reproduction_is_read_only():
    case = load_case()
    assert case["source"]["endpoint"] == "https://xahau.network/"
    assert case["source"]["methods"] == ["tx", "ledger"]
    assert case["source"]["request_mode"] == "read_only"
    assert case["safety_boundary"] == {
        "signing": False,
        "submission": False,
        "wallet_operation": False,
        "private_material_included": False,
    }


def test_ledger_fact_does_not_become_incident_attribution():
    limit = load_case()["incident_relation"]["limit"]
    assert "exploit provenance" in limit
    assert "actor identity" in limit
    assert "complete incident accounting" in limit


def test_fixture_contains_no_wallet_material():
    raw = FIXTURE.read_text(encoding="utf-8").lower()
    assert "-----begin" not in raw
    assert '"private_key": "' not in raw
    assert '"seed": "' not in raw
