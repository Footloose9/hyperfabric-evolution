"""Synthetic route-level assessment composition.

This module composes explicit route continuity, conservation results, and
conversion/service-receipt results. It never performs I/O or creates evidence.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from hyperfabric_public.cross_chain_route import CrossChainRoute
from hyperfabric_public.route_conservation import ConservationRegister, ConservationResult
from hyperfabric_public.route_conversion import ConversionRegister


@dataclass(frozen=True)
class RouteAssessment:
    """Bounded summary retaining component states rather than one confidence score."""

    domains: tuple[str, ...]
    route_legs: tuple[tuple[str, str], ...]
    conservation: tuple[ConservationResult, ...]
    conversions: tuple[tuple[str, str], ...]
    status: str


def assess_route(
    route: CrossChainRoute,
    leg_keys: Iterable[str],
    *,
    conservation: ConservationRegister,
    conservation_keys: Iterable[str] = (),
    conversions: ConversionRegister,
    conversion_keys: Iterable[str] = (),
) -> RouteAssessment:
    """Compose explicitly selected component results into a synthetic assessment."""
    if not isinstance(route, CrossChainRoute):
        raise ValueError("CrossChainRoute required")
    keys = tuple(leg_keys)
    domains = route.domains_for_path(keys)
    route_results = tuple(
        (key, route.legs[key].assessment) for key in keys
    )

    conservation_by_key = {item.leg: item for item in conservation.results()}
    selected_conservation_keys = tuple(conservation_keys)
    if any(key not in conservation_by_key for key in selected_conservation_keys):
        raise ValueError("unknown conservation key")
    conservation_results = tuple(
        conservation_by_key[key] for key in selected_conservation_keys
    )

    conversion_by_key = dict(conversions.assessments())
    selected_conversion_keys = tuple(conversion_keys)
    if any(key not in conversion_by_key for key in selected_conversion_keys):
        raise ValueError("unknown conversion key")
    conversion_results = tuple(
        (key, conversion_by_key[key]) for key in selected_conversion_keys
    )

    states = [assessment for _, assessment in route_results]
    states.extend(item.status for item in conservation_results)
    states.extend(assessment for _, assessment in conversion_results)

    if any(state in {"MISMATCH", "RECEIPT_MISMATCH"} for state in states):
        status = "MISMATCH"
    elif any(
        state in {
            "INCONCLUSIVE",
            "HYPOTHESIS_ONLY",
            "CORRELATION_ONLY",
            "DERIVED_SYNTHETIC_ONLY",
        }
        or state.startswith("CONVERSION_DERIVED_")
        or state.startswith("CONVERSION_OBSERVED_")
        for state in states
    ):
        # Derived and observed synthetic states remain explicitly synthetic;
        # they do not become a live or externally verified pass.
        status = "PASS_SYNTHETIC_ONLY"
        if any(state in {"INCONCLUSIVE", "HYPOTHESIS_ONLY", "CORRELATION_ONLY"} for state in states):
            status = "INCONCLUSIVE"
    else:
        status = "PASS_SYNTHETIC_ONLY"

    return RouteAssessment(
        domains=domains,
        route_legs=route_results,
        conservation=conservation_results,
        conversions=conversion_results,
        status=status,
    )
