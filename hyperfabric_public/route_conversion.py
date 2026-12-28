"""Synthetic explicit cross-asset conversion and service receipts.

Different assets are never reconciled as same-asset conservation. A conversion
requires exact source/destination identities and may be bound to a service
receipt; matching totals alone do not prove a swap, bridge, solver, or intent.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
import re
from typing import Iterable

from hyperfabric_public.route_conservation import AssetAmount

_SIM = re.compile(r"sim:[a-z][a-z0-9_-]{0,47}\Z")
_STATUS = frozenset({"SETTLED", "PENDING", "FAILED", "UNKNOWN"})
_COMPLETENESS = frozenset({"COMPLETE", "PARTIAL", "UNKNOWN"})
_FINALITY = frozenset({"FINALIZED", "VALIDATED", "CONFIRMED", "UNFINALIZED", "REORGED", "UNKNOWN"})
_MECHANISMS = frozenset({"dex_trade", "intent_swap", "bridge_conversion", "manual_exchange", "unknown"})
_CLAIMS = frozenset({"OBSERVED", "DERIVED", "HYPOTHESIS", "INCONCLUSIVE"})
_LINKS = frozenset({"DIRECT", "SERVICE_RECEIPT", "CORRELATED", "HYPOTHESIS_ONLY"})


def _sim(label: str, value: str | None, *, required: bool = True) -> None:
    if value is None and not required:
        return
    if not isinstance(value, str) or _SIM.fullmatch(value) is None:
        raise ValueError(f"{label} must be a fictional sim: identifier")


@dataclass(frozen=True)
class ServiceReceipt:
    """A synthetic service-layer record binding source and destination amounts."""

    key: str
    service_domain: str
    order_ref: str
    source: AssetAmount
    destination: AssetAmount
    status: str
    source_completeness: str = "COMPLETE"
    target_completeness: str = "COMPLETE"

    def __post_init__(self) -> None:
        _sim("receipt key", self.key)
        if not isinstance(self.service_domain, str) or not self.service_domain:
            raise ValueError("service domain required")
        _sim("order reference", self.order_ref)
        if not isinstance(self.source, AssetAmount) or not isinstance(self.destination, AssetAmount):
            raise ValueError("receipt source and destination amounts are required")
        if self.source.asset.key == self.destination.asset.key:
            raise ValueError("service receipt must describe different asset identities")
        if self.status not in _STATUS:
            raise ValueError("unsupported receipt status")
        if self.source_completeness not in _COMPLETENESS:
            raise ValueError("unsupported source completeness")
        if self.target_completeness not in _COMPLETENESS:
            raise ValueError("unsupported target completeness")


@dataclass(frozen=True)
class ConversionAssertion:
    """An explicit cross-asset assertion, optionally bound to a receipt."""

    key: str
    source: AssetAmount
    destination: AssetAmount
    mechanism: str
    claim_class: str
    link_type: str
    receipt_key: str | None = None
    basis: tuple[str, ...] = ()
    source_completeness: str = "COMPLETE"
    target_completeness: str = "COMPLETE"
    source_finality: str = "FINALIZED"
    target_finality: str = "FINALIZED"

    def __post_init__(self) -> None:
        _sim("conversion key", self.key)
        if not isinstance(self.source, AssetAmount) or not isinstance(self.destination, AssetAmount):
            raise ValueError("conversion source and destination amounts are required")
        if self.source.asset.key == self.destination.asset.key:
            raise ValueError("same asset requires conservation, not conversion")
        if self.mechanism not in _MECHANISMS:
            raise ValueError("unsupported conversion mechanism")
        if self.claim_class not in _CLAIMS:
            raise ValueError("unsupported conversion claim")
        if self.link_type not in _LINKS:
            raise ValueError("unsupported conversion link type")
        _sim("receipt key", self.receipt_key, required=False)
        if type(self.basis) is not tuple or len(self.basis) > 32:
            raise ValueError("basis must be a bounded tuple")
        for ref in self.basis:
            _sim("basis reference", ref)
        if len(set(self.basis)) != len(self.basis):
            raise ValueError("basis must not contain duplicates")
        if self.claim_class in {"DERIVED", "HYPOTHESIS"} and not self.basis:
            raise ValueError("derived and hypothetical conversions require basis")
        if self.claim_class == "HYPOTHESIS" and self.link_type != "HYPOTHESIS_ONLY":
            raise ValueError("hypotheses require HYPOTHESIS_ONLY links")
        if self.link_type == "HYPOTHESIS_ONLY" and self.claim_class != "HYPOTHESIS":
            raise ValueError("HYPOTHESIS_ONLY requires a hypothesis claim")
        if self.link_type == "SERVICE_RECEIPT" and self.receipt_key is None:
            raise ValueError("SERVICE_RECEIPT link requires a receipt")
        if self.receipt_key is not None and self.link_type != "SERVICE_RECEIPT":
            raise ValueError("receipt key requires SERVICE_RECEIPT link")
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

    @property
    def effective_rate(self) -> str:
        if self.source.decimal == 0:
            raise ValueError("zero source amount has no effective rate")
        return format(self.destination.decimal / self.source.decimal, "f")

    def evaluate(self, receipt: ServiceReceipt | None = None) -> str:
        if (
            self.source_completeness != "COMPLETE"
            or self.target_completeness != "COMPLETE"
            or self.source_finality in {"UNKNOWN", "UNFINALIZED", "REORGED"}
            or self.target_finality in {"UNKNOWN", "UNFINALIZED", "REORGED"}
        ):
            return "INCONCLUSIVE"
        if self.claim_class == "HYPOTHESIS":
            return "HYPOTHESIS_ONLY"
        if self.link_type == "CORRELATED":
            return "CORRELATION_ONLY"
        if self.receipt_key is not None:
            if receipt is None or receipt.key != self.receipt_key:
                return "INCONCLUSIVE"
            if (
                receipt.status != "SETTLED"
                or receipt.source.asset.key != self.source.asset.key
                or receipt.destination.asset.key != self.destination.asset.key
                or receipt.source.amount != self.source.amount.amount
                or receipt.destination.amount != self.destination.amount.amount
                or receipt.source_completeness != "COMPLETE"
                or receipt.target_completeness != "COMPLETE"
            ):
                return "RECEIPT_MISMATCH"
        if self.claim_class == "DERIVED":
            return "CONVERSION_DERIVED_SYNTHETIC_ONLY"
        return "CONVERSION_OBSERVED_SYNTHETIC_ONLY"


class ConversionRegister:
    """Bounded receipt/assertion register retaining unresolved states."""

    def __init__(
        self,
        receipts: Iterable[ServiceReceipt] = (),
        conversions: Iterable[ConversionAssertion] = (),
    ) -> None:
        self.receipts: dict[str, ServiceReceipt] = {}
        self.conversions: dict[str, ConversionAssertion] = {}
        for receipt in receipts:
            self.add_receipt(receipt)
        for conversion in conversions:
            self.add_conversion(conversion)

    def add_receipt(self, receipt: ServiceReceipt) -> None:
        if not isinstance(receipt, ServiceReceipt):
            raise ValueError("ServiceReceipt required")
        if receipt.key in self.receipts:
            raise ValueError("duplicate service receipt")
        self.receipts[receipt.key] = receipt

    def add_conversion(self, conversion: ConversionAssertion) -> None:
        if not isinstance(conversion, ConversionAssertion):
            raise ValueError("ConversionAssertion required")
        if conversion.key in self.conversions:
            raise ValueError("duplicate conversion assertion")
        if conversion.receipt_key is not None and conversion.receipt_key not in self.receipts:
            raise ValueError("conversion references missing receipt")
        self.conversions[conversion.key] = conversion

    def assessments(self) -> tuple[tuple[str, str], ...]:
        return tuple(
            (key, self.conversions[key].evaluate(
                self.receipts.get(self.conversions[key].receipt_key)
            ))
            for key in sorted(self.conversions)
        )
