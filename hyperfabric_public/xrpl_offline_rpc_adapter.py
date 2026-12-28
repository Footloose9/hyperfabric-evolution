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
MAX_LEDGER_INDEX = 0xFFFFFFFF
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
class ReserveLegObservation:
    asset_identity: str
    ledger_entry_id: str
    before: str
    after: str
    delta: str


@dataclass(frozen=True)
class AMMReserveObservation:
    """Synthetic paired reserve deltas, not route or execution attribution."""
    amm_id: str
    pool_account: str | None
    disposition: str
    reason: str
    legs: tuple[ReserveLegObservation, ...] = ()
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


@dataclass(frozen=True)
class AccountBalanceObservation:
    """A reported ledger entry delta, not account ownership or trade profit."""
    account: str
    asset_identity: str
    ledger_entry_id: str
    before: str | None
    after: str
    delta: str
    source_kind: str
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


@dataclass(frozen=True)
class FeeObservation:
    disposition: str
    reason: str
    declared_drops: str | None = None
    rule_payer: str | None = None
    observed_net_drops: str | None = None
    modeled_nonfee_drops: str | None = None
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


@dataclass(frozen=True)
class PoolBalanceLink:
    """A reference to one existing balance observation, not another movement."""
    amm_id: str
    pool_account: str
    ledger_entry_id: str
    asset_identity: str


@dataclass(frozen=True)
class EconomicReconciliation:
    """Within one synthetic transaction only; never global economic completeness."""
    disposition: str
    reason: str
    pool_balance_links: tuple[PoolBalanceLink, ...] = ()
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


@dataclass(frozen=True)
class AccountFundingObservation:
    """Role links to existing movements, not new amounts or ownership proof."""
    disposition: str
    reason: str
    sender_entry_id: str | None = None
    destination_entry_id: str | None = None
    reserve_state: str = "HISTORICAL_RESERVE_NOT_ESTABLISHED"
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


@dataclass(frozen=True)
class AccountSettingObservation:
    """One reported AccountRoot bit transition, not a permission grant."""
    disposition: str
    reason: str
    account: str | None = None
    ledger_entry_id: str | None = None
    setting: str | None = None
    before_flags: int | None = None
    after_flags: int | None = None
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


@dataclass(frozen=True)
class TrustLineSettingObservation:
    """One reported side-specific setting, not authenticated transfer rights."""
    disposition: str
    reason: str
    actor: str | None = None
    counterparty: str | None = None
    ledger_entry_id: str | None = None
    currency: str | None = None
    low_account: str | None = None
    high_account: str | None = None
    side: str | None = None
    setting: str | None = None
    issuer_asset_identity: str | None = None
    before_flags: int | None = None
    after_flags: int | None = None
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"
    amendment_context: str | None = None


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
    amm_reserves: tuple[AMMReserveObservation, ...] = ()
    balance_observations: tuple[AccountBalanceObservation, ...] = ()
    balance_observation_state: str = "NOT_ESTABLISHED"
    fee_observation: FeeObservation | None = None
    economic_reconciliation: EconomicReconciliation | None = None
    funding_observation: AccountFundingObservation | None = None
    account_setting_observation: AccountSettingObservation | None = None
    trust_line_setting_observation: TrustLineSettingObservation | None = None
    declared_inner_types: tuple[str, ...] = ()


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


_NATIVE_KEY = "xrpl:synthetic:native:XRP"
_NEUTRAL_BALANCE_ISSUER = "rrrrrrrrrrrrrrrrrrrrBZbvji"  # Public protocol ACCOUNT_ONE.
_AMM_NODE_FLAG = 0x01000000


def _pool_asset(asset):
    if asset == {"currency": "XRP"}:
        return _NATIVE_KEY
    if not isinstance(asset, dict) or set(asset) != {"currency", "issuer"}:
        return None
    parsed = _delivered(dict(asset, value="1"))
    return parsed[0] if parsed else None


def _valid_hex(value):
    return isinstance(value, str) and _HEX64.fullmatch(value) is not None


def _reserve_leg(asset, node_id, before, after):
    if before is None or after is None:
        return None
    with localcontext(Context(prec=220)):
        delta = Decimal(after) - Decimal(before)
    if not delta:
        return None
    return ReserveLegObservation(asset, node_id, before, after, format(delta, "f"))


def _issued_reserve(value, currency, pool_is_low):
    # RippleState.Balance is from the low account's perspective; its issuer
    # field is neutral, NOT the token's issuing account.
    if not isinstance(value, dict) or set(value) != {"currency", "issuer", "value"}:
        return None
    if (canonical_issued_currency(value["currency"], allow_lowercase_hex=True) != currency
            or value["issuer"] != _NEUTRAL_BALANCE_ISSUER):
        return None
    amount = value["value"]
    if not isinstance(amount, str):
        return None
    if pool_is_low:
        positive = amount
    else:
        if not amount.startswith("-"):
            return None
        positive = amount[1:]
    return positive if _positive_decimal(positive, integer=False) else None


def _amm_reserve_observations(meta):
    # Narrow subset: explicit modified AMM entry AND both modified reserve
    # nodes in the same metadata. Missing nodes are not zero or unchanged.
    nodes = []
    seen = set()
    ambiguous = False
    for wrapper in meta.get("AffectedNodes", []):
        if not isinstance(wrapper, dict) or len(wrapper) != 1:
            ambiguous = True
            continue
        action, node = next(iter(wrapper.items()))
        if not isinstance(node, dict):
            ambiguous = True
            continue
        if node.get("LedgerEntryType") not in ("AMM", "AccountRoot", "RippleState"):
            continue
        key = node.get("LedgerIndex")
        if not _valid_hex(key):
            ambiguous = True
            continue
        key = key.upper()
        if key in seen:
            ambiguous = True
        seen.add(key)
        nodes.append((action, key, node))
    output = []
    for action, key, node in nodes:
        if node.get("LedgerEntryType") != "AMM":
            continue
        final, previous = node.get("FinalFields"), node.get("PreviousFields", {})
        pool = final.get("Account") if isinstance(final, dict) else None
        pool = pool if isinstance(pool, str) and _SIM.fullmatch(pool) else None
        def unknown(reason):
            return AMMReserveObservation(key, pool, "INCONCLUSIVE", reason)
        if ambiguous:
            output.append(unknown("AMBIGUOUS_RESERVE_NODE_SET"))
            continue
        if action != "ModifiedNode" or pool is None or not isinstance(previous, dict):
            output.append(unknown("UNQUALIFIED_AMM_ANCHOR"))
            continue
        pair = (_pool_asset(final.get("Asset")), _pool_asset(final.get("Asset2")))
        if (None in pair or pair[0] == pair[1]
                or any(field in previous for field in ("Account", "Asset", "Asset2"))):
            output.append(unknown("UNQUALIFIED_AMM_ASSET_PAIR"))
            continue
        # Two distinct AMM anchors cannot both identify the same pool account.
        if sum(1 for _, _, candidate in nodes
               if candidate.get("LedgerEntryType") == "AMM"
               and isinstance(candidate.get("FinalFields"), dict)
               and candidate["FinalFields"].get("Account") == pool) != 1:
            output.append(unknown("AMBIGUOUS_AMM_ACCOUNT"))
            continue
        legs = []
        for asset in pair:
            candidates = []
            if asset == _NATIVE_KEY:
                for kind, entry_id, reserve in nodes:
                    fields = reserve.get("FinalFields")
                    if reserve.get("LedgerEntryType") != "AccountRoot" or not isinstance(fields, dict):
                        continue
                    ammid = fields.get("AMMID")
                    if fields.get("Account") != pool and not (
                            _valid_hex(ammid) and ammid.upper() == key):
                        continue
                    prev = reserve.get("PreviousFields")
                    if (kind != "ModifiedNode" or fields.get("Account") != pool
                            or not _valid_hex(ammid) or ammid.upper() != key
                            or not isinstance(prev, dict)
                            or any(f in prev for f in ("AMMID", "Account"))):
                        candidates.append(None)
                        continue
                    before, after = _delivered(prev.get("Balance")), _delivered(fields.get("Balance"))
                    candidates.append(_reserve_leg(asset, entry_id, before[1], after[1])
                                      if before and after and before[0] == after[0] == asset else None)
            else:
                _, _, _, currency, issuer = asset.split(":", 4)
                for kind, entry_id, reserve in nodes:
                    fields = reserve.get("FinalFields")
                    if reserve.get("LedgerEntryType") != "RippleState" or not isinstance(fields, dict):
                        continue
                    low, high = fields.get("LowLimit"), fields.get("HighLimit")
                    if not isinstance(low, dict) or not isinstance(high, dict):
                        continue
                    endpoints = (low.get("issuer"), high.get("issuer"))
                    if endpoints not in ((pool, issuer), (issuer, pool)):
                        continue
                    currencies = tuple(canonical_issued_currency(limit.get("currency"),
                                       allow_lowercase_hex=True) for limit in (low, high))
                    if currency not in currencies:
                        continue
                    flags, prev = fields.get("Flags"), reserve.get("PreviousFields")
                    if (kind != "ModifiedNode" or currencies != (currency, currency)
                            or type(flags) is not int or not 0 <= flags <= 0xFFFFFFFF
                            or not flags & _AMM_NODE_FLAG or not isinstance(prev, dict)
                            or any(f in prev for f in ("LowLimit", "HighLimit", "Flags"))):
                        candidates.append(None)
                        continue
                    pool_is_low = endpoints[0] == pool
                    before = _issued_reserve(prev.get("Balance"), currency, pool_is_low)
                    after = _issued_reserve(fields.get("Balance"), currency, pool_is_low)
                    candidates.append(_reserve_leg(asset, entry_id, before, after))
            if len(candidates) != 1 or candidates[0] is None:
                break
            legs.append(candidates[0])
        if len(legs) != 2 or legs[0].ledger_entry_id == legs[1].ledger_entry_id:
            output.append(unknown("MISSING_OR_CONTRADICTORY_RESERVE_LEGS"))
            continue
        output.append(AMMReserveObservation(
            key, pool, "SYNTHETIC_PAIRED_RESERVE_DELTAS",
            "RESERVE_CHANGE_NOT_TRADE_OR_PRICE_PROOF", tuple(legs)))
    return tuple(output)


