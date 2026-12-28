# Evernode/Xahau source-capture record R002

**Status:** source capture extension; read-only and bounded  
**Case:** December 2026 Evernode host-compromise and relaunch reports  
**Parent record:** [R001](EVERNODE_XAHAU_INCIDENT_R001.md)  
**Captured:** 2026-12-28 UTC

This record improves provenance without promoting mirror content to independently validated canonical evidence. It captures the exact Evernode status ID found in a mirror of the official account, records the Xahau statement only as an official-account mirror, and keeps all ledger candidates unvalidated.

## Source status

| ID | Source | Classification | What it establishes | What it does not establish |
|---|---|---|---|---|
| S1 | Evernode official-account post, mirrored by Nitter | REPORTED_NOT_CANONICAL | The mirror identifies the official account, post ID, and publication time; the post announces shutdown/relaunch and directs readers to the community update. | The mirror is not the canonical X page; it does not independently validate the underlying incident or loss accounting. |
| S2 | Xahau Network official-account statement, mirrored by Nitter/Teapawt | REPORTED_NOT_CANONICAL | The mirror attributes the statement to @XahauNetwork and says the network remained operational while the incident was confined to Evernode application infrastructure. | No exact Xahau status ID was recovered; this is not a canonical permalink or protocol audit. |
| S3 | StalkChain and xrpl.to technical reporting | REPORTED_NOT_CANONICAL | Secondary reports provide candidate transaction hashes, account identifiers, timing, and quoted project statements for follow-up. | They are not sufficient to promote a ledger-derived fact without an independent validated ledger/RPC reproduction. |

## Exact public source references

### Evernode

- Mirrored source: [Nitter mirror of the official Evernode account](https://nitter.gq/EvernodeXRPL/status/2135881161935364138)
- Account: @EvernodeXRPL
- Status ID: 2135881161935364138
- Inferred canonical permalink: https://x.com/EvernodeXRPL/status/2135881161935364138
- Mirror-reported publication: 2026-12-23 23:32 UTC
- Capture boundary: the canonical X page was not retrievable through the available public retrieval route, so the inferred permalink is retained for later direct capture and is not treated as a verified canonical fetch.

### Xahau

- Mirrored account page: [Nitter mirror of the Xahau Network account](https://nitter.gq/XahauNetwork)
- Corroborating mirror: [Teapawt mirror of the Xahau Network account](https://www.teapawt.net/XahauNetwork)
- Account: @XahauNetwork
- Statement date: 2026-12-24, as shown by the mirrors
- Exact status ID: not recovered
- Capture boundary: the statement is retained as an official-account mirror record, not a canonical permalink or independent protocol finding.

## Ledger-validation gate

No LEDGER-DERIVED FACT is added by R002.

Secondary reporting identifies a candidate Xahau transaction hash:

565AFE4450A2F14E3492162D8BD91DD1335F1644FDE5477DCE8D5DF060741405

R002 stores that value only as an **unvalidated candidate**. It must not be used as proof of a transfer, bridge failure, account control, loss amount, or actor identity until a read-only source adapter or explorer independently returns:

- network and exact asset identity;
- validated ledger index and ledger hash;
- transaction hash and transaction index;
- transaction type, engine result, and timestamp;
- memo/payment fields;
- complete pagination or bounded query evidence;
- public source URL and retrieval method;
- capture time and source digest where raw content is retained.

The candidate is retained because it is useful for a subsequent reproduction pass, not because the secondary report has been promoted.

## Explicit non-inferences

R002 does not infer:

- successful command execution from source-level injection risk;
- host-key access from a reported compromise;
- common control from matching Xahau/XRPL address text;
- protocol or validator compromise from an Evernode application incident;
- validated loss totals from third-party accounting;
- identity, intent, or attribution from transaction graphs.

No seeds, private keys, credentials, host logs containing secrets, personal information, or signing actions belong in this record.
