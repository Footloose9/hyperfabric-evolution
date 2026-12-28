"""Read-only contract for validated Evernode cross-chain anchor records.

The adapter consumes a pinned public evidence fixture. It does not perform
network I/O, infer route edges, or promote reported service relationships.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from hyperfabric_public.cross_chain_asset import AssetIdentity
from hyperfabric_public.route_conservation import AssetAmount

_VALIDATED = "VALIDATED"
_FINALIZED = "FINALIZED"
_COMPLETE = "COMPLETE"
_LEDGER_FACT = "LEDGER-DERIVED FACT"
_R004_SCHEMA = "hyperfabric.evernode_crosschain_ledger.v1"
_R004_STATUS = "validated_anchors_with_unpromoted_route"


def _mapping(label: str, value: object) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be an object")
    return value


def _required_string(label: str, value: object) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{label} must be a non-empty string")
    return value


def _optional_int(label: str, value: object) -> int | None:
    if value is None:
        return None
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} must be a nonnegative integer")
    return value


@dataclass(frozen=True)
class ValidatedLedgerAnchor:
    """One independently validated public-ledger fact."""

    anchor_id: str
    network: str
    asset: AssetIdentity
    amount: AssetAmount
    reference_kind: str
    reference: str
    finality: str
    completeness: str
    evidence_class: str
    result_state: str
    source_endpoint: str
    source_methods: tuple[str, ...]
    ledger_index: int | None = None
    ledger_hash: str | None = None
    slot: int | None = None

    def __post_init__(self) -> None:
        _required_string("anchor id", self.anchor_id)
        _required_string("network", self.network)
        if not isinstance(self.asset, AssetIdentity):
            raise ValueError("asset identity required")
        if not isinstance(self.amount, AssetAmount):
            raise ValueError("asset amount required")
        if self.reference_kind not in {"transaction_hash", "signature"}:
            raise ValueError("unsupported reference kind")
        _required_string("reference", self.reference)
        if self.finality not in {_VALIDATED, _FINALIZED}:
            raise ValueError("unsupported finality")
        if self.completeness != _COMPLETE:
            raise ValueError("validated anchors require complete records")
        if self.evidence_class != _LEDGER_FACT:
            raise ValueError("anchor must remain a ledger-derived fact")
        _required_string("result state", self.result_state)
        _required_string("source endpoint", self.source_endpoint)
        if type(self.source_methods) is not tuple or not self.source_methods:
            raise ValueError("source methods must be a non-empty tuple")
        if any(not isinstance(item, str) or not item for item in self.source_methods):
            raise ValueError("source methods must contain strings")
        if self.ledger_index is not None and (
            type(self.ledger_index) is not int or self.ledger_index < 0
        ):
            raise ValueError("ledger index must be a nonnegative integer")
        if self.ledger_hash is not None:
            _required_string("ledger hash", self.ledger_hash)
        if self.slot is not None and (type(self.slot) is not int or self.slot < 0):
            raise ValueError("slot must be a nonnegative integer")


@dataclass(frozen=True)
class ValidatedAnchorSet:
    """Validated facts plus explicitly unpromoted route context."""

    anchors: tuple[ValidatedLedgerAnchor, ...]
    route_context_class: str
    route_context_limit: str
    prohibited_inferences: tuple[str, ...]

    def __post_init__(self) -> None:
        if type(self.anchors) is not tuple or not self.anchors:
            raise ValueError("anchor set must contain anchors")
        if any(not isinstance(item, ValidatedLedgerAnchor) for item in self.anchors):
            raise ValueError("invalid anchor")
        if len({item.reference for item in self.anchors}) != len(self.anchors):
            raise ValueError("duplicate anchor reference")
        if self.route_context_class != "REPORTED_NOT_CANONICAL":
            raise ValueError("route context must remain unpromoted")
        _required_string("route context limit", self.route_context_limit)
        if type(self.prohibited_inferences) is not tuple:
            raise ValueError("prohibited inferences must be a tuple")

    @property
    def route_link_status(self) -> str:
        """Return the bounded status of the reported cross-chain relationship."""
        return "UNPROMOTED"

    @property
    def asset_keys(self) -> tuple[str, ...]:
        return tuple(item.asset.key for item in self.anchors)


def from_r004_fixture(fixture: Mapping[str, object]) -> ValidatedAnchorSet:
    """Parse the checked-in R004 fixture without creating route edges."""
    if not isinstance(fixture, Mapping):
        raise ValueError("fixture object required")
    if fixture.get("schema_version") != _R004_SCHEMA:
        raise ValueError("unsupported R004 schema")
    if fixture.get("status") != _R004_STATUS:
        raise ValueError("R004 route status must remain unpromoted")

    source_rows = {}
    for raw in fixture.get("source_methods", ()):
        row = _mapping("source method", raw)
        network = _required_string("source network", row.get("network"))
        if network in source_rows:
            raise ValueError("duplicate source network")
        methods = row.get("methods")
        if not isinstance(methods, list) or not methods or any(
            not isinstance(item, str) or not item for item in methods
        ):
            raise ValueError("source methods must be a non-empty string list")
        source_rows[network] = row

    identities = {}
    for raw in fixture.get("network_asset_matrix", ()):
        row = _mapping("asset matrix item", raw)
        network = _required_string("asset network", row.get("network"))
        symbol = _required_string("native asset", row.get("asset"))
        if row.get("asset_type") != "native" or row.get("issuer") is not None:
            raise ValueError("R004 adapter accepts native assets only")
        identity = AssetIdentity(network, "native", symbol)
        key = (network, symbol)
        if key in identities:
            raise ValueError("duplicate network asset identity")
        identities[key] = identity

    anchors = []
    raw_anchors = fixture.get("anchors")
    if not isinstance(raw_anchors, list) or not raw_anchors:
        raise ValueError("R004 fixture requires anchors")
    for raw in raw_anchors:
        row = _mapping("anchor", raw)
        anchor_id = _required_string("anchor id", row.get("id"))
        network = _required_string("anchor network", row.get("network"))
        symbol = _required_string("anchor asset", row.get("native_asset"))
        asset = identities.get((network, symbol))
        if asset is None:
            raise ValueError("anchor asset is absent from the identity matrix")
        source = source_rows.get(network)
        if source is None:
            raise ValueError("anchor source is absent")
        reference = row.get("transaction_hash")
        reference_kind = "transaction_hash"
        if reference is None:
            reference = row.get("signature")
            reference_kind = "signature"
        reference = _required_string("anchor reference", reference)

        if network in {"xahau", "xrpl"}:
            if row.get("validated") is not True or row.get("transaction_result") != "tesSUCCESS":
                raise ValueError("Xahau/XRPL anchor is not a validated success")
            finality = _VALIDATED
            result_state = "tesSUCCESS"
        elif network == "solana":
            if row.get("commitment") != "finalized" or row.get("execution_error") is not None:
                raise ValueError("Solana anchor is not finalized successfully")
            finality = _FINALIZED
            result_state = "finalized"
        else:
            raise ValueError("unsupported R004 network")

        amount = row.get("amount_decimal")
        if amount is None:
            amount = row.get("net_transfer_decimal")
        amount = _required_string("anchor amount", amount)
        source_endpoint = _required_string("source endpoint", source.get("endpoint"))
        methods = tuple(source["methods"])
        ledger_index = _optional_int("ledger index", row.get("ledger_index"))
        slot = _optional_int("slot", row.get("slot"))
        ledger_hash = row.get("ledger_hash")
        if ledger_hash is not None:
            ledger_hash = _required_string("ledger hash", ledger_hash)

        anchors.append(ValidatedLedgerAnchor(
            anchor_id=anchor_id,
            network=network,
            asset=asset,
            amount=AssetAmount(asset, amount),
            reference_kind=reference_kind,
            reference=reference,
            finality=finality,
            completeness=_COMPLETE,
            evidence_class=_LEDGER_FACT,
            result_state=result_state,
            source_endpoint=source_endpoint,
            source_methods=methods,
            ledger_index=ledger_index,
            ledger_hash=ledger_hash,
            slot=slot,
        ))

    route_context = _mapping("route context", fixture.get("route_context"))
    if route_context.get("evidence_class") != "REPORTED_NOT_CANONICAL":
        raise ValueError("R004 route context cannot be promoted")
    limit = _required_string("route context limit", route_context.get("limit"))
    prohibited = fixture.get("prohibited_inferences", ())
    if not isinstance(prohibited, list) or any(not isinstance(item, str) for item in prohibited):
        raise ValueError("prohibited inferences must be a string list")

    return ValidatedAnchorSet(
        anchors=tuple(anchors),
        route_context_class="REPORTED_NOT_CANONICAL",
        route_context_limit=limit,
        prohibited_inferences=tuple(prohibited),
    )


def from_r005_slice_fixture(fixture: Mapping[str, object]) -> ValidatedAnchorSet:
    """Parse the partial finalized Solana slice without promoting its context."""
    if not isinstance(fixture, Mapping):
        raise ValueError("fixture object required")
    if fixture.get("schema_version") != "hyperfabric.evernode_solana_route_slice.v1":
        raise ValueError("unsupported R005 slice schema")
    if fixture.get("status") != "partial_finalized_slice":
        raise ValueError("R005 slice must remain partial")
    source = _mapping("R005 source", fixture.get("source"))
    if source.get("method") != "getTransaction":
        raise ValueError("R005 source must use getTransaction")
    if source.get("commitment") != "finalized" or source.get("max_supported_transaction_version") != 0:
        raise ValueError("R005 source must be finalized and version-bounded")
    source_endpoint = _required_string("source endpoint", source.get("endpoint"))
    program_id = _required_string("program id", source.get("program_id"))
    instruction_log = _required_string("instruction log", source.get("instruction_log"))
    if not program_id or instruction_log != "FinalizeTransferSol":
        raise ValueError("unsupported R005 Solana source")

    asset = AssetIdentity("solana", "native", "SOL")
    anchors = []
    raw_anchors = fixture.get("anchors")
    if not isinstance(raw_anchors, list) or not raw_anchors:
        raise ValueError("R005 slice requires anchors")
    for raw in raw_anchors:
        row = _mapping("R005 anchor", raw)
        if row.get("evidence_class") != _LEDGER_FACT:
            raise ValueError("R005 anchor must remain a ledger-derived fact")
        if row.get("execution_error") is not None:
            raise ValueError("R005 anchor has an execution error")
        anchor_id = _required_string("R005 anchor id", row.get("id"))
        signature = _required_string("R005 signature", row.get("signature"))
        slot = _optional_int("R005 slot", row.get("slot"))
        if slot is None:
            raise ValueError("R005 anchor requires a slot")
        delta_lamports = _required_string("R005 lamport delta", row.get("delta_lamports"))
        delta_sol = _required_string("R005 SOL delta", row.get("delta_sol"))
        try:
            sender_delta = int(row["sender_pre_lamports"]) - int(row["sender_post_lamports"])
            receiver_delta = int(row["receiver_post_lamports"]) - int(row["receiver_pre_lamports"])
            declared_delta = int(delta_lamports)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("R005 balance fields must be integer strings") from exc
        if sender_delta != receiver_delta or receiver_delta != declared_delta:
            raise ValueError("R005 sender and receiver deltas do not reconcile")
        anchors.append(ValidatedLedgerAnchor(
            anchor_id=anchor_id,
            network="solana",
            asset=asset,
            amount=AssetAmount(asset, delta_sol),
            reference_kind="signature",
            reference=signature,
            finality=_FINALIZED,
            completeness=_COMPLETE,
            evidence_class=_LEDGER_FACT,
            result_state="finalized",
            source_endpoint=source_endpoint,
            source_methods=("getTransaction",),
            slot=slot,
        ))

    reported = _mapping("R005 reported context", fixture.get("reported_context"))
    if reported.get("evidence_class") != "REPORTED_NOT_CANONICAL":
        raise ValueError("R005 reported context cannot be promoted")
    limit = _required_string("R005 context limit", reported.get("limit"))
    prohibited = fixture.get("prohibited_inferences", ())
    if not isinstance(prohibited, list) or any(not isinstance(item, str) for item in prohibited):
        raise ValueError("R005 prohibited inferences must be a string list")
    return ValidatedAnchorSet(
        anchors=tuple(anchors),
        route_context_class="REPORTED_NOT_CANONICAL",
        route_context_limit=limit,
        prohibited_inferences=tuple(prohibited),
    )