def _native_balance(value):
    if (not isinstance(value, str) or not 0 < len(value) <= 80
            or re.fullmatch(r"[0-9]+", value) is None):
        return None
    number = int(value)
    return number if number <= 100_000_000_000_000_000 else None


def _signed_line_balance(value, currency):
    if (not isinstance(value, dict) or set(value) != {"currency", "issuer", "value"}
            or canonical_issued_currency(value["currency"], allow_lowercase_hex=True) != currency
            or value["issuer"] != _NEUTRAL_BALANCE_ISSUER):
        return None
    amount = value["value"]
    if not isinstance(amount, str) or not 0 < len(amount) <= 80:
        return None
    magnitude = amount[1:] if amount.startswith("-") else amount
    if _DECIMAL_TEXT.fullmatch(magnitude) is None:
        return None
    number = Decimal(amount)
    if number.is_zero():
        return Decimal(0)
    return number if _positive_decimal(magnitude, integer=False) else None


def _account_balance_observations(meta):
    # This is intentionally NOT a full balance sheet. A missing entry is not
    # evidence of zero holdings or a complete set of affected assets.
    seen_ids, seen_accounts, seen_lines = set(), set(), set()
    output = []
    incomplete = False
    for wrapper in meta.get("AffectedNodes", []):
        if not isinstance(wrapper, dict) or len(wrapper) != 1:
            return "AMBIGUOUS_BALANCE_EVIDENCE", ()
        action, node = next(iter(wrapper.items()))
        if not isinstance(node, dict):
            return "AMBIGUOUS_BALANCE_EVIDENCE", ()
        key = node.get("LedgerIndex")
        if not _valid_hex(key) or key.upper() in seen_ids:
            return "AMBIGUOUS_BALANCE_EVIDENCE", ()
        key = key.upper()
        seen_ids.add(key)
        kind = node.get("LedgerEntryType")
        if kind not in ("AccountRoot", "RippleState"):
            continue
        if action not in ("ModifiedNode", "CreatedNode", "DeletedNode"):
            return "AMBIGUOUS_BALANCE_EVIDENCE", ()
        final = node.get("NewFields" if action == "CreatedNode" else "FinalFields")
        prev = node.get("PreviousFields") if action == "ModifiedNode" else {}
        if not isinstance(final, dict) or not isinstance(prev, dict):
            return "AMBIGUOUS_BALANCE_EVIDENCE", ()
        if kind == "AccountRoot":
            account = final.get("Account")
            if (not isinstance(account, str) or _SIM.fullmatch(account) is None
                    or account in seen_accounts or "Account" in prev):
                return "AMBIGUOUS_BALANCE_EVIDENCE", ()
            seen_accounts.add(account)
            if action == "DeletedNode":
                incomplete = True
                continue
            if action == "ModifiedNode" and "Balance" not in prev:
                continue
            after = _native_balance(final.get("Balance"))
            before = _native_balance(prev.get("Balance")) if action == "ModifiedNode" else None
            if after is None or (action == "ModifiedNode" and before is None):
                return "AMBIGUOUS_BALANCE_EVIDENCE", ()
            delta = after - (before if before is not None else 0)
            if delta:
                output.append(AccountBalanceObservation(
                    account, _NATIVE_KEY, key, str(before) if before is not None else None,
                    str(after), str(delta), "CREATED_ACCOUNT_ROOT" if before is None else "MODIFIED_ACCOUNT_ROOT"))
            continue
        # Resolve line identity even for lifecycle-only or non-balance
        # records, so duplicate identities cannot evade the evidence check.
        low, high = final.get("LowLimit"), final.get("HighLimit")
        if (not isinstance(low, dict) or not isinstance(high, dict)
                or any(name in prev for name in ("LowLimit", "HighLimit"))):
            return "AMBIGUOUS_BALANCE_EVIDENCE", ()
        a, z = low.get("issuer"), high.get("issuer")
        currency = canonical_issued_currency(low.get("currency"), allow_lowercase_hex=True)
        if (not isinstance(a, str) or not isinstance(z, str)
                or not _SIM.fullmatch(a) or not _SIM.fullmatch(z) or a == z
                or currency is None
                or canonical_issued_currency(high.get("currency"), allow_lowercase_hex=True) != currency):
            return "AMBIGUOUS_BALANCE_EVIDENCE", ()
        line_key = (currency, *sorted((a, z)))
        if line_key in seen_lines:
            return "AMBIGUOUS_BALANCE_EVIDENCE", ()
        seen_lines.add(line_key)
        # Creation/deletion and default-field omissions need separate lifecycle
        # qualification. This subset handles explicit modified RippleState.
        if action != "ModifiedNode":
            incomplete = True
            continue
        if "Balance" not in prev:
            continue
        before = _signed_line_balance(prev.get("Balance"), currency)
        after = _signed_line_balance(final.get("Balance"), currency)
        if before is None or after is None:
            return "AMBIGUOUS_BALANCE_EVIDENCE", ()
        # The sign chooses the holder and issuer. A zero crossing is two
        # different asset identities, never a ticker-level net amount.
        with localcontext(Context(prec=220)):
            for holder, issuer, factor in ((a, z, 1), (z, a, -1)):
                start = max(Decimal(0), before * factor)
                end = max(Decimal(0), after * factor)
                delta = end - start
                if delta:
                    asset = f"xrpl:synthetic:issued:{currency}:{issuer}"
                    output.append(AccountBalanceObservation(
                        holder, asset, key, format(start, "f"), format(end, "f"),
                        format(delta, "f"), "MODIFIED_RIPPLESTATE_HOLDER"))
    return ("PARTIAL_BALANCE_OBSERVATIONS" if incomplete else "BOUNDED_BALANCE_OBSERVATIONS",
            tuple(output))


def _fee_observation(tx, meta, balance_state, balances):
    amount = _native_balance(tx.get("Fee"))
    if amount is None:
        return FeeObservation("INCONCLUSIVE", "MISSING_OR_INVALID_DECLARED_FEE")
    declared = str(amount)
    def unknown(reason):
        return FeeObservation("INCONCLUSIVE", reason, declared)
    # No automatic attribution for delegation, sponsorship or Batch inner
    # receipts. The declared Fee is not necessarily the amount actually paid.
    if (any(f in tx for f in ("Delegate", "Sponsor", "SponsorFlags", "SponsorSignature"))
            or "ParentBatchID" in meta or tx.get("TransactionType") == "Batch"):
        return unknown("SPECIAL_FEE_PAYER_OR_BATCH_CONTEXT")
    flags = tx.get("Flags", 0)
    if (type(flags) is not int or flags not in (0, 0x80000000)
            or tx.get("TransactionType") not in ("Payment", "OfferCreate", "OfferCancel", "AccountSet", "TrustSet")
            or amount == 0 or meta.get("TransactionResult") == "tecINSUFF_FEE"):
        return unknown("UNQUALIFIED_FEE_RULE")
    if balance_state != "BOUNDED_BALANCE_OBSERVATIONS":
        return unknown("BALANCE_EVIDENCE_UNQUALIFIED")
    payer = tx["Account"]
    matches = [v for v in balances if v.account == payer and v.asset_identity == _NATIVE_KEY
               and v.source_kind == "MODIFIED_ACCOUNT_ROOT"]
    if len(matches) != 1 or int(matches[0].before) < amount:
        return unknown("PAYER_BALANCE_NOT_ESTABLISHED")
    net = int(matches[0].delta)
    # This is only a rule-based decomposition of the claimed net change.
    # It is not independent proof of fee destruction or trade proceeds.
    return FeeObservation("SYNTHETIC_FEE_DECOMPOSITION", "DECLARED_FEE_RULE_NOT_AUTHENTICATED",
                          declared, payer, str(net), str(net + amount))


