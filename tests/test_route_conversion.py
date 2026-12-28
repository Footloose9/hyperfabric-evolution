"""Deterministic tests for conversion assertions and service receipts."""

import unittest

from hyperfabric_public.cross_chain_asset import AssetIdentity
from hyperfabric_public.route_conservation import AssetAmount
from hyperfabric_public.route_conversion import (
    ConversionAssertion,
    ConversionRegister,
    ServiceReceipt,
)


XAH = AssetIdentity("xahau:synthetic", "native", "XAH")
XRP = AssetIdentity("xrpl:synthetic", "native", "XRP")
SOL = AssetIdentity("solana:synthetic", "native", "SOL")


class RouteConversionTests(unittest.TestCase):
    def amount(self, asset, value):
        return AssetAmount(asset, value)

    def receipt(self, status="SETTLED"):
        return ServiceReceipt(
            "sim:receipt",
            "service:near-intents:synthetic",
            "sim:order",
            self.amount(XRP, "32199.40"),
            self.amount(SOL, "411.02"),
            status,
        )

    def conversion(self, **changes):
        fields = dict(
            key="sim:conversion",
            source=self.amount(XRP, "32199.40"),
            destination=self.amount(SOL, "411.02"),
            mechanism="intent_swap",
            claim_class="DERIVED",
            link_type="SERVICE_RECEIPT",
            receipt_key="sim:receipt",
            basis=("sim:xrpl_payment",),
        )
        fields.update(changes)
        return ConversionAssertion(**fields)

    def test_settled_receipt_binds_exact_assets_and_amounts(self):
        assertion = self.conversion()
        self.assertEqual(assertion.evaluate(self.receipt()), "CONVERSION_DERIVED_SYNTHETIC_ONLY")
        self.assertEqual(assertion.effective_rate, "0.01276483412734398777616974229")

    def test_missing_receipt_is_inconclusive(self):
        self.assertEqual(self.conversion().evaluate(), "INCONCLUSIVE")

    def test_pending_or_mismatched_receipt_is_not_settled(self):
        self.assertEqual(self.conversion().evaluate(self.receipt("PENDING")), "RECEIPT_MISMATCH")
        wrong_amount = ServiceReceipt(
            "sim:receipt",
            "service:near-intents:synthetic",
            "sim:order",
            self.amount(XRP, "1"),
            self.amount(SOL, "411.02"),
            "SETTLED",
        )
        self.assertEqual(self.conversion().evaluate(wrong_amount), "RECEIPT_MISMATCH")

    def test_same_asset_conversion_is_refused(self):
        with self.assertRaisesRegex(ValueError, "conservation"):
            ConversionAssertion(
                "sim:same",
                self.amount(XAH, "100"),
                self.amount(XAH, "99"),
                "dex_trade",
                "OBSERVED",
                "DIRECT",
            )

    def test_correlation_is_not_a_swap_finding(self):
        item = self.conversion(
            claim_class="DERIVED",
            link_type="CORRELATED",
            receipt_key=None,
        )
        self.assertEqual(item.evaluate(), "CORRELATION_ONLY")

    def test_hypothesis_requires_hypothesis_link(self):
        with self.assertRaisesRegex(ValueError, "HYPOTHESIS_ONLY"):
            self.conversion(
                claim_class="HYPOTHESIS",
                link_type="CORRELATED",
                receipt_key=None,
            )

    def test_service_receipt_requires_explicit_binding(self):
        with self.assertRaisesRegex(ValueError, "requires a receipt"):
            self.conversion(receipt_key=None)
        with self.assertRaisesRegex(ValueError, "missing receipt"):
            ConversionRegister().add_conversion(self.conversion())

    def test_register_retains_assessments(self):
        register = ConversionRegister([self.receipt()], [self.conversion()])
        self.assertEqual(
            register.assessments(),
            (("sim:conversion", "CONVERSION_DERIVED_SYNTHETIC_ONLY"),),
        )
        with self.assertRaises(ValueError):
            register.add_receipt(self.receipt())

    def test_receipt_cannot_claim_same_asset(self):
        with self.assertRaisesRegex(ValueError, "different asset"):
            ServiceReceipt(
                "sim:same_receipt",
                "service:bridge:synthetic",
                "sim:order2",
                self.amount(XAH, "10"),
                self.amount(XAH, "10"),
                "SETTLED",
            )


if __name__ == "__main__":
    unittest.main()
