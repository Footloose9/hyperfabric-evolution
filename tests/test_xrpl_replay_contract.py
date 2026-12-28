"""Synthetic replay-contract tests; no network, wallet or private data."""
import unittest

from hyperfabric_public.identity import AssetIdentity
from hyperfabric_public.xrpl_replay_contract import (
    AssetAmount,
    BatchRoles,
    OfferDisposition,
    OfferObservation,
    ReplayCandidate,
    ReplayStatus,
    SourceReceipt,
    VenueDelta,
    classify_offer,
    qualify_replay,
)


class ReplayContractTests(unittest.TestCase):
    def setUp(self):
        self.issuer_a = "r" + "a" * 24
        self.issuer_b = "r" + "b" * 24
        self.usd_a = AssetIdentity.issued("USD", self.issuer_a)
        self.usd_b = AssetIdentity.issued("USD", self.issuer_b)
        self.xrp = AssetIdentity.xrp()
        self.roles = BatchRoles(
            outer_account="sim:outer",
            sponsor="sim:sponsor",
            batch_signer="sim:signer",
            inner_executor="sim:executor",
            raw_account="sim:raw",
        )

    def candidate(self, *, complete=True, ledger=100, tx="sim:tx-a"):
        receipt = SourceReceipt(
            source="sim:source",
            network="xrpl",
            validated_ledger=ledger,
            transaction_index=7,
            complete=complete,
        )
        return ReplayCandidate(
            transaction_hash=tx,
            receipt=receipt,
            assets=(self.usd_a, self.xrp),
            roles=self.roles,
            delivered=(
                AssetAmount(self.usd_a, "2.5"),
                AssetAmount(self.xrp, "10"),
            ),
            venue_deltas=(
                VenueDelta("sim:amm", self.usd_a, "-2.5", tx),
                VenueDelta("sim:amm", self.xrp, "10", tx),
            ),
        )

    def test_exact_issuer_identity_is_required(self):
        self.assertNotEqual(self.usd_a, self.usd_b)
        result = qualify_replay(
            [self.candidate()],
            expected_assets=(self.usd_b, self.xrp),
            target_ledger=100,
        )
        self.assertEqual(result.status, ReplayStatus.REJECTED)

    def test_positive_fixed_ledger_replay_is_deterministic(self):
        result = qualify_replay(
            [self.candidate()],
            expected_assets=(self.usd_a, self.xrp),
            target_ledger=100,
        )
        self.assertEqual(result.status, ReplayStatus.REPLAYABLE)
        self.assertEqual(result.delivered_by_asset, (
            (self.usd_a.key, "2.5"),
            (self.xrp.key, "10"),
        ))
        self.assertEqual(result.venue_delta_by_key, (
            ("sim:amm", self.usd_a.key, "-2.5"),
            ("sim:amm", self.xrp.key, "10"),
        ))

    def test_venue_delta_must_belong_to_candidate_transaction(self):
        receipt = SourceReceipt(
            source="sim:source",
            network="xrpl",
            validated_ledger=100,
            transaction_index=7,
            complete=True,
        )
        with self.assertRaisesRegex(ValueError, "belong to candidate transaction"):
            ReplayCandidate(
                transaction_hash="sim:tx-a",
                receipt=receipt,
                assets=(self.usd_a, self.xrp),
                roles=self.roles,
                delivered=(
                    AssetAmount(self.usd_a, "2.5"),
                    AssetAmount(self.xrp, "10"),
                ),
                venue_deltas=(
                    VenueDelta("sim:amm", self.usd_a, "-2.5", "sim:other-tx"),
                    VenueDelta("sim:amm", self.xrp, "10", "sim:other-tx"),
                ),
            )

    def test_incomplete_source_is_evidence_gap(self):
        result = qualify_replay(
            [self.candidate(complete=False)],
            expected_assets=(self.usd_a, self.xrp),
        )
        self.assertEqual(result.status, ReplayStatus.EVIDENCE_GAP)
        self.assertIn("incomplete", result.reasons[0])

    def test_duplicate_transaction_cannot_be_counted_twice(self):
        result = qualify_replay(
            [self.candidate(), self.candidate()],
            expected_assets=(self.usd_a, self.xrp),
        )
        self.assertEqual(result.status, ReplayStatus.REJECTED)
        self.assertIn("duplicate transaction", result.reasons[0])

    def test_mixed_validated_ledgers_are_rejected(self):
        result = qualify_replay(
            [self.candidate(), self.candidate(ledger=101, tx="sim:tx-b")],
            expected_assets=(self.usd_a, self.xrp),
        )
        self.assertEqual(result.status, ReplayStatus.REJECTED)
        self.assertIn("mixed validated ledgers", result.reasons[0])

    def test_roles_remain_typed(self):
        self.assertEqual(
            [label for label, _ in self.roles.ordered_roles],
            ["outer_account", "sponsor", "batch_signer", "inner_executor", "raw_account"],
        )

    def test_deleted_offer_without_fill_proof_is_unknown(self):
        result = classify_offer(OfferObservation(deleted=True, source_complete=True))
        self.assertEqual(result, OfferDisposition.UNKNOWN_DELETION)

    def test_cancelled_offer_is_not_a_fill(self):
        result = classify_offer(OfferObservation(
            deleted=True,
            source_complete=True,
            explicit_disposition="cancelled",
        ))
        self.assertEqual(result, OfferDisposition.CANCELLED)

    def test_partial_source_never_promotes_deleted_offer(self):
        result = classify_offer(OfferObservation(
            deleted=True,
            source_complete=False,
            delivered_amount="1",
            fill_balance_delta_proven=True,
        ))
        self.assertEqual(result, OfferDisposition.EVIDENCE_GAP)

    def test_fill_requires_balance_delta(self):
        result = classify_offer(OfferObservation(
            deleted=True,
            source_complete=True,
            delivered_amount="1",
            fill_balance_delta_proven=False,
        ))
        self.assertEqual(result, OfferDisposition.UNKNOWN_DELETION)


if __name__ == "__main__":
    unittest.main()