def _account_funding_observation(tx, meta, assessment, balance_state, balances, fee):
    """Narrow ordinary direct-XRP account creation; no reserve or ownership inference."""
    if tx.get("TransactionType") != "Payment":
        return None

    def unknown(reason):
        return AccountFundingObservation("INCONCLUSIVE", reason)

    nodes = meta.get("AffectedNodes", [])
    created = [w["CreatedNode"] for w in nodes
               if isinstance(w, dict) and isinstance(w.get("CreatedNode"), dict)
               and w["CreatedNode"].get("LedgerEntryType") == "AccountRoot"]
    if not created:
        return AccountFundingObservation("NOT_ESTABLISHED", "NO_REPORTED_ACCOUNTROOT_CREATION")
    if assessment.recorded_outcome != "VALIDATED_SUCCESS":
        return unknown("ACCOUNT_CREATION_REQUIRES_SUCCESS")
    if (len(nodes) != 2 or len(created) != 1
            or balance_state != "BOUNDED_BALANCE_OBSERVATIONS"):
        return unknown("CREATION_OR_BALANCE_EVIDENCE_AMBIGUOUS")
    # Positive qualification uses a closed teaching profile, not a list of
    # known special-payment fields that could miss an unfamiliar extension.
    if (set(tx) - {"TransactionType", "Account", "Destination", "DeliverMax",
                   "Fee", "Flags", "Sequence", "SourceTag", "DestinationTag",
                   "hash", "ledger_index"}
            or "ParentBatchID" in meta
            or fee is None or fee.disposition != "SYNTHETIC_FEE_DECOMPOSITION"
            or fee.rule_payer != tx["Account"]):
        return unknown("ORDINARY_DIRECT_PAYMENT_CONTEXT_UNQUALIFIED")
    sender, destination = tx["Account"], tx.get("Destination")
    if not isinstance(destination, str) or destination == sender:
        return unknown("DISTINCT_DESTINATION_REQUIRED")
    if set(created[0]) != {"LedgerEntryType", "LedgerIndex", "NewFields"}:
        return unknown("CONTRADICTORY_CREATION_NODE_SHAPE")
    modified = [w["ModifiedNode"] for w in nodes if "ModifiedNode" in w]
    if (len(modified) != 1 or modified[0].get("LedgerEntryType") != "AccountRoot"
            or set(modified[0]) - {"LedgerEntryType", "LedgerIndex", "FinalFields",
                                   "PreviousFields", "PreviousTxnID", "PreviousTxnLgrSeq"}):
        return unknown("CONTRADICTORY_SENDER_NODE_SHAPE")
    sender_final, sender_previous = modified[0]["FinalFields"], modified[0]["PreviousFields"]
    # Only ordinary account fields are supported in this narrow fixture.
    # AMMID, VaultID, future pseudo-account markers and unsupported changes
    # cannot silently pass merely because the balance arithmetic agrees.
    if (set(sender_final) - {"Account", "Balance", "Sequence", "Flags",
                             "OwnerCount", "AccountTxnID"}
            or set(sender_previous) - {"Balance", "Sequence", "AccountTxnID"}
            or any("Sequence" in f and (type(f["Sequence"]) is not int
                   or not 1 <= f["Sequence"] <= MAX_LEDGER_INDEX)
                   for f in (sender_final, sender_previous))
            or any(k in sender_final and (type(sender_final[k]) is not int
                   or not 0 <= sender_final[k] <= MAX_LEDGER_INDEX)
                   for k in ("Flags", "OwnerCount"))):
        return unknown("UNSUPPORTED_SENDER_ACCOUNT_FIELDS")
    fields = created[0].get("NewFields")
    # Deliberately narrow fixture subset; pseudo accounts and unsupported
    # new-account settings are not ordinary direct funding.
    if (not isinstance(fields, dict)
            or set(fields) - {"Account", "Balance", "Sequence", "OwnerCount", "Flags"}
            or any(type(fields.get(k, 0)) is not int or fields.get(k, 0) != 0
                   for k in ("OwnerCount", "Flags"))
            or ("Sequence" in fields and (type(fields["Sequence"]) is not int
                or not 1 <= fields["Sequence"] <= MAX_LEDGER_INDEX))):
        return unknown("UNSUPPORTED_CREATED_ACCOUNT_FIELDS")
    if fields.get("Account") != destination:
        return unknown("CREATED_ACCOUNT_DESTINATION_MISMATCH")
    if assessment.asset_identity != _NATIVE_KEY:
        return unknown("NATIVE_DELIVERY_NOT_ESTABLISHED")
    delivered = _native_balance(assessment.delivered_value)
    requested = _native_balance(tx.get("DeliverMax"))
    if delivered is None or delivered == 0 or requested != delivered:
        return unknown("DIRECT_REQUEST_AND_DELIVERY_MISMATCH")
    credits = [v for v in balances if v.account == destination
               and v.asset_identity == _NATIVE_KEY
               and v.source_kind == "CREATED_ACCOUNT_ROOT"]
    debits = [v for v in balances if v.account == sender
              and v.asset_identity == _NATIVE_KEY
              and v.source_kind == "MODIFIED_ACCOUNT_ROOT"]
    if len(balances) != 2 or len(credits) != 1 or len(debits) != 1:
        return unknown("SENDER_AND_CREATION_MOVEMENTS_NOT_ESTABLISHED")
    credit, debit = credits[0], debits[0]
    if (credit.before is not None or int(credit.after) != delivered
            or int(credit.delta) != delivered
            or int(debit.delta) != -(delivered + int(fee.declared_drops))
            or int(fee.modeled_nonfee_drops) != -delivered):
        return unknown("DIRECT_FUNDING_AMOUNT_CONTRADICTION")
    return AccountFundingObservation(
        "SYNTHETIC_DIRECT_FUNDING_RECONCILED",
        "REPORTED_CREATION_DELIVERY_AND_DEBIT_AGREE",
        debit.ledger_entry_id, credit.ledger_entry_id)


# AccountSet selectors are enum values, not transaction or ledger bit masks.
# Narrow reversible subset; irreversible and signer settings are separate work.
_ACCOUNT_SETTING_SELECTORS = {
    1: ("REQUIRE_DEST_TAG", 0x00020000),
    2: ("REQUIRE_AUTH", 0x00040000),
    3: ("DISALLOW_XRP_ADVISORY", 0x00080000),
    7: ("GLOBAL_FREEZE", 0x00400000),
    8: ("DEFAULT_RIPPLE", 0x00800000),
}


def _uint32(value):
    return type(value) is int and 0 <= value <= 0xFFFFFFFF


def _account_setting_observation(tx, meta, assessment, balance_state):
    """Reconcile supplied command and one explicit stored-bit transition."""
    if tx.get("TransactionType") != "AccountSet":
        return None

    def unknown(reason):
        return AccountSettingObservation("INCONCLUSIVE", reason)

    if assessment.recorded_outcome != "VALIDATED_SUCCESS":
        return unknown("ACCOUNT_SETTING_REQUIRES_SUCCESS")
    if (set(tx) - {"TransactionType", "Account", "SetFlag", "ClearFlag",
                   "Flags", "Fee", "Sequence", "hash", "ledger_index"}
            or "ParentBatchID" in meta
            or not _uint32(tx.get("Flags", 0))
            or tx.get("Flags", 0) not in (0, 0x80000000)
            or ("Sequence" in tx and
                (not _uint32(tx["Sequence"]) or tx["Sequence"] == 0))):
        return unknown("UNSUPPORTED_ACCOUNTSET_CONTEXT")
    commands = [k for k in ("SetFlag", "ClearFlag") if k in tx]
    if len(commands) != 1:
        return unknown("SINGLE_ACCOUNTSET_SELECTOR_REQUIRED")
    command = commands[0]
    selector = tx[command]
    if not _uint32(selector):
        return unknown("INVALID_ACCOUNTSET_SELECTOR")
    if selector in (6, 16):
        return unknown("IRREVERSIBLE_SETTING_NOT_QUALIFIED")
    if selector not in _ACCOUNT_SETTING_SELECTORS:
        return unknown("UNSUPPORTED_ACCOUNTSET_SELECTOR")
    nodes = meta.get("AffectedNodes", [])
    if len(nodes) != 1 or balance_state != "BOUNDED_BALANCE_OBSERVATIONS":
        return unknown("ACCOUNT_SETTING_EVIDENCE_AMBIGUOUS")
    wrapper = nodes[0]
    if not isinstance(wrapper, dict) or set(wrapper) != {"ModifiedNode"}:
        return unknown("ACCOUNT_SETTING_MODIFIED_ROOT_REQUIRED")
    node = wrapper["ModifiedNode"]
    if (not isinstance(node, dict) or node.get("LedgerEntryType") != "AccountRoot"
            or not _valid_hex(node.get("LedgerIndex"))
            or set(node) - {"LedgerEntryType", "LedgerIndex", "FinalFields",
                            "PreviousFields", "PreviousTxnID", "PreviousTxnLgrSeq"}):
        return unknown("ACCOUNT_SETTING_ROOT_SHAPE_UNQUALIFIED")
    before, after = node.get("PreviousFields"), node.get("FinalFields")
    if (not isinstance(before, dict) or not isinstance(after, dict)
            or set(before) - {"Flags", "Balance", "Sequence"}
            or set(after) - {"Account", "Flags", "Balance", "Sequence", "OwnerCount"}
            or after.get("Account") != tx["Account"]
            or any("Sequence" in f and (not _uint32(f["Sequence"])
                   or f["Sequence"] == 0) for f in (before, after))
            or ("OwnerCount" in after and not _uint32(after["OwnerCount"]))):
        return unknown("ACCOUNT_SETTING_ACTOR_OR_FIELDS_UNQUALIFIED")
    prior, final = before.get("Flags"), after.get("Flags")
    if not _uint32(prior) or not _uint32(final):
        return unknown("EXPLICIT_UINT32_FLAG_STATES_REQUIRED")
    setting, mask = _ACCOUNT_SETTING_SELECTORS[selector]
    # NoFreeze prevents clearing an existing GlobalFreeze. Other historical
    # preconditions (e.g. RequireAuth and existing lines) are not authenticated.
    if selector == 7 and command == "ClearFlag" and prior & 0x00200000:
        return unknown("NOFREEZE_GLOBAL_CLEAR_NOT_QUALIFIED")
    expected = prior | mask if command == "SetFlag" else prior & ~mask
    if final != expected:
        return unknown("ACCOUNT_SETTING_STATE_CONTRADICTION")
    if prior == final:
        return unknown("NO_EXPLICIT_FLAG_TRANSITION")
    return AccountSettingObservation(
        "SYNTHETIC_ACCOUNT_SETTING_TRANSITION",
        "REPORTED_COMMAND_AND_STORED_BITS_AGREE",
        tx["Account"], node["LedgerIndex"].upper(), setting, prior, final)


