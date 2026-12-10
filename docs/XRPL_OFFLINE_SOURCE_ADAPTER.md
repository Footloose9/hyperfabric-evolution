# XRPL account_tx: bounded offline source-observation pilot

**Classification:** newly authored public-only synthetic research for [issue #16](https://github.com/Footloose9/hyperfabric-evolution/issues/16). The module is **not a live ledger adapter**, verifier, wallet, trading product, monitoring daemon, account-owner attribution engine, or authority over any private system. Its fixtures and account/provider labels are invented.

This deliberately separate decoder complements [the existing synthetic typed-event claim contract](XRPL_TYPED_EVENT_CONFORMANCE.md). That contract does not decode RPC bytes; this one parses **API-v2-shaped fabricated account_tx JSON** and hashes the **exact caller-supplied bytes**. It does not invoke xrpl-py, HTTP, WebSocket, a signer, or GitHub API.

## Why another narrow component?

An account_tx response, a validated transaction, a successful transaction, a delivered payment, an executed DEX fill, and a complete historical account record are **different statements**. Combining them into one boolean would create false confidence.

The module is `hyperfabric_public/xrpl_offline_rpc_adapter.py`, exercised by `tests/test_xrpl_offline_rpc_adapter.py`. It accepts a `SyntheticCapture` descriptor and a single bounded `bytes` payload; only `xrpl:synthetic`, `sim:` account/provider labels, and method `account_tx` are admitted. **Real XRPL Mainnet and Xahau identifiers are explicitly refused.** The JSON envelope resembles the documented v2 method but is not validated against XRPL's full schema. Structural hex checks are not cryptographic hash, address checksum, issuer, or ledger verification.

## Source fields and output

| Source/evidence dimension | Exact behavior |
| --- | --- |
| Chain and method | `xrpl:synthetic` and `account_tx` only; no cross-chain conversion |
| Provenance | Provider label, captured UTC and SHA-256 of **unmodified response bytes**; no fake transaction hash derivation |
| Limits | Max 128 KiB response, 32 transactions; refuses empty, oversized, duplicate-key and malformed JSON |
| Ledger | Page min/max and each transaction ledger index/hash; requires a positive unsigned 32-bit ledger index in the reported range and a 64-hex hash shape |
| Finality | Validated status must be an actual JSON boolean at page and transaction levels. A page claiming validation while any included transaction claims `validated=false` is **INCONCLUSIVE**, not corroborated finality; reported success/failure is **not independently attested finality** |
| Pagination | `MARKER_PRESENT_PARTIAL` or `PAGE_END_ONLY`; no marker does **not** prove all ledger history was available |
| Provider failures | `tooBusy` and other provider errors return `INCONCLUSIVE`; no indefinite retries or zero-filled values |
| Contradictions | Malformed transaction or duplicate hash keeps whole-page state `INCONCLUSIVE`, with individual failure evidence retained |
| Provider comparison | Same-hash claims compare all fields of each fabricated transaction entry using an order-independent canonical JSON SHA-256; known hexadecimal transaction/ledger hash anchors are compared case-insensitively, while other fields preserve their case. Conflicting `tx_json`/`meta` produces `CONFLICT`, even when selected projected fields agree. Before comparing shared transactions, the union of reported ledger anchors must agree on index-to-hash, hash-to-index and occupied transaction positions. A contradiction returns `CONFLICT` even without shared transaction hashes; contradictory ledger identities within a single page yield `INCONCLUSIVE`. Missing positions or omitted transactions are not contradictions. Matching separately labeled responses are still **unattested source claims** |
| Transaction results | `tesSUCCESS` and validated `tec...` outcomes are kept separate from intended effect; unsupported codes do not establish success |
| Payment delivered value | Uses `meta.delivered_amount` only, **not** requested `Amount`/`DeliverMax`; absent, unavailable, zero or invalid values remain `INCONCLUSIVE` |
| Asset identity | Native XRP has no issuer; a classic issued asset uses full `(currency, issuer)` with its teaching-subset currency normalized to uppercase 160-bit hex and reserved native encodings refused; MPT uses a distinct **48-hex issuance ID**; numeric magnitudes and precision are bounded conservatively |
| DEX/AMM and Batch | OfferCreate/deletion is not fill proof; OfferCancel is not a trade; AMM state is not execution price; successful Batch outer transaction is not proof of successful inner transactions |

Each `OfflinePage` and `OfflineTransaction` carries `SYNTHETIC_PROVIDER_CLAIM_NOT_VERIFIED`. The label `VALIDATED_SUCCESS` applies only to the **fixture's claimed validated result**; it never proves consensus or that the fabricated bytes occurred on a live ledger. `SIMULATED_DELIVERY_METADATA_ONLY` is a parser classification, not an authorization to assert real asset transfer.

The classic-currency projection reuses the public [watch-only identity correction](https://github.com/Footloose9/hyperfabric-evolution/pull/106) at `fbac44987e9673872ee78adb784f9623878e5614`. The projected issued key normalizes supported three-character and hex aliases; the full synthetic source-claim digest still preserves the original currency representation for evidence comparison. This does not claim complete XRPL currency decoding.

## Explicit negative boundaries

- No automatic or manual RPC request is made by this code, even when the fabricated page includes a marker.
- The caller's claimed source timestamp, provider name, validation flags and ledger hashes are **not authenticated**.
- A page's lack of marker does not attest full account history, independent source range, or source agreement.
- `AffectedNodes` presence or Offer deletion does not establish a traded quantity. A successful OfferCreate can leave an unfilled offer; cancellation or unfunded removal can also delete it.
- For `Batch`, the outer `tesSUCCESS` can coexist with failed/skipped inner transactions. The decoder now retains reported `ParentBatchID`, `TransactionIndex` and outer declared inner count, and groups only same-capture receipts. It does **not** fetch missing receipts, compute inner transaction hashes, establish raw-declaration membership, verify Batch mode/amendment semantics or certify completeness.
- The `AccountSet` / `TrustSet` flags do not establish live issuer rights, trust lines or participant control. A valid Payment alone does not prove new-account funding or real-world account ownership.
- A payment's issuer field in different XRPL contexts can represent a counterparty, not necessarily the canonical issuing account. This pilot retains only the declared metadata identity and makes no independent trust-line reconstruction.
- `MPT` `mpt_issuance_id` (192-bit) is **not** an interchangeable classic `currency + issuer`. MPT decimal display depends on issuance scale; the parser preserves the raw integer amount string and does not infer user-facing units.
- This prototype does not authenticate source coverage across pages, decode Ripple binary, verify signatures/UNL consensus, check real classic-address checksums, evaluate Batch inner results, derive AMM spot price or confirm a cross-chain bridge.

## Batch receipt reconstruction: first consumer increment

The public [BITx pilot](BITX_PILOT.md) requires separate outer and inner result evidence. The existing account_tx decoder now emits `batch_receipts` observations over already parsed transactions, with no new adapter or network request. An inner receipt's reported parent is linked only when the same capture contains a successful outer Batch, same ledger identity, increasing recorded transaction indices, and no duplicate inner position or count exceeding the declared count. Missing parent/order stays inconclusive; contradictory anchors make the page inconclusive. Receipt ordering is determined by metadata, not array order. Distinct transactions claiming the same position in the same ledger make the page inconclusive even when only one belongs to a Batch. A reported failed inner retains its own failure. Missing children may have been skipped, omitted by account filtering, or unavailable; even equal receipt and declaration counts do not prove complete execution or declared membership. This model is synthetic, does not authenticate ledger claims, and is not a numerical BITx reproduction.

Protocol basis: [Batch transaction](https://xrpl.org/docs/references/protocol/transactions/types/batch), [Batch concepts](https://xrpl.org/docs/concepts/transactions/batch-transactions), [XLS-0056 inner transaction metadata](https://xls.xrpl.org/xls/XLS-0056-batch.html) and [transaction metadata](https://xrpl.org/docs/references/protocol/transactions/metadata). These are public reference documents, not evidence of the historical amendment set at the BITx ledger.

## Offer-entry reduction reconstruction: bounded second consumer increment

The public BITx question distinguishes Offer consumption from deletion, cancellation and unfunded removal. The decoder now preserves a per-transaction `offer_reductions` tuple for successful synthetic Payment/OfferCreate records. A ModifiedNode Offer with explicit positive previous and final amounts on both TakerGets and TakerPays, unchanged distinct full asset identities, and strict reduction on both sides yields exact decimal differences. Native XRP remains drops; classic issued amounts retain their own issuer and currency. The bounded subtraction is independent of the ambient decimal precision. No deleted or created Offer is interpreted as a reduction, even if its fields appear suggestive; MPT, zero-ended, missing, malformed, duplicate, unsupported transaction context or contradictory observations remain inconclusive. Duplicated Offer IDs suppress all quantitative Offer claims for that transaction. A failed transaction emits no reductions.

These are **reported entry-quantity reductions**, not independently authenticated fills, net account debits/credits, route output, realized price, transfer fees or proof of complete event history. Existing transaction effect classifications remain unchanged. The separate typed claim contract is not automatically promoted from a reduction. References: [Offer entry](https://xrpl.org/docs/references/protocol/ledger-data/ledger-entry-types/offer), [transaction metadata](https://xrpl.org/docs/references/protocol/transactions/metadata), [look up transaction results](https://xrpl.org/docs/concepts/transactions/finality-of-results/look-up-transaction-results).

## AMM reserve reconstruction: bounded third consumer increment

The [AMM entry](https://xrpl.org/docs/references/protocol/ledger-data/ledger-entry-types/amm) identifies its special account and its two assets, not the balances themselves. XRP is held in the [AccountRoot](https://xrpl.org/docs/references/protocol/ledger-data/ledger-entry-types/accountroot); classic issued reserves are held in [RippleState](https://xrpl.org/docs/references/protocol/ledger-data/ledger-entry-types/ripplestate) trust lines. The latter records the balance from the low account's perspective, with the protocol ACCOUNT_ONE neutral balance issuer. The issued asset identity must instead come from the declared AMM asset and exact trust-line endpoints. Low/high is supplied by metadata, not guessed from synthetic label sorting.

The same offline decoder now produces `amm_reserves` over a narrow subset: an explicit modified AMM object, two distinct declared full asset keys, and exactly one qualified modified reserve node per asset in the same transaction metadata. Native reserve records must match both the AMM account and AMMID; classic issued reserve records must match the pool/issuer pair, currency, AMM trust-line flag and correct positive holder perspective. The exact signed change is after minus before, using the existing bounded amount model and a fixed local decimal context. XRP is in drops. Two pools with the same displayed ticker but different issuers remain distinct. Missing, malformed, duplicated or contradictory source anchors abstain; missing nodes are never zero or unchanged. Creation, deletion, zero-ended balances, unmodified AMM anchors outside this capture, MPT reserves and failed transactions are not quantified by this subset.

Paired changes do **not** establish whether a swap, deposit, withdrawal, fee, multiple routes or other mechanism caused the net state change. They do not establish a realized price, LP share, independent ledger consensus, global pool completeness or historical BITx outcome. No live capture or transaction effect is performed. The protocol evidence is also described in [XLS-0030](https://xls.xrpl.org/xls/XLS-0030-automated-market-maker.html) and [transaction metadata](https://xrpl.org/docs/references/protocol/transactions/metadata).

## Account-level balance and fee reconciliation

The decoder now observes explicit changed AccountRoot XRP balances and created AccountRoot balances (prior object absent, not a previously observed zero). Modified RippleState balances retain the actual low/high endpoints and neutral balance issuer. Positive holdings belong to the low account with the high account as issuer; negative holdings reverse the roles. A zero crossing is represented by two distinct holder/issuer asset identities, not a net ticker amount. Exact changes use a bounded local decimal context. Malformed or duplicate relevant identity evidence suppresses the balance projection, including duplicate identities on distinct entry IDs and records without a changed Balance. Unsupported lifecycle changes remain partial and cannot qualify the fee decomposition. Missing nodes do not establish zero holdings or complete account history. This subset excludes trust-line creation/deletion, other XRP-bearing objects, MPTs and liability aggregation.

Validated tec failures can still have ledger effects, including fees. The ordinary fee projection reports the declared Fee, rule-based payer, observed net XRP change and modeled nonfee remainder only for a narrow set of simple transaction types/flags with explicit payer AccountRoot balance evidence. Delegation, sponsorship, Batch context, insufficient-fee failures, missing or invalid fee/balance fields and unsupported contexts remain inconclusive. This is not independent fee authentication or a proof of profit. A created account balance is not by itself proof of who funded it. Pool reserve and account-balance records may describe the same underlying ledger entry; **never add them together as independent movements**. No live RPC or new dependencies.

Protocol sources: [transaction metadata](https://xrpl.org/docs/references/protocol/transactions/metadata), [RippleState](https://xrpl.org/docs/references/protocol/ledger-data/ledger-entry-types/ripplestate), [transaction cost](https://xrpl.org/docs/concepts/transactions/transaction-cost), [tec results](https://xrpl.org/docs/references/protocol/transactions/transaction-results/tec-codes), [common transaction fields](https://xrpl.org/docs/references/protocol/transactions/common-fields), [permission delegation](https://xrpl.org/docs/concepts/accounts/permission-delegation), and [Batch](https://xrpl.org/docs/references/protocol/transactions/types/batch). No historical amendment applicability is inferred.

## Cross-view economic reconciliation

The same transaction assessment now includes an `economic_reconciliation` result. It identifies AMM reserve legs as references to existing amount-bearing `balance_observations`, keyed by ledger-entry ID, pool/holder account and full asset identity, within that transaction's existing hash and ledger anchors. This is a role association, not another quantity-bearing movement. Each linked pair must match exact before/after/delta values and source kind; a repeated pool or movement, identity mismatch or quantity contradiction suppresses reconciled links. Missing evidence yields partial or inconclusive status, and a half-observed pool pair is not promoted to a reconciled pair. Links are deterministically ordered. The same ledger-entry ID in different transactions is NOT the same movement.

This deliberately does not sum the reserve view on top of the account-balance view, the Offer-entry reduction view, or the modeled fee remainder. It does not infer ordered paths, counterparties, completeness of the ledger, profit, conservation across unsupported ledger objects, or actual BITx economic results. A qualified synthetic view is only an internally consistent projection of supplied metadata; page-level contradictions and unverified provenance still apply. Failed or unvalidated records cannot establish successful AMM execution.

## Ordinary direct XRP account-funding reconciliation

The optional `funding_observation` identifies role links to the existing sender and newly created destination AccountRoot balance observations within one qualified synthetic Payment. It does not introduce another amount-bearing movement. The narrow API-v2 teaching subset requires a reported successful Payment, exact matching positive native XRP DeliverMax and metadata delivered_amount, an explicit destination CreatedNode and sender ModifiedNode, and ordinary qualified sender fee decomposition. Exactly two affected nodes and two existing native balance movements must agree: new destination starting balance equals delivered drops and sender net debit equals delivered drops plus declared fee. A missing prior account object is not a measured zero balance. The positive classification uses an explicit narrow transaction-field profile and ordinary sender AccountRoot field profile; unfamiliar fields, unsupported sender changes, pseudo-account markers and zero sender sequence cannot silently qualify. A CreatedNode must carry only its identity and NewFields, while a ModifiedNode cannot carry NewFields or unfamiliar wrapper fields. This rejects mixed lifecycle metadata even if the reported amounts balance. Unknown creation settings, paths, special fee contexts, sponsorship, Batch inner receipts, ambiguous nodes, failed/unvalidated transactions and contradictory amounts cannot qualify. Ordinary sender flags and owner-count fields are not interpreted as proof of signing rights or reserve sufficiency. The absence of a creation node establishes no historical account lifecycle conclusion.

The positive result is `SYNTHETIC_DIRECT_FUNDING_RECONCILED` with `HISTORICAL_RESERVE_NOT_ESTABLISHED`, not proof of actual funding, reserve sufficiency, transaction authenticity, current spendability, or common ownership. Reserve rules change by ledger; this adapter does not retrieve or authenticate historical FeeSettings and does not substitute the current reserve for an old ledger's requirement. No reserve is added to the transferred amount as a second debit. See [Direct XRP Payments](https://xrpl.org/docs/concepts/payment-types/direct-xrp-payments), [Transaction Results](https://xrpl.org/docs/concepts/transactions/finality-of-results/look-up-transaction-results), [AccountRoot](https://xrpl.org/docs/references/protocol/ledger-data/ledger-entry-types/accountroot), and [Reserves](https://xrpl.org/docs/concepts/accounts/reserves).

## Bounded multi-page synthetic continuity

The existing adapter also accepts a tuple of up to eight explicitly supplied fictional request/response exchanges via `assess_synthetic_account_tx_sequence`. It hashes exact request bytes, reuses the existing single-page decoder and preserves each assessed page and its response digest. No requests are sent. The teaching profile admits only explicit API-v2 JSON-mode `account_tx`, a pinned positive unsigned 32-bit ledger range, explicit direction and the same fictional account/provider/network across all exchanges. Unknown filters, floating marker values, explicit null markers and unsupported marker shapes are refused conservatively; this is not a general XRPL request parser.

The first request must omit a marker, each next request must carry the preceding response's opaque marker (canonical JSON object key order is irrelevant), and the last response must omit it. Repeated cursors, extra exchanges after page end, repeated responses or transactions, range drift, provider failure, contradictory ledger anchors and reversed inter-page ledger order remain inconclusive. Same-ledger page boundaries are allowed, and individual pages need not be internally sorted. Empty intermediate pages do not reset ordering. A chain ending with an outstanding marker is incomplete. A successful result is only `CONSISTENT_SYNTHETIC_SEQUENCE` / `CLAIMED_PAGE_END_NOT_HISTORY_PROOF`. It does not establish that all qualifying events were included, a request actually occurred, the provider is independent, its marker remains valid, or that a ledger is authentic. No cross-page Batch membership or aggregate economic proof is inferred.

Protocol basis: [account_tx request and response](https://xrpl.org/docs/references/http-websocket-apis/public-api-methods/account-methods/account_tx) and [markers and pagination](https://xrpl.org/docs/references/http-websocket-apis/api-conventions/markers-and-pagination). The [ledger header specification](https://xrpl.org/docs/references/protocol/ledger-data/ledger-header) defines the ledger index as an unsigned 32-bit integer. Fixed identical returned ranges are a deliberately stricter fixture condition, not a claim that every valid XRPL server response uses identical ranges.

## Reproduce

From the public repository root:

```shell
python -B -m unittest discover -s tests -p test_xrpl_offline_rpc_adapter.py -v
python -B -m unittest discover -s tests -q
```

The test suite uses only invented `sim:` records and repeated hexadecimal placeholders; no real account IDs, keys or sensitive user data. Positive tests exercise exact-byte hashing, native/issued/MPT identities and `delivered_amount`. Negative tests exercise invalid JSON/capacity, false validation, incomplete pagination, provider errors, missing delivery evidence, tec failure, misleading Offer/AMM/Batch claims, cross-source disagreement, malformed IDs, replay/duplicate transaction hashes and improper chain input.

### Public protocol references

- [XRPL `account_tx` response and marker semantics](https://xrpl.org/docs/references/http-websocket-apis/public-api-methods/account-methods/account_tx)
- [Transaction results](https://xrpl.org/docs/references/protocol/transactions/transaction-results) and [transaction metadata / delivered_amount](https://xrpl.org/docs/references/protocol/transactions/metadata)
- [Payment semantics, partial payments, MPT](https://xrpl.org/docs/references/protocol/transactions/types/payment)
- [Batch outer vs inner results](https://xrpl.org/docs/references/protocol/transactions/types/batch)
- [Offer entry creation, removal and unfunded cases](https://xrpl.org/docs/references/protocol/ledger-data/ledger-entry-types/offer)
- [XRPL currency formats](https://xrpl.org/docs/references/protocol/data-types/currency-formats)

## Next independent gates

1. Establish general chain-scoped evidence schema and immutable competing-source custody under [issue #14](https://github.com/Footloose9/hyperfabric-evolution/issues/14); this small module does **not** claim to complete it.
2. Compare pinned public `xrpl-py` and RPC specifications; prepare signed-off public test vectors with full XRPL address/asset decoding, delivered-amount edge cases, raw byte and ledger-source verification.
3. Independently qualify provider privacy, service limits, bounded pagination/retry, consensus source cross-checks, fault and recovery behavior under [issue #35](https://github.com/Footloose9/hyperfabric-evolution/issues/35) before any real RPC ingestion.
4. Keep live public read-only features, later wallet custody, production releases and all private-system effects in separately governed lanes. Passing these offline tests does not clear any of those gates.
