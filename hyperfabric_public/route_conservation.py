"""Synthetic deterministic same-asset conservation for route legs.

This module never equates different assets, infers exchange rates, or proves
ledger inclusion. Cross-asset conversion requires a separate explicit contract.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re
from typing import Iterable

from hyperfabric_public.cross_chain_asset import AssetIdentity

_SIM = re.compile(r"sim:[a-z][a-z0-9_-]{0,47}\Z")
_AMOUNT = re.compile(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z")
_COMPLETENESS = frozenset({"COMPLETE", "PARTIAL", "UNKNOWN"})
_FINALITY = frozenset({"FINALIZED", "VALIDATED", "CONFIRMED", "UNFINALIZED", "REORGED", "UNKNOWN"})


def _sim(label: str, value: str) -> None:
    if not isinstance(value, str) or _SIM.fullmatch(value) is None:
        raise ValueError(f"{label} must be a fictional sim: identifier")


def _amount(label: str, value: str) -> Decimal:
    if not isinstance(value, str) or _AMOUNT.fullmatch(value) is None:
        raise ValueError(f"{label} must be a nonnegative decimal string")
    if value.count(".") == 1 and len(value.rsplit(".", 1)[1]) > 30:
        raise ValueError(f"{label} exceeds decimal precision limit")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{label} is not numeric") from exc
    if not parsed.is_finite() or parsed < 0:
        raise ValueError(f"{label} must be finite and nonnegative")
    return parsed


@dataclass(frozen=True)
class AssetAmount:
    asset: AssetIdentity
    amount: str

    def __post_init__(self) -> None:
        if not isinstance(self.asset, AssetIdentity):
            raise ValueError("asset identity required")
        canonical = _amount("amount", self.amount)
        object.__setattr__(self, "amount", format(canonical, "f"))

    @property
    def decimal(self) -> Decimal:
        return _amount("amount", self.amount)


@dataclass(frozen=True)
class ConservationResult:
    leg: str
    status: str
    input_amount: str
    output_plus_fee: str
    delta: str
    asset_key: str


@dataclass(frozen=True)
class ConservationLeg:
    """One same-asset input/output reconciliation with an explicit fee."""

    key: str
    input: AssetAmount
    output: AssetAmount
    fee: AssetAmount | None = None
    source_completeness: str = "COMPLETE"
    target_completeness: str = "COMPLETE"
    source_finality: str = "FINALIZED"
    target_finality: str = "FINALIZED"

    def __post_init__(self) -> None:
        _sim("leg key", self.key)
        if not isinstance(self.input, AssetAmount) or not isinstance(self.output, AssetAmount):
            raise ValueError("input and output AssetAmount values are required")
        if self.input.asset.key != self.output.asset.key:
            raise ValueError("same-asset conservation requires exact asset identity")
        if self.fee is not None:
            if not isinstance(self.fee, AssetAmount):
                raise ValueError("fee must be an AssetAmount")
            if self.fee.asset.key != self.input.asset.key:
                raise ValueError("fee asset differs from conserved asset")
        for label, value in (
            ("source completeness", self.source_completeness),
            ("target completeness", self.target_completeness),
        ):
            if value not in _COMPLETENESS:
                raise ValueError(f"unsupported {label}")
        for label, value in (
            ("source finality", self.source_finality),
            ("target finality", self.target_finality),
        ):
            if value not in _FINALITY:
                raise ValueError(f"unsupported {label}")

    def evaluate(self) -> ConservationResult:
        if (
            self.source_completeness != "COMPLETE"
            or self.target_completeness != "COMPLETE"
            or self.source_finality in {"UNKNOWN", "UNFINALIZED", "REORGED"}
            or self.target_finality in {"UNKNOWN", "UNFINALIZED", "REORGED"}
        ):
            status = "INCONCLUSIVE"
        else:
            fee = self.fee.decimal if self.fee is not None else Decimal("0")
            expected = self.output.decimal + fee
            status = "PASS" if self.input.decimal == expected else "MISMATCH"
        fee = self.fee.decimal if self.fee is not None else Decimal("0")
        expected = self.output.decimal + fee
        delta = self.input.decimal - expected
        return ConservationResult(
            leg=self.key,
            status=status,
            input_amount=format(self.input.decimal, "f"),
            output_plus_fee=format(expected, "f"),
            delta=format(delta.normalize(), "f"),
            asset_key=self.input.asset.key,
        )


class ConservationRegister:
    """Bounded register that retains pass, mismatch, and inconclusive results."""

    def __init__(self, legs: Iterable[ConservationLeg] = ()) -> None:
        self._legs: dict[str, ConservationLeg] = {}
        for leg in legs:
            self.add(leg)

    def add(self, leg: ConservationLeg) -> None:
        if not isinstance(leg, ConservationLeg):
            raise ValueError("ConservationLeg required")
        if leg.key in self._legs:
            raise ValueError("duplicate conservation leg")
        self._legs[leg.key] = leg

    def results(self) -> tuple[ConservationResult, ...]:
        return tuple(self._legs[key].evaluate() for key in sorted(self._legs))

    @property
    def all_passed(self) -> bool:
        results = self.results()
        return bool(results) and all(item.status == "PASS" for item in results)