# Separate transaction masks from the low/high stored RippleState masks.
_TRUST_SETTING_COMMANDS = {
    0x00010000: ("AUTHORIZE", 0x00040000, 0x00080000, True),
    0x00020000: ("NO_RIPPLE", 0x00100000, 0x00200000, True),
    0x00040000: ("NO_RIPPLE", 0x00100000, 0x00200000, False),
    0x00100000: ("FREEZE", 0x00400000, 0x00800000, True),
    0x00200000: ("FREEZE", 0x00400000, 0x00800000, False),
    0x00400000: ("DEEP_FREEZE", 0x02000000, 0x04000000, True),
    0x00800000: ("DEEP_FREEZE", 0x02000000, 0x04000000, False),
    # Only coherent same-direction combinations of the two freeze commands.
    0x00500000: ("FREEZE_AND_DEEP_FREEZE", 0x02400000, 0x04800000, True),
    0x00A00000: ("FREEZE_AND_DEEP_FREEZE", 0x02400000, 0x04800000, False),
}
_FREEZE_SETTINGS = frozenset({"FREEZE", "DEEP_FREEZE", "FREEZE_AND_DEEP_FREEZE"})


def _consistent_deep_freeze(flags):
    """Both sides must independently satisfy deep freeze implies freeze."""
    return ((not flags & 0x02000000 or bool(flags & 0x00400000))
            and (not flags & 0x04000000 or bool(flags & 0x00800000)))


def _trust_limit(value):
    if not isinstance(value, dict) or set(value) != {"currency", "issuer", "value"}:
        return None
    currency = canonical_issued_currency(value["currency"], allow_lowercase_hex=True)
    account, amount = value["issuer"], value["value"]
    if (currency is None or not isinstance(account, str) or not _SIM.fullmatch(account)
            or not isinstance(amount, str) or not 0 < len(amount) <= 80
            or not _DECIMAL_TEXT.fullmatch(amount)):
        return None
    number = Decimal(amount)
    if not number.is_zero() and not _positive_decimal(amount, integer=False):
        return None
    return currency, account, number


def _trust_line_setting_observation(tx, meta, assessment, balance_state):
    """Reconcile a supported flag operation with unchanged reported limits."""
    if tx.get("TransactionType") != "TrustSet":
        return None

    def unknown(reason):
        return TrustLineSettingObservation("INCONCLUSIVE", reason)

    if assessment.recorded_outcome != "VALIDATED_SUCCESS":
        return unknown("TRUST_SETTING_REQUIRES_SUCCESS")
    flags = tx.get("Flags")
    if (set(tx) - {"TransactionType", "Account", "LimitAmount", "Flags",
                   "Fee", "Sequence", "hash", "ledger_index"}
            or "ParentBatchID" in meta
            or not _uint32(flags)
            or ("Sequence" in tx and
                (not _uint32(tx["Sequence"]) or tx["Sequence"] == 0))):
        return unknown("UNSUPPORTED_TRUSTSET_CONTEXT")
    command = flags & ~0x80000000
    if command not in _TRUST_SETTING_COMMANDS:
        return unknown("SINGLE_SUPPORTED_TRUSTSET_COMMAND_REQUIRED")
    requested = _trust_limit(tx.get("LimitAmount"))
    if requested is None or requested[1] == tx["Account"]:
        return unknown("TRUSTSET_LIMIT_OR_COUNTERPARTY_UNQUALIFIED")
    nodes = meta.get("AffectedNodes", [])
    if len(nodes) != 2 or balance_state != "BOUNDED_BALANCE_OBSERVATIONS":
        return unknown("TRUST_SETTING_EVIDENCE_AMBIGUOUS")
    by_kind = {}
    for wrapper in nodes:
        if not isinstance(wrapper, dict) or set(wrapper) != {"ModifiedNode"}:
            return unknown("TRUST_SETTING_MODIFIED_NODES_REQUIRED")
        node = wrapper["ModifiedNode"]
        if (not isinstance(node, dict) or not _valid_hex(node.get("LedgerIndex"))
                or set(node) - {"LedgerEntryType", "LedgerIndex", "PreviousFields",
                                "FinalFields", "PreviousTxnID", "PreviousTxnLgrSeq"}
                or not isinstance(node.get("PreviousFields"), dict)
                or not isinstance(node.get("FinalFields"), dict)):
            return unknown("TRUST_SETTING_NODE_SHAPE_UNQUALIFIED")
        kind = node.get("LedgerEntryType")
        if kind not in ("AccountRoot", "RippleState") or kind in by_kind:
            return unknown("TRUST_SETTING_NODE_IDENTITIES_UNQUALIFIED")
        by_kind[kind] = node
    if set(by_kind) != {"AccountRoot", "RippleState"}:
        return unknown("TRUST_SETTING_NODE_IDENTITIES_UNQUALIFIED")
    root, line = by_kind["AccountRoot"], by_kind["RippleState"]
    rb, rf = root["PreviousFields"], root["FinalFields"]
    lb, lf = line["PreviousFields"], line["FinalFields"]
    actor = tx["Account"]
    root_flags = rf.get("Flags")
    # No reserve or other account-setting transitions in this subset.
    if (set(rb) - {"Balance", "Sequence"}
            or set(rf) - {"Account", "Balance", "Flags", "Sequence", "OwnerCount"}
            or rf.get("Account") != actor or not _uint32(root_flags)
            or ("OwnerCount" in rf and not _uint32(rf["OwnerCount"]))
            or any("Sequence" in f and (not _uint32(f["Sequence"])
                   or f["Sequence"] == 0) for f in (rb, rf))):
        return unknown("TRUST_SETTING_ACTOR_ROOT_UNQUALIFIED")
    fee, start, end = (_native_balance(tx.get("Fee")), _native_balance(rb.get("Balance")),
                       _native_balance(rf.get("Balance")))
    if fee is None or fee == 0 or start is None or end is None or start - end != fee:
        return unknown("TRUST_SETTING_FEE_ONLY_CONTEXT_UNQUALIFIED")
    # Missing PreviousFields changes are sparse claims, not proof of global state.
    # Explicit limit/balance/quality changes or unsupported line fields abstain.
    if (set(lb) != {"Flags"}
            or set(lf) - {"Flags", "LowLimit", "HighLimit", "Balance"}):
        return unknown("TRUST_SETTING_NOT_FLAG_ONLY")
    low, high = _trust_limit(lf.get("LowLimit")), _trust_limit(lf.get("HighLimit"))
    currency, peer, limit = requested
    if (low is None or high is None or low[0] != currency or high[0] != currency
            or {low[1], high[1]} != {actor, peer}):
        return unknown("TRUST_SETTING_LINE_IDENTITY_MISMATCH")
    side = "LOW" if low[1] == actor else "HIGH"
    if (low[2] if side == "LOW" else high[2]) != limit:
        return unknown("TRUST_SETTING_LIMIT_MISMATCH")
    balance = _signed_line_balance(lf.get("Balance"), currency)
    prior, final = lb.get("Flags"), lf.get("Flags")
    # Known ordinary and DeepFreeze masks only; AMM and other extensions abstain.
    if (balance is None or not _uint32(prior) or not _uint32(final)
            or (prior | final) & ~0x06FF0000
            or not _consistent_deep_freeze(prior)
            or not _consistent_deep_freeze(final)):
        return unknown("TRUST_SETTING_LINE_STATE_UNQUALIFIED")
    setting, low_mask, high_mask, enable = _TRUST_SETTING_COMMANDS[command]
    if setting == "AUTHORIZE" and not root_flags & 0x00040000:
        return unknown("TRUST_AUTH_REQUIREAUTH_NOT_REPORTED")
    if setting in _FREEZE_SETTINGS and root_flags & 0x00200000:
        return unknown("TRUST_FREEZE_NOFREEZE_CONTEXT_UNQUALIFIED")
    if setting == "NO_RIPPLE" and enable and (
            (side == "LOW" and balance < 0) or (side == "HIGH" and balance > 0)):
        return unknown("TRUST_NORIPPLE_NEGATIVE_ACTOR_BALANCE")
    mask = low_mask if side == "LOW" else high_mask
    expected = prior | mask if enable else prior & ~mask
    # A valid reported final state is insufficient if the command itself
    # would produce an invalid state (e.g. clearing ordinary freeze alone).
    if not _consistent_deep_freeze(expected):
        return unknown("TRUST_SETTING_FREEZE_DEPENDENCY_CONTRADICTION")
    if final != expected:
        return unknown("TRUST_SETTING_STATE_CONTRADICTION")
    if prior == final:
        return unknown("NO_EXPLICIT_TRUST_SETTING_TRANSITION")
    # Necessary reserve-bit consistency after a reported TrustSet. Do not
    # infer reserve sufficiency, the peer's default rippling setting, or a
    # historical owner count from these sparse claims.
    if ((low[2] > 0 or balance > 0 or final & 0x00400000)
            and not final & 0x00010000
            or (high[2] > 0 or balance < 0 or final & 0x00800000)
            and not final & 0x00020000):
        return unknown("TRUST_SETTING_REQUIRED_RESERVE_BIT_MISSING")
    asset = (f"xrpl:synthetic:issued:{currency}:{actor}"
             if setting == "AUTHORIZE" or setting in _FREEZE_SETTINGS else None)
    # DeepFreeze command flags depend on the amendment even when the
    # operation changes only ordinary freeze and no deep bit is present.
    amendment = ("DEEPFREEZE_RULES_CONDITIONAL_ACTIVATION_UNVERIFIED"
                 if command & 0x00C00000 or (prior | final) & 0x06000000 else None)
    return TrustLineSettingObservation(
        "SYNTHETIC_TRUST_SETTING_TRANSITION", "REPORTED_SIDE_AND_STORED_BITS_AGREE",
        actor, peer, line["LedgerIndex"].upper(), currency, low[1], high[1], side,
        setting, asset, prior, final, amendment_context=amendment)


