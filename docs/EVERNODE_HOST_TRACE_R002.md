# Evernode Host Trace Supplement — R002

Status: replay-ready primary-object index, not yet an independent ledger verification
Parent dossier: [EVERNODE_HOST_EXPLOIT_R001](EVERNODE_HOST_EXPLOIT_R001.md)
Source trace: [XRPL.to Evernode exploit analysis](https://xrpl.to/insights/evernode-host-exploit-two-waves)

## Purpose

The public trace analysis links exact Xahau and XRPL transaction objects. This supplement preserves those locators so Hyperfabric can replay them against network APIs or explorer JSON without treating the secondary article's interpretation as settled fact.

The hashes below are public transaction identifiers. Their inclusion does not establish attacker identity, causality, or authorization status. Each object remains a candidate evidence object until its serialized ledger fields, ledger index, transaction result, delivered amount, Hook state, and surrounding payments are independently retrieved.

## Candidate Xahau objects

| Role in reported trace | Network | Transaction hash | Locator | Replay status |
|---|---|---|---|---|
| Wave 1 host transfer including EVR | Xahau | 5C4801381CF8E47F0FBAE505A66DB6ABB163E029CFFA779EB79C6287907686DB | [XAHSCAN](https://xahscan.com/tx/5C4801381CF8E47F0FBAE505A66DB6ABB163E029CFFA779EB79C6287907686DB) | hash linked by public trace; fields pending |
| Wave 1 EVR sale | Xahau | FA87935FF959AB8E92FEEFEDB49E9FAF2B9EC56779D8EA59C60FA7DCB6AFE63F | [XAHSCAN](https://xahscan.com/tx/FA87935FF959AB8E92FEEFEDB49E9FAF2B9EC56779D8EA59C60FA7DCB6AFE63F) | hash linked by public trace; fields pending |
| Wave 2 large Teleport transfer referenced by later refund memo | Xahau | 565AFE4450A2F14E3492162D8BD91DD1335F1644FDE5477DCE8D5DF060741405 | [XAHSCAN](https://xahscan.com/tx/565AFE4450A2F14E3492162D8BD91DD1335F1644FDE5477DCE8D5DF060741405) | hash linked by public trace; fields pending |
| First subsequent refund/credit request | Xahau | 92523F10AC7FC2F5E21EABCF0C18A14F7E425F3CD6496707B9930992F253212E | [XAHSCAN](https://xahscan.com/tx/92523F10AC7FC2F5E21EABCF0C18A14F7E425F3CD6496707B9930992F253212E) | hash linked by public trace; fields pending |
| Second subsequent refund/credit request | Xahau | A297393605042D3A561469D54B4F86114E7161B3CA241F754B7E6740146EA957 | [XAHSCAN](https://xahscan.com/tx/A297393605042D3A561469D54B4F86114E7161B3CA241F754B7E6740146EA957) | hash linked by public trace; fields pending |
| Third subsequent refund/credit request | Xahau | 2D736C4440E06CA95A068D90BFB78577608A76C5DBE245ECE41AA62B33B97A49 | [XAHSCAN](https://xahscan.com/tx/2D736C4440E06CA95A068D90BFB78577608A76C5DBE245ECE41AA62B33B97A49) | hash linked by public trace; fields pending |

## Candidate XRPL objects

| Role in reported trace | Network | Transaction hash | Locator | Replay status |
|---|---|---|---|---|
| 2,800 XRP movement at 02:57 UTC | XRPL | 48DF0CECB32E30B0B3F79A303D46CE571EC222C0315832DBCA933EB5D3A94F51 | [XRPL.to locator](https://xrpl.to/tx/48DF0CECB32E30B0B3F79A303D46CE571EC222C0315832DBCA933EB5D3A94F51) | source page associates this movement; network/hash reconciliation pending |
| Teleport credit transaction | XRPL | 1153043C3238734DD6F151B7F5628E6F2F65606DC93A0567684CDCC82AF1BBD0 | [XRPL.to locator](https://xrpl.to/tx/1153043C3238734DD6F151B7F5628E6F2F65606DC93A0567684CDCC82AF1BBD0) | hash linked by public trace; fields pending |
## Correction guard

The source article presents the 454,835.543132 XAH Teleport transaction and the 2,800 XRP movement in adjacent trace prose. The article's link targets must be reconciled against the network before those two claims are joined to a single causal object. This supplement therefore keeps the network association explicit and marks the relationship as pending.

## Required replay fields

For every candidate object, retrieve and store:

- network and validated RPC endpoint;
- ledger index and close time;
- transaction hash and canonical transaction type;
- source and destination accounts;
- delivered amount, fees, currency, issuer, and flags;
- destination tag and memos;
- transaction result and metadata effects;
- Hook execution/state effects where applicable;
- predecessor/successor links;
- conservation check;
- whether the object is independently reproduced by a second source.

## Promotion rule

A candidate becomes PUBLIC_PRIMARY_REPLAYED only after the serialized ledger object is retrieved from the relevant network and the amount, participants, result, and causal relationship pass deterministic checks. Until then it remains PUBLIC_SECONDARY_TRACE_LOCATOR.
