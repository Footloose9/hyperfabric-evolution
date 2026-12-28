"""End-to-end synthetic dogfood for the Evernode-style cross-chain route."""

import unittest

from hyperfabric_public.cross_chain_asset import AssetIdentity
from hyperfabric_public.cross_chain_route import (
    CrossChainRoute,
    RouteEndpoint,
    RouteLeg,
)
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
EVR = AssetIdentity(
    "xahau:synthetic", "issued", "EVR", issuer_or_contract="sim:evr_issuer"
)
XRP = AssetIdentity("xrpl:synthetic", "native", "XRP")
SOL = AssetIdentity("solana:synthetic", "native", "SOL")


class EvernodeRouteDogfoodTests(unittest.TestCase):
    def setUp(self):
        self.endpoints = [
            RouteEndpoint("sim:xahau_collector", "xahau:synthetic", "account"),
            RouteEndpoint("sim:xah_teleport", "service:xah-teleport:synthetic", "service"),
            RouteEndpoint("sim:xrpl_settlement", "xrpl:synthetic", "account"),
            RouteEndpoint("sim:near_intents", "service:near-intents:synthetic", "service"),
            RouteEndpoint("sim:solana_destination", "solana:synthetic", "account"),
        ]
        self.route_legs = [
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

    def test_route_path_preserves_all_domains(self):
        route = CrossChainRoute(self.endpoints, self.route_legs)
        self.assertEqual(
            route.domains_for_path((
                "sim:deposit",
                "sim:bridge_settlement",
                "sim:intent_order",
                "sim:solver_settlement",
            )),
            (
                "xahau:synthetic",
                "service:xah-teleport:synthetic",
                "xrpl:synthetic",
                "service:near-intents:synthetic",
                "solana:synthetic",
            ),
        )

    def test_same_asset_bridge_legs_conserve(self):
        register = ConservationRegister([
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
        self.assertTrue(register.all_passed)
        self.assertNotEqual(XAH.key, EVR.key)

    def test_xrp_to_sol_conversion_requires_and_accepts_receipt(self):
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
        register = ConversionRegister([receipt], [conversion])
        self.assertEqual(
            register.assessments(),
            (("sim:xrp_to_sol", "CONVERSION_DERIVED_SYNTHETIC_ONLY"),),
        )

    def test_direct_claim_and_pending_receipt_remain_distinct(self):
        conversion = ConversionAssertion(
            "sim:unbound_conversion",
            AssetAmount(XRP, "32199.40"),
            AssetAmount(SOL, "411.02"),
            "intent_swap",
            "OBSERVED",
            "DIRECT",
        )
        self.assertEqual(conversion.evaluate(), "CONVERSION_OBSERVED_SYNTHETIC_ONLY")

        pending = ServiceReceipt(
            "sim:pending_receipt",
            "service:near-intents:synthetic",
            "sim:pending_order",
            AssetAmount(XRP, "32199.40"),
            AssetAmount(SOL, "411.02"),
            "PENDING",
        )
        bound = ConversionAssertion(
            "sim:pending_conversion",
            AssetAmount(XRP, "32199.40"),
            AssetAmount(SOL, "411.02"),
            "intent_swap",
            "DERIVED",
            "SERVICE_RECEIPT",
            "sim:pending_receipt",
            ("sim:xrpl_payment",),
        )
        self.assertEqual(bound.evaluate(pending), "RECEIPT_MISMATCH")

    def test_route_cannot_be_reordered_or_cross_asset_conserved(self):
        route = CrossChainRoute(self.endpoints, self.route_legs)
        with self.assertRaisesRegex(ValueError, "not contiguous"):
            route.ordered_path(("sim:deposit", "sim:solver_settlement"))
        with self.assertRaisesRegex(ValueError, "exact asset identity"):
            ConservationLeg(
                "sim:xah_to_xrp",
                AssetAmount(XAH, "100"),
                AssetAmount(XRP, "100"),
            )


if __name__ == "__main__":
    unittest.main()
