import json
from decimal import Decimal
from pathlib import Path

FIXTURE = Path(__file__).parents[1] / "tests" / "fixtures" / "evernode_solana_route_census_r006.json"


def load_case():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_census_has_four_receivers_and_seventeen_finalized_anchors():
    case = load_case()
    assert case["schema_version"] == "hyperfabric.evernode_solana_route_census.v1"
    assert case["status"] == "complete_reproduced_address_window"
    assert case["source"]["commitment"] == "finalized"
    assert case["source"]["instruction_log"] == "FinalizeTransferSol"
    assert [item["expected_count"] for item in case["receiver_summary"]] == [6, 6, 3, 2]
    assert len(case["receiver_summary"]) == 4
    assert len(case["anchors"]) == 17
    assert len({item["signature"] for item in case["anchors"]}) == 17
    assert all(item["execution_error"] is None for item in case["anchors"])
    assert all(item["finalize_instruction"] is True for item in case["anchors"])
    assert all(item["evidence_class"] == "LEDGER-DERIVED FACT" for item in case["anchors"])


def test_receiver_subtotals_and_total_reconcile_from_individual_anchors():
    case = load_case()
    by_receiver = {}
    for anchor in case["anchors"]:
        by_receiver.setdefault(anchor["receiver_account"], []).append(anchor)

        assert len(anchor["signature"]) == 88
        assert int(anchor["block_time_epoch"]) > 0
        assert int(anchor["delta_lamports"]) > 0
        assert Decimal(anchor["delta_lamports"]) / Decimal(1_000_000_000) == Decimal(anchor["delta_sol"])

    for summary in case["receiver_summary"]:
        anchors = by_receiver[summary["address"]]
        assert len(anchors) == summary["expected_count"]
        subtotal = sum(int(item["delta_lamports"]) for item in anchors)
        assert subtotal == int(summary["expected_lamport_subtotal"])
        assert Decimal(subtotal) / Decimal(1_000_000_000) == Decimal(summary["expected_sol_subtotal"])

    total = sum(int(item["delta_lamports"]) for item in case["anchors"])
    assert total == int(case["census"]["total_lamports"]) == 411016510108
    assert Decimal(total) / Decimal(1_000_000_000) == Decimal(case["census"]["total_sol"]) == Decimal("411.016510108")
    assert Decimal(case["census"]["total_sol"]).quantize(Decimal("0.01")) == Decimal(case["census"]["reported_rounded_sol"])
    assert case["census"]["reconciles_to_reported_rounding"] is True


def test_reported_context_and_scope_remain_explicitly_bounded():
    case = load_case()
    context = case["reported_context"]
    assert context["evidence_class"] == "REPORTED_NOT_CANONICAL"
    assert context["reported_transfer_count"] == 17
    assert context["reported_total_sol"] == "411.02"
    assert context["claimed_near_linkage"] == "REPORTED_NOT_CANONICAL"
    assert "four cited receiver addresses" in context["limit"]
    assert "attacker identity" in case["prohibited_inferences"]
    assert "NEAR linkage" in case["prohibited_inferences"]
    assert "complete loss total" in case["prohibited_inferences"]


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
