import json
from pathlib import Path

FIXTURE = Path(__file__).parents[1] / "tests" / "fixtures" / "evernode_solana_route_slice_r005.json"


def load_case():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_slice_contains_two_finalized_ledger_facts():
    case = load_case()
    assert case["schema_version"] == "hyperfabric.evernode_solana_route_slice.v1"
    assert case["status"] == "partial_finalized_slice"
    assert len(case["anchors"]) == 2
    assert all(item["evidence_class"] == "LEDGER-DERIVED FACT" for item in case["anchors"])
    assert all(item["execution_error"] is None for item in case["anchors"])


def test_sender_and_receiver_deltas_reconcile():
    total = 0
    for anchor in load_case()["anchors"]:
        sender_delta = int(anchor["sender_pre_lamports"]) - int(anchor["sender_post_lamports"])
        receiver_delta = int(anchor["receiver_post_lamports"]) - int(anchor["receiver_pre_lamports"])
        assert sender_delta == receiver_delta == int(anchor["delta_lamports"])
        total += receiver_delta
    assert total == 27349202489


def test_reported_aggregate_remains_unpromoted():
    case = load_case()
    context = case["reported_context"]
    assert context["evidence_class"] == "REPORTED_NOT_CANONICAL"
    assert context["reported_transfer_count"] == 17
    assert context["reported_total_sol"] == "411.02"
    assert "complete validated accounting" in context["limit"]
    assert "two finalized transfers imply the complete 17-transfer route" in case["prohibited_inferences"]


def test_fixture_is_read_only_and_contains_no_wallet_material():
    assert load_case()["safety_boundary"] == {
        "signing": False,
        "submission": False,
        "wallet_operation": False,
        "private_material_included": False,
    }
    raw = FIXTURE.read_text(encoding="utf-8").lower()
    assert "-----begin" not in raw
    assert '"private_key": "' not in raw
    assert '"seed": "' not in raw
