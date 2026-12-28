"""Deterministic synthetic tests for the typed cross-chain route contract."""

import unittest

from hyperfabric_public.cross_chain_route import (
    CrossChainRoute,
    RouteEndpoint,
    RouteLeg,
)


def leg(key, source, target, edge_type, *, claim="OBSERVED", link="DIRECT",
        source_finality="FINALIZED", target_finality="FINALIZED",
        source_completeness="COMPLETE", target_completeness="COMPLETE",
        basis=()):
    return RouteLeg(
        key, source, target, edge_type, claim, link,
        source_finality, target_finality,
        source_completeness, target_completeness, basis,
    )


class CrossChainRouteTests(unittest.TestCase):
    def setUp(self):
        self.endpoints = [
            RouteEndpoint("sim:xahau_account", "xahau:synthetic", "account"),
            RouteEndpoint("sim:teleport", "service:xah-teleport:synthetic", "service"),
            RouteEndpoint("sim:xrpl_settlement", "xrpl:synthetic", "account"),
            RouteEndpoint("sim:near_order", "service:near-intents:synthetic", "service"),
            RouteEndpoint("sim:solana_destination", "solana:synthetic", "account"),
        ]
        self.legs = [
            leg("sim:bridge_deposit", "sim:xahau_account", "sim:teleport", "bridge_transfer"),
            leg("sim:bridge_settlement", "sim:teleport", "sim:xrpl_settlement", "bridge_transfer"),
            leg(
                "sim:intent_order", "sim:xrpl_settlement", "sim:near_order",
                "intent_order", claim="DERIVED", link="SERVICE_RECEIPT",
                basis=("sim:bridge_settlement",),
            ),
            leg(
                "sim:solver_settlement", "sim:near_order", "sim:solana_destination",
                "solver_settlement", claim="DERIVED", link="SERVICE_RECEIPT",
                basis=("sim:intent_order",),
            ),
        ]

    def route(self):
        return CrossChainRoute(self.endpoints, self.legs)

    def route_from_legs(self, legs):
        return CrossChainRoute(self.endpoints, legs)

    def test_explicit_route_preserves_ledger_and_service_domains(self):
        route = self.route()
        keys = (
            "sim:bridge_deposit",
            "sim:bridge_settlement",
            "sim:intent_order",
            "sim:solver_settlement",
        )
        self.assertEqual(
            route.domains_for_path(keys),
            (
                "xahau:synthetic",
                "service:xah-teleport:synthetic",
                "xrpl:synthetic",
                "service:near-intents:synthetic",
                "solana:synthetic",
            ),
        )
        self.assertEqual(route.assessments(), (
            ("sim:bridge_deposit", "OBSERVED_SYNTHETIC_ONLY"),
            ("sim:bridge_settlement", "OBSERVED_SYNTHETIC_ONLY"),
            ("sim:intent_order", "DERIVED_SYNTHETIC_ONLY"),
            ("sim:solver_settlement", "DERIVED_SYNTHETIC_ONLY"),
        ))

    def test_route_does_not_infer_path_from_unordered_legs(self):
        with self.assertRaisesRegex(ValueError, "not contiguous"):
            self.route().ordered_path((
                "sim:bridge_deposit",
                "sim:solver_settlement",
            ))

    def test_incomplete_or_unfinalized_leg_abstains(self):
        item = leg(
            "sim:partial", "sim:xahau_account", "sim:teleport",
            "bridge_transfer", source_finality="UNFINALIZED",
            target_completeness="PARTIAL",
        )
        self.assertEqual(item.assessment, "INCONCLUSIVE")

    def test_correlated_link_is_not_a_transfer_finding(self):
        item = leg(
            "sim:correlation", "sim:xrpl_settlement", "sim:near_order",
            "correlation", claim="DERIVED", link="CORRELATED",
            basis=("sim:bridge_settlement",),
        )
        self.assertEqual(item.assessment, "CORRELATION_ONLY")

    def test_hypothesis_requires_explicit_hypothesis_link(self):
        with self.assertRaisesRegex(ValueError, "HYPOTHESIS_ONLY"):
            leg(
                "sim:hypothesis", "sim:xrpl_settlement", "sim:solana_destination",
                "correlation", claim="HYPOTHESIS", link="CORRELATED",
                basis=("sim:intent_order",),
            )

    def test_missing_basis_and_concealed_observed_basis_refused(self):
        with self.assertRaises(ValueError):
            leg(
                "sim:derived_missing_basis", "sim:xrpl_settlement",
                "sim:near_order", "intent_order", claim="DERIVED",
            )
        with self.assertRaises(ValueError):
            leg(
                "sim:observed_with_basis", "sim:xrpl_settlement",
                "sim:near_order", "intent_order",
                basis=("sim:bridge_settlement",),
            )

    def test_real_identifiers_and_unknown_route_objects_refused(self):
        with self.assertRaises(ValueError):
            RouteEndpoint("rRealWalletAddress", "xrpl:synthetic", "account")
        with self.assertRaises(ValueError):
            RouteEndpoint("sim:real", "https://rpc.example", "service")
        with self.assertRaises(ValueError):
            self.route().ordered_path(("sim:missing",))

    def test_duplicate_and_self_edges_refused(self):
        with self.assertRaises(ValueError):
            CrossChainRoute(self.endpoints + [self.endpoints[0]], self.legs)
        with self.assertRaises(ValueError):
            CrossChainRoute(
                self.endpoints,
                self.legs + [leg(
                    "sim:bridge_deposit", "sim:xahau_account",
                    "sim:teleport", "bridge_transfer",
                )],
            )
        with self.assertRaises(ValueError):
            self.route_from_legs(self.legs + [
                leg(
                    "sim:self", "sim:xahau_account", "sim:xahau_account",
                    "bridge_transfer",
                ),
            ])

    def test_no_cross_network_inference_is_added(self):
        route = self.route()
        self.assertEqual(len(route.endpoints), 5)
        self.assertEqual(len(route.legs), 4)
        self.assertNotEqual(
            route.endpoints["sim:xahau_account"].domain,
            route.endpoints["sim:xrpl_settlement"].domain,
        )


if __name__ == "__main__":
    unittest.main()
