"""Adversarial offline API-v2-shaped XRPL source-observation fixtures.

All accounts, providers, hashes and amounts are invented. These tests make
zero RPC requests. Positive results are SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED.
"""
from __future__ import annotations

from copy import deepcopy
from decimal import Decimal
from dataclasses import replace
from hashlib import sha256
import json
import unittest

from hyperfabric_public.xrpl_offline_rpc_adapter import (
    MAX_CAPTURE_BYTES,
    MAX_PAGE_ENTRIES,
    SyntheticCapture,
    assess_synthetic_account_tx,
    assess_synthetic_parent_amendment,
    assess_synthetic_parent_fee_settings,
    assess_synthetic_funding_reserve,
    compare_synthetic_page_sources,
    _reconcile_economic_views,
    MAX_SEQUENCE_PAGES,
    MAX_LEDGER_INDEX,
    SyntheticPageExchange,
    assess_synthetic_account_tx_sequence,
)

A = "A" * 64
B = "B" * 64
C = "C" * 64
ISSUANCE = "D" * 48
SOURCE = SyntheticCapture(
    network="xrpl:synthetic",
    provider="sim:provider_alpha",
    method="account_tx",
    account="sim:account_a",
    captured_utc="2026-11-21T00:00:00Z",
)


def tx(*, tx_type="Payment", result="tesSUCCESS", delivered="250",
       transaction_hash=A, ledger_hash=B, ledger_index=11):
    item = {
        "hash": transaction_hash,
        "ledger_hash": ledger_hash,
        "ledger_index": ledger_index,
        "validated": True,
        "tx_json": {
            "TransactionType": tx_type,
            "Account": "sim:sender",
            "Destination": "sim:receiver",
            "DeliverMax": "999",
        },
        "meta": {"TransactionResult": result, "AffectedNodes": []},
    }
    if delivered is not None:
        item["meta"]["delivered_amount"] = delivered
    return item


def page(*entries, validated=True, marker=None, account="sim:account_a"):
    return {"result": {
        "status": "success", "account": account,
        "ledger_index_min": 10, "ledger_index_max": 12,
        "validated": validated,
        "transactions": list(entries) if entries else [tx()],
        **({"marker": marker} if marker is not None else {}),
    }}


def raw(item):
    return json.dumps(item, separators=(",", ":"), sort_keys=True).encode("utf-8")


def evaluate(item=None, *, source=SOURCE):
    return assess_synthetic_account_tx(raw(item if item is not None else page()), source)


