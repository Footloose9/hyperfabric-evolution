import json
from pathlib import Path

FIXTURE = Path(__file__).parents[1] / "tests" / "fixtures" / "evernode_xahau_crosschain_r004.json"


def load_case():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_three_networks_remain_separate():
    case = load_case()
    assert case["schema_version"] == "hyperfabric.evernode_crosschain_ledger.v1"
    assert case["status"] == "validated_anchors_with_unpromoted_route"
    assert {(item["network"], item["asset"]) for item in case["network_asset_matrix"]} == {
        ("xahau", "XAH"),
        ("xrpl", "XRP"),
        ("solana", "SOL"),
    }
    assert all(item["asset_type"] == "native" and item["issuer"] is None for item in case["network_asset_matrix"])


def test_xahau_and_xrpl_anchors_are_validated():
    case = load_case()
    xahau = next(item for item in case["anchors"] if item["id"] == "XAH_REFUND_REQUEST")
    xrpl = next(item for item in case["anchors"] if item["id"] == "XRPL_CASH_OUT")
    for anchor in (xahau, xrpl):
        assert anchor["evidence_class"] == "LEDGER-DERIVED FACT"
        assert anchor["validated"] is True
        assert anchor["transaction_result"] == "tesSUCCESS"
        assert len(anchor["ledger_hash"]) == 64
        assert anchor["transaction_index"] >= 0
    assert xahau["amount_decimal"] == "1"
    assert xahau["native_asset"] == "XAH"
    assert xahau["memo_references_transaction"] == "565AFE4450A2F14E3492162D8BD91DD1335F1644FDE5477DCE8D5DF060741405"
    assert xrpl["amount_decimal"] == "2800"
    assert xrpl["native_asset"] == "XRP"
    assert xrpl["memo_text"] == "844073446"


def test_solana_anchor_is_finalized_and_balance_deltas_reconcile():
    anchor = next(item for item in load_case()["anchors"] if item["id"] == "SOLANA_FINALIZE_TRANSFER")
    assert anchor["commitment"] == "finalized"
    assert anchor["execution_error"] is None
    assert anchor["instruction_log"] == "FinalizeTransferSol"
    assert int(anchor["sender_pre_lamports"]) - int(anchor["sender_post_lamports"]) == int(anchor["net_transfer_lamports"])
    assert int(anchor["receiver_post_lamports"]) - int(anchor["receiver_pre_lamports"]) == int(anchor["net_transfer_lamports"])
    assert anchor["net_transfer_decimal"] == "14.522430022"


def test_route_context_is_not_promoted_to_fact():
    case = load_case()
    assert case["route_context"]["evidence_class"] == "REPORTED_NOT_CANONICAL"
    assert "service-level linkage" in case["route_context"]["limit"]
    assert "NEAR Intents linkage" in case["prohibited_inferences"]
    assert "one Solana finalized transaction represents all 17 reported transfers" in case["prohibited_inferences"]


def test_fixture_is_read_only_and_contains_no_wallet_material():
    case = load_case()
    assert case["safety_boundary"] == {
        "signing": False,
        "submission": False,
        "wallet_operation": False,
        "private_material_included": False,
    }
    raw = FIXTURE.read_text(encoding="utf-8").lower()
    assert "-----begin" not in raw
    assert '"private_key": "' not in raw
    assert '"seed": "' not in raw
