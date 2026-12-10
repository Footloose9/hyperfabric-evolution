"""Strict offline, synthetic XRPL account_tx JSON-shape observation adapter.

This is an educational decoder for invented API-v2-like response bytes. It
does not communicate with a ledger, validate signatures/checksums or confirm
provider claims. A synthetic recorded result is never authenticated finality,
account ownership, a trading fill, or a financial authorization.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Context, Decimal, InvalidOperation, localcontext
from hashlib import sha256
import json
import re

from .identity import canonical_issued_currency

MAX_CAPTURE_BYTES = 128 * 1024
MAX_PAGE_ENTRIES = 32
_HEX64 = re.compile(r"[0-9A-Fa-f]{64}\Z")
_HEX48 = re.compile(r"[0-9A-Fa-f]{48}\Z")
_DECIMAL_TEXT = re.compile(r"[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]{1,3})?\Z")
_SIM = re.compile(r"sim:[a-z][a-z0-9_-]{0,47}\Z")
_TEC = re.compile(r"tec[A-Z0-9_]+\Z")
_AMM_TYPES = frozenset({
    "AMMCreate", "AMMDelete", "AMMDeposit", "AMMWithdraw",
    "AMMVote", "AMMBid", "AMMClawback",
})


@dataclass(frozen=True)
class SyntheticCapture:
    """Caller-specified provenance, not a qualified live network identity."""
    network: str
    provider: str
    method: str
    account: str
    captured_utc: str


@dataclass(frozen=True)
class OfferReductionObservation:
    """Synthetic ledger-entry amount reductions; not net account transfers."""
    offer_id: str | None
    disposition: str
    reason: str
    taker_gets_asset: str | None = None
    taker_gets_reduction: str | None = None
    taker_pays_asset: str | None = None
    taker_pays_reduction: str | None = None
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


@dataclass(frozen=True)
class OfflineTransaction:
    transaction_hash: str | None
    ledger_hash: str | None
    ledger_index: int | None
    transaction_type: str | None
    transaction_result: str | None
    recorded_outcome: str
    effect_state: str
    reason: str
    asset_identity: str | None = None
    delivered_value: str | None = None
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"
    synthetic_entry_sha256: str | None = None
    transaction_index: int | None = None
    parent_batch_id: str | None = None
    declared_inner_count: int | None = None
    offer_reductions: tuple[OfferReductionObservation, ...] = ()


@dataclass(frozen=True)
class BatchReceiptObservation:
    """Reported same-page parent linkage, never membership or execution proof."""
    parent_hash: str
    child_hashes: tuple[str, ...]
    disposition: str
    reason: str
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


@dataclass(frozen=True)
class OfflinePage:
    disposition: str
    reason: str
    raw_content_sha256: str | None
    provider: str | None
    network: str | None
    rpc_method: str | None
    captured_utc: str | None
    ledger_index_min: int | None
    ledger_index_max: int | None
    pagination: str
    source_validated_claim: bool
    transactions: tuple[OfflineTransaction, ...]
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"
    batch_receipts: tuple[BatchReceiptObservation, ...] = ()


def _utc(value: object) -> bool:
    if not isinstance(value, str) or len(value) > 45:
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.utcoffset() == timedelta(0)
    except (ValueError, TypeError):
        return False


def _positive_decimal(value: object, *, integer: bool) -> bool:
    if not isinstance(value, str) or not 0 < len(value) <= 80:
        return False
    if integer and re.fullmatch(r"[0-9]+", value) is None:
        return False
    if not integer and _DECIMAL_TEXT.fullmatch(value) is None:
        return False
    try:
        number = Decimal(value)
    except InvalidOperation:
        return False
    if not number.is_finite() or number <= 0:
        return False
    if integer:
        return number == number.to_integral_value()
    digits = list(number.as_tuple().digits)
    while len(digits) > 1 and digits[-1] == 0:
        digits.pop()
    # Conservative public teaching subset; not canonical XRPL serialization.
    return len(digits) <= 16 and -96 <= number.adjusted() <= 80


def _delivered(value: object) -> tuple[str, str] | None:
    """Parse only metadata.delivered_amount, never requested DeliverMax/Amount."""
    if isinstance(value, str):
        if (_positive_decimal(value, integer=True)
                and int(value) <= 100_000_000_000_000_000):
            return ("xrpl:synthetic:native:XRP", value)
        return None
    if not isinstance(value, dict):
        return None
    if set(value) == {"currency", "issuer", "value"}:
        currency, issuer, amount = (
            value["currency"], value["issuer"], value["value"]
        )
        canonical = canonical_issued_currency(currency, allow_lowercase_hex=True)
        if (canonical is not None
                and isinstance(issuer, str) and _SIM.fullmatch(issuer)
                and _positive_decimal(amount, integer=False)):
            return (f"xrpl:synthetic:issued:{canonical}:{issuer}", amount)
        return None
    if set(value) == {"mpt_issuance_id", "value"}:
        issuance, amount = value["mpt_issuance_id"], value["value"]
        if (isinstance(issuance, str) and _HEX48.fullmatch(issuance)
                and _positive_decimal(amount, integer=True)
                and int(amount) <= (2**63 - 1)):
            return (f"xrpl:synthetic:mpt:{issuance.upper()}", amount)
    return None


def _no_duplicate_keys(pairs: list[tuple[str, object]]) -> dict:
    obj = {}
    for name, value in pairs:
        if name in obj:
            raise ValueError("duplicate JSON key")
        obj[name] = value
    return obj


def _reject_constant(value: str):
    raise ValueError("nonstandard JSON constant")


def _tx(entry: object, *, min_index: int, max_index: int,
        page_validated: bool) -> OfflineTransaction:
    claim_digest = None

    def incomplete(reason: str, *, outcome: str = "NOT_ESTABLISHED",
                   effect: str = "INCONCLUSIVE") -> OfflineTransaction:
        return OfflineTransaction(
            h if isinstance(h, str) else None,
            lh if isinstance(lh, str) else None,
            idx if type(idx) is int else None,
            typ if isinstance(typ, str) else None,
            result if isinstance(result, str) else None,
            outcome, effect, reason,
            synthetic_entry_sha256=claim_digest,
        )

    h, lh, idx, typ, result = None, None, None, None, None
    if not isinstance(entry, dict):
        return incomplete("MALFORMED_ENTRY", effect="REFUSE")
    h, lh, idx = entry.get("hash"), entry.get("ledger_hash"), entry.get("ledger_index")
    tx, meta = entry.get("tx_json"), entry.get("meta")
    typ = tx.get("TransactionType") if isinstance(tx, dict) else None
    result = meta.get("TransactionResult") if isinstance(meta, dict) else None
    if (not isinstance(h, str) or not _HEX64.fullmatch(h)
            or not isinstance(lh, str) or not _HEX64.fullmatch(lh)
            or type(idx) is not int or not min_index <= idx <= max_index
            or not isinstance(tx, dict) or not isinstance(meta, dict)
            or not isinstance(typ, str) or not typ
            or not isinstance(tx.get("Account"), str)
            or _SIM.fullmatch(tx["Account"]) is None
            or ("Destination" in tx and (
                not isinstance(tx["Destination"], str)
                or _SIM.fullmatch(tx["Destination"]) is None))
            or type(entry.get("validated")) is not bool
            or ("hash" in tx and (
                not isinstance(tx["hash"], str)
                or tx["hash"].upper() != h.upper()))
            or ("ledger_index" in tx and (
                type(tx["ledger_index"]) is not int
                or tx["ledger_index"] != idx))):
        return incomplete("INVALID_TRANSACTION_ANCHOR", effect="REFUSE")
    if "AffectedNodes" in meta and not isinstance(meta["AffectedNodes"], list):
        return incomplete("MALFORMED_AFFECTED_NODES", effect="REFUSE")
    if ("TransactionIndex" in meta and
            (type(meta["TransactionIndex"]) is not int or
             not 0 <= meta["TransactionIndex"] <= 0xFFFFFFFF)):
        return incomplete("INVALID_TRANSACTION_INDEX", effect="REFUSE")
    if "ParentBatchID" in meta:
        parent = meta["ParentBatchID"]
        if (not isinstance(parent, str) or not _HEX64.fullmatch(parent)
                or parent.upper() == h.upper() or typ == "Batch"):
            return incomplete("INVALID_PARENT_BATCH_ID", effect="REFUSE")
    if result != "tesSUCCESS" and (
        not isinstance(result, str) or not _TEC.fullmatch(result)
    ):
        return incomplete("INVALID_VALIDATED_RESULT", effect="REFUSE")
    # Hex-encoded transaction and ledger hashes are case-insensitive identities.
    # Normalize only known hex anchors: account labels, currency codes and all
    # other claimed fields preserve their original case-sensitive semantics.
    normalized_entry = dict(entry)
    normalized_entry["hash"] = h.upper()
    normalized_entry["ledger_hash"] = lh.upper()
    if "ParentBatchID" in meta:
        normalized_meta = dict(meta)
        normalized_meta["ParentBatchID"] = meta["ParentBatchID"].upper()
        normalized_entry["meta"] = normalized_meta
    if "hash" in tx:
        normalized_tx = dict(tx)
        normalized_tx["hash"] = tx["hash"].upper()
        normalized_entry["tx_json"] = normalized_tx
    # Canonicalize the full *invented* entry for cross-source claim comparison.
    # This is not the XRPL signed transaction hash and proves no ledger fact.
    try:
        claim_digest = sha256(json.dumps(
            normalized_entry, sort_keys=True, separators=(",", ":"),
            ensure_ascii=True, allow_nan=False,
        ).encode("ascii")).hexdigest().upper()
    except (TypeError, ValueError, OverflowError):
        return incomplete("INVALID_TRANSACTION_CLAIM", effect="REFUSE")
    if not (page_validated and entry["validated"]):
        return incomplete("SOURCE_NOT_VALIDATED")
    if result.startswith("tec"):
        return incomplete("VALIDATED_FAILURE_NO_INTENDED_EFFECT",
                          outcome="VALIDATED_FAILED",
                          effect="NO_INTENDED_EFFECT")
    outcome = "VALIDATED_SUCCESS"
    if typ == "Payment":
        parsed = _delivered(meta.get("delivered_amount"))
        if parsed is None:
            return incomplete("DELIVERED_AMOUNT_ABSENT_OR_UNQUALIFIED",
                              outcome=outcome)
        asset_key, amount = parsed
        return OfflineTransaction(
            h, lh, idx, typ, result, outcome,
            "SIMULATED_DELIVERY_METADATA_ONLY",
            "NO_ACCOUNT_OWNERSHIP_OR_PATH_PROOF",
            asset_key, amount,
            synthetic_entry_sha256=claim_digest,
        )
    if typ == "OfferCreate":
        effect, reason = "INCONCLUSIVE", "OFFER_CREATED_OR_REMOVED_NOT_FILL_PROOF"
    elif typ == "OfferCancel":
        effect, reason = "NO_FILL_CLAIM", "CANCELLATION_NOT_TRADE_PROOF"
    elif typ in _AMM_TYPES:
        effect, reason = "INCONCLUSIVE", "AMM_LEDGER_STATE_NOT_EXECUTION_PRICE"
    elif typ == "Batch":
        nested = tx.get("RawTransactions")
        if not isinstance(nested, list) or not 2 <= len(nested) <= 8:
            return incomplete("INVALID_BATCH_SHAPE", effect="REFUSE",
                              outcome=outcome)
        effect, reason = "INCONCLUSIVE", "BATCH_OUTER_SUCCESS_NOT_INNER_SUCCESS"
    elif typ in ("AccountSet", "TrustSet", "SetRegularKey"):
        effect, reason = "INCONCLUSIVE", "ISSUER_OR_ACCOUNT_FLAGS_NOT_DERIVED"
    else:
        effect, reason = "INCONCLUSIVE", "UNSUPPORTED_EFFECT_MAPPING"
    return OfflineTransaction(
        h, lh, idx, typ, result, outcome, effect, reason,
        synthetic_entry_sha256=claim_digest,
    )


def _offer_reductions(meta: dict, tx_type: str) -> tuple[OfferReductionObservation, ...]:
    # The existing delivery parser supplies bounded positive amounts and full
    # canonical asset identities. This first subset excludes MPT Offer amounts.
    observations = []
    seen = set()
    duplicate = False
    for wrapper in meta.get("AffectedNodes", []):
        if not isinstance(wrapper, dict):
            continue
        for action, node in wrapper.items():
            if not isinstance(node, dict) or node.get("LedgerEntryType") != "Offer":
                continue
            key = node.get("LedgerIndex")
            if not isinstance(key, str) or not _HEX64.fullmatch(key):
                observations.append(OfferReductionObservation(
                    None, "INCONCLUSIVE", "INVALID_OFFER_ID"))
                continue
            key = key.upper()
            if key in seen:
                duplicate = True
            seen.add(key)
            def unknown(reason):
                return OfferReductionObservation(key, "INCONCLUSIVE", reason)
            if len(wrapper) != 1 or action not in ("CreatedNode", "ModifiedNode", "DeletedNode"):
                observations.append(unknown("INVALID_OFFER_NODE_WRAPPER"))
                continue
            if action != "ModifiedNode":
                observations.append(unknown("CREATION_OR_DELETION_NOT_REDUCTION_PROOF"))
                continue
            if tx_type not in ("Payment", "OfferCreate"):
                observations.append(unknown("UNSUPPORTED_REDUCTION_CONTEXT"))
                continue
            previous, final = node.get("PreviousFields"), node.get("FinalFields")
            if not isinstance(previous, dict) or not isinstance(final, dict):
                observations.append(unknown("MISSING_OFFER_AMOUNT_FIELDS"))
                continue
            values = [_delivered(fields.get(side)) for side in ("TakerGets", "TakerPays")
                      for fields in (previous, final)]
            if any(value is None or ":mpt:" in value[0] for value in values):
                observations.append(unknown("MISSING_OR_UNQUALIFIED_OFFER_AMOUNTS"))
                continue
            gets_before, gets_after, pays_before, pays_after = values
            if (gets_before[0] != gets_after[0] or pays_before[0] != pays_after[0]
                    or gets_before[0] == pays_before[0]):
                observations.append(unknown("CONTRADICTORY_OFFER_ASSET_IDENTITY"))
                continue
            # Bounded issued values have at most 16 significant digits and
            # adjusted exponents -96..80. 220 digits cover exact subtraction
            # across that range, independent of caller decimal context.
            with localcontext(Context(prec=220)):
                gets = Decimal(gets_before[1]) - Decimal(gets_after[1])
                pays = Decimal(pays_before[1]) - Decimal(pays_after[1])
            if gets <= 0 or pays <= 0:
                observations.append(unknown("BOTH_SIDES_MUST_DECREASE"))
                continue
            observations.append(OfferReductionObservation(
                key, "SYNTHETIC_OFFER_REDUCTION", "ENTRY_DELTA_NOT_NET_TRANSFER",
                gets_before[0], format(gets, "f"), pays_before[0], format(pays, "f")))
    if duplicate:
        return tuple(OfferReductionObservation(
            item.offer_id, "INCONCLUSIVE", "DUPLICATED_OFFER_NODE_ID")
            for item in observations)
    return tuple(observations)


def _with_receipt_anchors(assessment: OfflineTransaction, entry: object) -> OfflineTransaction:
    # Only retain anchors from structurally accepted entries, including tec.
    if assessment.effect_state == "REFUSE" or not isinstance(entry, dict):
        return assessment
    meta, tx = entry["meta"], entry["tx_json"]
    nested = tx.get("RawTransactions")
    count = (len(nested) if assessment.transaction_type == "Batch"
             and isinstance(nested, list) and 2 <= len(nested) <= 8 else None)
    parent = meta.get("ParentBatchID")
    return replace(assessment, transaction_index=meta.get("TransactionIndex"),
                   parent_batch_id=parent.upper() if parent else None,
                   declared_inner_count=count,
                   offer_reductions=_offer_reductions(meta, assessment.transaction_type)
                   if assessment.recorded_outcome == "VALIDATED_SUCCESS" else ())


def _batch_receipts(txs: tuple[OfflineTransaction, ...]) -> tuple[BatchReceiptObservation, ...]:
    """Link only observed receipts; account_tx is not a complete ledger."""
    by_hash = {t.transaction_hash.upper(): t for t in txs
               if t.transaction_hash is not None}
    groups = {t.transaction_hash.upper(): [] for t in txs
              if t.transaction_type == "Batch" and t.transaction_hash is not None}
    for t in txs:
        if t.parent_batch_id is not None:
            groups.setdefault(t.parent_batch_id, []).append(t)
    output = []
    for key, children in sorted(groups.items()):
        outer = by_hash.get(key)
        ids = tuple(sorted(t.transaction_hash.upper() for t in children))
        state, reason = "INCONCLUSIVE", "PARENT_NOT_IN_CAPTURE"
        if outer is not None:
            if outer.transaction_type != "Batch":
                state, reason = "CONFLICT", "PARENT_IS_NOT_BATCH"
            elif children and outer.recorded_outcome != "VALIDATED_SUCCESS":
                state, reason = "CONFLICT", "PARENT_NOT_SUCCESSFUL"
            elif not children:
                reason = "NO_INNER_RECEIPTS_IN_CAPTURE"
            elif any((t.ledger_index != outer.ledger_index or
                      t.ledger_hash.upper() != outer.ledger_hash.upper())
                     for t in children):
                state, reason = "CONFLICT", "PARENT_CHILD_LEDGER_MISMATCH"
            elif (outer.declared_inner_count is not None and
                  len(children) > outer.declared_inner_count):
                state, reason = "CONFLICT", "RECEIPT_COUNT_EXCEEDS_DECLARATION"
            elif outer.transaction_index is None or any(
                    t.transaction_index is None for t in children):
                reason = "TRANSACTION_ORDER_NOT_ESTABLISHED"
            elif (len({t.transaction_index for t in children}) != len(children)
                  or any(t.transaction_index <= outer.transaction_index
                         for t in children)):
                state, reason = "CONFLICT", "CONTRADICTORY_RECEIPT_ORDER"
            else:
                state, reason = "LINKED_SYNTHETIC_RECEIPTS", "NOT_COMPLETE_BATCH_OR_MEMBERSHIP_PROOF"
        output.append(BatchReceiptObservation(key, ids, state, reason))
    return tuple(output)


def assess_synthetic_account_tx(raw_bytes: bytes, capture: SyntheticCapture) -> OfflinePage:
    """Read a single fabricated account_tx response; never call network APIs.

    Even a valid API-shaped response remains an unauthenticated source claim.
    PAGE_END_ONLY is not proof of global account-history completeness.
    """
    provider = capture.provider if isinstance(capture, SyntheticCapture) else None
    network = capture.network if isinstance(capture, SyntheticCapture) else None
    method = capture.method if isinstance(capture, SyntheticCapture) else None
    observed = capture.captured_utc if isinstance(capture, SyntheticCapture) else None
    digest = (sha256(raw_bytes).hexdigest().upper()
              if isinstance(raw_bytes, bytes) else None)

    def report(state, reason, *, lmin=None, lmax=None, pagination="UNKNOWN",
               validated=False, txs=(), batch_receipts=()):
        return OfflinePage(state, reason, digest, provider, network, method,
                           observed, lmin, lmax, pagination, validated, tuple(txs),
                           batch_receipts=tuple(batch_receipts))

    if (not isinstance(capture, SyntheticCapture)
            or capture.network != "xrpl:synthetic"
            or capture.method != "account_tx"
            or not isinstance(capture.provider, str)
            or not _SIM.fullmatch(capture.provider)
            or not isinstance(capture.account, str)
            or not _SIM.fullmatch(capture.account)
            or not _utc(capture.captured_utc)):
        return report("REFUSE", "NON_SYNTHETIC_OR_MALFORMED_CAPTURE")
    if not isinstance(raw_bytes, bytes) or not 0 < len(raw_bytes) <= MAX_CAPTURE_BYTES:
        return report("REFUSE", "UNBOUNDED_OR_EMPTY_SOURCE_BYTES")
    try:
        page = json.loads(
            raw_bytes.decode("utf-8"), object_pairs_hook=_no_duplicate_keys,
            parse_constant=_reject_constant,
        )
    except (UnicodeError, ValueError, TypeError, RecursionError):
        return report("REFUSE", "INVALID_OR_AMBIGUOUS_JSON")
    if not isinstance(page, dict) or not isinstance(page.get("result"), dict):
        return report("REFUSE", "MISSING_RESULT")
    result = page["result"]
    if result.get("error"):
        return report("INCONCLUSIVE", "PROVIDER_ERROR:" + str(result["error"])[:60])
    if result.get("status") != "success" or result.get("account") != capture.account:
        return report("REFUSE", "SOURCE_ACCOUNT_OR_STATUS_MISMATCH")
    lo, hi, txs = (
        result.get("ledger_index_min"), result.get("ledger_index_max"),
        result.get("transactions"),
    )
    if (type(lo) is not int or type(hi) is not int or lo <= 0 or hi < lo
            or type(result.get("validated")) is not bool
            or not isinstance(txs, list) or len(txs) > MAX_PAGE_ENTRIES):
        return report("REFUSE", "INVALID_RANGE_VALIDATION_OR_CAPACITY")
    marker = result.get("marker")
    if marker is not None and not (
        isinstance(marker, str) and 0 < len(marker) <= 512 or
        isinstance(marker, dict) and 0 < len(marker) <= 24
    ):
        return report("REFUSE", "INVALID_PAGINATION_MARKER")
    pagination = "MARKER_PRESENT_PARTIAL" if marker is not None else "PAGE_END_ONLY"
    assessments = tuple(
        _with_receipt_anchors(_tx(item, min_index=lo, max_index=hi,
                                  page_validated=result["validated"]), item)
        for item in txs
    )
    hashes = [item.transaction_hash.upper() for item in assessments
              if item.transaction_hash is not None]
    if len(hashes) != len(set(hashes)):
        return report("INCONCLUSIVE", "DUPLICATED_TRANSACTION_ANCHOR",
                      lmin=lo, lmax=hi, pagination=pagination,
                      validated=result["validated"], txs=assessments)
    if any(item.effect_state == "REFUSE" for item in assessments):
        return report("INCONCLUSIVE", "ONE_OR_MORE_MALFORMED_TRANSACTION_RECORDS",
                      lmin=lo, lmax=hi, pagination=pagination,
                      validated=result["validated"], txs=assessments)
    if not result["validated"]:
        return report("INCONCLUSIVE", "PAGE_VALIDATION_NOT_ESTABLISHED",
                      lmin=lo, lmax=hi, pagination=pagination,
                      validated=False, txs=assessments)
    # A page-level validated claim cannot override a transaction's own
    # validated=False flag. Otherwise source-comparison can mistake a
    # disputed transaction for two corroborating validated observations.
    if any(item.reason == "SOURCE_NOT_VALIDATED" for item in assessments):
        return report("INCONCLUSIVE", "TRANSACTION_VALIDATION_NOT_ESTABLISHED",
                      lmin=lo, lmax=hi, pagination=pagination,
                      validated=True, txs=assessments)
    batches = _batch_receipts(assessments)
    if any(item.disposition == "CONFLICT" for item in batches):
        return report("INCONCLUSIVE", "CONTRADICTORY_BATCH_RECEIPT_LINK",
                      lmin=lo, lmax=hi, pagination=pagination,
                      validated=True, txs=assessments, batch_receipts=batches)
    # Position uniqueness is ledger-wide, not scoped to a single Batch.
    positions = [(t.ledger_hash.upper(), t.transaction_index) for t in assessments
                 if t.transaction_index is not None]
    if len(positions) != len(set(positions)):
        return report("INCONCLUSIVE", "DUPLICATED_LEDGER_TRANSACTION_POSITION",
                      lmin=lo, lmax=hi, pagination=pagination,
                      validated=True, txs=assessments)
    return report("SIMULATED_PAGE_OBSERVATION", "SOURCE_STATEMENTS_ONLY_NOT_CONSENSUS",
                  lmin=lo, lmax=hi, pagination=pagination,
                  validated=True, txs=assessments, batch_receipts=batches)


def _hex_id(value: str | None) -> str | None:
    """Normalize case of syntactically hexadecimal identities only."""
    return value.upper() if isinstance(value, str) else value


def compare_synthetic_page_sources(left: OfflinePage, right: OfflinePage) -> str:
    """Cross-check fabricated claims; matching sources are not consensus."""
    if not isinstance(left, OfflinePage) or not isinstance(right, OfflinePage):
        return "INCONCLUSIVE"
    if left.disposition != "SIMULATED_PAGE_OBSERVATION" or (
        right.disposition != "SIMULATED_PAGE_OBSERVATION"
    ):
        return "INCONCLUSIVE"
    if left.network != right.network or left.rpc_method != right.rpc_method:
        return "CONFLICT"
    lmap = {_hex_id(t.transaction_hash): t for t in left.transactions
            if t.transaction_hash and t.effect_state != "REFUSE"}
    rmap = {_hex_id(t.transaction_hash): t for t in right.transactions
            if t.transaction_hash and t.effect_state != "REFUSE"}
    shared = set(lmap) & set(rmap)
    if not shared:
        return "NO_SHARED_EVENT"
    if any(
        lmap[key].synthetic_entry_sha256 is None
        or rmap[key].synthetic_entry_sha256 is None
        for key in shared
    ):
        return "INCONCLUSIVE"
    if any((
        _hex_id(lmap[key].ledger_hash), lmap[key].ledger_index,
        lmap[key].transaction_type, lmap[key].transaction_result,
        lmap[key].asset_identity, lmap[key].delivered_value,
        lmap[key].synthetic_entry_sha256,
    ) != (
        _hex_id(rmap[key].ledger_hash), rmap[key].ledger_index,
        rmap[key].transaction_type, rmap[key].transaction_result,
        rmap[key].asset_identity, rmap[key].delivered_value,
        rmap[key].synthetic_entry_sha256,
    ) for key in shared):
        return "CONFLICT"
    if left.provider == right.provider:
        return "NOT_INDEPENDENT"
    return "MATCHING_SYNTHETIC_CLAIMS_NOT_ATTESTED"
