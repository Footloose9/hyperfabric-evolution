"""Synthetic-only typed cross-chain route contract.

This module models explicit ledger and service-layer legs without claiming
that unlike networks share transaction semantics. It performs no I/O, RPC,
wallet, signing, monitoring, or attribution.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Iterable

_SYNTH_ID = re.compile(r"sim:[a-z][a-z0-9_-]{0,47}\Z")
_DOMAIN = re.compile(r"[a-z][a-z0-9:_-]{1,63}\Z")
_ROLES = frozenset({"account", "asset", "service", "transaction", "venue"})
_EDGE_TYPES = frozenset({
    "bridge_transfer",
    "asset_conversion",
    "intent_order",
    "solver_settlement",
    "destination_settlement",
    "downstream_hop",
    "correlation",
})
_CLAIMS = frozenset({"OBSERVED", "DERIVED", "HYPOTHESIS", "INCONCLUSIVE"})
_LINK_TYPES = frozenset({"DIRECT", "SERVICE_RECEIPT", "CORRELATED", "HYPOTHESIS_ONLY"})
_FINALITY = frozenset({"VALIDATED", "FINALIZED", "CONFIRMED", "UNFINALIZED", "REORGED", "UNKNOWN"})
_COMPLETENESS = frozenset({"COMPLETE", "PARTIAL", "UNKNOWN"})


def _synthetic(label: str, value: str) -> None:
    if not isinstance(value, str) or _SYNTH_ID.fullmatch(value) is None:
        raise ValueError(f"{label} must be a fictional sim: identifier")


def _domain(label: str, value: str) -> None:
    if not isinstance(value, str) or _DOMAIN.fullmatch(value) is None:
        raise ValueError(f"{label} must be an explicit route domain")


def _enum(label: str, value: str, allowed: frozenset[str]) -> None:
    if value not in allowed:
        raise ValueError(f"unsupported {label}")


@dataclass(frozen=True)
class RouteEndpoint:
    """A synthetic endpoint whose ledger/service domain is explicit."""

    key: str
    domain: str
    role: str

    def __post_init__(self) -> None:
        _synthetic("endpoint key", self.key)
        _domain("endpoint domain", self.domain)
        _enum("endpoint role", self.role, _ROLES)


@dataclass(frozen=True)
class RouteLeg:
    """One explicitly asserted route leg; never inferred from adjacency alone."""

    key: str
    source: str
    target: str
    edge_type: str
    claim_class: str
    link_type: str
    source_finality: str
    target_finality: str
    source_completeness: str
    target_completeness: str
    basis: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _synthetic("leg key", self.key)
        _synthetic("leg source", self.source)
        _synthetic("leg target", self.target)
        _enum("edge type", self.edge_type, _EDGE_TYPES)
        _enum("claim class", self.claim_class, _CLAIMS)
        _enum("link type", self.link_type, _LINK_TYPES)
        _enum("source finality", self.source_finality, _FINALITY)
        _enum("target finality", self.target_finality, _FINALITY)
        _enum("source completeness", self.source_completeness, _COMPLETENESS)
        _enum("target completeness", self.target_completeness, _COMPLETENESS)
        if type(self.basis) is not tuple or len(self.basis) > 32:
            raise ValueError("basis must be a bounded tuple")
        for ref in self.basis:
            _synthetic("basis ref", ref)
            if ref == self.key:
                raise ValueError("self-referential route basis")
        if len(set(self.basis)) != len(self.basis):
            raise ValueError("basis must not contain duplicates")
        if self.claim_class == "OBSERVED" and self.basis:
            raise ValueError("OBSERVED route legs must not conceal derived basis")
        if self.claim_class in {"DERIVED", "HYPOTHESIS"} and not self.basis:
            raise ValueError("derived and hypothetical route legs require basis")
        if self.claim_class == "HYPOTHESIS" and self.link_type != "HYPOTHESIS_ONLY":
            raise ValueError("hypotheses require HYPOTHESIS_ONLY links")
        if self.link_type == "HYPOTHESIS_ONLY" and self.claim_class != "HYPOTHESIS":
            raise ValueError("HYPOTHESIS_ONLY links require a hypothesis claim")

    @property
    def assessment(self) -> str:
        if (
            self.claim_class == "INCONCLUSIVE"
            or self.source_completeness != "COMPLETE"
            or self.target_completeness != "COMPLETE"
            or self.source_finality in {"UNKNOWN", "UNFINALIZED", "REORGED"}
            or self.target_finality in {"UNKNOWN", "UNFINALIZED", "REORGED"}
        ):
            return "INCONCLUSIVE"
        if self.claim_class == "HYPOTHESIS":
            return "HYPOTHESIS_ONLY"
        if self.link_type == "CORRELATED":
            return "CORRELATION_ONLY"
        if self.claim_class == "DERIVED":
            return "DERIVED_SYNTHETIC_ONLY"
        return "OBSERVED_SYNTHETIC_ONLY"


class CrossChainRoute:
    """Bounded synthetic route collection with explicit service-layer domains."""

    def __init__(self, endpoints: Iterable[RouteEndpoint], legs: Iterable[RouteLeg]) -> None:
        self.endpoints: dict[str, RouteEndpoint] = {}
        self.legs: dict[str, RouteLeg] = {}
        for endpoint in endpoints:
            if not isinstance(endpoint, RouteEndpoint):
                raise ValueError("invalid route endpoint")
            if endpoint.key in self.endpoints:
                raise ValueError("duplicate route endpoint")
            self.endpoints[endpoint.key] = endpoint
        for leg in legs:
            if not isinstance(leg, RouteLeg):
                raise ValueError("invalid route leg")
            if leg.key in self.legs:
                raise ValueError("duplicate route leg")
            if leg.source not in self.endpoints or leg.target not in self.endpoints:
                raise ValueError("route leg refers to missing endpoint")
            if leg.source == leg.target:
                raise ValueError("route leg must have distinct endpoints")
            self.legs[leg.key] = leg

    def ordered_path(self, leg_keys: Iterable[str]) -> tuple[str, ...]:
        """Return endpoint keys only when the caller supplies a contiguous path."""
        keys = tuple(leg_keys)
        if not keys:
            raise ValueError("at least one route leg is required")
        if len(set(keys)) != len(keys):
            raise ValueError("route path must not repeat a leg")
        if any(key not in self.legs for key in keys):
            raise ValueError("unknown route leg")
        first = self.legs[keys[0]]
        path = [first.source, first.target]
        for key in keys[1:]:
            leg = self.legs[key]
            if leg.source != path[-1]:
                raise ValueError("route legs are not contiguous")
            path.append(leg.target)
        return tuple(path)

    def domains_for_path(self, leg_keys: Iterable[str]) -> tuple[str, ...]:
        return tuple(self.endpoints[key].domain for key in self.ordered_path(leg_keys))

    def assessments(self) -> tuple[tuple[str, str], ...]:
        return tuple((key, self.legs[key].assessment) for key in sorted(self.legs))
