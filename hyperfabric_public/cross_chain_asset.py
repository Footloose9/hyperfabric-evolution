"""Synthetic-only exact cross-chain asset identity.

This module preserves network, asset kind, issuer/contract/mint/denom or
outpoint identity. It never proves existence, balances, issuance, ownership,
bridge redemption, or equivalence across representations.
"""

from __future__ import annotations

from dataclasses import dataclass
import re

_NETWORK = re.compile(r"[a-z][a-z0-9:_-]{1,63}\Z")
_NATIVE = frozenset({"native"})
_KINDS = frozenset({
    "native",
    "issued",
    "mpt",
    "evm_contract",
    "solana_mint",
    "bitcoin_utxo",
    "cosmos_denom",
    "bridged",
})
_SIM = re.compile(r"sim:[a-z][a-z0-9_-]{0,47}\Z")
_CURRENCY = re.compile(r"[A-Za-z0-9]{1,40}\Z")
_NATIVE_BY_PREFIX = {
    "xrpl": "XRP",
    "xahau": "XAH",
    "bitcoin": "BTC",
    "solana": "SOL",
}


def _network(value: str) -> None:
    if not isinstance(value, str) or _NETWORK.fullmatch(value) is None:
        raise ValueError("network must be explicit")


def _sim(label: str, value: str | None, *, required: bool = True) -> None:
    if value is None and not required:
        return
    if not isinstance(value, str) or _SIM.fullmatch(value) is None:
        raise ValueError(f"{label} must be a fictional sim: identifier")


def _currency(value: str) -> None:
    if not isinstance(value, str) or _CURRENCY.fullmatch(value) is None:
        raise ValueError("asset identifier must be bounded display currency text")


def _network_prefix(network: str) -> str:
    return network.split(":", 1)[0]


@dataclass(frozen=True)
class AssetIdentity:
    """A chain-qualified asset identity; display_symbol is never identity."""

    network: str
    kind: str
    identifier: str
    issuer_or_contract: str | None = None
    origin_network: str | None = None
    origin_identifier: str | None = None
    display_symbol: str | None = None

    def __post_init__(self) -> None:
        _network(self.network)
        if self.kind not in _KINDS:
            raise ValueError("unsupported asset kind")

        prefix = _network_prefix(self.network)
        if self.kind == "native":
            expected = _NATIVE_BY_PREFIX.get(prefix)
            if expected is not None and self.identifier != expected:
                raise ValueError("native identifier conflicts with network")
            if self.issuer_or_contract is not None:
                raise ValueError("native asset cannot have issuer or contract")
            if self.origin_network is not None or self.origin_identifier is not None:
                raise ValueError("native asset cannot have origin representation")
        elif self.kind == "issued":
            if prefix not in {"xrpl", "xahau"}:
                raise ValueError("issued teaching identity requires XRPL-family network")
            _currency(self.identifier)
            _sim("issuer", self.issuer_or_contract)
            if self.origin_network is not None or self.origin_identifier is not None:
                raise ValueError("issued asset cannot contain bridge origin fields")
        elif self.kind == "mpt":
            _sim("MPT issuance", self.identifier)
            if self.issuer_or_contract is not None:
                raise ValueError("MPT identity is not an issuer-plus-currency identity")
        elif self.kind == "evm_contract":
            if prefix != "eip155":
                raise ValueError("EVM contract identity requires eip155 network")
            _sim("contract", self.identifier)
            if self.issuer_or_contract is not None:
                raise ValueError("contract is the asset identity, not a second issuer")
        elif self.kind == "solana_mint":
            if prefix != "solana":
                raise ValueError("Solana mint identity requires solana network")
            _sim("mint", self.identifier)
            if self.issuer_or_contract is not None:
                raise ValueError("mint identity cannot have a second issuer")
        elif self.kind == "bitcoin_utxo":
            if prefix != "bitcoin":
                raise ValueError("UTXO identity requires bitcoin network")
            _sim("outpoint", self.identifier)
            if self.issuer_or_contract is not None:
                raise ValueError("UTXO identity cannot have an issuer")
        elif self.kind == "cosmos_denom":
            if prefix != "cosmos":
                raise ValueError("denom identity requires cosmos network")
            _sim("denom", self.identifier)
            if self.issuer_or_contract is not None:
                raise ValueError("denom identity cannot have an issuer")
        elif self.kind == "bridged":
            _sim("representation", self.identifier)
            _network(self.origin_network)
            _sim("origin asset", self.origin_identifier)
            if self.issuer_or_contract is not None:
                raise ValueError("bridged identity cannot have a second issuer")
            if self.origin_network == self.network:
                raise ValueError("bridged origin must be a different network")

        if self.display_symbol is not None:
            if not isinstance(self.display_symbol, str) or not 0 < len(self.display_symbol) <= 24:
                raise ValueError("display symbol must be a bounded string")

    @property
    def key(self) -> str:
        """Canonical identity key; display metadata is deliberately excluded."""
        if self.kind == "native":
            return f"{self.network}:native:{self.identifier}"
        if self.kind == "issued":
            return f"{self.network}:issued:{self.identifier}:{self.issuer_or_contract}"
        if self.kind == "bridged":
            return (
                f"{self.network}:bridged:{self.identifier}:"
                f"{self.origin_network}:{self.origin_identifier}"
            )
        return f"{self.network}:{self.kind}:{self.identifier}"

    def same_identity(self, other: object) -> bool:
        """Require exact canonical identity; never infer bridge equivalence."""
        return isinstance(other, AssetIdentity) and self.key == other.key