class OfflineXRPLSourceTests(unittest.TestCase):
    def _parent_amendment_context(self):
        return {
            "network": SOURCE.network, "provider": SOURCE.provider,
            "transaction_ledger": {"ledger_index": 11, "ledger_hash": B,
                                   "parent_hash": C, "validated": True},
            "parent_ledger": {"ledger_index": 10, "ledger_hash": C, "validated": True},
            "amendments_response": {"ledger_index": 10, "ledger_hash": C,
                                    "validated": True, "node": {
                "LedgerEntryType": "Amendments", "Flags": 0,
                "index": "7DB0788C020F02780A673DC74757F23823FA3014C1866E72CC4CD8B226CD6EF4",
                "Amendments": ["D" * 64],
                "Majorities": [{"Majority": {"Amendment": "E" * 64, "CloseTime": 100}}],
            }},
        }

    def _amendment(self, context=None, query="D" * 64, item=None, source=SOURCE):
        return assess_synthetic_parent_amendment(
            raw(page() if item is None else item), source, A,
            raw(self._parent_amendment_context() if context is None else context), query)

    def _parent_fee_context(self, legacy=False):
        ctx = self._parent_amendment_context()
        response = ctx.pop("amendments_response")
        ctx["fee_settings_response"] = response
        response["node"] = {
            "LedgerEntryType": "FeeSettings", "Flags": 0,
            "index": "4BC50C9B0D8515D3EAAE1E74B29A95804346C491EE1A95BF25E4AAB854A6A651",
            **({"BaseFee": "000000000000000A", "ReferenceFeeUnits": 10,
                "ReserveBase": 1000000, "ReserveIncrement": 200000} if legacy else
               {"BaseFeeDrops": "10", "ReserveBaseDrops": "1000000",
                "ReserveIncrementDrops": "200000"}),
        }
        return ctx

    def _fee_settings(self, ctx, item=None):
        return assess_synthetic_parent_fee_settings(
            raw(page() if item is None else item), SOURCE, A, raw(ctx))

    def test_parent_fee_settings_formats_preserve_exact_drops_and_provenance(self):
        for legacy in (False, True):
            ctx = self._parent_fee_context(legacy)
            node = ctx["fee_settings_response"]["node"]
            node["PreviousTxnID"], node["PreviousTxnLgrSeq"] = "F" * 64, 9
            out = self._fee_settings(ctx)
            self.assertEqual(out.disposition, "REPORTED_PARENT_FEE_SETTINGS")
            self.assertEqual((out.base_fee_drops, out.reserve_base_drops,
                              out.reserve_increment_drops), (10, 1000000, 200000))
            self.assertEqual(out.encoding, "LEGACY_HEX_UINT64" if legacy else "NATIVE_DROPS")
            self.assertEqual(out.reference_fee_units, 10 if legacy else None)
            self.assertEqual((out.parent_hash, out.parent_index), (C, 10))
            self.assertEqual((out.previous_txn_id, out.previous_txn_ledger), ("F" * 64, 9))
            self.assertEqual(out.context_sha256, sha256(raw(ctx)).hexdigest().upper())
            self.assertEqual(out.applicability, "HISTORICAL_FEE_RESERVE_APPLICABILITY_NOT_AUTHENTICATED")
        ctx = self._parent_fee_context(True)
        ctx["fee_settings_response"]["node"]["BaseFee"] = "10"
        self.assertEqual(self._fee_settings(ctx).base_fee_drops, 16)
        ctx["fee_settings_response"]["node"]["BaseFee"] = "FFFFFFFFFFFFFFFF"
        self.assertEqual(self._fee_settings(ctx).base_fee_drops, 2**64 - 1)

    def test_parent_fee_settings_rejects_mixed_missing_or_unknown_fields(self):
        for legacy in (False, True):
            ctx = self._parent_fee_context(legacy)
            node = ctx["fee_settings_response"]["node"]
            node["BaseFeeDrops" if legacy else "BaseFee"] = "10"
            self.assertEqual(self._fee_settings(ctx).reason, "FEE_SETTINGS_FORMAT_UNQUALIFIED")
            ctx = self._parent_fee_context(legacy)
            del ctx["fee_settings_response"]["node"]["ReserveBase" if legacy else "ReserveBaseDrops"]
            self.assertEqual(self._fee_settings(ctx).reason, "FEE_SETTINGS_FORMAT_UNQUALIFIED")
        ctx = self._parent_fee_context()
        ctx["fee_settings_response"]["node"]["FutureFee"] = "10"
        self.assertEqual(self._fee_settings(ctx).reason, "FEE_SETTINGS_FORMAT_UNQUALIFIED")

    def test_parent_fee_settings_rejects_numeric_type_and_range_confusion(self):
        for legacy, key, value in (
            (True, "BaseFee", "0xA"), (True, "BaseFee", "1" * 17),
            (True, "BaseFee", 10), (True, "BaseFee", "-A"),
            (True, "ReferenceFeeUnits", 0), (True, "ReferenceFeeUnits", True),
            (True, "ReserveBase", 2**32), (True, "ReserveIncrement", -1),
            (False, "BaseFeeDrops", 10), (False, "BaseFeeDrops", "1e1"),
            (False, "ReserveBaseDrops", False), (False, "ReserveIncrementDrops", "-1"),
            (False, "ReserveBaseDrops", "100000000000000001"),
            (False, "BaseFeeDrops", {"currency": "USD", "issuer": "sim:issuer", "value": "10"}),
        ):
            with self.subTest(legacy=legacy, key=key, value=value):
                ctx = self._parent_fee_context(legacy)
                ctx["fee_settings_response"]["node"][key] = value
                out = self._fee_settings(ctx)
                self.assertEqual(out.disposition, "INCONCLUSIVE")
                self.assertIsNone(out.base_fee_drops)

    def test_parent_fee_settings_reuses_strict_parent_join(self):
        for section, key, value in (
            ("fee_settings_response", "ledger_hash", B),
            ("fee_settings_response", "ledger_index", 11),
            ("transaction_ledger", "parent_hash", A),
            ("parent_ledger", "validated", 1),
        ):
            ctx = self._parent_fee_context()
            ctx[section][key] = value
            self.assertEqual(self._fee_settings(ctx).disposition, "INCONCLUSIVE")
        for key, value in (("index", A), ("LedgerEntryType", "Amendments"),
                           ("Flags", False), ("PreviousTxnLgrSeq", 11)):
            ctx = self._parent_fee_context()
            ctx["fee_settings_response"]["node"][key] = value
            self.assertEqual(self._fee_settings(ctx).reason, "FEE_SETTINGS_ENTRY_UNQUALIFIED")
        other = tx(transaction_hash="F" * 64, ledger_hash="E" * 64, ledger_index=10)
        self.assertEqual(self._fee_settings(self._parent_fee_context(), page(tx(), other)).reason,
                         "PARENT_PAGE_LEDGER_CONTRADICTION")
        self.assertEqual(self._fee_settings(self._parent_amendment_context()).reason,
                         "PARENT_CONTEXT_SOURCE_MISMATCH")

    def test_shared_parent_receipt_rejects_contradictory_modifier_anchors(self):
        for kind, make_context, assess, tx_type in (
            ("fee_settings_response", self._parent_fee_context, self._fee_settings, "SetFee"),
            ("amendments_response", self._parent_amendment_context,
             lambda ctx, item: self._amendment(ctx, item=item), "EnableAmendment"),
        ):
            for modifier, index, extra in (
                (A.lower(), 9, None),
                (A, None, None),
                ("F" * 64, 10, tx(transaction_hash="F" * 64, ledger_hash="E" * 64,
                                   ledger_index=12)),
                ("F" * 64, 9, tx(transaction_hash="F" * 64, ledger_hash=C,
                                  ledger_index=10)),
            ):
                with self.subTest(kind=kind, modifier=modifier, index=index):
                    ctx = make_context()
                    node = ctx[kind]["node"]
                    node["PreviousTxnID"] = modifier
                    if index is not None:
                        node["PreviousTxnLgrSeq"] = index
                    item = page(tx(), extra) if extra is not None else page()
                    out = assess(ctx, item)
                    self.assertEqual(out.reason, "PARENT_MODIFIER_ANCHOR_CONTRADICTION")
                    self.assertIsNone(out.parent_hash)
            # A consistent parent-ledger transaction anchor is not rejected.
            ctx = make_context()
            ctx[kind]["node"].update(PreviousTxnID="f" * 64, PreviousTxnLgrSeq=10)
            prior = tx(tx_type=tx_type, transaction_hash="F" * 64, ledger_hash=C,
                       ledger_index=10, delivered=None)
            out = assess(ctx, page(tx(), prior))
            self.assertEqual(out.parent_hash, C)
            self.assertNotEqual(out.disposition, "INCONCLUSIVE")

    def test_parent_amendment_membership_distinguishes_majority_and_absence(self):
        ctx = self._parent_amendment_context()
        out = self._amendment(ctx)
        self.assertEqual(out.disposition, "REPORTED_ENABLED_IN_PARENT")
        self.assertEqual((out.transaction_hash, out.ledger_hash, out.parent_hash, out.parent_index),
                         (A, B, C, 10))
        self.assertEqual(out.page_sha256, sha256(raw(page())).hexdigest().upper())
        self.assertEqual(out.context_sha256, sha256(raw(ctx)).hexdigest().upper())
        self.assertEqual(out.applicability, "HISTORICAL_RULE_APPLICABILITY_NOT_AUTHENTICATED")
        self.assertFalse(out.majority_reported)
        pending = self._amendment(ctx, "E" * 64)
        self.assertEqual(pending.disposition, "REPORTED_ABSENT_FROM_PARENT_LIST")
        self.assertTrue(pending.majority_reported)
        absent = self._amendment(ctx, "F" * 64)
        self.assertEqual(absent.disposition, "REPORTED_ABSENT_FROM_PARENT_LIST")
        self.assertFalse(absent.majority_reported)
        node = ctx["amendments_response"]["node"]
        del node["Amendments"]
        del node["Majorities"]
        self.assertEqual(self._amendment(ctx).disposition, "REPORTED_ABSENT_FROM_PARENT_LIST")

    def test_parent_amendment_rejects_wrong_source_or_ledger_join(self):
        for section, key, value in (
            (None, "network", "xrpl:mainnet"), (None, "provider", "sim:other"),
            ("transaction_ledger", "ledger_hash", "F" * 64),
            ("transaction_ledger", "parent_hash", "F" * 64),
            ("transaction_ledger", "ledger_index", 12),
            ("parent_ledger", "ledger_index", 11),
            ("parent_ledger", "ledger_hash", B),
            ("amendments_response", "ledger_hash", B),
            ("amendments_response", "ledger_index", 11),
            ("amendments_response", "validated", 1),
            ("parent_ledger", "validated", False),
        ):
            with self.subTest(section=section, key=key):
                ctx = self._parent_amendment_context()
                (ctx if section is None else ctx[section])[key] = value
                out = self._amendment(ctx)
                self.assertEqual(out.disposition, "INCONCLUSIVE")
                self.assertIsNone(out.parent_hash)
                self.assertEqual(out.applicability, "HISTORICAL_RULE_APPLICABILITY_NOT_AUTHENTICATED")

    def test_parent_amendment_rejects_conflicting_page_anchors(self):
        for index, ledger in ((10, "F" * 64), (12, C)):
            other = tx(transaction_hash="F" * 64, ledger_hash=ledger, ledger_index=index)
            self.assertEqual(self._amendment(item=page(tx(), other)).reason,
                             "PARENT_PAGE_LEDGER_CONTRADICTION")
        self.assertEqual(self._amendment(item=page(tx(), tx())).reason,
                         "TRANSACTION_PAGE_UNQUALIFIED")
        item = page(tx())
        item["result"]["transactions"][0]["validated"] = False
        self.assertEqual(self._amendment(item=item).reason, "TRANSACTION_PAGE_UNQUALIFIED")
        self.assertEqual(self._amendment(item=page(tx(transaction_hash="F" * 64))).reason,
                         "TRANSACTION_ANCHOR_UNQUALIFIED")

    def test_parent_amendment_rejects_bad_singleton_and_conflicting_vectors(self):
        for key, value in (
            ("index", A), ("LedgerEntryType", "FeeSettings"), ("Flags", False),
            ("Flags", 1), ("Amendments", None), ("Amendments", [1]),
            ("Amendments", ["D" * 64, "d" * 64]),
            ("Majorities", [{"Majority": {"Amendment": "d" * 64, "CloseTime": 1}}]),
            ("Majorities", [{"Majority": {"Amendment": "E" * 64, "CloseTime": True}}]),
            ("Majorities", [{"Majority": {"Amendment": "E" * 64, "CloseTime": 1}}] * 2),
            ("PreviousTxnLgrSeq", 11), ("UnknownField", 1),
        ):
            with self.subTest(key=key, value=value):
                ctx = self._parent_amendment_context()
                ctx["amendments_response"]["node"][key] = value
                self.assertEqual(self._amendment(ctx).disposition, "INCONCLUSIVE")

    def test_parent_amendment_canonical_ids_and_raw_json_refusal(self):
        ctx = self._parent_amendment_context()
        for v in (ctx["transaction_ledger"], ctx["parent_ledger"], ctx["amendments_response"]):
            v["ledger_hash"] = v["ledger_hash"].lower()
        ctx["transaction_ledger"]["parent_hash"] = C.lower()
        self.assertEqual(self._amendment(ctx, "d" * 64).disposition, "REPORTED_ENABLED_IN_PARENT")
        self.assertEqual(self._amendment(ctx, "D" * 63).disposition, "INCONCLUSIVE")
        for blob in (b'{"network":1,"network":2}', b'{"a":NaN}', b'\xff', b''):
            got = assess_synthetic_parent_amendment(raw(page()), SOURCE, A, blob, "D" * 64)
            self.assertEqual(got.disposition, "INCONCLUSIVE")
        self.assertEqual(self._amendment(source=replace(SOURCE, network="xrpl:mainnet")).disposition,
                         "INCONCLUSIVE")

    def test_hashed_exact_supplied_api_bytes_not_a_fabricated_digest(self):
        blob = raw(page())
        out = assess_synthetic_account_tx(blob, SOURCE)
        self.assertEqual(out.raw_content_sha256, sha256(blob).hexdigest().upper())
        self.assertEqual(out.disposition, "SIMULATED_PAGE_OBSERVATION")
        self.assertEqual(out.provenance, "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED")
        self.assertEqual(out.provider, SOURCE.provider)
        self.assertEqual(out.rpc_method, "account_tx")
        self.assertEqual(out.captured_utc, SOURCE.captured_utc)
        self.assertEqual((out.ledger_index_min, out.ledger_index_max), (10, 12))
        self.assertEqual((out.transactions[0].transaction_hash,
                          out.transactions[0].ledger_hash), (A, B))

    def test_payment_uses_metadata_delivered_amount_not_requested_maximum(self):
        actual = evaluate(page(tx(delivered="250")))
        t = actual.transactions[0]
        self.assertEqual(t.recorded_outcome, "VALIDATED_SUCCESS")
        self.assertEqual(t.effect_state, "SIMULATED_DELIVERY_METADATA_ONLY")
        self.assertEqual(t.delivered_value, "250")
        self.assertEqual(t.asset_identity, "xrpl:synthetic:native:XRP")
        self.assertNotEqual(t.delivered_value, "999")
        self.assertIn("NO_ACCOUNT_OWNERSHIP", t.reason)

    def test_distinct_classic_issued_asset_issuers_cannot_collide(self):
        amt = {"currency": "USD", "issuer": "sim:issuer_alpha", "value": "1.5"}
        first = evaluate(page(tx(delivered=amt)))
        amt2 = deepcopy(amt)
        amt2["issuer"] = "sim:issuer_beta"
        second = evaluate(page(tx(delivered=amt2)))
        self.assertEqual(first.transactions[0].delivered_value, "1.5")
        self.assertNotEqual(first.transactions[0].asset_identity,
                            second.transactions[0].asset_identity)
        self.assertIn("sim:issuer_alpha", first.transactions[0].asset_identity)
        self.assertIn("sim:issuer_beta", second.transactions[0].asset_identity)

    def test_classic_currency_aliases_preserve_issuer_identity(self):
        usd_hex = "00" * 12 + "555344" + "00" * 5
        alpha = {"issuer": "sim:issuer_alpha", "value": "1.5"}
        def identity(currency, issuer=alpha["issuer"]):
            return evaluate(page(tx(delivered={**alpha, "currency": currency,
                                               "issuer": issuer}))).transactions[0].asset_identity
        expected = "xrpl:synthetic:issued:" + usd_hex + ":sim:issuer_alpha"
        self.assertEqual(identity("USD"), expected)
        self.assertEqual(identity(usd_hex), expected)
        self.assertEqual(identity("ab" * 20), identity("AB" * 20))
        self.assertIsNotNone(identity("ab" * 20))
        self.assertNotEqual(identity("USD"), identity("EUR"))
        self.assertNotEqual(identity("USD"), identity("USD", "sim:issuer_beta"))

    def test_reserved_currency_fields_never_become_issued_delivery(self):
        for currency in ("XRP", "00" * 20, "00" * 12 + "585250" + "00" * 5):
            with self.subTest(currency=currency):
                amt = {"currency": currency, "issuer": "sim:issuer_alpha", "value": "1"}
                item = evaluate(page(tx(delivered=amt))).transactions[0]
                self.assertEqual(item.effect_state, "INCONCLUSIVE")
                self.assertIsNone(item.asset_identity)
                self.assertIsNone(item.delivered_value)
        self.assertEqual(evaluate(page(tx(delivered="1"))).transactions[0].asset_identity,
                         "xrpl:synthetic:native:XRP")

    def test_conservative_amount_ranges_reject_unrepresentable_values(self):
        issued = {"currency": "USD", "issuer": "sim:issuer_alpha"}
        for amount in ("1e81", "1e-100", "12345678901234567",
                       " 1 ", "1.234567890123456789"):
            with self.subTest(issued_amount=amount):
                t = evaluate(page(tx(delivered={**issued, "value": amount}))).transactions[0]
                self.assertEqual(t.effect_state, "INCONCLUSIVE")
        t = evaluate(page(tx(delivered="100000000000000001"))).transactions[0]
        self.assertEqual(t.effect_state, "INCONCLUSIVE")

    def test_mpt_identity_uses_192_bit_issuance_and_integer_value(self):
        amt = {"mpt_issuance_id": ISSUANCE.lower(), "value": "20"}
        item = evaluate(page(tx(delivered=amt))).transactions[0]
        self.assertEqual(item.asset_identity, "xrpl:synthetic:mpt:" + ISSUANCE)
        self.assertEqual(item.delivered_value, "20")
        self.assertEqual(item.effect_state, "SIMULATED_DELIVERY_METADATA_ONLY")

    def test_missing_or_unavailable_delivered_amount_never_inferred(self):
        for amount in (None, "unavailable", "", "0", "-2", "NaN", "1.5"):
            with self.subTest(amount=amount):
                t = evaluate(page(tx(delivered=amount))).transactions[0]
                self.assertEqual(t.recorded_outcome, "VALIDATED_SUCCESS")
                self.assertEqual(t.effect_state, "INCONCLUSIVE")
                self.assertIsNone(t.delivered_value)
                self.assertIsNone(t.asset_identity)

    def test_bad_issued_or_mpt_formats_are_inconclusive(self):
        bad = (
            {"currency": "USD", "value": "1"},
            {"currency": "USD", "issuer": "sim:issuer_alpha", "value": "-1"},
            {"currency": "XRP", "issuer": "sim:issuer_alpha", "value": "1"},
            {"currency": "USD", "issuer": "rRealAddressShape123", "value": "1"},
            {"mpt_issuance_id": "D" * 40, "value": "2"},
            {"mpt_issuance_id": ISSUANCE, "value": "1.5"},
            {"mpt_issuance_id": ISSUANCE, "value": str(2**63)},
            {"currency": "ABC", "issuer": "sim:issuer_alpha",
             "mpt_issuance_id": ISSUANCE, "value": "1"},
        )
        for amount in bad:
            with self.subTest(amount=amount):
                t = evaluate(page(tx(delivered=amount))).transactions[0]
                self.assertEqual(t.effect_state, "INCONCLUSIVE")
                self.assertIsNone(t.asset_identity)

    def test_validated_failure_is_final_failed_result_not_transfer(self):
        item = evaluate(page(tx(result="tecPATH_DRY", delivered="250")))
        t = item.transactions[0]
        self.assertEqual(t.recorded_outcome, "VALIDATED_FAILED")
        self.assertEqual(t.effect_state, "NO_INTENDED_EFFECT")
        self.assertIsNone(t.delivered_value)

    def test_page_claim_cannot_override_unvalidated_transaction(self):
        # The outer page can claim validated=True while the transaction
        # explicitly claims validated=False. This must not become a
        # simulated validated observation or corroborated source event.
        omitted = tx()
        omitted["validated"] = False
        suspect = evaluate(page(omitted))
        self.assertEqual(
            suspect.transactions[0].reason, "SOURCE_NOT_VALIDATED"
        )
        self.assertEqual(suspect.disposition, "INCONCLUSIVE")
        self.assertEqual(
            suspect.reason, "TRANSACTION_VALIDATION_NOT_ESTABLISHED"
        )
        validated = evaluate()
        second_provider = replace(SOURCE, provider="sim:provider_beta")
        suspect_other = evaluate(page(omitted), source=second_provider)
        self.assertEqual(
            compare_synthetic_page_sources(validated, suspect_other),
            "INCONCLUSIVE",
        )

    def test_consistently_validated_transaction_remains_observable(self):
        good = evaluate(page(tx()))
        self.assertEqual(good.disposition, "SIMULATED_PAGE_OBSERVATION")
        self.assertEqual(good.transactions[0].recorded_outcome, "VALIDATED_SUCCESS")

    def test_unvalidated_page_and_transaction_cannot_claim_finality(self):
        entry = tx()
        unvalidated = evaluate(page(entry, validated=False))
        self.assertEqual(unvalidated.disposition, "INCONCLUSIVE")
        self.assertEqual(unvalidated.transactions[0].recorded_outcome,
                         "NOT_ESTABLISHED")
        entry["validated"] = False
        partial = evaluate(page(entry))
        self.assertEqual(partial.transactions[0].recorded_outcome,
                         "NOT_ESTABLISHED")
        self.assertIsNone(partial.transactions[0].asset_identity)

    def test_marker_and_page_end_never_prove_historical_completeness(self):
        with_marker = evaluate(page(tx(), marker={"opaque": "continuation"}))
        no_marker = evaluate(page())
        self.assertEqual(with_marker.pagination, "MARKER_PRESENT_PARTIAL")
        self.assertEqual(no_marker.pagination, "PAGE_END_ONLY")
        self.assertNotIn("COMPLETE", no_marker.pagination)
        self.assertEqual(with_marker.transactions[0].recorded_outcome,
                         "VALIDATED_SUCCESS")

    def test_provider_too_busy_and_other_errors_abstain(self):
        for code in ("tooBusy", "lgrNotFound", "notSynced"):
            with self.subTest(code=code):
                v = evaluate({"result": {"status": "error", "error": code}})
                self.assertEqual(v.disposition, "INCONCLUSIVE")
                self.assertEqual(v.transactions, ())
                self.assertIn(code, v.reason)

    def test_offer_create_deleted_or_created_node_never_proves_fill(self):
        item = tx(tx_type="OfferCreate", delivered=None)
        item["meta"]["AffectedNodes"] = [{"DeletedNode": {
            "LedgerEntryType": "Offer", "LedgerIndex": "A" * 64,
        }}]
        t = evaluate(page(item)).transactions[0]
        self.assertEqual(t.recorded_outcome, "VALIDATED_SUCCESS")
        self.assertEqual(t.effect_state, "INCONCLUSIVE")
        self.assertIn("NOT_FILL_PROOF", t.reason)

    def test_offer_reductions_derive_both_exact_asset_quantities(self):
        item = tx(tx_type="OfferCreate", delivered=None)
        issued = lambda amount: {"currency": "USD", "issuer": "sim:issuer_a", "value": amount}
        item["meta"]["AffectedNodes"] = [{"ModifiedNode": {
            "LedgerEntryType": "Offer", "LedgerIndex": C,
            "PreviousFields": {"TakerGets": "1000", "TakerPays": issued("1.234567890123456")},
            "FinalFields": {"TakerGets": "600", "TakerPays": issued("0.234567890123456")},
        }}]
        observed = evaluate(page(item)).transactions[0]
        delta, = observed.offer_reductions
        self.assertEqual(observed.effect_state, "INCONCLUSIVE")
        self.assertEqual(delta.disposition, "SYNTHETIC_OFFER_REDUCTION")
        self.assertEqual(delta.taker_gets_asset, "xrpl:synthetic:native:XRP")
        self.assertEqual(delta.taker_gets_reduction, "400")
        self.assertEqual(delta.taker_pays_asset,
                         "xrpl:synthetic:issued:" + "00" * 12 + "555344" + "00" * 5 + ":sim:issuer_a")
        self.assertEqual(Decimal(delta.taker_pays_reduction), Decimal("1"))
        from decimal import localcontext
        with localcontext() as ctx:
            ctx.prec = 2
            self.assertEqual(evaluate(page(item)).transactions[0].offer_reductions,
                             observed.offer_reductions)

    def test_offer_reductions_do_not_conflate_identity_or_removal(self):
        item = tx(tx_type="Payment")
        node = {"LedgerEntryType": "Offer", "LedgerIndex": C,
                "PreviousFields": {"TakerGets": "1000", "TakerPays": {
                    "currency": "USD", "issuer": "sim:issuer_a", "value": "10"}},
                "FinalFields": {"TakerGets": "600", "TakerPays": {
                    "currency": "USD", "issuer": "sim:issuer_a", "value": "6"}}}
        for action in ("CreatedNode", "DeletedNode"):
            item["meta"]["AffectedNodes"] = [{action: deepcopy(node)}]
            delta, = evaluate(page(item)).transactions[0].offer_reductions
            self.assertEqual(delta.disposition, "INCONCLUSIVE")
            self.assertIsNone(delta.taker_gets_reduction)
        for mutate, reason in (
            ({"TakerGets": "1000"}, "BOTH_SIDES_MUST_DECREASE"),
            ({"TakerGets": "1001"}, "BOTH_SIDES_MUST_DECREASE"),
            ({"TakerGets": "0"}, "MISSING_OR_UNQUALIFIED_OFFER_AMOUNTS"),
            ({"TakerPays": {"currency": "USD", "issuer": "sim:issuer_b", "value": "6"}},
             "CONTRADICTORY_OFFER_ASSET_IDENTITY"),
        ):
            with self.subTest(mutate=mutate):
                changed = deepcopy(node)
                changed["FinalFields"].update(mutate)
                item["meta"]["AffectedNodes"] = [{"ModifiedNode": changed}]
                delta, = evaluate(page(item)).transactions[0].offer_reductions
                self.assertEqual(delta.reason, reason)
                self.assertIsNone(delta.taker_pays_reduction)
        item["meta"]["AffectedNodes"] = [{"ModifiedNode": node},
                                         {"ModifiedNode": deepcopy(node)}]
        reductions = evaluate(page(item)).transactions[0].offer_reductions
        self.assertEqual(len(reductions), 2)
        self.assertTrue(all(x.reason == "DUPLICATED_OFFER_NODE_ID"
                            and x.taker_gets_reduction is None for x in reductions))
        item["meta"]["AffectedNodes"] = [{"ModifiedNode": node}]
        item["meta"]["TransactionResult"] = "tecPATH_DRY"
        self.assertEqual(evaluate(page(item)).transactions[0].offer_reductions, ())

    def test_offer_cancel_does_not_prove_trade(self):
        t = evaluate(page(tx(tx_type="OfferCancel", delivered=None))).transactions[0]
        self.assertEqual(t.effect_state, "NO_FILL_CLAIM")
        self.assertIn("CANCELLATION", t.reason)

    def _reserve_nodes(self, *, pool="sim:pool_a", issuer="sim:issuer_a",
                       high=False, prefix=1):
        ids = [f"{prefix * 10 + n:064X}" for n in range(3)]
        low, high_account = (issuer, pool) if high else (pool, issuer)
        balance = lambda amount: {"currency": "USD",
            "issuer": "rrrrrrrrrrrrrrrrrrrrBZbvji",
            "value": ("-" if high else "") + amount}
        return [
            {"ModifiedNode": {"LedgerEntryType": "AMM", "LedgerIndex": ids[0],
                "FinalFields": {"Account": pool, "Asset": {"currency": "XRP"},
                                "Asset2": {"currency": "USD", "issuer": issuer}},
                "PreviousFields": {}}},
            {"ModifiedNode": {"LedgerEntryType": "AccountRoot", "LedgerIndex": ids[1],
                "FinalFields": {"Account": pool, "AMMID": ids[0], "Balance": "1200"},
                "PreviousFields": {"Balance": "1000"}}},
            {"ModifiedNode": {"LedgerEntryType": "RippleState", "LedgerIndex": ids[2],
                "FinalFields": {"LowLimit": {"currency": "USD", "issuer": low, "value": "0"},
                                "HighLimit": {"currency": "USD", "issuer": high_account, "value": "0"},
                                "Flags": 0x01000000, "Balance": balance("8.25")},
                "PreviousFields": {"Balance": balance("10.50")}}},
        ]

    def test_amm_reserve_reconstruction_preserves_low_high_and_issuer_identity(self):
        item = tx(tx_type="Payment")
        item["meta"]["AffectedNodes"] = self._reserve_nodes() + self._reserve_nodes(
            pool="sim:pool_b", issuer="sim:issuer_b", high=True, prefix=2)
        observed = evaluate(page(item)).transactions[0].amm_reserves
        self.assertEqual(len(observed), 2)
        for pool in observed:
            self.assertEqual(pool.disposition, "SYNTHETIC_PAIRED_RESERVE_DELTAS")
            native, issued = pool.legs
            self.assertEqual(native.asset_identity, "xrpl:synthetic:native:XRP")
            self.assertEqual(native.delta, "200")
            self.assertEqual(Decimal(issued.delta), Decimal("-2.25"))
            self.assertEqual(pool.reason, "RESERVE_CHANGE_NOT_TRADE_OR_PRICE_PROOF")
        self.assertNotEqual(observed[0].legs[1].asset_identity,
                            observed[1].legs[1].asset_identity)
        self.assertTrue(observed[0].legs[1].asset_identity.endswith(":sim:issuer_a"))
        self.assertTrue(observed[1].legs[1].asset_identity.endswith(":sim:issuer_b"))
        from decimal import localcontext
        with localcontext() as ctx:
            ctx.prec = 2
            self.assertEqual(evaluate(page(item)).transactions[0].amm_reserves,
                             observed)

    def test_amm_reserve_missing_or_contradictory_evidence_never_infers_zero(self):
        item = tx()
        base = self._reserve_nodes()
        variants = [base[:2], base + [deepcopy(base[2])]]
        for field, value in (("AMMID", C), ("Account", "sim:other")):
            changed = deepcopy(base)
            changed[1]["ModifiedNode"]["FinalFields"][field] = value
            variants.append(changed)
        for field, value in (("Flags", 0), ("Flags", True)):
            changed = deepcopy(base)
            changed[2]["ModifiedNode"]["FinalFields"][field] = value
            variants.append(changed)
        for value in ({"currency": "USD", "issuer": "sim:issuer_a", "value": "8"},
                      {"currency": "USD", "issuer": "rrrrrrrrrrrrrrrrrrrrBZbvji", "value": "-8"},
                      {"currency": "EUR", "issuer": "rrrrrrrrrrrrrrrrrrrrBZbvji", "value": "8"}):
            changed = deepcopy(base)
            changed[2]["ModifiedNode"]["FinalFields"]["Balance"] = value
            variants.append(changed)
        changed = deepcopy(base)
        changed[2]["ModifiedNode"]["FinalFields"]["HighLimit"]["issuer"] = "sim:issuer_b"
        variants.append(changed)
        for i, nodes in enumerate(variants):
            with self.subTest(case=i):
                item["meta"]["AffectedNodes"] = nodes
                reserve, = evaluate(page(item)).transactions[0].amm_reserves
                self.assertEqual(reserve.disposition, "INCONCLUSIVE")
                self.assertEqual(reserve.legs, ())
        item["meta"]["AffectedNodes"] = base
        item["meta"]["TransactionResult"] = "tecPATH_DRY"
        self.assertEqual(evaluate(page(item)).transactions[0].amm_reserves, ())

    def test_amm_two_issued_reserves_use_separate_full_asset_keys(self):
        item = tx(tx_type="AMMDeposit", delivered=None)
        nodes = self._reserve_nodes()
        nodes[0]["ModifiedNode"]["FinalFields"]["Asset"] = {
            "currency": "USD", "issuer": "sim:issuer_b"}
        second = self._reserve_nodes(issuer="sim:issuer_b", high=True, prefix=3)[2]
        nodes = [nodes[0], second, nodes[2]]
        item["meta"]["AffectedNodes"] = nodes
        reserve, = evaluate(page(item)).transactions[0].amm_reserves
        self.assertEqual(reserve.disposition, "SYNTHETIC_PAIRED_RESERVE_DELTAS")
        self.assertTrue(reserve.legs[0].asset_identity.endswith(":sim:issuer_b"))
        self.assertTrue(reserve.legs[1].asset_identity.endswith(":sim:issuer_a"))
        self.assertEqual(reserve.legs[0].delta, "-2.25")
        self.assertEqual(reserve.legs[1].delta, "-2.25")
        self.assertEqual(evaluate(page(item)).transactions[0].effect_state, "INCONCLUSIVE")

    def _native_node(self, account, before, after, key):
        return {"ModifiedNode": {"LedgerEntryType": "AccountRoot", "LedgerIndex": key,
                "FinalFields": {"Account": account, "Balance": after},
                "PreviousFields": {"Balance": before}}}

    def _funding_item(self):
        item = tx(delivered="250")
        item["tx_json"].update(DeliverMax="250", Fee="10")
        item["meta"]["AffectedNodes"] = [
            self._native_node("sim:sender", "1000", "740", B),
            {"CreatedNode": {"LedgerEntryType": "AccountRoot", "LedgerIndex": C,
                             "NewFields": {"Account": "sim:receiver", "Balance": "250"}}},
        ]
        return item

    def _funding_reserve(self, context, item=None, source=SOURCE):
        return assess_synthetic_funding_reserve(
            raw(page(self._funding_item() if item is None else item)),
            source, A, raw(context))

    def test_funding_reserve_threshold_and_encoding_equivalence(self):
        for legacy in (False, True):
            for reserve, difference, direction in (
                (0, 250, "ABOVE"), (249, 1, "ABOVE"), (250, 0, "EQUALS"),
                (251, -1, "BELOW"), (2**32 - 1, 251 - 2**32, "BELOW"),
            ):
                with self.subTest(legacy=legacy, reserve=reserve):
                    ctx = self._parent_fee_context(legacy)
                    node = ctx["fee_settings_response"]["node"]
                    node["ReserveBase" if legacy else "ReserveBaseDrops"] = (
                        reserve if legacy else str(reserve))
                    item = self._funding_item()
                    before = evaluate(page(item)).transactions[0]
                    result = self._funding_reserve(ctx, item)
                    self.assertEqual(result.disposition,
                                     "REPORTED_CREATION_" + direction + "_PARENT_BASE_RESERVE")
                    self.assertEqual(result.difference_drops, difference)
                    self.assertEqual((result.destination_credit_drops,
                                      result.reported_base_reserve_drops), (250, reserve))
                    self.assertEqual((result.sender_entry_id, result.destination_entry_id), (B, C))
                    self.assertEqual((result.parent_hash, result.parent_index), (C, 10))
                    self.assertEqual(result.context_sha256, sha256(raw(ctx)).hexdigest().upper())
                    self.assertEqual(result.page_sha256, sha256(raw(page(item))).hexdigest().upper())
                    self.assertEqual(result.applicability,
                                     "HISTORICAL_FEE_RESERVE_APPLICABILITY_NOT_AUTHENTICATED")
                    self.assertEqual(evaluate(page(item)).transactions[0], before)
                    self.assertEqual(before.funding_observation.reserve_state,
                                     "HISTORICAL_RESERVE_NOT_ESTABLISHED")

    def test_funding_reserve_exact_integer_precision_and_node_order(self):
        credit = 2**53 + 1
        item = self._funding_item()
        item["tx_json"]["DeliverMax"] = str(credit)
        item["meta"]["delivered_amount"] = str(credit)
        item["meta"]["AffectedNodes"][0]["ModifiedNode"]["PreviousFields"]["Balance"] = str(credit + 100)
        item["meta"]["AffectedNodes"][0]["ModifiedNode"]["FinalFields"]["Balance"] = "90"
        item["meta"]["AffectedNodes"][1]["CreatedNode"]["NewFields"]["Balance"] = str(credit)
        ctx = self._parent_fee_context()
        for offset in (-1, 0, 1):
            ctx["fee_settings_response"]["node"]["ReserveBaseDrops"] = str(credit + offset)
            result = self._funding_reserve(ctx, item)
            self.assertEqual(result.difference_drops, -offset)
            self.assertEqual(result.destination_credit_drops, credit)
            item["meta"]["AffectedNodes"].reverse()
            reordered = self._funding_reserve(ctx, item)
            self.assertEqual(reordered.difference_drops, result.difference_drops)
            self.assertEqual(reordered.destination_entry_id, result.destination_entry_id)
            item["meta"]["AffectedNodes"].reverse()

    def test_funding_reserve_refuses_unqualified_component_evidence(self):
        for section, field, value in (
            ("tx_json", "DeliverMax", "249"),
            ("tx_json", "Sponsor", "sim:sponsor"),
            ("meta", "TransactionResult", "tecNO_DST_INSUF_XRP"),
            ("meta", "AffectedNodes", []),
        ):
            item = self._funding_item()
            item[section][field] = value
            result = self._funding_reserve(self._parent_fee_context(), item)
            self.assertEqual(result.disposition, "INCONCLUSIVE")
            self.assertIsNone(result.difference_drops)
            self.assertIsNone(result.destination_entry_id)
        item = self._funding_item()
        item["validated"] = False
        self.assertEqual(self._funding_reserve(self._parent_fee_context(), item).disposition,
                         "INCONCLUSIVE")
        for section, field, value in (
            ("fee_settings_response", "ledger_index", 11),
            ("fee_settings_response", "ledger_hash", B),
            ("transaction_ledger", "parent_hash", A),
            ("parent_ledger", "validated", False),
        ):
            ctx = self._parent_fee_context()
            ctx[section][field] = value
            out = self._funding_reserve(ctx)
            self.assertEqual(out.disposition, "INCONCLUSIVE")
            self.assertIsNone(out.reported_base_reserve_drops)
        ctx = self._parent_fee_context()
        ctx["fee_settings_response"]["node"]["ReserveBaseDrops"] = "1e3"
        self.assertEqual(self._funding_reserve(ctx).disposition, "INCONCLUSIVE")
        self.assertEqual(self._funding_reserve(self._parent_fee_context(), tx()).disposition,
                         "INCONCLUSIVE")

    def test_direct_funding_links_existing_movements_without_reserve_claim(self):
        item = self._funding_item()
        obs = evaluate(page(item)).transactions[0]
        funding = obs.funding_observation
        self.assertEqual(funding.disposition, "SYNTHETIC_DIRECT_FUNDING_RECONCILED")
        self.assertEqual((funding.sender_entry_id, funding.destination_entry_id), (B, C))
        self.assertEqual(funding.reserve_state, "HISTORICAL_RESERVE_NOT_ESTABLISHED")
        self.assertEqual(len(obs.balance_observations), 2)
        self.assertEqual(obs.fee_observation.modeled_nonfee_drops, "-250")
        self.assertIsNone(obs.balance_observations[1].before)
        item["meta"]["AffectedNodes"].reverse()
        self.assertEqual(evaluate(page(item)).transactions[0].funding_observation, funding)

    def test_funding_refuses_amount_and_destination_contradictions(self):
        item = self._funding_item()
        for section, field, value, reason in (
            ("tx_json", "DeliverMax", "251", "DIRECT_REQUEST_AND_DELIVERY_MISMATCH"),
            ("meta", "delivered_amount", "249", "DIRECT_REQUEST_AND_DELIVERY_MISMATCH"),
            ("tx_json", "Destination", "sim:other", "CREATED_ACCOUNT_DESTINATION_MISMATCH"),
        ):
            changed = deepcopy(item)
            changed[section][field] = value
            got = evaluate(page(changed)).transactions[0].funding_observation
            self.assertEqual(got.reason, reason)
            self.assertIsNone(got.sender_entry_id)
        for node, section, value in ((0, "FinalFields", "739"), (1, "NewFields", "251")):
            changed = deepcopy(item)
            next(iter(changed["meta"]["AffectedNodes"][node].values()))[section]["Balance"] = value
            got = evaluate(page(changed)).transactions[0].funding_observation
            self.assertEqual(got.reason, "DIRECT_FUNDING_AMOUNT_CONTRADICTION")

    def test_funding_special_contexts_never_receive_positive_link(self):
        item = self._funding_item()
        for key, value in (("SendMax", "250"), ("Paths", []), ("DeliverMin", "250"),
                           ("Delegate", "sim:delegate"), ("Sponsor", "sim:sponsor"),
                           ("Flags", 0x00080000), ("Fee", "0"), ("Amount", "250")):
            with self.subTest(key=key):
                changed = deepcopy(item)
                changed["tx_json"][key] = value
                got = evaluate(page(changed)).transactions[0].funding_observation
                self.assertEqual(got.disposition, "INCONCLUSIVE")
                self.assertIsNone(got.destination_entry_id)
        changed = deepcopy(item)
        changed["meta"]["ParentBatchID"] = "E" * 64
        self.assertEqual(evaluate(page(changed)).transactions[0].funding_observation.disposition,
                         "INCONCLUSIVE")

    def test_funding_requires_created_root_and_success(self):
        item = self._funding_item()
        changed = deepcopy(item)
        changed["meta"]["AffectedNodes"][1] = self._native_node(
            "sim:receiver", "500", "750", C)
        self.assertEqual(evaluate(page(changed)).transactions[0].funding_observation.disposition,
                         "NOT_ESTABLISHED")
        changed = deepcopy(item)
        changed["meta"]["TransactionResult"] = "tecPATH_DRY"
        self.assertEqual(evaluate(page(changed)).transactions[0].funding_observation.reason,
                         "ACCOUNT_CREATION_REQUIRES_SUCCESS")
        changed = deepcopy(item)
        changed["validated"] = False
        self.assertIsNone(evaluate(page(changed)).transactions[0].funding_observation)
        changed = deepcopy(item)
        changed["tx_json"]["TransactionType"] = "AMMCreate"
        self.assertIsNone(evaluate(page(changed)).transactions[0].funding_observation)

    def test_funding_abstains_on_missing_or_unsupported_creation_evidence(self):
        item = self._funding_item()
        for field, value in (("AMMID", "D" * 64), ("Flags", True),
                             ("OwnerCount", 1), ("Sequence", 0)):
            with self.subTest(field=field):
                changed = deepcopy(item)
                changed["meta"]["AffectedNodes"][1]["CreatedNode"]["NewFields"][field] = value
                self.assertEqual(evaluate(page(changed)).transactions[0].funding_observation.reason,
                                 "UNSUPPORTED_CREATED_ACCOUNT_FIELDS")
        changed = deepcopy(item)
        changed["meta"]["AffectedNodes"].pop(0)
        self.assertEqual(evaluate(page(changed)).transactions[0].funding_observation.reason,
                         "CREATION_OR_BALANCE_EVIDENCE_AMBIGUOUS")
        changed = deepcopy(item)
        changed["meta"]["AffectedNodes"].append(deepcopy(changed["meta"]["AffectedNodes"][1]))
        self.assertEqual(evaluate(page(changed)).transactions[0].funding_observation.reason,
                         "CREATION_OR_BALANCE_EVIDENCE_AMBIGUOUS")
        changed = deepcopy(item)
        changed["meta"]["delivered_amount"] = {"currency": "USD", "issuer": "sim:issuer_a", "value": "250"}
        self.assertEqual(evaluate(page(changed)).transactions[0].funding_observation.reason,
                         "NATIVE_DELIVERY_NOT_ESTABLISHED")

    def test_funding_rejects_mixed_lifecycle_node_shapes(self):
        for index, key, value, reason in (
            (1, "PreviousFields", {"Balance": "200"}, "CONTRADICTORY_CREATION_NODE_SHAPE"),
            (1, "FinalFields", {"Balance": "200"}, "CONTRADICTORY_CREATION_NODE_SHAPE"),
            (1, "PreviousFields", {}, "CONTRADICTORY_CREATION_NODE_SHAPE"),
            (0, "NewFields", {"Balance": "100"}, "CONTRADICTORY_SENDER_NODE_SHAPE"),
        ):
            with self.subTest(index=index, key=key):
                item = self._funding_item()
                next(iter(item["meta"]["AffectedNodes"][index].values()))[key] = value
                got = evaluate(page(item)).transactions[0].funding_observation
                self.assertEqual(got.reason, reason)
                self.assertIsNone(got.destination_entry_id)

    def test_funding_rejects_pseudo_sender_and_unsupported_sender_fields(self):
        for section, key, value in (
            ("FinalFields", "AMMID", "D" * 64),
            ("FinalFields", "VaultID", "D" * 64),
            ("FinalFields", "LoanBrokerID", "D" * 64),
            ("FinalFields", "FuturePseudoID", "D" * 64),
            ("FinalFields", "Sequence", 0),
            ("FinalFields", "Sequence", True),
            ("FinalFields", "Flags", True),
            ("FinalFields", "OwnerCount", -1),
            ("PreviousFields", "Sequence", 0),
            ("PreviousFields", "OwnerCount", 1),
        ):
            with self.subTest(section=section, key=key):
                item = self._funding_item()
                item["meta"]["AffectedNodes"][0]["ModifiedNode"][section][key] = value
                got = evaluate(page(item)).transactions[0].funding_observation
                self.assertEqual(got.reason, "UNSUPPORTED_SENDER_ACCOUNT_FIELDS")
                self.assertIsNone(got.sender_entry_id)

    def test_funding_closed_context_accepts_ordinary_fields_not_unknown_extensions(self):
        item = self._funding_item()
        item["tx_json"].update(Sequence=12, Flags=0x80000000, SourceTag=1, DestinationTag=2)
        root = item["meta"]["AffectedNodes"][0]["ModifiedNode"]
        root["FinalFields"].update(Sequence=13, Flags=0, OwnerCount=2)
        root["PreviousFields"]["Sequence"] = 12
        self.assertEqual(evaluate(page(item)).transactions[0].funding_observation.disposition,
                         "SYNTHETIC_DIRECT_FUNDING_RECONCILED")
        for key in ("FutureFundingMode", "UnknownFeePayer", "TicketSequence"):
            with self.subTest(key=key):
                changed = deepcopy(item)
                changed["tx_json"][key] = 1
                got = evaluate(page(changed)).transactions[0].funding_observation
                self.assertEqual(got.reason, "ORDINARY_DIRECT_PAYMENT_CONTEXT_UNQUALIFIED")
                self.assertIsNone(got.destination_entry_id)

    def _setting_item(self, selector=8, before=0, after=0x00800000, clear=False):
        item = tx(tx_type="AccountSet", delivered=None)
        item["tx_json"] = {
            "TransactionType": "AccountSet", "Account": "sim:sender", "Fee": "10",
            "ClearFlag" if clear else "SetFlag": selector,
        }
        item["meta"]["AffectedNodes"] = [{
            "ModifiedNode": {"LedgerEntryType": "AccountRoot", "LedgerIndex": B,
                             "PreviousFields": {"Flags": before, "Balance": "1000"},
                             "FinalFields": {"Account": "sim:sender", "Flags": after,
                                             "Balance": "990"}}
        }]
        return item

    def test_account_setting_selector_mapping_and_exact_transition(self):
        for selector, name, mask in (
            (1, "REQUIRE_DEST_TAG", 0x00020000), (2, "REQUIRE_AUTH", 0x00040000),
            (3, "DISALLOW_XRP_ADVISORY", 0x00080000),
            (7, "GLOBAL_FREEZE", 0x00400000), (8, "DEFAULT_RIPPLE", 0x00800000),
        ):
            for clear in (False, True):
                with self.subTest(selector=selector, clear=clear):
                    prior, final = ((mask, 0) if clear else (0, mask))
                    # Preserve an unrelated stored bit.
                    prior |= 0x01000000
                    final |= 0x01000000
                    obs = evaluate(page(self._setting_item(selector, prior, final, clear))).transactions[0]
                    setting = obs.account_setting_observation
                    self.assertEqual(setting.disposition, "SYNTHETIC_ACCOUNT_SETTING_TRANSITION")
                    self.assertEqual((setting.setting, setting.account, setting.ledger_entry_id,
                                      setting.before_flags, setting.after_flags),
                                     (name, "sim:sender", B, prior, final))
                    self.assertEqual(obs.effect_state, "INCONCLUSIVE")
                    self.assertEqual(obs.fee_observation.modeled_nonfee_drops, "0")

    def test_account_setting_wrong_mask_unrelated_change_and_noop(self):
        for prior, final, reason in (
            (0, 8, "ACCOUNT_SETTING_STATE_CONTRADICTION"),
            (0, 0x00840000, "ACCOUNT_SETTING_STATE_CONTRADICTION"),
            (0x00800000, 0x00800000, "NO_EXPLICIT_FLAG_TRANSITION"),
            (0, 0, "ACCOUNT_SETTING_STATE_CONTRADICTION"),
        ):
            with self.subTest(prior=prior, final=final):
                got = evaluate(page(self._setting_item(8, prior, final))).transactions[0].account_setting_observation
                self.assertEqual(got.reason, reason)
                self.assertIsNone(got.ledger_entry_id)

    def test_account_setting_missing_malformed_and_irreversible_flags(self):
        for before, after in ((False, 0x00800000), (0, True), (-1, 0x00800000),
                              (0, 2**32), ("0", 0x00800000)):
            got = evaluate(page(self._setting_item(8, before, after))).transactions[0].account_setting_observation
            self.assertEqual(got.reason, "EXPLICIT_UINT32_FLAG_STATES_REQUIRED")
        item = self._setting_item()
        del item["meta"]["AffectedNodes"][0]["ModifiedNode"]["PreviousFields"]["Flags"]
        self.assertEqual(evaluate(page(item)).transactions[0].account_setting_observation.reason,
                         "EXPLICIT_UINT32_FLAG_STATES_REQUIRED")
        for selector in (6, 16):
            for clear in (False, True):
                got = evaluate(page(self._setting_item(selector, clear=clear))).transactions[0].account_setting_observation
                self.assertEqual(got.reason, "IRREVERSIBLE_SETTING_NOT_QUALIFIED")
        got = evaluate(page(self._setting_item(7, 0x00600000, 0x00200000, True))).transactions[0].account_setting_observation
        self.assertEqual(got.reason, "NOFREEZE_GLOBAL_CLEAR_NOT_QUALIFIED")

    def test_account_setting_context_and_identity_are_not_inferred(self):
        for key, value in (("Flags", 0x00040000), ("Delegate", "sim:delegate"),
                           ("FutureMode", 1), ("ClearFlag", 2)):
            item = self._setting_item()
            item["tx_json"][key] = value
            got = evaluate(page(item)).transactions[0].account_setting_observation
            self.assertEqual(got.disposition, "INCONCLUSIVE")
            self.assertIsNone(got.account)
        for selector in (True, 0x00800000, 2**32, 4):
            got = evaluate(page(self._setting_item(selector))).transactions[0].account_setting_observation
            self.assertEqual(got.disposition, "INCONCLUSIVE")
        item = self._setting_item()
        item["meta"]["ParentBatchID"] = C
        self.assertEqual(evaluate(page(item)).transactions[0].account_setting_observation.reason,
                         "UNSUPPORTED_ACCOUNTSET_CONTEXT")
        item = self._setting_item()
        root = item["meta"]["AffectedNodes"][0]["ModifiedNode"]
        root["FinalFields"]["Account"] = "sim:other"
        self.assertEqual(evaluate(page(item)).transactions[0].account_setting_observation.reason,
                         "ACCOUNT_SETTING_ACTOR_OR_FIELDS_UNQUALIFIED")
        root["FinalFields"]["Account"] = "sim:sender"
        root["FinalFields"]["AMMID"] = C
        self.assertEqual(evaluate(page(item)).transactions[0].account_setting_observation.reason,
                         "ACCOUNT_SETTING_ACTOR_OR_FIELDS_UNQUALIFIED")

    def test_account_setting_failed_unvalidated_and_mixed_lifecycle(self):
        item = self._setting_item()
        item["meta"]["TransactionResult"] = "tecNO_PERMISSION"
        self.assertEqual(evaluate(page(item)).transactions[0].account_setting_observation.reason,
                         "ACCOUNT_SETTING_REQUIRES_SUCCESS")
        item = self._setting_item()
        item["validated"] = False
        self.assertIsNone(evaluate(page(item)).transactions[0].account_setting_observation)
        item = self._setting_item()
        node = item["meta"]["AffectedNodes"][0]["ModifiedNode"]
        node["NewFields"] = {"Flags": 0}
        self.assertEqual(evaluate(page(item)).transactions[0].account_setting_observation.reason,
                         "ACCOUNT_SETTING_ROOT_SHAPE_UNQUALIFIED")
        del node["NewFields"]
        item["meta"]["AffectedNodes"].append(deepcopy(item["meta"]["AffectedNodes"][0]))
        self.assertEqual(evaluate(page(item)).transactions[0].account_setting_observation.reason,
                         "ACCOUNT_SETTING_EVIDENCE_AMBIGUOUS")
        self.assertIsNone(evaluate(page(tx())).transactions[0].account_setting_observation)

    def _trust_setting_item(self, command=0x00010000, side="LOW",
                            prior=0x00030000, final=0x00070000):
        item = tx(tx_type="TrustSet", delivered=None)
        actor, peer = "sim:z_actor", "sim:a_peer"
        low, high = (actor, peer) if side == "LOW" else (peer, actor)
        item["tx_json"] = {
            "TransactionType": "TrustSet", "Account": actor, "Flags": command,
            "Fee": "10", "LimitAmount": {"currency": "USD", "issuer": peer, "value": "100"},
        }
        root = self._native_node(actor, "1000", "990", B)
        root["ModifiedNode"]["FinalFields"]["Flags"] = 0x00040000
        line = {"ModifiedNode": {"LedgerEntryType": "RippleState", "LedgerIndex": C,
                "PreviousFields": {"Flags": prior},
                "FinalFields": {"Flags": final,
                    "LowLimit": {"currency": "USD", "issuer": low, "value": "100"},
                    "HighLimit": {"currency": "USD", "issuer": high, "value": "100"},
                    "Balance": {"currency": "USD", "issuer": "rrrrrrrrrrrrrrrrrrrrBZbvji",
                                "value": "0"}}}}
        item["meta"]["AffectedNodes"] = [root, line]
        return item

    def test_trust_setting_side_masks_and_directional_identity(self):
        for command, name, masks, enable in (
            (0x00010000, "AUTHORIZE", (0x00040000, 0x00080000), True),
            (0x00020000, "NO_RIPPLE", (0x00100000, 0x00200000), True),
            (0x00040000, "NO_RIPPLE", (0x00100000, 0x00200000), False),
            (0x00100000, "FREEZE", (0x00400000, 0x00800000), True),
            (0x00200000, "FREEZE", (0x00400000, 0x00800000), False),
        ):
            for index, side in enumerate(("LOW", "HIGH")):
                with self.subTest(command=command, side=side):
                    mask, other = masks[index], masks[1-index]
                    prior, final = ((0x30000 | other, 0x30000 | other | mask)
                                    if enable else (0x30000 | other | mask, 0x30000 | other))
                    item = self._trust_setting_item(command | 0x80000000, side, prior, final)
                    obs = evaluate(page(item)).transactions[0]
                    result = obs.trust_line_setting_observation
                    self.assertEqual(result.disposition, "SYNTHETIC_TRUST_SETTING_TRANSITION")
                    self.assertEqual((result.actor, result.counterparty, result.side, result.setting),
                                     ("sim:z_actor", "sim:a_peer", side, name))
                    self.assertEqual((result.ledger_entry_id, result.currency,
                                      result.before_flags, result.after_flags),
                                     (C, "0000000000000000000000005553440000000000", prior, final))
                    self.assertEqual(result.low_account, "sim:z_actor" if side == "LOW" else "sim:a_peer")
                    self.assertEqual(result.issuer_asset_identity,
                                     None if name == "NO_RIPPLE" else
                                     "xrpl:synthetic:issued:0000000000000000000000005553440000000000:sim:z_actor")
                    self.assertEqual(obs.effect_state, "INCONCLUSIVE")
                    self.assertEqual(len(obs.balance_observations), 1)
                    item["meta"]["AffectedNodes"].reverse()
                    self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation, result)

    def test_trust_setting_wrong_side_unrelated_bits_and_noop(self):
        for side, prior, final, reason in (
            ("LOW", 0x30000, 0xB0000, "TRUST_SETTING_STATE_CONTRADICTION"),
            ("HIGH", 0x30000, 0x70000, "TRUST_SETTING_STATE_CONTRADICTION"),
            ("LOW", 0x30000, 0x60000, "TRUST_SETTING_STATE_CONTRADICTION"),
            ("LOW", 0x70000, 0x70000, "NO_EXPLICIT_TRUST_SETTING_TRANSITION"),
        ):
            got = evaluate(page(self._trust_setting_item(side=side, prior=prior, final=final))).transactions[0].trust_line_setting_observation
            self.assertEqual(got.reason, reason)
            self.assertIsNone(got.actor)
            self.assertIsNone(got.issuer_asset_identity)

    def test_trust_setting_counterparty_currency_and_limit_must_match(self):
        for field, value in (("issuer", "sim:other"), ("currency", "EUR"), ("value", "101")):
            item = self._trust_setting_item()
            item["tx_json"]["LimitAmount"][field] = value
            result = evaluate(page(item)).transactions[0].trust_line_setting_observation
            self.assertEqual(result.disposition, "INCONCLUSIVE")
            self.assertIsNone(result.ledger_entry_id)
        item = self._trust_setting_item()
        item["tx_json"]["LimitAmount"]["issuer"] = item["tx_json"]["Account"]
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUSTSET_LIMIT_OR_COUNTERPARTY_UNQUALIFIED")
        item = self._trust_setting_item()
        item["tx_json"]["LimitAmount"]["value"] = "100.0"
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.disposition,
                         "SYNTHETIC_TRUST_SETTING_TRANSITION")

    def test_trust_setting_currency_aliases_and_distinct_issuers(self):
        canonical = "0000000000000000000000005553440000000000"
        item = self._trust_setting_item()
        original = evaluate(page(item)).transactions[0].trust_line_setting_observation
        self.assertEqual(original.disposition, "SYNTHETIC_TRUST_SETTING_TRANSITION")
        self.assertEqual(original.currency, canonical)
        self.assertEqual(original.issuer_asset_identity,
                         "xrpl:synthetic:issued:" + canonical + ":sim:z_actor")
        for field in ("LowLimit", "HighLimit", "Balance"):
            changed = deepcopy(item)
            changed["meta"]["AffectedNodes"][1]["ModifiedNode"]["FinalFields"][field]["currency"] = canonical
            self.assertEqual(evaluate(page(changed)).transactions[0].trust_line_setting_observation,
                             original)
        changed = deepcopy(item)
        changed["tx_json"]["LimitAmount"]["currency"] = canonical
        self.assertEqual(evaluate(page(changed)).transactions[0].trust_line_setting_observation,
                         original)
        # Same currency, different issuing actor: do not merge asset keys.
        changed = deepcopy(item)
        changed["tx_json"]["Account"] = "sim:other_issuer"
        changed["meta"]["AffectedNodes"][0]["ModifiedNode"]["FinalFields"]["Account"] = "sim:other_issuer"
        changed["meta"]["AffectedNodes"][1]["ModifiedNode"]["FinalFields"]["LowLimit"]["issuer"] = "sim:other_issuer"
        other = evaluate(page(changed)).transactions[0].trust_line_setting_observation
        self.assertEqual(other.disposition, "SYNTHETIC_TRUST_SETTING_TRANSITION")
        self.assertEqual(other.currency, original.currency)
        self.assertEqual(other.issuer_asset_identity,
                         "xrpl:synthetic:issued:" + canonical + ":sim:other_issuer")
        self.assertNotEqual(other.issuer_asset_identity, original.issuer_asset_identity)
        # Nonstandard currency hex is normalized without ticker guessing.
        custom = "AB" * 20
        changed = deepcopy(item)
        changed["tx_json"]["LimitAmount"]["currency"] = custom.lower()
        for field in ("LowLimit", "HighLimit", "Balance"):
            changed["meta"]["AffectedNodes"][1]["ModifiedNode"]["FinalFields"][field]["currency"] = custom
        result = evaluate(page(changed)).transactions[0].trust_line_setting_observation
        self.assertEqual(result.disposition, "SYNTHETIC_TRUST_SETTING_TRANSITION")
        self.assertEqual(result.currency, custom)
        self.assertEqual(result.issuer_asset_identity,
                         "xrpl:synthetic:issued:" + custom + ":sim:z_actor")

    def test_trust_setting_root_and_balance_preconditions(self):
        item = self._trust_setting_item()
        item["meta"]["AffectedNodes"][0]["ModifiedNode"]["FinalFields"]["Flags"] = 0
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUST_AUTH_REQUIREAUTH_NOT_REPORTED")
        item = self._trust_setting_item(0x00100000, prior=0x30000, final=0x430000)
        item["meta"]["AffectedNodes"][0]["ModifiedNode"]["FinalFields"]["Flags"] = 0x00200000
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUST_FREEZE_NOFREEZE_CONTEXT_UNQUALIFIED")
        for side, final, balance in (("LOW", 0x130000, "-1"), ("HIGH", 0x230000, "1")):
            item = self._trust_setting_item(0x00020000, side, 0x30000, final)
            item["meta"]["AffectedNodes"][1]["ModifiedNode"]["FinalFields"]["Balance"]["value"] = balance
            self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                             "TRUST_NORIPPLE_NEGATIVE_ACTOR_BALANCE")
        item = self._trust_setting_item()
        item["meta"]["AffectedNodes"][0]["ModifiedNode"]["FinalFields"]["Balance"] = "989"
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUST_SETTING_FEE_ONLY_CONTEXT_UNQUALIFIED")

    def test_trust_setting_unchanged_reserve_bits_can_still_contradict_state(self):
        # Explicit positive limits require both sides' reserve bits.
        for missing in (0x10000, 0x20000, 0x30000):
            item = self._trust_setting_item(prior=0x30000 & ~missing,
                                            final=0x70000 & ~missing)
            got = evaluate(page(item)).transactions[0].trust_line_setting_observation
            self.assertEqual(got.reason, "TRUST_SETTING_REQUIRED_RESERVE_BIT_MISSING")
            self.assertIsNone(got.ledger_entry_id)
        # With zero limits, holding the balance still requires its side's reserve.
        for balance, missing in (("1", 0x10000), ("-1", 0x20000)):
            item = self._trust_setting_item(prior=0x30000 & ~missing,
                                            final=0x70000 & ~missing)
            item["tx_json"]["LimitAmount"]["value"] = "0"
            line = item["meta"]["AffectedNodes"][1]["ModifiedNode"]["FinalFields"]
            line["LowLimit"]["value"] = line["HighLimit"]["value"] = "0"
            line["Balance"]["value"] = balance
            got = evaluate(page(item)).transactions[0].trust_line_setting_observation
            self.assertEqual(got.reason, "TRUST_SETTING_REQUIRED_RESERVE_BIT_MISSING")
        # Freeze on either side requires its reserve even with zero limits/balance.
        for side, freeze, missing in (("LOW", 0x400000, 0x10000),
                                      ("HIGH", 0x800000, 0x20000)):
            prior = 0x30000 & ~missing
            item = self._trust_setting_item(0x100000, side, prior, prior | freeze)
            item["tx_json"]["LimitAmount"]["value"] = "0"
            line = item["meta"]["AffectedNodes"][1]["ModifiedNode"]["FinalFields"]
            line["LowLimit"]["value"] = line["HighLimit"]["value"] = "0"
            got = evaluate(page(item)).transactions[0].trust_line_setting_observation
            self.assertEqual(got.reason, "TRUST_SETTING_REQUIRED_RESERVE_BIT_MISSING")
        # Authorization alone does not require a reserve; keep a supported
        # positive control with a zero-limit low side and positive peer limit.
        item = self._trust_setting_item(prior=0x20000, final=0x60000)
        item["tx_json"]["LimitAmount"]["value"] = "0"
        item["meta"]["AffectedNodes"][1]["ModifiedNode"]["FinalFields"]["LowLimit"]["value"] = "0"
        item["meta"]["AffectedNodes"][0]["ModifiedNode"]["FinalFields"]["Flags"] |= 0x800000
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.disposition,
                         "SYNTHETIC_TRUST_SETTING_TRANSITION")

    def test_deep_freeze_valid_state_transitions_on_both_sides(self):
        for side, freeze, deep, peer_freeze, peer_deep in (
            ("LOW", 0x400000, 0x02000000, 0x800000, 0x04000000),
            ("HIGH", 0x800000, 0x04000000, 0x400000, 0x02000000),
        ):
            # The other side may already be deep-frozen; its state must survive.
            other = 0x30000 | peer_freeze | peer_deep
            for command, before, after, name in (
                (0x400000, freeze, freeze | deep, "DEEP_FREEZE"),
                (0x800000, freeze | deep, freeze, "DEEP_FREEZE"),
                (0x500000, 0, freeze | deep, "FREEZE_AND_DEEP_FREEZE"),
                (0xA00000, freeze | deep, 0, "FREEZE_AND_DEEP_FREEZE"),
                (0x500000, freeze, freeze | deep, "FREEZE_AND_DEEP_FREEZE"),
                (0xA00000, freeze, 0, "FREEZE_AND_DEEP_FREEZE"),
            ):
                with self.subTest(side=side, command=command, before=before):
                    item = self._trust_setting_item(command | 0x80000000, side,
                                                    other | before, other | after)
                    obs = evaluate(page(item)).transactions[0]
                    result = obs.trust_line_setting_observation
                    self.assertEqual(result.disposition, "SYNTHETIC_TRUST_SETTING_TRANSITION")
                    self.assertEqual((result.side, result.setting, result.before_flags,
                                      result.after_flags),
                                     (side, name, other | before, other | after))
                    self.assertEqual(result.issuer_asset_identity,
                                     "xrpl:synthetic:issued:0000000000000000000000005553440000000000:sim:z_actor")
                    self.assertEqual(result.amendment_context,
                                     "DEEPFREEZE_RULES_CONDITIONAL_ACTIVATION_UNVERIFIED")
                    self.assertEqual(len(obs.balance_observations), 1)
                    self.assertEqual(obs.effect_state, "INCONCLUSIVE")

    def test_deep_freeze_dependencies_and_peer_attribution(self):
        for side, freeze, deep, peer_freeze, peer_deep in (
            ("LOW", 0x400000, 0x02000000, 0x800000, 0x04000000),
            ("HIGH", 0x800000, 0x04000000, 0x400000, 0x02000000),
        ):
            for command, before, after in (
                (0x400000, 0, deep),
                (0x400000, peer_freeze, peer_freeze | deep),
                (0x400000, peer_freeze, peer_freeze | peer_deep),
                (0x400000, 0, freeze | deep),
                (0x200000, freeze | deep, deep),
                (0x200000, freeze | deep, 0),
                (0x800000, freeze | deep, 0),
                (0x400000, deep, freeze | deep),
                (0x400000, freeze | deep, freeze | deep),
                (0xC00000, freeze, freeze | deep),
                (0x600000, freeze, freeze | deep),
                (0x900000, freeze | deep, freeze),
                (0x300000, 0, freeze),
            ):
                with self.subTest(side=side, command=command, before=before, after=after):
                    item = self._trust_setting_item(command, side,
                                                    0x30000 | before, 0x30000 | after)
                    got = evaluate(page(item)).transactions[0].trust_line_setting_observation
                    self.assertEqual(got.disposition, "INCONCLUSIVE")
                    self.assertIsNone(got.actor)
                    self.assertIsNone(got.issuer_asset_identity)

    def test_deep_freeze_command_requires_amendment_context_without_deep_state(self):
        # A combined clear can change ordinary freeze without any deep bit
        # being present. Amendment provenance must follow the command too.
        for side, freeze in (("LOW", 0x400000), ("HIGH", 0x800000)):
            for canonical in (0, 0x80000000):
                with self.subTest(side=side, canonical=canonical):
                    item = self._trust_setting_item(0xA00000 | canonical, side,
                                                    0x30000 | freeze, 0x30000)
                    result = evaluate(page(item)).transactions[0].trust_line_setting_observation
                    self.assertEqual(result.disposition, "SYNTHETIC_TRUST_SETTING_TRANSITION")
                    self.assertEqual(result.amendment_context,
                                     "DEEPFREEZE_RULES_CONDITIONAL_ACTIVATION_UNVERIFIED")
                    self.assertEqual(result.setting, "FREEZE_AND_DEEP_FREEZE")
                    # Ordinary clear with the same states has no amendment dependency.
                    item["tx_json"]["Flags"] = 0x200000 | canonical
                    control = evaluate(page(item)).transactions[0].trust_line_setting_observation
                    self.assertEqual(control.disposition, "SYNTHETIC_TRUST_SETTING_TRANSITION")
                    self.assertIsNone(control.amendment_context)

    def test_deep_freeze_context_reserve_and_amendment_ceiling(self):
        item = self._trust_setting_item(0x400000, prior=0x430000, final=0x2430000)
        result = evaluate(page(item)).transactions[0].trust_line_setting_observation
        self.assertEqual(result.amendment_context,
                         "DEEPFREEZE_RULES_CONDITIONAL_ACTIVATION_UNVERIFIED")
        item["meta"]["AffectedNodes"][0]["ModifiedNode"]["FinalFields"]["Flags"] |= 0x200000
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUST_FREEZE_NOFREEZE_CONTEXT_UNQUALIFIED")
        item = self._trust_setting_item(0x400000, prior=0x420000, final=0x2420000)
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUST_SETTING_REQUIRED_RESERVE_BIT_MISSING")
        item = self._trust_setting_item(0x800000, prior=0x2430000, final=0x430000)
        item["meta"]["TransactionResult"] = "tecNO_PERMISSION"
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUST_SETTING_REQUIRES_SUCCESS")
        ordinary = evaluate(page(self._trust_setting_item())).transactions[0].trust_line_setting_observation
        self.assertIsNone(ordinary.amendment_context)

    def test_trust_setting_refuses_unsupported_flags_and_lifecycle(self):
        for command in (0x00400000, 0x00800000, 0x00030000, 0, True, 2**32):
            item = self._trust_setting_item(command)
            got = evaluate(page(item)).transactions[0].trust_line_setting_observation
            self.assertEqual(got.disposition, "INCONCLUSIVE")
        for prior, final in ((True, 0x70000), (0x30000, 2**32),
                              (0x1030000, 0x1070000), (0x2030000, 0x2070000)):
            item = self._trust_setting_item(prior=prior, final=final)
            self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                             "TRUST_SETTING_LINE_STATE_UNQUALIFIED")
        item = self._trust_setting_item()
        item["meta"]["AffectedNodes"][1]["ModifiedNode"]["PreviousFields"]["Balance"] = {
            "currency": "USD", "issuer": "rrrrrrrrrrrrrrrrrrrrBZbvji", "value": "1"}
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUST_SETTING_NOT_FLAG_ONLY")
        item = self._trust_setting_item()
        line = item["meta"]["AffectedNodes"][1].pop("ModifiedNode")
        line["NewFields"] = line.pop("FinalFields")
        del line["PreviousFields"]
        item["meta"]["AffectedNodes"][1]["CreatedNode"] = line
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.disposition,
                         "INCONCLUSIVE")

    def test_trust_setting_fails_closed_on_outcome_context_and_duplicates(self):
        for field, value in (("QualityIn", 1), ("Delegate", "sim:delegate"), ("FutureMode", 1)):
            item = self._trust_setting_item()
            item["tx_json"][field] = value
            self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                             "UNSUPPORTED_TRUSTSET_CONTEXT")
        item = self._trust_setting_item()
        item["meta"]["ParentBatchID"] = "D" * 64
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "UNSUPPORTED_TRUSTSET_CONTEXT")
        item = self._trust_setting_item()
        item["meta"]["TransactionResult"] = "tecNO_PERMISSION"
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUST_SETTING_REQUIRES_SUCCESS")
        item = self._trust_setting_item()
        item["validated"] = False
        self.assertIsNone(evaluate(page(item)).transactions[0].trust_line_setting_observation)
        item = self._trust_setting_item()
        item["meta"]["AffectedNodes"].append(deepcopy(item["meta"]["AffectedNodes"][1]))
        self.assertEqual(evaluate(page(item)).transactions[0].trust_line_setting_observation.reason,
                         "TRUST_SETTING_EVIDENCE_AMBIGUOUS")
        self.assertIsNone(evaluate(page(tx())).transactions[0].trust_line_setting_observation)

    def test_account_balance_fee_and_failed_transaction_remain_distinct(self):
        item = tx()
        item["tx_json"]["Fee"] = "10"
        item["meta"]["AffectedNodes"] = [
            self._native_node("sim:sender", "1000", "740", B),
            self._native_node("sim:receiver", "500", "750", C)]
        observed = evaluate(page(item)).transactions[0]
        self.assertEqual([v.delta for v in observed.balance_observations], ["-260", "250"])
        self.assertEqual(observed.fee_observation.declared_drops, "10")
        self.assertEqual(observed.fee_observation.rule_payer, "sim:sender")
        self.assertEqual(observed.fee_observation.modeled_nonfee_drops, "-250")
        item["meta"]["TransactionResult"] = "tecPATH_DRY"
        item["meta"]["AffectedNodes"] = [self._native_node("sim:sender", "1000", "990", B)]
        observed = evaluate(page(item)).transactions[0]
        self.assertEqual(observed.recorded_outcome, "VALIDATED_FAILED")
        self.assertEqual(observed.balance_observations[0].delta, "-10")
        self.assertEqual(observed.fee_observation.modeled_nonfee_drops, "0")

    def test_account_balance_fee_special_contexts_withhold_attribution(self):
        item = tx()
        item["tx_json"]["Fee"] = "10"
        item["meta"]["AffectedNodes"] = [self._native_node("sim:sender", "1000", "990", B)]
        for field, value in (("Delegate", "sim:delegate"), ("Sponsor", "sim:sponsor"),
                             ("SponsorFlags", 1), ("SponsorSignature", {}),
                             ("Flags", 1), ("Fee", "0"), ("Fee", True)):
            with self.subTest(field=field, value=value):
                changed = deepcopy(item)
                changed["tx_json"][field] = value
                observed = evaluate(page(changed)).transactions[0]
                self.assertEqual(observed.balance_observations[0].delta, "-10")
                self.assertEqual(observed.fee_observation.disposition, "INCONCLUSIVE")
                self.assertIsNone(observed.fee_observation.rule_payer)
        changed = deepcopy(item)
        changed["meta"]["ParentBatchID"] = C
        self.assertEqual(evaluate(page(changed)).transactions[0].fee_observation.reason,
                         "SPECIAL_FEE_PAYER_OR_BATCH_CONTEXT")
        item["meta"]["TransactionResult"] = "tecINSUFF_FEE"
        self.assertIsNone(evaluate(page(item)).transactions[0].fee_observation.modeled_nonfee_drops)

    def test_trustline_zero_crossing_preserves_two_distinct_issuers(self):
        item = tx()
        line = self._reserve_nodes()[2]
        fields = line["ModifiedNode"]
        fields["PreviousFields"]["Balance"]["value"] = "2.5"
        fields["FinalFields"]["Balance"]["value"] = "-3.25"
        item["meta"]["AffectedNodes"] = [line]
        observed = evaluate(page(item)).transactions[0].balance_observations
        self.assertEqual(len(observed), 2)
        a, b = observed
        self.assertEqual((a.account, a.delta), ("sim:pool_a", "-2.5"))
        self.assertEqual((b.account, b.delta), ("sim:issuer_a", "3.25"))
        self.assertTrue(a.asset_identity.endswith(":sim:issuer_a"))
        self.assertTrue(b.asset_identity.endswith(":sim:pool_a"))
        self.assertNotEqual(a.asset_identity, b.asset_identity)
        from decimal import localcontext
        with localcontext() as ctx:
            ctx.prec = 2
            self.assertEqual(evaluate(page(item)).transactions[0].balance_observations, observed)

    def test_account_balance_missing_and_duplicate_evidence_abstains(self):
        item = tx()
        node = self._native_node("sim:sender", "1000", "990", B)
        for nodes in ([node, deepcopy(node)],
                      [node, self._native_node("sim:sender", "1000", "990", C)],
                      [node, self._native_node("sim:receiver", True, "10", C)]):
            item["meta"]["AffectedNodes"] = nodes
            observed = evaluate(page(item)).transactions[0]
            self.assertEqual(observed.balance_observation_state, "AMBIGUOUS_BALANCE_EVIDENCE")
            self.assertEqual(observed.balance_observations, ())
        item["meta"]["AffectedNodes"] = [{"CreatedNode": {"LedgerEntryType": "AccountRoot",
            "LedgerIndex": C, "NewFields": {"Account": "sim:receiver", "Balance": "250"}}}]
        observed = evaluate(page(item)).transactions[0].balance_observations[0]
        self.assertIsNone(observed.before)
        self.assertEqual((observed.source_kind, observed.delta), ("CREATED_ACCOUNT_ROOT", "250"))
        item["validated"] = False
        self.assertEqual(evaluate(page(item)).transactions[0].balance_observations, ())

    def test_balance_lifecycle_collision_cannot_qualify_fee_or_delta(self):
        item = tx()
        item["tx_json"]["Fee"] = "10"
        sender = self._native_node("sim:sender", "1000", "990", B)
        deleted = {"DeletedNode": {"LedgerEntryType": "AccountRoot", "LedgerIndex": C,
                   "FinalFields": {"Account": "sim:sender", "Balance": "990"}}}
        item["meta"]["AffectedNodes"] = [sender, deleted]
        observed = evaluate(page(item)).transactions[0]
        self.assertEqual(observed.balance_observation_state, "AMBIGUOUS_BALANCE_EVIDENCE")
        self.assertEqual(observed.balance_observations, ())
        self.assertIsNone(observed.fee_observation.modeled_nonfee_drops)
        deleted["DeletedNode"]["FinalFields"]["Account"] = "sim:other"
        observed = evaluate(page(item)).transactions[0]
        self.assertEqual(observed.balance_observation_state, "PARTIAL_BALANCE_OBSERVATIONS")
        self.assertEqual(observed.balance_observations[0].delta, "-10")
        self.assertEqual(observed.fee_observation.reason, "BALANCE_EVIDENCE_UNQUALIFIED")
        line = self._reserve_nodes()[2]
        second = deepcopy(line)
        second["ModifiedNode"]["LedgerIndex"] = C
        second["ModifiedNode"]["PreviousFields"] = {}
        item["meta"]["AffectedNodes"] = [line, second]
        observed = evaluate(page(item)).transactions[0]
        self.assertEqual(observed.balance_observation_state, "AMBIGUOUS_BALANCE_EVIDENCE")
        self.assertEqual(observed.balance_observations, ())

    def test_economic_reconciliation_references_each_pool_movement_once(self):
        item = tx()
        nodes = self._reserve_nodes() + self._reserve_nodes(
            pool="sim:pool_b", issuer="sim:issuer_b", high=True, prefix=2)
        item["meta"]["AffectedNodes"] = nodes
        first = evaluate(page(item)).transactions[0]
        rec = first.economic_reconciliation
        self.assertEqual(rec.disposition, "SYNTHETIC_VIEWS_RECONCILED")
        self.assertEqual(len(first.balance_observations), 4)
        self.assertEqual(len(rec.pool_balance_links), 4)
        self.assertEqual(len({(x.ledger_entry_id, x.pool_account, x.asset_identity)
                              for x in rec.pool_balance_links}), 4)
        for link in rec.pool_balance_links:
            match, = [v for v in first.balance_observations
                      if (v.ledger_entry_id, v.account, v.asset_identity) ==
                         (link.ledger_entry_id, link.pool_account, link.asset_identity)]
            self.assertIn(match.delta, ("200", "-2.25"))
        self.assertEqual(len({x.asset_identity for x in rec.pool_balance_links}), 3)
        self.assertEqual(rec.reason, "SHARED_ENTRY_REFERENCES_NOT_INDEPENDENT_MOVEMENTS")
        item["meta"]["AffectedNodes"] = list(reversed(nodes))
        self.assertEqual(evaluate(page(item)).transactions[0].economic_reconciliation, rec)
        second = deepcopy(item)
        second["hash"] = C
        results = evaluate(page(item, second)).transactions
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].economic_reconciliation, results[1].economic_reconciliation)
        self.assertNotEqual(results[0].transaction_hash, results[1].transaction_hash)

    def test_economic_reconciliation_does_not_invent_missing_reserve_or_fee_effects(self):
        item = tx()
        nodes = self._reserve_nodes()
        item["meta"]["AffectedNodes"] = nodes[:2]
        observed = evaluate(page(item)).transactions[0]
        self.assertEqual(observed.economic_reconciliation.disposition, "PARTIAL")
        self.assertEqual(observed.economic_reconciliation.pool_balance_links, ())
        self.assertEqual(len(observed.balance_observations), 1)
        item["meta"]["AffectedNodes"] = nodes + [deepcopy(nodes[2])]
        observed = evaluate(page(item)).transactions[0]
        self.assertEqual(observed.economic_reconciliation.disposition, "INCONCLUSIVE")
        self.assertEqual(observed.economic_reconciliation.pool_balance_links, ())
        item["meta"]["AffectedNodes"] = nodes
        item["meta"]["TransactionResult"] = "tecPATH_DRY"
        observed = evaluate(page(item)).transactions[0]
        self.assertEqual(observed.economic_reconciliation.reason, "NO_REPORTED_AMM_RESERVE_VIEWS")
        self.assertEqual(observed.economic_reconciliation.pool_balance_links, ())
        item["validated"] = False
        self.assertIsNone(evaluate(page(item)).transactions[0].economic_reconciliation)

    def test_economic_reconciliation_falsifies_mismatched_identity_and_quantity(self):
        item = tx()
        item["meta"]["AffectedNodes"] = self._reserve_nodes()
        observed = evaluate(page(item)).transactions[0]
        balances, reserves = observed.balance_observations, observed.amm_reserves
        state = observed.balance_observation_state
        for changed, reason in (
            (replace(balances[0], delta="201"), "RESERVE_BALANCE_QUANTITY_MISMATCH"),
            (replace(balances[0], after="1201"), "RESERVE_BALANCE_QUANTITY_MISMATCH"),
            (replace(balances[0], account="sim:other"), "RESERVE_BALANCE_IDENTITY_MISMATCH"),
        ):
            with self.subTest(reason=reason):
                rec = _reconcile_economic_views(state, (changed, balances[1]), reserves)
                self.assertEqual((rec.disposition, rec.reason), ("CONFLICT", reason))
                self.assertEqual(rec.pool_balance_links, ())
        rec = _reconcile_economic_views(state, balances + (balances[0],), reserves)
        self.assertEqual(rec.reason, "DUPLICATE_BALANCE_MOVEMENT_KEY")
        rec = _reconcile_economic_views(state, balances, reserves + reserves)
        self.assertEqual(rec.reason, "CONTRADICTORY_POOL_VIEW_IDENTITY")
        rec = _reconcile_economic_views(state, balances[1:], reserves)
        self.assertEqual(rec.disposition, "PARTIAL")
        self.assertEqual(rec.pool_balance_links, ())
        rec = _reconcile_economic_views("PARTIAL_BALANCE_OBSERVATIONS", balances, reserves)
        self.assertEqual(rec.disposition, "PARTIAL")
        self.assertEqual(len(rec.pool_balance_links), 2)

    def test_amm_ledger_changes_do_not_prove_price_or_trade(self):
        for name in ("AMMDeposit", "AMMWithdraw", "AMMVote"):
            with self.subTest(name=name):
                t = evaluate(page(tx(tx_type=name, delivered=None))).transactions[0]
                self.assertEqual(t.effect_state, "INCONCLUSIVE")
                self.assertIn("NOT_EXECUTION_PRICE", t.reason)

    def test_batch_outer_success_does_not_prove_any_inner_success(self):
        batch = tx(tx_type="Batch", delivered=None)
        batch["tx_json"]["RawTransactions"] = [
            {"RawTransaction": {"TransactionType": "Payment"}},
            {"RawTransaction": {"TransactionType": "OfferCreate"}},
        ]
        t = evaluate(page(batch)).transactions[0]
        self.assertEqual(t.recorded_outcome, "VALIDATED_SUCCESS")
        self.assertEqual(t.effect_state, "INCONCLUSIVE")
        self.assertIn("NOT_INNER_SUCCESS", t.reason)

    def test_batch_receipt_linkage_preserves_inner_failure_and_partial_capture(self):
        outer = tx(tx_type="Batch", delivered=None)
        outer["tx_json"]["RawTransactions"] = [
            {"RawTransaction": {"TransactionType": "Payment"}},
            {"RawTransaction": {"TransactionType": "Payment"}},
        ]
        outer["meta"]["TransactionIndex"] = 4
        child = tx(transaction_hash=C, result="tecPATH_DRY", delivered=None)
        child["meta"].update(ParentBatchID=A.lower(), TransactionIndex=5)
        # account_tx ordering need not be ledger execution order.
        result = evaluate(page(child, outer, marker={"opaque": "more"}))
        self.assertEqual(result.disposition, "SIMULATED_PAGE_OBSERVATION")
        self.assertEqual(result.transactions[0].recorded_outcome, "VALIDATED_FAILED")
        self.assertEqual(result.transactions[0].parent_batch_id, A)
        self.assertEqual(result.transactions[1].declared_inner_count, 2)
        link, = result.batch_receipts
        self.assertEqual(link.parent_hash, A)
        self.assertEqual(link.child_hashes, (C,))
        self.assertEqual(link.disposition, "LINKED_SYNTHETIC_RECEIPTS")
        self.assertEqual(link.reason, "NOT_COMPLETE_BATCH_OR_MEMBERSHIP_PROOF")
        self.assertEqual(result.pagination, "MARKER_PRESENT_PARTIAL")

    def test_batch_observed_inner_type_must_match_declared_type(self):
        outer = tx(tx_type="Batch", delivered=None)
        outer["tx_json"]["RawTransactions"] = [
            {"RawTransaction": {"TransactionType": "Payment"}},
            {"RawTransaction": {"TransactionType": "OfferCreate"}},
        ]
        outer["meta"]["TransactionIndex"] = 4
        child = tx(transaction_hash=C, tx_type="TrustSet")
        child["meta"].update(ParentBatchID=A, TransactionIndex=5)
        result = evaluate(page(outer, child))
        self.assertEqual(result.reason, "CONTRADICTORY_BATCH_RECEIPT_LINK")
        self.assertEqual(result.batch_receipts[0].disposition, "CONFLICT")
        self.assertEqual(result.batch_receipts[0].reason,
                         "INNER_RECEIPT_TYPE_NOT_DECLARED")

    def test_batch_missing_parent_or_order_is_not_membership_proof(self):
        child = tx(transaction_hash=C)
        child["meta"]["ParentBatchID"] = A
        missing = evaluate(page(child))
        self.assertEqual(missing.batch_receipts[0].reason, "PARENT_NOT_IN_CAPTURE")
        outer = tx(tx_type="Batch", delivered=None)
        outer["tx_json"]["RawTransactions"] = [{}, {}]
        incomplete = evaluate(page(outer, child))
        self.assertEqual(incomplete.batch_receipts[0].reason,
                         "TRANSACTION_ORDER_NOT_ESTABLISHED")

    def test_batch_contradictory_links_are_inconclusive(self):
        outer = tx(tx_type="Batch", delivered=None)
        outer["tx_json"]["RawTransactions"] = [{}, {}]
        outer["meta"]["TransactionIndex"] = 4
        child = tx(transaction_hash=C)
        child["meta"].update(ParentBatchID=A, TransactionIndex=5)
        for variant, reason in (
            ({"ledger_hash": "D" * 64}, "PARENT_CHILD_LEDGER_MISMATCH"),
            ({"ledger_index": 12}, "PARENT_CHILD_LEDGER_MISMATCH"),
        ):
            with self.subTest(variant=variant):
                changed = deepcopy(child)
                changed.update(variant)
                result = evaluate(page(outer, changed))
                self.assertEqual(result.reason, "CONTRADICTORY_BATCH_RECEIPT_LINK")
                self.assertEqual(result.batch_receipts[0].reason, reason)
        for index in (0, 4):
            changed = deepcopy(child)
            changed["meta"]["TransactionIndex"] = index
            result = evaluate(page(outer, changed))
            self.assertEqual(result.batch_receipts[0].reason,
                             "CONTRADICTORY_RECEIPT_ORDER")
        ordinary = tx()
        ordinary["meta"]["TransactionIndex"] = 4
        self.assertEqual(evaluate(page(ordinary, child)).batch_receipts[0].reason,
                         "PARENT_IS_NOT_BATCH")
        failed = deepcopy(outer)
        failed["meta"]["TransactionResult"] = "tecFAILED"
        self.assertEqual(evaluate(page(failed, child)).batch_receipts[0].reason,
                         "PARENT_NOT_SUCCESSFUL")
        duplicate_order = deepcopy(child)
        duplicate_order["hash"] = "D" * 64
        self.assertEqual(evaluate(page(outer, child, duplicate_order)).batch_receipts[0].reason,
                         "CONTRADICTORY_RECEIPT_ORDER")
        extra = deepcopy(child)
        extra["hash"] = "E" * 64
        extra["meta"]["TransactionIndex"] = 7
        duplicate_order["meta"]["TransactionIndex"] = 6
        self.assertEqual(evaluate(page(outer, child, duplicate_order, extra)).batch_receipts[0].reason,
                         "RECEIPT_COUNT_EXCEEDS_DECLARATION")

    def test_batch_receipt_position_cannot_collide_with_unrelated_transaction(self):
        outer = tx(tx_type="Batch", delivered=None)
        outer["tx_json"]["RawTransactions"] = [{}, {}]
        outer["meta"]["TransactionIndex"] = 4
        child = tx(transaction_hash=C)
        child["meta"].update(ParentBatchID=A, TransactionIndex=5)
        unrelated = tx(transaction_hash="D" * 64)
        unrelated["meta"]["TransactionIndex"] = 5
        result = evaluate(page(outer, child, unrelated))
        self.assertEqual(result.disposition, "INCONCLUSIVE")
        self.assertEqual(result.reason, "DUPLICATED_LEDGER_TRANSACTION_POSITION")
        self.assertEqual(result.batch_receipts, ())

    def test_malformed_batch_receipt_anchors_refused(self):
        for field, values in (("ParentBatchID", (None, "bad", A, True)),
                              ("TransactionIndex", (None, -1, True, 1.0, 2**32))):
            for value in values:
                with self.subTest(field=field, value=value):
                    item = tx()
                    item["meta"][field] = value
                    result = evaluate(page(item))
                    self.assertEqual(result.disposition, "INCONCLUSIVE")
                    self.assertEqual(result.transactions[0].effect_state, "REFUSE")

    def test_parent_batch_hash_case_only_does_not_create_conflict(self):
        one = tx(transaction_hash=C)
        one["meta"].update(ParentBatchID=A, TransactionIndex=5)
        two = deepcopy(one)
        two["meta"]["ParentBatchID"] = A.lower()
        self.assertEqual(compare_synthetic_page_sources(
            evaluate(page(one)),
            evaluate(page(two), source=replace(SOURCE, provider="sim:provider_beta"))),
            "MATCHING_SYNTHETIC_CLAIMS_NOT_ATTESTED")

    def test_malformed_batch_refused_without_execution_claim(self):
        for raw_inners in ([], [{}], [None] * 9, "bad"):
            with self.subTest(inner=raw_inners):
                batch = tx(tx_type="Batch", delivered=None)
                batch["tx_json"]["RawTransactions"] = raw_inners
                t = evaluate(page(batch)).transactions[0]
                self.assertEqual(t.effect_state, "REFUSE")
                self.assertIn("INVALID_BATCH_SHAPE", t.reason)

    def test_account_flag_or_trustline_changes_are_not_issuer_authority(self):
        for kind in ("AccountSet", "TrustSet", "SetRegularKey"):
            with self.subTest(kind=kind):
                t = evaluate(page(tx(tx_type=kind, delivered=None))).transactions[0]
                self.assertEqual(t.effect_state, "INCONCLUSIVE")
                self.assertIn("NOT_DERIVED", t.reason)

    def test_unsupported_success_type_has_no_derived_effect(self):
        t = evaluate(page(tx(tx_type="UnknownFutureType", delivered=None))).transactions[0]
        self.assertEqual(t.recorded_outcome, "VALIDATED_SUCCESS")
        self.assertEqual(t.effect_state, "INCONCLUSIVE")
        self.assertEqual(t.reason, "UNSUPPORTED_EFFECT_MAPPING")

    def test_invalid_chain_method_provider_account_or_timezone_refused(self):
        wrong = (
            replace(SOURCE, network="xrpl:mainnet"),
            replace(SOURCE, network="xahau:synthetic"),
            replace(SOURCE, method="submit"),
            replace(SOURCE, provider="https://live-rpc.test"),
            replace(SOURCE, account="rRealAccountShape"),
            replace(SOURCE, captured_utc="2026-11-21T00:00:00+01:00"),
            replace(SOURCE, captured_utc="not-a-time"),
        )
        for context in wrong:
            with self.subTest(context=context):
                v = evaluate(source=context)
                self.assertEqual(v.disposition, "REFUSE")

    def test_invalid_json_duplicate_keys_and_nonstandard_numbers_refused(self):
        for payload in (
            b"not json",
            b'{"result":{"status":"success","status":"success"}}',
            b'{"result":{"value":NaN}}',
            b'{"result":true}',
            b"\xff",
        ):
            with self.subTest(payload=payload):
                self.assertEqual(assess_synthetic_account_tx(payload, SOURCE).disposition,
                                 "REFUSE")

    def test_invalid_account_and_page_range_refused(self):
        wrong = (
            {"account": "sim:wrong"},
            {"status": "error"},
            {"ledger_index_min": 13},
            {"ledger_index_min": True},
            {"ledger_index_max": "12"},
            {"validated": "true"},
            {"transactions": {}},
        )
        for modify in wrong:
            with self.subTest(modify=modify):
                p = page()
                p["result"].update(modify)
                self.assertEqual(evaluate(p).disposition, "REFUSE")

    def test_invalid_marker_and_capacity_abstain_or_refuse(self):
        for marker in ("", [], {"x": 0, "y": 1, **{
            str(i): i for i in range(25)
        }}):
            p = page()
            p["result"]["marker"] = marker
            with self.subTest(marker=marker):
                self.assertEqual(evaluate(p).reason, "INVALID_PAGINATION_MARKER")
        p = page(*[tx(transaction_hash=f"{i:064X}") for i in range(MAX_PAGE_ENTRIES + 1)])
        self.assertEqual(evaluate(p).reason, "INVALID_RANGE_VALIDATION_OR_CAPACITY")

    def test_empty_oversized_or_nonbytes_capture_is_refused(self):
        for value in (b"", b" " * (MAX_CAPTURE_BYTES + 1), "{}", None):
            with self.subTest(type=type(value), size=len(value) if value else 0):
                self.assertEqual(assess_synthetic_account_tx(value, SOURCE).disposition,
                                 "REFUSE")

    def test_transaction_anchor_mismatch_or_missing_meta_is_inconclusive(self):
        for variant in (
            {"hash": "not-a-sha"},
            {"ledger_hash": "not-a-sha"},
            {"ledger_index": 99},
            {"ledger_index": False},
            {"validated": "true"},
            {"meta": None},
        ):
            obj = tx()
            obj.update(variant)
            with self.subTest(variant=variant):
                p = evaluate(page(obj))
                self.assertEqual(p.disposition, "INCONCLUSIVE")
                self.assertEqual(p.transactions[0].effect_state, "REFUSE")
        obj = tx()
        obj["tx_json"]["hash"] = C
        self.assertEqual(evaluate(page(obj)).transactions[0].effect_state, "REFUSE")

    def test_embedded_ledger_index_requires_integer_not_numeric_equality(self):
        valid = tx()
        valid["tx_json"]["ledger_index"] = 11
        self.assertEqual(
            evaluate(page(valid)).disposition, "SIMULATED_PAGE_OBSERVATION"
        )

        for invalid in (11.0, "11", None):
            with self.subTest(inner_index=invalid):
                item = tx()
                item["tx_json"]["ledger_index"] = invalid
                assessed = evaluate(page(item))
                self.assertEqual(assessed.disposition, "INCONCLUSIVE")
                self.assertEqual(
                    assessed.transactions[0].reason, "INVALID_TRANSACTION_ANCHOR"
                )

        boolean_index = tx(ledger_index=1)
        boolean_index["tx_json"]["ledger_index"] = True
        boolean_page = page(boolean_index)
        boolean_page["result"]["ledger_index_min"] = 1
        boolean_page["result"]["ledger_index_max"] = 2
        assessed = evaluate(boolean_page)
        self.assertEqual(assessed.disposition, "INCONCLUSIVE")
        self.assertEqual(
            assessed.transactions[0].reason, "INVALID_TRANSACTION_ANCHOR"
        )

    def test_malformed_metadata_or_result_code_never_assumed_success(self):
        for change in (
            {"TransactionResult": "telFAILED_PROCESSING"},
            {"TransactionResult": "tesNOT_REAL"},
            {"AffectedNodes": "bad"},
        ):
            item = tx()
            item["meta"].update(change)
            with self.subTest(change=change):
                self.assertEqual(evaluate(page(item)).transactions[0].effect_state,
                                 "REFUSE")

    def test_unauthenticated_source_comparison_is_not_consensus(self):
        first = evaluate()
        same_provider = evaluate()
        self.assertEqual(compare_synthetic_page_sources(first, same_provider),
                         "NOT_INDEPENDENT")
        second_context = replace(SOURCE, provider="sim:provider_beta")
        second = evaluate(source=second_context)
        self.assertEqual(compare_synthetic_page_sources(first, second),
                         "MATCHING_SYNTHETIC_CLAIMS_NOT_ATTESTED")
        disagree = evaluate(page(tx(delivered="251")), source=second_context)
        self.assertEqual(compare_synthetic_page_sources(first, disagree),
                         "CONFLICT")
        disjoint = evaluate(page(tx(transaction_hash=C)), source=second_context)
        self.assertEqual(compare_synthetic_page_sources(first, disjoint),
                         "NO_SHARED_EVENT")

    def test_page_rejects_contradictory_ledger_identity_in_both_directions(self):
        for second in (
            tx(transaction_hash=C, ledger_hash="E" * 64),
            tx(transaction_hash=C, ledger_index=12),
        ):
            with self.subTest(second=second):
                actual = evaluate(page(tx(), second))
                self.assertEqual(actual.disposition, "INCONCLUSIVE")
                self.assertEqual(actual.reason, "CONTRADICTORY_LEDGER_IDENTITY")
                self.assertEqual(len(actual.transactions), 2)

    def test_disjoint_provider_claims_detect_ledger_and_position_conflicts(self):
        other_source = replace(SOURCE, provider="sim:provider_beta")
        first_entry = tx()
        first_entry["meta"]["TransactionIndex"] = 0
        first = evaluate(page(first_entry))
        occupied = tx(transaction_hash=C)
        occupied["meta"]["TransactionIndex"] = 0
        for second in (
            tx(transaction_hash=C, ledger_hash="E" * 64),
            tx(transaction_hash=C, ledger_index=12),
            occupied,
        ):
            with self.subTest(second=second):
                other = evaluate(page(second), source=other_source)
                self.assertEqual(other.disposition, "SIMULATED_PAGE_OBSERVATION")
                self.assertEqual(compare_synthetic_page_sources(first, other), "CONFLICT")
                self.assertEqual(compare_synthetic_page_sources(other, first), "CONFLICT")

    def test_shared_transaction_does_not_mask_other_anchor_conflicts(self):
        other_source = replace(SOURCE, provider="sim:provider_beta")
        common = tx()
        first_extra = tx(transaction_hash=C, ledger_hash="E" * 64, ledger_index=12)
        first_extra["meta"]["TransactionIndex"] = 1
        first = evaluate(page(common, first_extra))
        position_conflict = tx(transaction_hash="F" * 64, ledger_hash="e" * 64,
                               ledger_index=12)
        position_conflict["meta"]["TransactionIndex"] = 1
        for extra in (
            tx(transaction_hash="F" * 64, ledger_hash="D" * 64, ledger_index=12),
            position_conflict,
        ):
            with self.subTest(extra=extra):
                other = evaluate(page(common, extra), source=other_source)
                self.assertEqual(first.disposition, "SIMULATED_PAGE_OBSERVATION")
                self.assertEqual(other.disposition, "SIMULATED_PAGE_OBSERVATION")
                self.assertEqual(compare_synthetic_page_sources(first, other), "CONFLICT")

    def test_sparse_and_case_normalized_ledger_anchors_remain_compatible(self):
        other_source = replace(SOURCE, provider="sim:provider_beta")
        first_entry = tx()
        first_entry["meta"]["TransactionIndex"] = 0
        first = evaluate(page(first_entry))
        later = tx(transaction_hash=C, ledger_hash=B.lower())
        later["meta"]["TransactionIndex"] = 1
        for second in (
            later,
            tx(transaction_hash=C, ledger_hash=B.lower()),
            tx(transaction_hash=C, ledger_hash="E" * 64, ledger_index=12),
        ):
            with self.subTest(second=second):
                other = evaluate(page(second), source=other_source)
                self.assertEqual(other.disposition, "SIMULATED_PAGE_OBSERVATION")
                self.assertEqual(compare_synthetic_page_sources(first, other),
                                 "NO_SHARED_EVENT")
                self.assertEqual(evaluate(page(first_entry, second)).disposition,
                                 "SIMULATED_PAGE_OBSERVATION")

    def test_identical_hash_cannot_mask_distinct_transaction_claims(self):
        first = evaluate()
        self.assertEqual(first.disposition, "SIMULATED_PAGE_OBSERVATION")
        other_source = replace(SOURCE, provider="sim:provider_beta")
        for section, field, replacement in (
            ("tx_json", "Account", "sim:other_sender"),
            ("tx_json", "Destination", "sim:other_receiver"),
            ("meta", "AffectedNodes", [{"ModifiedNode": {"LedgerEntryType": "Offer"}}]),
        ):
            with self.subTest(section=section, field=field):
                changed = tx()
                changed[section][field] = replacement
                other = evaluate(page(changed), source=other_source)
                self.assertEqual(other.disposition, "SIMULATED_PAGE_OBSERVATION")
                self.assertEqual(
                    compare_synthetic_page_sources(first, other), "CONFLICT"
                )

    def test_semantically_identical_claims_can_have_different_json_whitespace(self):
        left_raw = raw(page())
        right_raw = json.dumps(page(), indent=2).encode("utf-8")
        left = assess_synthetic_account_tx(left_raw, SOURCE)
        right = assess_synthetic_account_tx(
            right_raw, replace(SOURCE, provider="sim:provider_beta")
        )
        self.assertNotEqual(left.raw_content_sha256, right.raw_content_sha256)
        self.assertEqual(
            compare_synthetic_page_sources(left, right),
            "MATCHING_SYNTHETIC_CLAIMS_NOT_ATTESTED",
        )

    def test_hex_case_only_is_same_synthetic_transaction_claim(self):
        """Hex digits encode one hash regardless of their letter case."""
        first = evaluate(page(tx(transaction_hash="A" * 64)))
        other_source = replace(SOURCE, provider="sim:provider_beta")
        second = evaluate(page(tx(transaction_hash="a" * 64)), source=other_source)
        self.assertEqual(first.disposition, "SIMULATED_PAGE_OBSERVATION")
        self.assertEqual(second.disposition, "SIMULATED_PAGE_OBSERVATION")
        self.assertEqual(
            compare_synthetic_page_sources(first, second),
            "MATCHING_SYNTHETIC_CLAIMS_NOT_ATTESTED",
        )

    def test_hash_hex_case_must_not_hide_conflicting_account(self):
        first = evaluate(page(tx(transaction_hash="A" * 64)))
        altered = tx(transaction_hash="a" * 64)
        altered["tx_json"]["Account"] = "sim:other_sender"
        second = evaluate(
            page(altered),
            source=replace(SOURCE, provider="sim:provider_beta"),
        )
        self.assertEqual(second.disposition, "SIMULATED_PAGE_OBSERVATION")
        self.assertEqual(compare_synthetic_page_sources(first, second), "CONFLICT")

    def test_ledger_hash_hex_case_only_does_not_create_conflict(self):
        first = evaluate(page(tx(ledger_hash="B" * 64)))
        second = evaluate(
            page(tx(ledger_hash="b" * 64)),
            source=replace(SOURCE, provider="sim:provider_beta"),
        )
        self.assertEqual(
            compare_synthetic_page_sources(first, second),
            "MATCHING_SYNTHETIC_CLAIMS_NOT_ATTESTED",
        )

    def test_embedded_transaction_hash_case_is_consistent(self):
        first_entry = tx(transaction_hash="A" * 64)
        first_entry["tx_json"]["hash"] = "a" * 64
        second_entry = tx(transaction_hash="a" * 64)
        second_entry["tx_json"]["hash"] = "A" * 64
        first = evaluate(page(first_entry))
        second = evaluate(
            page(second_entry),
            source=replace(SOURCE, provider="sim:provider_beta"),
        )
        self.assertEqual(first.disposition, "SIMULATED_PAGE_OBSERVATION")
        self.assertEqual(second.disposition, "SIMULATED_PAGE_OBSERVATION")
        self.assertEqual(
            compare_synthetic_page_sources(first, second),
            "MATCHING_SYNTHETIC_CLAIMS_NOT_ATTESTED",
        )

    def test_forged_page_with_missing_ledger_hash_does_not_raise(self):
        first = evaluate()
        malformed = replace(
            first,
            transactions=(replace(first.transactions[0], ledger_hash=None),),
        )
        second = evaluate(source=replace(SOURCE, provider="sim:provider_beta"))
        self.assertEqual(compare_synthetic_page_sources(malformed, second), "CONFLICT")

    def test_case_variant_same_page_hashes_cannot_evade_duplicate_check(self):
        duplicate = evaluate(page(
            tx(transaction_hash="A" * 64),
            tx(transaction_hash="a" * 64),
        ))
        self.assertEqual(duplicate.disposition, "INCONCLUSIVE")
        self.assertEqual(duplicate.reason, "DUPLICATED_TRANSACTION_ANCHOR")

    def test_duplicated_hash_in_one_page_is_not_silently_overwritten(self):
        duplicated = evaluate(page(tx(), tx(delivered="251")))
        self.assertEqual(duplicated.disposition, "INCONCLUSIVE")
        self.assertEqual(duplicated.reason, "DUPLICATED_TRANSACTION_ANCHOR")
        self.assertEqual(len(duplicated.transactions), 2)

    def test_nonfiction_account_inside_synthetic_transaction_is_refused(self):
        item = tx()
        item["tx_json"]["Account"] = "rFictionalButNotSimulatedAccount"
        self.assertEqual(evaluate(page(item)).transactions[0].effect_state,
                         "REFUSE")
        item = tx()
        item["tx_json"]["Destination"] = "rFictionalButNotSimulatedAccount"
        self.assertEqual(evaluate(page(item)).transactions[0].effect_state,
                         "REFUSE")

    def test_same_provider_conflicting_responses_still_report_conflict(self):
        first = evaluate()
        conflicting = evaluate(page(tx(delivered="251")))
        self.assertEqual(compare_synthetic_page_sources(first, conflicting),
                         "CONFLICT")

    def test_only_stdlib_imports_and_no_network_or_signer_in_adapter(self):
        import ast
        from pathlib import Path
        src = (Path(__file__).resolve().parents[1] /
               "hyperfabric_public" / "xrpl_offline_rpc_adapter.py").read_text("utf-8")
        tree = ast.parse(src)
        modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.update(v.name.split(".")[0] for v in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                modules.add(node.module.split(".")[0])
        self.assertTrue(modules.isdisjoint(
            {"requests", "urllib", "socket", "subprocess", "http", "ssl", "os"}
        ))


class SyntheticSequenceTests(unittest.TestCase):
    def exchange(self, response, *, source=SOURCE, **changes):
        request = {
            "command": "account_tx", "account": source.account,
            "ledger_index_min": 10, "ledger_index_max": 12,
            "forward": True, "binary": False, "api_version": 2,
        }
        request.update(changes)
        return SyntheticPageExchange(source, raw(request), raw(response))

    def test_linked_pages_preserve_exact_digests_and_claim_ceiling(self):
        marker = {"ledger": 11, "seq": 0}
        first = self.exchange(page(tx(), marker=marker))
        second = self.exchange(page(tx(transaction_hash=C)), marker={"seq": 0, "ledger": 11})
        result = assess_synthetic_account_tx_sequence((first, second))
        self.assertEqual(result.disposition, "CONSISTENT_SYNTHETIC_SEQUENCE")
        self.assertEqual(result.reason, "CLAIMED_PAGE_END_NOT_HISTORY_PROOF")
        self.assertEqual(result.request_sha256s, tuple(
            sha256(x.request_bytes).hexdigest().upper() for x in (first, second)))
        self.assertEqual(tuple(x.raw_content_sha256 for x in result.pages), tuple(
            sha256(x.response_bytes).hexdigest().upper() for x in (first, second)))

    def test_wrong_missing_repeated_and_unfinished_markers(self):
        first = self.exchange(page(tx(), marker="next"))
        for second, reason in (
            (self.exchange(page(tx(transaction_hash=C))), "CONTINUATION_MARKER_MISMATCH"),
            (self.exchange(page(tx(transaction_hash=C)), marker="wrong"), "CONTINUATION_MARKER_MISMATCH"),
            (self.exchange(page(tx(transaction_hash=C), marker="next"), marker="next"), "CONTINUATION_MARKER_REPEATED"),
        ):
            with self.subTest(reason=reason):
                self.assertEqual(assess_synthetic_account_tx_sequence((first, second)).reason, reason)
        self.assertEqual(assess_synthetic_account_tx_sequence((first,)).reason,
                         "CONTINUATION_OUTSTANDING")
        orphan = self.exchange(page(tx()), marker="next")
        self.assertEqual(assess_synthetic_account_tx_sequence((orphan,)).reason,
                         "CONTINUATION_MARKER_MISMATCH")

    def test_fixed_query_and_range_are_not_interchangeable(self):
        first = self.exchange(page(tx(), marker="next"))
        for kwargs in ({"forward": False}, {"ledger_index_max": 13},
                       {"source": replace(SOURCE, provider="sim:provider_beta")}):
            second = self.exchange(page(tx(transaction_hash=C)), marker="next", **kwargs)
            self.assertEqual(assess_synthetic_account_tx_sequence((first, second)).reason,
                             "REQUEST_PROFILE_CHANGED")
        narrowed = page(tx(transaction_hash=C))
        narrowed["result"]["ledger_index_min"] = 11
        second = self.exchange(narrowed, marker="next")
        self.assertEqual(assess_synthetic_account_tx_sequence((first, second)).reason,
                         "REPORTED_RANGE_NOT_PINNED")

    def test_cross_page_replay_and_ledger_contradiction(self):
        first = self.exchange(page(tx(), marker="next"))
        for entry, reason in (
            (tx(), "REPEATED_TRANSACTION_ACROSS_PAGES"),
            (tx(transaction_hash=C, ledger_hash="E" * 64), "CONTRADICTORY_LEDGER_ANCHORS_ACROSS_PAGES"),
        ):
            second = self.exchange(page(entry), marker="next")
            self.assertEqual(assess_synthetic_account_tx_sequence((first, second)).reason, reason)

    def test_page_order_not_internal_array_order(self):
        early = tx(transaction_hash=C, ledger_hash="E" * 64, ledger_index=10)
        late = tx(transaction_hash="F" * 64, ledger_hash="D" * 64, ledger_index=12)
        first = self.exchange(page(late, early, marker="next"))
        second = self.exchange(page(tx()), marker="next")
        self.assertEqual(assess_synthetic_account_tx_sequence((first, second)).reason,
                         "PAGE_LEDGER_ORDER_CONTRADICTION")
        first = self.exchange(page(late, marker="next"), forward=False)
        second = self.exchange(page(early), marker="next", forward=False)
        self.assertEqual(assess_synthetic_account_tx_sequence((first, second)).disposition,
                         "CONSISTENT_SYNTHETIC_SEQUENCE")

    def test_invalid_profile_capacity_explicit_null_and_provider_failure(self):
        first = self.exchange(page(tx(), marker="next"))
        for changes in ({"binary": True}, {"api_version": True}, {"ledger_index_min": -1},
                        {"tx_type": "Payment"}, {"marker": None}):
            with self.subTest(changes=changes):
                invalid = self.exchange(page(tx()), **changes)
                self.assertEqual(assess_synthetic_account_tx_sequence((invalid,)).disposition, "REFUSE")
        self.assertEqual(assess_synthetic_account_tx_sequence((first,) * (MAX_SEQUENCE_PAGES + 1)).disposition,
                         "REFUSE")
        failure = self.exchange({"result": {"error": "tooBusy"}}, marker="next")
        self.assertEqual(assess_synthetic_account_tx_sequence((first, failure)).reason,
                         "PAGE_NOT_QUALIFIED")
        terminal = self.exchange(page(tx()))
        self.assertEqual(assess_synthetic_account_tx_sequence((terminal, terminal)).reason,
                         "EXCHANGE_AFTER_PAGE_END")

    def test_ledger_index_domain_in_request_response_and_comparison(self):
        last = MAX_LEDGER_INDEX
        at_limit = page(tx(ledger_index=last))
        at_limit["result"].update(ledger_index_min=last, ledger_index_max=last)
        good = self.exchange(at_limit, ledger_index_min=last, ledger_index_max=last)
        self.assertEqual(assess_synthetic_account_tx_sequence((good,)).disposition,
                         "CONSISTENT_SYNTHETIC_SEQUENCE")
        for index in (0, -1, last + 1, 10**50):
            with self.subTest(index=index):
                outside = page(tx(ledger_index=index))
                outside["result"].update(ledger_index_min=index, ledger_index_max=index)
                self.assertEqual(evaluate(outside).disposition, "REFUSE")
        bad_request = self.exchange(page(tx()), ledger_index_max=last + 1)
        self.assertEqual(assess_synthetic_account_tx_sequence((bad_request,)).reason,
                         "INVALID_FIXED_REQUEST_PROFILE")
        outside = page(tx(ledger_index=last + 1))
        outside["result"].update(ledger_index_min=last + 1, ledger_index_max=last + 1)
        bad_response = self.exchange(outside, ledger_index_min=last + 1, ledger_index_max=last + 1)
        self.assertEqual(assess_synthetic_account_tx_sequence((bad_response,)).reason,
                         "PAGE_NOT_QUALIFIED")
        observed = evaluate(page(tx()))
        forged = replace(observed, transactions=(
            replace(observed.transactions[0], ledger_index=last + 1),))
        self.assertEqual(compare_synthetic_page_sources(forged, forged), "CONFLICT")

    def test_empty_intermediate_page_cannot_reset_ledger_order(self):
        late = tx(ledger_hash="E" * 64, ledger_index=12)
        early = tx(transaction_hash=C, ledger_hash="D" * 64, ledger_index=10)
        first = self.exchange(page(late, marker="one"))
        empty = page(marker="two")
        empty["result"]["transactions"] = []
        middle = self.exchange(empty, marker="one")
        last = self.exchange(page(early), marker="two")
        self.assertEqual(assess_synthetic_account_tx_sequence((first, middle, last)).reason,
                         "PAGE_LEDGER_ORDER_CONTRADICTION")

    def test_opaque_marker_type_and_multi_step_cycle(self):
        first = self.exchange(page(tx(), marker={"cursor": True}))
        second = self.exchange(page(tx(transaction_hash=C)), marker={"cursor": 1})
        self.assertEqual(assess_synthetic_account_tx_sequence((first, second)).reason,
                         "CONTINUATION_MARKER_MISMATCH")
        first = self.exchange(page(tx(), marker="one"))
        middle = self.exchange(page(tx(transaction_hash=C), marker="two"), marker="one")
        last = self.exchange(page(tx(transaction_hash="E" * 64), marker="one"), marker="two")
        self.assertEqual(assess_synthetic_account_tx_sequence((first, middle, last)).reason,
                         "CONTINUATION_MARKER_REPEATED")

    def test_fractional_marker_values_abstain_instead_of_rounding(self):
        first = self.exchange(page(tx(), marker={"cursor": 0.1}))
        self.assertEqual(assess_synthetic_account_tx_sequence((first,)).disposition, "REFUSE")


if __name__ == "__main__":
    unittest.main()