def _reconcile_economic_views(balance_state, balances, reserves):
    # Balance observations are the amount-bearing records. Reserve links
    # merely identify roles of those SAME records within this transaction.
    # Offer reductions and fee decomposition are different views, not
    # additional account movements. No route ordering or profit is inferred.
    def decision(state, reason, links=()):
        return EconomicReconciliation(state, reason, tuple(links))
    if balance_state not in ("BOUNDED_BALANCE_OBSERVATIONS", "PARTIAL_BALANCE_OBSERVATIONS"):
        return decision("INCONCLUSIVE", "BALANCE_EVIDENCE_UNQUALIFIED")
    if not reserves:
        return decision("INCONCLUSIVE", "NO_REPORTED_AMM_RESERVE_VIEWS")
    by_key = {}
    for movement in balances:
        key = (movement.ledger_entry_id, movement.account, movement.asset_identity)
        if key in by_key:
            return decision("CONFLICT", "DUPLICATE_BALANCE_MOVEMENT_KEY")
        by_key[key] = movement
    incomplete = balance_state != "BOUNDED_BALANCE_OBSERVATIONS"
    links, used, pools, accounts = [], set(), set(), set()
    for reserve in reserves:
        if reserve.disposition != "SYNTHETIC_PAIRED_RESERVE_DELTAS":
            incomplete = True
            continue
        if (reserve.amm_id in pools or reserve.pool_account in accounts
                or reserve.pool_account is None or len(reserve.legs) != 2
                or len({leg.asset_identity for leg in reserve.legs}) != 2
                or len({leg.ledger_entry_id for leg in reserve.legs}) != 2):
            return decision("CONFLICT", "CONTRADICTORY_POOL_VIEW_IDENTITY")
        pools.add(reserve.amm_id)
        accounts.add(reserve.pool_account)
        pending = []
        for leg in reserve.legs:
            key = (leg.ledger_entry_id, reserve.pool_account, leg.asset_identity)
            if key in used:
                return decision("CONFLICT", "BALANCE_MOVEMENT_REUSED_BY_POOLS")
            movement = by_key.get(key)
            if movement is None:
                # A different identity at this same entry is contradictory;
                # an absent entry is a gap, not an implied zero balance.
                if any(k[0] == key[0] for k in by_key):
                    return decision("CONFLICT", "RESERVE_BALANCE_IDENTITY_MISMATCH")
                incomplete = True
                continue
            expected_kind = ("MODIFIED_ACCOUNT_ROOT" if leg.asset_identity == _NATIVE_KEY
                             else "MODIFIED_RIPPLESTATE_HOLDER")
            if (movement.source_kind != expected_kind or movement.before is None
                    or tuple(Decimal(v) for v in (movement.before, movement.after, movement.delta))
                    != tuple(Decimal(v) for v in (leg.before, leg.after, leg.delta))):
                return decision("CONFLICT", "RESERVE_BALANCE_QUANTITY_MISMATCH")
            pending.append((key, PoolBalanceLink(reserve.amm_id, reserve.pool_account,
                                                leg.ledger_entry_id, leg.asset_identity)))
        # Never present half of a pool pair as a reconciled pair.
        if len(pending) == 2:
            for key, link in pending:
                used.add(key)
                links.append(link)
    links.sort(key=lambda x: (x.amm_id, x.ledger_entry_id, x.asset_identity, x.pool_account))
    if incomplete or not links:
        return decision("PARTIAL", "UNRESOLVED_RESERVE_OR_BALANCE_EVIDENCE", links)
    return decision("SYNTHETIC_VIEWS_RECONCILED",
                    "SHARED_ENTRY_REFERENCES_NOT_INDEPENDENT_MOVEMENTS", links)


def _with_receipt_anchors(assessment: OfflineTransaction, entry: object) -> OfflineTransaction:
    # Only retain anchors from structurally accepted entries, including tec.
    if assessment.effect_state == "REFUSE" or not isinstance(entry, dict):
        return assessment
    meta, tx = entry["meta"], entry["tx_json"]
    nested = tx.get("RawTransactions")
    count = (len(nested) if assessment.transaction_type == "Batch"
             and isinstance(nested, list) and 2 <= len(nested) <= 8 else None)
    declared_types = ()
    if count is not None:
        candidates = []
        for wrapper in nested:
            raw_tx = wrapper.get("RawTransaction") if isinstance(wrapper, dict) else None
            typ = raw_tx.get("TransactionType") if isinstance(raw_tx, dict) else None
            if isinstance(typ, str) and typ:
                candidates.append(typ)
        if len(candidates) == len(nested):
            declared_types = tuple(candidates)
    parent = meta.get("ParentBatchID")
    balance_state, balances = ("NOT_ESTABLISHED", ())
    fee = None
    reserves = (_amm_reserve_observations(meta)
                if assessment.recorded_outcome == "VALIDATED_SUCCESS" else ())
    reconciliation = None
    funding = None
    setting = None
    trust_setting = None
    if assessment.recorded_outcome in ("VALIDATED_SUCCESS", "VALIDATED_FAILED"):
        balance_state, balances = _account_balance_observations(meta)
        fee = _fee_observation(tx, meta, balance_state, balances)
        reconciliation = _reconcile_economic_views(balance_state, balances, reserves)
        funding = _account_funding_observation(tx, meta, assessment, balance_state, balances, fee)
        setting = _account_setting_observation(tx, meta, assessment, balance_state)
        trust_setting = _trust_line_setting_observation(tx, meta, assessment, balance_state)
    return replace(assessment, transaction_index=meta.get("TransactionIndex"),
                   parent_batch_id=parent.upper() if parent else None,
                   declared_inner_count=count,
                   declared_inner_types=declared_types,
                   offer_reductions=_offer_reductions(meta, assessment.transaction_type)
                   if assessment.recorded_outcome == "VALIDATED_SUCCESS" else (),
                   amm_reserves=reserves,
                   balance_observations=balances, balance_observation_state=balance_state,
                   fee_observation=fee, economic_reconciliation=reconciliation,
                   funding_observation=funding, account_setting_observation=setting,
                   trust_line_setting_observation=trust_setting)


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
            elif (outer.declared_inner_types and any(
                    sum(t.transaction_type == typ for t in children) >
                    sum(declared == typ for declared in outer.declared_inner_types)
                    for typ in {t.transaction_type for t in children})):
                state, reason = "CONFLICT", "INNER_RECEIPT_TYPE_NOT_DECLARED"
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


