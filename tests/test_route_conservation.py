"""Deterministic tests for same-asset route conservation."""

import unittest

from hyperfabric_public.cross_chain_asset import AssetIdentity
from hyperfabric_public.route_conservation import (
    AssetAmount,
    ConservationLeg,
    ConservationRegister,
)


XAH = AssetIdentity("xahau:synthetic", "native", "XAH")
EVR = AssetIdentity(
    "xahau:synthetic", "issued", "EVR", issuer_or_contract="sim:evr_issuer"
)


class RouteConservationTests(unittest.TestCase):
    def amount(self, asset, value):
        return AssetAmount(asset, value)

    def test_pass_with_explicit_fee(self):
        leg = ConservationLeg(
            "sim:bridge_leg",
            self.amount(XAH, "100"),
            self.amount(XAH, "99.5"),
            self.amount(XAH, "0.5"),
        )
        result = leg.evaluate()
        self.assertEqual(result.status, "PASS")
        self.assertEqual(result.delta, "0")

    def test_pass_without_fee(self):
        result = ConservationLeg(
            "sim:identity_leg",
            self.amount(EVR, "12.25"),
            self.amount(EVR, "12.25"),
        ).evaluate()
        self.assertEqual(result.status, "PASS")
        self.assertEqual(result.output_plus_fee, "12.25")

    def test_mismatch_is_visible(self):
        result = ConservationLeg(
            "sim:mismatch",
            self.amount(XAH, "100"),
            self.amount(XAH, "99"),
        ).evaluate()
        self.assertEqual(result.status, "MISMATCH")
        self.assertEqual(result.delta, "1")

    def test_different_asset_identity_is_refused(self):
        with self.assertRaisesRegex(ValueError, "exact asset identity"):
            ConservationLeg(
                "sim:wrong_asset",
                self.amount(XAH, "10"),
                self.amount(EVR, "10"),
            )

    def test_fee_asset_must_match(self):
        with self.assertRaisesRegex(ValueError, "fee asset"):
            ConservationLeg(
                "sim:wrong_fee",
                self.amount(XAH, "10"),
                self.amount(XAH, "9"),
                self.amount(EVR, "1"),
            )

    def test_incomplete_or_unfinalized_is_inconclusive(self):
        partial = ConservationLeg(
            "sim:partial",
            self.amount(XAH, "10"),
            self.amount(XAH, "10"),
            source_completeness="PARTIAL",
        )
        reorged = ConservationLeg(
            "sim:reorged",
            self.amount(XAH, "10"),
            self.amount(XAH, "10"),
            target_finality="REORGED",
        )
        self.assertEqual(partial.evaluate().status, "INCONCLUSIVE")
        self.assertEqual(reorged.evaluate().status, "INCONCLUSIVE")

    def test_decimal_strings_are_exact_and_bounded(self):
        item = AssetAmount(XAH, "001") if False else AssetAmount(XAH, "1.2500")
        self.assertEqual(item.amount, "1.2500")
        with self.assertRaises(ValueError):
            AssetAmount(XAH, "1e-3")
        with self.assertRaises(ValueError):
            AssetAmount(XAH, "-1")
        with self.assertRaises(ValueError):
            AssetAmount(XAH, "1." + "0" * 31)

    def test_register_retains_all_results(self):
        register = ConservationRegister([
            ConservationLeg("sim:a", self.amount(XAH, "2"), self.amount(XAH, "2")),
            ConservationLeg("sim:b", self.amount(XAH, "3"), self.amount(XAH, "2")),
        ])
        results = register.results()
        self.assertEqual([item.status for item in results], ["PASS", "MISMATCH"])
        self.assertFalse(register.all_passed)
        with self.assertRaises(ValueError):
            register.add(ConservationLeg("sim:a", self.amount(XAH, "1"), self.amount(XAH, "1")))

    def test_conversion_requires_a_separate_contract(self):
        with self.assertRaisesRegex(ValueError, "exact asset identity"):
            ConservationLeg(
                "sim:xah_to_xrp",
                self.amount(XAH, "100"),
                self.amount(AssetIdentity("xrpl:synthetic", "native", "XRP"), "100"),
            )


if __name__ == "__main__":
    unittest.main()
