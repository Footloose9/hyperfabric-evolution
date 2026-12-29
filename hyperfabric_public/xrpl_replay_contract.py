"""Deterministic, synthetic-only XRPL transaction-index replay contract.

This module does not query XRPL, identify controllers, infer intent, sign,
submit, trade, or publish live-ledger facts. It provides a small public
contract for replay fixtures and investigation controls.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import Enum
import re
from typing import Iterable

from .identity import AssetIdentity

_SYNTHETIC = re.compile(r"sim:[a-z][a-z0-9_-]{0,47}\Z")
_NETWORK = re.compile(r"[a-z][a-z0-9:_-]{1,63}\Z")


class ReplayStatus(str, Enum):
    REPLAYABLE = "REPLAYABLE"
    EVIDENCE_GAP = "EVIDENCE_GAP"
    REJECTED = "REJECTED"


class OfferDisposition(str, Enum):
    ACTIVE = "ACTIVE"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
    UNFUNDED_REMOVAL = "UNFUNDED_REMOVAL"
    UNKNOWN_DELETION = "UNKNOWN_DELETION"
    EVIDENCE_GAP = "EVIDENCE_GAP"


def _synthetic(label: str, value: str) -> None:
    if not isinstance(value, str) or _SYNTHETIC.fullmatch(value) is None:
        raise ValueError(f"{label} must be a fictional sim: identifier")


def _network(value: str) -> None:
    if not isinstance(value, str) or _NETWORK.fullmatch(value) is None:
        raise ValueError("network must be an explicit label")


def _amount(label: str, value: str, *, nonnegative: bool = True) -> Decimal:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a decimal string")
    try:
        number = Decimal(value)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{label} must be a valid decimal string") from exc
    if not number.is_finite() or (nonnegative and number < 0):
        raise ValueError(f"{label} must be finite and nonnegative")
    return number


def _text(number: Decimal) -> str:
    if number == 0:
        return "0"
    return format(number.normalize(), "f")


@dataclass(frozen=True)
class BatchRoles:
    """Typed transaction roles; equal values do not imply common ownership."""

    outer_account: str
    sponsor: str
    batch_signer: str
    inner_executor: str
    raw_account: str

    def __post_init__(self) -> None:
        for label, value in (
            ("outer_account", self.outer_account),
            ("sponsor", self.sponsor),
            ("batch_signer", self.batch_signer),
            ("inner_executor", self.inner_executor),
            ("raw_account", self.raw_account),
        ):
            _synthetic(label, value)

    @property
    def ordered_roles(self) -> tuple[tuple[str, str], ...]:
        return (
            ("outer_account", self.outer_account),
            ("sponsor", self.sponsor),
            ("batch_signer", self.batch_signer),
            ("inner_executor", self.inner_executor),
            ("raw_account", self.raw_account),
        )


@dataclass(frozen=True)
class SourceReceipt:
    """A declared source boundary, not an authenticated ledger receipt."""

    source: str
    network: str
    validated_ledger: int
    transaction_index: int
    complete: bool

    def __post_init__(self) -> None:
        _synthetic("source", self.source)
        _network(self.network)
        if self.network != "xrpl":
            raise ValueError("this contract models XRPL fixtures only")
        if type(self.validated_ledger) is not int or self.validated_ledger < 0:
            raise ValueError("validated_ledger must be a nonnegative integer")
        if type(self.transaction_index) is not int or self.transaction_index < 0:
            raise ValueError("transaction_index must be a nonnegative integer")
        if type(self.complete) is not bool:
            raise ValueError("complete must be boolean")


@dataclass(frozen=True)
class AssetAmount:
    asset: AssetIdentity
    amount: str

    def __post_init__(self) -> None:
        if not isinstance(self.asset, AssetIdentity):
            raise ValueError("asset must be an AssetIdentity")
        _amount("amount", self.amount)


@dataclass(frozen=True)
class VenueDelta:
    venue: str
    asset: AssetIdentity
    delta: str
    transaction_hash: str

    def __post_init__(self) -> None:
        _synthetic("venue", self.venue)
        if not isinstance(self.asset, AssetIdentity):
            raise ValueError("asset must be an AssetIdentity")
        _amount("delta", self.delta, nonnegative=False)
        _synthetic("transaction_hash", self.transaction_hash)


@dataclass(frozen=True)
class ReplayCandidate:
    """One bounded synthetic transaction-family observation."""

    transaction_hash: str
    receipt: SourceReceipt
    assets: tuple[AssetIdentity, ...]
    roles: BatchRoles
    delivered: tuple[AssetAmount, ...]
    venue_deltas: tuple[VenueDelta, ...]

    def __post_init__(self) -> None:
        _synthetic("transaction_hash", self.transaction_hash)
        if not isinstance(self.receipt, SourceReceipt):
            raise ValueError("receipt must be a SourceReceipt")
        if not isinstance(self.roles, BatchRoles):
            raise ValueError("roles must be BatchRoles")
        if not self.assets:
            raise ValueError("candidate needs at least one exact asset")
        if any(not isinstance(asset, AssetIdentity) for asset in self.assets):
            raise ValueError("assets must be AssetIdentity values")
        if any(not isinstance(item, AssetAmount) for item in self.delivered):
            raise ValueError("delivered values must be AssetAmount values")
        if any(not isinstance(item, VenueDelta) for item in self.venue_deltas):
            raise ValueError("venue deltas must be VenueDelta values")
        if any(item.transaction_hash != self.transaction_hash for item in self.venue_deltas):
            raise ValueError("venue delta must belong to candidate transaction")


@dataclass(frozen=True)
class ReplayResult:
    status: ReplayStatus
    reasons: tuple[str, ...]
    validated_ledger: int | None
    delivered_by_asset: tuple[tuple[str, str], ...] = ()
    venue_delta_by_key: tuple[tuple[str, str, str], ...] = ()


def _asset_key(asset: AssetIdentity) -> str:
    return asset.key


def _asset_keys(assets: Iterable[AssetIdentity]) -> tuple[str, ...]:
    return tuple(sorted(_asset_key(asset) for asset in assets))


def qualify_replay(
    candidates: Iterable[ReplayCandidate],
    *,
    expected_assets: Iterable[AssetIdentity],
    target_ledger: int | None = None,
) -> ReplayResult:
    """Qualify a fixed-ledger fixture without inferring identity or intent.

    A result is REPLAYABLE only when every candidate has complete source
    coverage, the same validated ledger, exact expected asset identities, and
    unique transaction hashes. Venue effects are summed once per
    (transaction, venue, asset) key.
    """
    items = tuple(candidates)
    expected = _asset_keys(expected_assets)
    if not items:
        return ReplayResult(ReplayStatus.REJECTED, ("no candidates",), None)
    if not expected or len(set(expected)) != len(expected):
        return ReplayResult(
            ReplayStatus.REJECTED,
            ("expected assets must be nonempty and unique",),
            None,
        )

    hashes = tuple(item.transaction_hash for item in items)
    if len(set(hashes)) != len(hashes):
        return ReplayResult(
            ReplayStatus.REJECTED,
            ("duplicate transaction hash would double count a family",),
            None,
        )

    ledgers = {item.receipt.validated_ledger for item in items}
    if len(ledgers) != 1:
        return ReplayResult(
            ReplayStatus.REJECTED,
            ("mixed validated ledgers cannot share one replay scope",),
            None,
        )
    ledger = next(iter(ledgers))
    if target_ledger is not None and ledger != target_ledger:
        return ReplayResult(
            ReplayStatus.REJECTED,
            ("candidate ledger differs from requested target ledger",),
            ledger,
        )

    if any(not item.receipt.complete for item in items):
        return ReplayResult(
            ReplayStatus.EVIDENCE_GAP,
            ("source pagination or coverage is incomplete",),
            ledger,
        )

    for item in items:
        if _asset_keys(item.assets) != expected:
            return ReplayResult(
                ReplayStatus.REJECTED,
                ("candidate asset set does not match exact expected identities",),
                ledger,
            )
        delivered_keys = _asset_keys(value.asset for value in item.delivered)
        if delivered_keys != expected:
            return ReplayResult(
                ReplayStatus.REJECTED,
                ("delivered amounts are missing or use the wrong exact asset",),
                ledger,
            )

    seen_venue_keys: set[tuple[str, str, str]] = set()
    delivered: dict[str, Decimal] = {}
    venues: dict[tuple[str, str], Decimal] = {}
    for item in items:
        for value in item.delivered:
            key = _asset_key(value.asset)
            delivered[key] = delivered.get(key, Decimal("0")) + _amount(
                "amount", value.amount
            )
        for value in item.venue_deltas:
            key = (value.transaction_hash, value.venue, _asset_key(value.asset))
            if key in seen_venue_keys:
                return ReplayResult(
                    ReplayStatus.REJECTED,
                    ("duplicate venue effect would double count a transaction",),
                    ledger,
                )
            seen_venue_keys.add(key)
            venue_key = (value.venue, _asset_key(value.asset))
            venues[venue_key] = venues.get(venue_key, Decimal("0")) + _amount(
                "delta", value.delta, nonnegative=False
            )

    return ReplayResult(
        ReplayStatus.REPLAYABLE,
        (),
        ledger,
        tuple(sorted((key, _text(value)) for key, value in delivered.items())),
        tuple(sorted(
            (venue, asset, _text(value))
            for (venue, asset), value in venues.items()
        )),
    )


@dataclass(frozen=True)
class OfferObservation:
    """Minimal evidence needed before calling a deleted Offer a fill."""

    deleted: bool
    source_complete: bool
    explicit_disposition: str | None = None
    fill_balance_delta_proven: bool = False
    delivered_amount: str | None = None

    def __post_init__(self) -> None:
        if type(self.deleted) is not bool or type(self.source_complete) is not bool:
            raise ValueError("deleted and source_complete must be boolean")
        if self.explicit_disposition not in {
            None, "filled", "cancelled", "expired", "unfunded_removal"
        }:
            raise ValueError("unsupported explicit Offer disposition")
        if self.delivered_amount is not None:
            _amount("delivered_amount", self.delivered_amount)


def classify_offer(observation: OfferObservation) -> OfferDisposition:
    """Classify an Offer conservatively; deletion alone never means filled."""
    if not observation.source_complete:
        return OfferDisposition.EVIDENCE_GAP
    if not observation.deleted:
        return OfferDisposition.ACTIVE
    if observation.explicit_disposition == "cancelled":
        return OfferDisposition.CANCELLED
    if observation.explicit_disposition == "expired":
        return OfferDisposition.EXPIRED
    if observation.explicit_disposition == "unfunded_removal":
        return OfferDisposition.UNFUNDED_REMOVAL
    if (
        observation.explicit_disposition == "filled"
        and observation.fill_balance_delta_proven
        and observation.delivered_amount is not None
        and _amount("delivered_amount", observation.delivered_amount) > 0
    ):
        return OfferDisposition.FILLED
    if (
        observation.fill_balance_delta_proven
        and observation.delivered_amount is not None
        and _amount("delivered_amount", observation.delivered_amount) > 0
    ):
        return OfferDisposition.FILLED
    return OfferDisposition.UNKNOWN_DELETION