def _ledger_anchor_conflict(txs: tuple[OfflineTransaction, ...]) -> bool:
    """Check claimed ledger identity and occupied positions, not consensus."""
    by_index: dict[int, str] = {}
    by_hash: dict[str, int] = {}
    positions: dict[tuple[str, int], str] = {}
    for t in txs:
        if (not isinstance(t.ledger_hash, str) or not _HEX64.fullmatch(t.ledger_hash)
                or type(t.ledger_index) is not int
                or not 1 <= t.ledger_index <= MAX_LEDGER_INDEX
                or not isinstance(t.transaction_hash, str)
                or not _HEX64.fullmatch(t.transaction_hash)):
            return True
        ledger = t.ledger_hash.upper()
        index = t.ledger_index
        if (by_index.setdefault(index, ledger) != ledger
                or by_hash.setdefault(ledger, index) != index):
            return True
        position = t.transaction_index
        if position is not None:
            if type(position) is not int or not 0 <= position <= 0xFFFFFFFF:
                return True
            if positions.setdefault((ledger, position), t.transaction_hash.upper()) != (
                    t.transaction_hash.upper()):
                return True
    return False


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
    if (type(lo) is not int or type(hi) is not int
            or not 1 <= lo <= hi <= MAX_LEDGER_INDEX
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
    if _ledger_anchor_conflict(assessments):
        return report("INCONCLUSIVE", "CONTRADICTORY_LEDGER_IDENTITY",
                      lmin=lo, lmax=hi, pagination=pagination,
                      validated=True, txs=assessments, batch_receipts=batches)
    return report("SIMULATED_PAGE_OBSERVATION", "SOURCE_STATEMENTS_ONLY_NOT_CONSENSUS",
                  lmin=lo, lmax=hi, pagination=pagination,
                  validated=True, txs=assessments, batch_receipts=batches)


_AMENDMENTS_ENTRY_ID = "7DB0788C020F02780A673DC74757F23823FA3014C1866E72CC4CD8B226CD6EF4"


@dataclass(frozen=True)
class HistoricalAmendmentObservation:
    """A linked synthetic parent-state claim, never authenticated rules."""
    disposition: str
    reason: str
    page_sha256: str | None = None
    context_sha256: str | None = None
    network: str | None = None
    provider: str | None = None
    transaction_hash: str | None = None
    ledger_hash: str | None = None
    parent_hash: str | None = None
    parent_index: int | None = None
    amendment_id: str | None = None
    majority_reported: bool | None = None
    applicability: str = "HISTORICAL_RULE_APPLICABILITY_NOT_AUTHENTICATED"
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


def _join_synthetic_parent_receipt(page_bytes, capture, transaction_hash,
                                   context_bytes, response_key):
    """Shared strict synthetic page/header/parent singleton receipt join."""
    if (type(capture) is not SyntheticCapture or type(page_bytes) is not bytes
            or not 0 < len(page_bytes) <= MAX_CAPTURE_BYTES
            or type(context_bytes) is not bytes
            or not 0 < len(context_bytes) <= MAX_CAPTURE_BYTES
            or type(transaction_hash) is not str or not _valid_hex(transaction_hash)):
        return "PARENT_CONTEXT_INPUT_UNQUALIFIED", None
    page = assess_synthetic_account_tx(page_bytes, capture)
    if page.disposition != "SIMULATED_PAGE_OBSERVATION":
        return "TRANSACTION_PAGE_UNQUALIFIED", None
    matches = [t for t in page.transactions if t.transaction_hash is not None
               and t.transaction_hash.upper() == transaction_hash.upper()]
    if len(matches) != 1 or matches[0].recorded_outcome not in (
            "VALIDATED_SUCCESS", "VALIDATED_FAILED"):
        return "TRANSACTION_ANCHOR_UNQUALIFIED", None
    tx = matches[0]
    try:
        ctx = json.loads(context_bytes.decode("utf-8"),
                         object_pairs_hook=_no_duplicate_keys, parse_constant=_reject_constant)
    except (UnicodeError, ValueError, TypeError, RecursionError):
        return "INVALID_OR_AMBIGUOUS_PARENT_JSON", None
    if (not isinstance(ctx, dict)
            or set(ctx) != {"network", "provider", "transaction_ledger",
                           "parent_ledger", response_key}
            or ctx["network"] != page.network or ctx["provider"] != page.provider):
        return "PARENT_CONTEXT_SOURCE_MISMATCH", None
    current, parent, response = (ctx[k] for k in
                                 ("transaction_ledger", "parent_ledger", response_key))
    if (not all(isinstance(v, dict) for v in (current, parent, response))
            or set(current) != {"ledger_index", "ledger_hash", "parent_hash", "validated"}
            or set(parent) != {"ledger_index", "ledger_hash", "validated"}
            or set(response) != {"ledger_index", "ledger_hash", "validated", "node"}
            or any(v["validated"] is not True or not _uint32(v["ledger_index"])
                   or v["ledger_index"] == 0 or not _valid_hex(v["ledger_hash"])
                   for v in (current, parent, response))
            or not _valid_hex(current["parent_hash"])):
        return "PARENT_HEADER_OR_RESPONSE_UNQUALIFIED", None
    curr_hash, parent_hash = current["ledger_hash"].upper(), parent["ledger_hash"].upper()
    if (current["ledger_index"] != tx.ledger_index or curr_hash != tx.ledger_hash.upper()
            or parent["ledger_index"] != current["ledger_index"] - 1
            or current["parent_hash"].upper() != parent_hash
            or parent_hash == curr_hash
            or response["ledger_index"] != parent["ledger_index"]
            or response["ledger_hash"].upper() != parent_hash):
        return "PARENT_LEDGER_LINK_CONTRADICTION", None
    # Reconcile the parent header against every existing page ledger anchor.
    for observed in page.transactions:
        if ((observed.ledger_index == parent["ledger_index"]) !=
                (observed.ledger_hash.upper() == parent_hash)):
            return "PARENT_PAGE_LEDGER_CONTRADICTION", None
    node = response["node"]
    # A well-formed modifier hash cannot refer to a transaction from a
    # later ledger, or to a different index than an explicit modifier index.
    # This cross-check is not proof that the transaction modified the object.
    if isinstance(node, dict) and _valid_hex(node.get("PreviousTxnID")):
        previous_id = node["PreviousTxnID"].upper()
        previous_index = node.get("PreviousTxnLgrSeq")
        for observed in page.transactions:
            if observed.transaction_hash.upper() == previous_id and (
                    observed.ledger_index > parent["ledger_index"]
                    or (_uint32(previous_index) and 1 <= previous_index <= parent["ledger_index"]
                        and observed.ledger_index != previous_index)):
                return "PARENT_MODIFIER_ANCHOR_CONTRADICTION", None
    return None, (page, tx, curr_hash, parent_hash, parent["ledger_index"], node)


def assess_synthetic_parent_amendment(
    page_bytes: bytes, capture: SyntheticCapture, transaction_hash: str,
    context_bytes: bytes, amendment_id: str,
) -> HistoricalAmendmentObservation:
    """Join one decoded transaction to a fictional parent Amendments receipt.

    The context is a closed teaching envelope, not a wire RPC specification.
    No header hash computation, state membership proof, or consensus check is
    performed. In particular, list absence does not imply inactive semantics.
    """
    page_digest = (sha256(page_bytes).hexdigest().upper()
                   if type(page_bytes) is bytes and len(page_bytes) <= MAX_CAPTURE_BYTES else None)
    context_digest = (sha256(context_bytes).hexdigest().upper()
                      if type(context_bytes) is bytes and len(context_bytes) <= MAX_CAPTURE_BYTES else None)

    def unknown(reason):
        return HistoricalAmendmentObservation("INCONCLUSIVE", reason,
                                              page_digest, context_digest)

    if type(amendment_id) is not str or not _valid_hex(amendment_id):
        return unknown("PARENT_CONTEXT_INPUT_UNQUALIFIED")
    reason, joined = _join_synthetic_parent_receipt(
        page_bytes, capture, transaction_hash, context_bytes, "amendments_response")
    if reason is not None:
        return unknown(reason)
    page, tx, curr_hash, parent_hash, parent_index, node = joined
    if (not isinstance(node, dict)
            or set(node) - {"LedgerEntryType", "index", "Flags", "Amendments",
                            "Majorities", "PreviousTxnID", "PreviousTxnLgrSeq"}
            or node.get("LedgerEntryType") != "Amendments"
            or not _valid_hex(node.get("index"))
            or node["index"].upper() != _AMENDMENTS_ENTRY_ID
            or not _uint32(node.get("Flags")) or node["Flags"] != 0
            or ("PreviousTxnID" in node and not _valid_hex(node["PreviousTxnID"]))
            or ("PreviousTxnLgrSeq" in node and (
                not _uint32(node["PreviousTxnLgrSeq"])
                or not 1 <= node["PreviousTxnLgrSeq"] <= parent_index))):
        return unknown("AMENDMENTS_ENTRY_UNQUALIFIED")
    # Omitted vectors mean empty in the protocol. Unknown object fields
    # abstain rather than treating a projection of a different schema as complete.
    enabled, majorities = node.get("Amendments", []), node.get("Majorities", [])
    if (not isinstance(enabled, list) or not isinstance(majorities, list)
            or any(not _valid_hex(item) for item in enabled)):
        return unknown("AMENDMENT_LIST_UNQUALIFIED")
    enabled_ids = {item.upper() for item in enabled}
    if len(enabled_ids) != len(enabled):
        return unknown("DUPLICATED_AMENDMENT_ID")
    majority_ids = set()
    for item in majorities:
        if not isinstance(item, dict) or set(item) != {"Majority"}:
            return unknown("MAJORITY_LIST_UNQUALIFIED")
        majority = item["Majority"]
        if (not isinstance(majority, dict) or set(majority) != {"Amendment", "CloseTime"}
                or not _valid_hex(majority["Amendment"]) or not _uint32(majority["CloseTime"])):
            return unknown("MAJORITY_LIST_UNQUALIFIED")
        key = majority["Amendment"].upper()
        if key in majority_ids or key in enabled_ids:
            return unknown("CONTRADICTORY_AMENDMENT_MEMBERSHIP")
        majority_ids.add(key)
    query = amendment_id.upper()
    return HistoricalAmendmentObservation(
        "REPORTED_ENABLED_IN_PARENT" if query in enabled_ids else "REPORTED_ABSENT_FROM_PARENT_LIST",
        "LINKED_SYNTHETIC_PARENT_STATE_ONLY", page_digest, context_digest,
        page.network, page.provider, tx.transaction_hash.upper(), curr_hash, parent_hash,
        parent_index, query, query in majority_ids)


_FEE_SETTINGS_ENTRY_ID = "4BC50C9B0D8515D3EAAE1E74B29A95804346C491EE1A95BF25E4AAB854A6A651"


@dataclass(frozen=True)
class HistoricalFeeSettingsObservation:
    """Reported parent snapshot, not an authenticated fee or reserve rule."""
    disposition: str
    reason: str
    page_sha256: str | None = None
    context_sha256: str | None = None
    network: str | None = None
    provider: str | None = None
    transaction_hash: str | None = None
    ledger_hash: str | None = None
    parent_hash: str | None = None
    parent_index: int | None = None
    encoding: str | None = None
    base_fee_drops: int | None = None
    reserve_base_drops: int | None = None
    reserve_increment_drops: int | None = None
    reference_fee_units: int | None = None
    previous_txn_id: str | None = None
    previous_txn_ledger: int | None = None
    applicability: str = "HISTORICAL_FEE_RESERVE_APPLICABILITY_NOT_AUTHENTICATED"
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


def assess_synthetic_parent_fee_settings(
    page_bytes: bytes, capture: SyntheticCapture, transaction_hash: str,
    context_bytes: bytes,
) -> HistoricalFeeSettingsObservation:
    """Decode one reported parent FeeSettings singleton; never query a ledger.

    Select the encoding by the fields actually supplied, not the observed
    amendment list. Neither format establishes transaction-time fee sufficiency.
    """
    page_digest = (sha256(page_bytes).hexdigest().upper()
                   if type(page_bytes) is bytes and len(page_bytes) <= MAX_CAPTURE_BYTES else None)
    context_digest = (sha256(context_bytes).hexdigest().upper()
                      if type(context_bytes) is bytes and len(context_bytes) <= MAX_CAPTURE_BYTES else None)

    def unknown(reason):
        return HistoricalFeeSettingsObservation("INCONCLUSIVE", reason,
                                                page_digest, context_digest)

    reason, joined = _join_synthetic_parent_receipt(
        page_bytes, capture, transaction_hash, context_bytes, "fee_settings_response")
    if reason is not None:
        return unknown(reason)
    page, tx, curr_hash, parent_hash, parent_index, node = joined
    common = {"LedgerEntryType", "index", "Flags", "PreviousTxnID", "PreviousTxnLgrSeq"}
    legacy = {"BaseFee", "ReferenceFeeUnits", "ReserveBase", "ReserveIncrement"}
    modern = {"BaseFeeDrops", "ReserveBaseDrops", "ReserveIncrementDrops"}
    if (not isinstance(node, dict) or node.get("LedgerEntryType") != "FeeSettings"
            or not _valid_hex(node.get("index"))
            or node["index"].upper() != _FEE_SETTINGS_ENTRY_ID
            or not _uint32(node.get("Flags")) or node["Flags"] != 0
            or ("PreviousTxnID" in node and not _valid_hex(node["PreviousTxnID"]))
            or ("PreviousTxnLgrSeq" in node and (
                not _uint32(node["PreviousTxnLgrSeq"])
                or not 1 <= node["PreviousTxnLgrSeq"] <= parent_index))):
        return unknown("FEE_SETTINGS_ENTRY_UNQUALIFIED")
    fields = set(node) - common
    units = None
    if fields == legacy:
        encoding = "LEGACY_HEX_UINT64"
        fee_text = node["BaseFee"]
        if (not isinstance(fee_text, str) or re.fullmatch(r"[0-9A-Fa-f]{1,16}", fee_text) is None
                or not all(_uint32(node[k]) for k in
                           ("ReferenceFeeUnits", "ReserveBase", "ReserveIncrement"))
                or node["ReferenceFeeUnits"] == 0):
            return unknown("LEGACY_FEE_FIELDS_UNQUALIFIED")
        fee = int(fee_text, 16)
        reserve, increment, units = (node[k] for k in
                                      ("ReserveBase", "ReserveIncrement", "ReferenceFeeUnits"))
    elif fields == modern:
        encoding = "NATIVE_DROPS"
        fee, reserve, increment = (_native_balance(node[k]) for k in
                                    ("BaseFeeDrops", "ReserveBaseDrops", "ReserveIncrementDrops"))
        if any(v is None for v in (fee, reserve, increment)):
            return unknown("NATIVE_FEE_FIELDS_UNQUALIFIED")
    else:
        return unknown("FEE_SETTINGS_FORMAT_UNQUALIFIED")
    return HistoricalFeeSettingsObservation(
        "REPORTED_PARENT_FEE_SETTINGS", "LINKED_SYNTHETIC_PARENT_STATE_ONLY",
        page_digest, context_digest, page.network, page.provider,
        tx.transaction_hash.upper(), curr_hash, parent_hash, parent_index,
        encoding, fee, reserve, increment, units,
        node["PreviousTxnID"].upper() if "PreviousTxnID" in node else None,
        node.get("PreviousTxnLgrSeq"))


@dataclass(frozen=True)
class HistoricalFundingReserveComparison:
    """Conditional comparison of existing funding and parent reserve claims."""
    disposition: str
    reason: str
    page_sha256: str | None = None
    context_sha256: str | None = None
    network: str | None = None
    provider: str | None = None
    transaction_hash: str | None = None
    ledger_hash: str | None = None
    parent_hash: str | None = None
    parent_index: int | None = None
    sender_entry_id: str | None = None
    destination_entry_id: str | None = None
    destination_credit_drops: int | None = None
    reported_base_reserve_drops: int | None = None
    difference_drops: int | None = None
    fee_settings_encoding: str | None = None
    applicability: str = "HISTORICAL_FEE_RESERVE_APPLICABILITY_NOT_AUTHENTICATED"
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


def assess_synthetic_funding_reserve(
    page_bytes: bytes, capture: SyntheticCapture, transaction_hash: str,
    context_bytes: bytes,
) -> HistoricalFundingReserveComparison:
    """Compare one ordinary account creation against reported parent reserve.

    No new balance movement, sender reserve calculation, or spendability
    assertion is produced. Both component observers remain unchanged.
    """
    settings = assess_synthetic_parent_fee_settings(
        page_bytes, capture, transaction_hash, context_bytes)

    def unknown(reason):
        return HistoricalFundingReserveComparison(
            "INCONCLUSIVE", reason, settings.page_sha256, settings.context_sha256)

    if settings.disposition != "REPORTED_PARENT_FEE_SETTINGS":
        return unknown(settings.reason)
    # Decode the identical immutable page bytes through the existing observer,
    # rather than accepting externally constructed funding or balance objects.
    page = assess_synthetic_account_tx(page_bytes, capture)
    if (page.disposition != "SIMULATED_PAGE_OBSERVATION"
            or page.raw_content_sha256 != settings.page_sha256
            or page.network != settings.network or page.provider != settings.provider):
        return unknown("FUNDING_PAGE_JOIN_UNQUALIFIED")
    matches = [t for t in page.transactions
               if t.transaction_hash is not None
               and t.transaction_hash.upper() == settings.transaction_hash]
    if len(matches) != 1:
        return unknown("FUNDING_TRANSACTION_JOIN_UNQUALIFIED")
    tx = matches[0]
    if (tx.ledger_hash.upper() != settings.ledger_hash
            or tx.ledger_index != settings.parent_index + 1):
        return unknown("FUNDING_TRANSACTION_JOIN_UNQUALIFIED")
    funding = tx.funding_observation
    if (funding is None
            or funding.disposition != "SYNTHETIC_DIRECT_FUNDING_RECONCILED"):
        return unknown("ORDINARY_ACCOUNT_FUNDING_NOT_ESTABLISHED")
    credits = [v for v in tx.balance_observations
               if v.ledger_entry_id == funding.destination_entry_id
               and v.source_kind == "CREATED_ACCOUNT_ROOT"
               and v.asset_identity == _NATIVE_KEY and v.before is None]
    if len(credits) != 1:
        return unknown("CREATION_CREDIT_ROLE_NOT_ESTABLISHED")
    credit = _native_balance(credits[0].after)
    reserve = settings.reserve_base_drops
    if (credit is None or credit == 0
            or _native_balance(credits[0].delta) != credit
            or type(reserve) is not int or reserve < 0):
        return unknown("FUNDING_RESERVE_AMOUNTS_UNQUALIFIED")
    difference = credit - reserve
    if difference < 0:
        disposition = "REPORTED_CREATION_BELOW_PARENT_BASE_RESERVE"
        reason = "CONDITIONAL_SYNTHETIC_RESERVE_CONTRADICTION"
    elif difference == 0:
        disposition = "REPORTED_CREATION_EQUALS_PARENT_BASE_RESERVE"
        reason = "CONDITIONAL_SYNTHETIC_THRESHOLD_COMPARISON"
    else:
        disposition = "REPORTED_CREATION_ABOVE_PARENT_BASE_RESERVE"
        reason = "CONDITIONAL_SYNTHETIC_THRESHOLD_COMPARISON"
    return HistoricalFundingReserveComparison(
        disposition, reason, settings.page_sha256, settings.context_sha256,
        settings.network, settings.provider, settings.transaction_hash,
        settings.ledger_hash, settings.parent_hash, settings.parent_index,
        funding.sender_entry_id, funding.destination_entry_id,
        credit, reserve, difference, settings.encoding)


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
    # Compare all reported anchors, not only the intersection of tx hashes.
    # A missing receipt or position is not a contradictory observation.
    if _ledger_anchor_conflict(left.transactions + right.transactions):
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


# A fixed, deliberately narrow synthetic request profile; no RPC is performed.
MAX_SEQUENCE_PAGES = 8
MAX_REQUEST_BYTES = 8192
MAX_MARKER_BYTES = 4096
_SEQUENCE_REQUEST_FIELDS = frozenset({
    "command", "account", "ledger_index_min", "ledger_index_max",
    "forward", "binary", "api_version",
})


@dataclass(frozen=True)
class SyntheticPageExchange:
    capture: SyntheticCapture
    request_bytes: bytes
    response_bytes: bytes


@dataclass(frozen=True)
class SyntheticPageSequence:
    disposition: str
    reason: str
    request_sha256s: tuple[str, ...] = ()
    pages: tuple[OfflinePage, ...] = ()
    provenance: str = "SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED"


def _sequence_marker(value: object) -> str:
    """Compare opaque JSON markers without interpreting server semantics.

    Conservative teaching subset: strings or objects, no fractional numbers.
    This avoids conflating distinct number lexemes through floating rounding.
    """
    if not (type(value) is str and 0 < len(value) <= 512
            or type(value) is dict and 0 < len(value) <= 24):
        raise ValueError("unsupported marker")
    pending = [value]
    while pending:
        item = pending.pop()
        if type(item) is dict:
            pending.extend(item.values())
        elif type(item) is list:
            pending.extend(item)
        elif type(item) not in (str, int, bool, type(None)):
            raise ValueError("unsupported marker value")
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True, allow_nan=False)
    if len(encoded) > MAX_MARKER_BYTES:
        raise ValueError("marker capacity")
    return encoded


