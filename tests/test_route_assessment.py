"""Tests for integrated synthetic route assessment composition."""

import unittest

from hyperfabric_public.cross_chain_asset import AssetIdentity
from hyperfabric_public.cross_chain_route import CrossChainRoute, RouteEndpoint, RouteLeg
from hyperfabric_public.route_assessment import assess_route
from hyperfabric_public.route_conservation import (
    AssetAmount,
    ConservationLeg,
    ConservationRegister,
)
from hyperfabric_public.route_conversion import (
    ConversionAssertion,
    ConversionRegister,
    ServiceReceipt,
)


XAH = AssetIdentity("xahau:synthetic", "native", "XAH")
XRP = AssetIdentity("xrpl:synthetic", "native", "XRP")
SOL = AssetIdentity("solana:synthetic", "native", "SOL")


class RouteAssessmentTests(unittest.TestCase):
    def setUp(self):
        endpoints = [
            RouteEndpoint("sim:xahau_collector", "xahau:synthetic", "account"),
            RouteEndpoint("sim:xah_teleport", "service:xah-teleport:synthetic", "service"),
            RouteEndpoint("sim:xrpl_settlement", "xrpl:synthetic", "account"),
            RouteEndpoint("sim:near_intents", "service:near-intents:synthetic", "service"),
            RouteEndpoint("sim:solana_destination", "solana:synthetic", "account"),
        ]
        legs = [
            RouteLeg(
                "sim:deposit",
                "sim:xahau_collector",
                "sim:xah_teleport",
                "bridge_transfer",
                "OBSERVED",
                "DIRECT",
                "FINALIZED",
                "FINALIZED",
                "COMPLETE",
                "COMPLETE",
            ),
            RouteLeg(
                "sim:bridge_settlement",
                "sim:xah_teleport",
                "sim:xrpl_settlement",
                "bridge_transfer",
                "OBSERVED",
                "DIRECT",
                "FINALIZED",
                "FINALIZED",
                "COMPLETE",
                "COMPLETE",
            ),
            RouteLeg(
                "sim:intent_order",
                "sim:xrpl_settlement",
                "sim:near_intents",
                "intent_order",
                "DERIVED",
                "SERVICE_RECEIPT",
                "FINALIZED",
                "FINALIZED",
                "COMPLETE",
                "COMPLETE",
                ("sim:xrpl_payment",),
            ),
            RouteLeg(
                "sim:solver_settlement",
                "sim:near_intents",
                "sim:solana_destination",
                "solver_settlement",
                "DERIVED",
                "SERVICE_RECEIPT",
                "FINALIZED",
                "FINALIZED",
                "COMPLETE",
                "COMPLETE",
                ("sim:intent_order",),
            ),
        ]
        self.route = CrossChainRoute(endpoints, legs)
        self.path = (
            "sim:deposit",
            "sim:bridge_settlement",
            "sim:intent_order",
            "sim:solver_settlement",
        )
        self.conservation = ConservationRegister([
            ConservationLeg(
                "sim:xah_deposit",
                AssetAmount(XAH, "100"),
                AssetAmount(XAH, "99.9"),
                AssetAmount(XAH, "0.1"),
            ),
            ConservationLeg(
                "sim:xah_settlement",
                AssetAmount(XAH, "99.9"),
                AssetAmount(XAH, "99.9"),
            ),
        ])
        receipt = ServiceReceipt(
            "sim:near_receipt",
            "service:near-intents:synthetic",
            "sim:near_order",
            AssetAmount(XRP, "32199.40"),
            AssetAmount(SOL, "411.02"),
            "SETTLED",
        )
        conversion = ConversionAssertion(
            "sim:xrp_to_sol",
            AssetAmount(XRP, "32199.40"),
            AssetAmount(SOL, "411.02"),
            "intent_swap",
            "DERIVED",
            "SERVICE_RECEIPT",
            "sim:near_receipt",
            ("sim:xrpl_payment",),
        )
        self.conversions = ConversionRegister([receipt], [conversion])

    def test_composes_domains_components_and_synthetic_status(self):
        assessment = assess_route(
            self.route,
            self.path,
            conservation=self.conservation,
            conservation_keys=("sim:xah_deposit", "sim:xah_settlement"),
            conversions=self.conversions,
            conversion_keys=("sim:xrp_to_sol",),
        )
        self.assertEqual(
            assessment.domains,
            (
                "xahau:synthetic",
                "service:xah-teleport:synthetic",
                "xrpl:synthetic",
                "service:near-intents:synthetic",
                "solana:synthetic",
            ),
        )
        self.assertEqual(
            assessment.route_legs,
            (
                ("sim:deposit", "OBSERVED_SYNTHETIC_ONLY"),
                ("sim:bridge_settlement", "OBSERVED_SYNTHETIC_ONLY"),
                ("sim:intent_order", "DERIVED_SYNTHETIC_ONLY"),
                ("sim:solver_settlement", "DERIVED_SYNTHETIC_ONLY"),
            ),
        )
        self.assertEqual(
            tuple(item.status for item in assessment.conservation),
            ("PASS", "PASS"),
        )
        self.assertEqual(
            assessment.conversions,
            (("sim:xrp_to_sol", "CONVERSION_DERIVED_SYNTHETIC_ONLY"),),
        )
        self.assertEqual(assessment.status, "PASS_SYNTHETIC_ONLY")

    def test_pending_receipt_is_not_a_pass(self):
        pending = ServiceReceipt(
            "sim:near_receipt",
            "service:near-intents:synthetic",
            "sim:near_order",
            AssetAmount(XRP, "32199.40"),
            AssetAmount(SOL, "411.02"),
            "PENDING",
        )
        conversion = ConversionRegister(
            [pending],
            [ConversionAssertion(
                "sim:xrp_to_sol",
                AssetAmount(XRP, "32199.40"),
                AssetAmount(SOL, "411.02"),
                "intent_swap",
                "DERIVED",
                "SERVICE_RECEIPT",
                "sim:near_receipt",
                ("sim:xrpl_payment",),
            )],
        )
        assessment = assess_route(
            self.route,
            self.path,
            conservation=self.conservation,
            conservation_keys=("sim:xah_deposit",),
            conversions=conversion,
            conversion_keys=("sim:xrp_to_sol",),
        )
        self.assertEqual(assessment.status, "MISMATCH")
        self.assertEqual(assessment.conversions, (("sim:xrp_to_sol", "RECEIPT_MISMATCH"),))

    def test_hypothesis_or_unknown_state_is_inconclusive(self):
        route = CrossChainRoute(
            self.route.endpoints.values(),
            [
                self.route.legs["sim:deposit"],
                self.route.legs["sim:bridge_settlement"],
                RouteLeg(
                    "sim:intent_order_hypothesis",
                    "sim:xrpl_settlement",
                    "sim:near_intents",
                    "intent_order",
                    "HYPOTHESIS",
                    "HYPOTHESIS_ONLY",
                    "UNKNOWN",
                    "UNKNOWN",
                    "UNKNOWN",
                    "UNKNOWN",
                    ("sim:xrpl_payment",),
                ),
                self.route.legs["sim:solver_settlement"],
            ],
        )
        assessment = assess_route(
            route,
            ("sim:deposit", "sim:bridge_settlement", "sim:intent_order_hypothesis", "sim:solver_settlement"),
            conservation=self.conservation,
            conservation_keys=("sim:xah_deposit",),
            conversions=self.conversions,
            conversion_keys=(),
        )
        self.assertEqual(assessment.status, "INCONCLUSIVE")

    def test_selected_component_keys_must_exist(self):
        with self.assertRaisesRegex(ValueError, "unknown conservation key"):
            assess_route(
                self.route,
                self.path,
                conservation=self.conservation,
                conservation_keys=("sim:missing",),
                conversions=self.conversions,
            )
        with self.assertRaisesRegex(ValueError, "unknown conversion key"):
            assess_route(
                self.route,
                self.path,
                conservation=self.conservation,
                conversions=self.conversions,
                conversion_keys=("sim:missing",),
            )


if __name__ == "__main__":
    unittest.main()