def assess_synthetic_account_tx_sequence(
        exchanges: tuple[SyntheticPageExchange, ...]) -> SyntheticPageSequence:
    """Check supplied exchanges from initial request to claimed page end.

    Even an internally consistent sequence is not proof of complete history,
    a real request, provider authenticity, or ledger consensus.
    """
    requests: list[str] = []
    pages: list[OfflinePage] = []

    def report(reason, disposition="INCONCLUSIVE"):
        return SyntheticPageSequence(disposition, reason, tuple(requests),
                                     tuple(pages))

    if type(exchanges) is not tuple or not 1 <= len(exchanges) <= MAX_SEQUENCE_PAGES:
        return report("INVALID_SEQUENCE_CAPACITY", "REFUSE")
    profile = None
    expected_marker = None
    seen_markers: set[str] = set()
    seen_responses: set[str] = set()
    seen_transactions: set[str] = set()
    all_transactions: list[OfflineTransaction] = []
    previous_boundary = None
    for number, exchange in enumerate(exchanges):
        if (type(exchange) is not SyntheticPageExchange
                or type(exchange.capture) is not SyntheticCapture
                or type(exchange.request_bytes) is not bytes
                or not 0 < len(exchange.request_bytes) <= MAX_REQUEST_BYTES
                or type(exchange.response_bytes) is not bytes
                or not 0 < len(exchange.response_bytes) <= MAX_CAPTURE_BYTES):
            return report("INVALID_EXCHANGE", "REFUSE")
        requests.append(sha256(exchange.request_bytes).hexdigest().upper())
        page = assess_synthetic_account_tx(exchange.response_bytes, exchange.capture)
        pages.append(page)
        if page.disposition != "SIMULATED_PAGE_OBSERVATION":
            return report("PAGE_NOT_QUALIFIED")
        try:
            request = json.loads(exchange.request_bytes.decode("utf-8"),
                                 object_pairs_hook=_no_duplicate_keys,
                                 parse_constant=_reject_constant)
            result = json.loads(exchange.response_bytes.decode("utf-8"),
                                object_pairs_hook=_no_duplicate_keys,
                                parse_constant=_reject_constant)["result"]
            if (type(request) is not dict or
                    set(request) - {"marker"} != _SEQUENCE_REQUEST_FIELDS
                    or request["command"] != "account_tx"
                    or request["account"] != exchange.capture.account
                    or type(request["api_version"]) is not int
                    or request["api_version"] != 2
                    or request["binary"] is not False
                    or type(request["forward"]) is not bool
                    or type(request["ledger_index_min"]) is not int
                    or type(request["ledger_index_max"]) is not int
                    or not 1 <= request["ledger_index_min"] <= request["ledger_index_max"] <= MAX_LEDGER_INDEX):
                return report("INVALID_FIXED_REQUEST_PROFILE", "REFUSE")
            incoming = (_sequence_marker(request["marker"])
                        if "marker" in request else None)
            outgoing = (_sequence_marker(result["marker"])
                        if "marker" in result else None)
        except (ValueError, TypeError, KeyError, UnicodeError, RecursionError):
            return report("INVALID_REQUEST_OR_MARKER", "REFUSE")
        current_profile = (
            exchange.capture.network, exchange.capture.provider,
            exchange.capture.method, exchange.capture.account,
            request["ledger_index_min"], request["ledger_index_max"],
            request["forward"],
        )
        if number == 0:
            profile = current_profile
        elif current_profile != profile:
            return report("REQUEST_PROFILE_CHANGED")
        if (page.ledger_index_min, page.ledger_index_max) != (
                request["ledger_index_min"], request["ledger_index_max"]):
            return report("REPORTED_RANGE_NOT_PINNED")
        if number and expected_marker is None:
            return report("EXCHANGE_AFTER_PAGE_END")
        if incoming != expected_marker:
            return report("CONTINUATION_MARKER_MISMATCH")
        if outgoing is not None:
            if outgoing in seen_markers:
                return report("CONTINUATION_MARKER_REPEATED")
            seen_markers.add(outgoing)
        if page.raw_content_sha256 in seen_responses:
            return report("REPEATED_RESPONSE_BYTES")
        seen_responses.add(page.raw_content_sha256)
        for transaction in page.transactions:
            key = transaction.transaction_hash.upper()
            if key in seen_transactions:
                return report("REPEATED_TRANSACTION_ACROSS_PAGES")
            seen_transactions.add(key)
        all_transactions.extend(page.transactions)
        if _ledger_anchor_conflict(tuple(all_transactions)):
            return report("CONTRADICTORY_LEDGER_ANCHORS_ACROSS_PAGES")
        indices = [t.ledger_index for t in page.transactions]
        if indices:
            forward = request["forward"]
            start = min(indices) if forward else max(indices)
            end = max(indices) if forward else min(indices)
            if previous_boundary is not None and (
                    (forward and start < previous_boundary)
                    or (not forward and start > previous_boundary)):
                return report("PAGE_LEDGER_ORDER_CONTRADICTION")
            previous_boundary = end
        expected_marker = outgoing
    if expected_marker is not None:
        return report("CONTINUATION_OUTSTANDING")
    return report("CLAIMED_PAGE_END_NOT_HISTORY_PROOF",
                  "CONSISTENT_SYNTHETIC_SEQUENCE")
