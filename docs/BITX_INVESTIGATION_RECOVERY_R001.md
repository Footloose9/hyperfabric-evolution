# BITx / XRPL investigation recovery — public synthesis R001

Status: public research document; not a forensic verdict, production monitor, attribution finding, or trading signal.
Historical evidence cutoff: 12 November 2026 for the primary incident; September 2026 for the earlier bounded threat-evaluation corpus.
Repository integration date: 28 December 2026.
Capability class: RESEARCH_DOC_ONLY.

## Purpose and recovery result

Earlier XRPL/BITx work was distributed across ChatGPT research, an owner-local investigation registry, evidence-map runs, and forensic reports. The public repository previously exposed only a bounded BITx pilot and general methods. This record integrates the substantive public research conclusions, calculations, hypotheses, negative controls, and watch requirements into one durable public investigation record.

The recovered material includes September Phase 3–8 threat/LP/issuer work; November incident R001–R003; lineage and execution reconstruction R001–R012; later integration records; the master dossier; forensic reconstruction; network diagrams; and the recurring threat-watch design. This file does not reproduce credentials, unpublished internal methods, local-only paths, private raw traces, personal information, or unsupported identity claims. Those are source-custody exclusions, not omissions of the public research findings.

## Evidence classes

- LEDGER-VERIFIED: tied to a validated XRPL ledger, transaction metadata, exact asset identity, and a stated public reproduction method.
- SOURCE-REPLAYED: reproduced from a bounded source corpus with scope and limitations stated.
- PUBLIC-REPORTED: a claim made by an independent public report; not adopted without separate reproduction.
- DERIVED: arithmetic or graph interpretation computed from stated observations.
- HYPOTHESIS: mechanism or relationship requiring falsification.
- UNKNOWN / NOT ESTABLISHED: evidence is incomplete, conflicting, or insufficient.

A public address is protocol data, not proof of a person's identity, control, intent, or wrongdoing.

## Executive findings

1. The primary BITx shock is mechanically established at the level of the stated ledger effects. In validated mainnet ledger 108241726, a newly created zero-fee BITx/DipKing AMM became a route into existing BITx/XRP AMM and DEX liquidity.
2. Two successful self-directed cross-currency Payments nested in separate Batch transactions spent about 119.194077886 DipKing and delivered 743.757816 XRP to their initiating accounts.
3. The recovered accounting attributes 382.447924 XRP to the existing BITx/XRP AMM reserve and 361.309892 XRP to other XRP-bearing accounts associated with executed DEX-maker portions.
4. The BITx/XRP AMM reserve-implied marginal ratio moved from 49.948154 XRP/BITx immediately before the event to 0.496443 XRP/BITx afterward. This is a pool-reserve ratio, not a market-wide valuation or guaranteed executable price.
5. The original BITx/XRP LP-token supply remained 22,307.280629 across the two conversions. The observed effect is swap-driven reserve repricing, not LP-share withdrawal.
6. The accounting closes exactly in XRP drops for the identified operations. It does not establish the unique internal AMM-versus-DEX traversal order: seven deleted Offer entries remained unqualified in the recovered R012 analysis.
7. The evidence does not independently establish a software exploit, theft, collusion, a unified controller, counterfeit BITx issuance, a compromised wallet, validator/orderer MEV, or the identity of any person.
8. The same-currency-code rippling/counterfeit-token mechanism is a distinct research lane. It must not be merged with the November liquidity event merely because labels, timing, funding edges, or venue use appear related.

## Exact asset identity

XRPL issued assets require the complete (currency, issuer) pair. The ticker BITx alone is insufficient. Native XRP has no issuer.

| Asset | Currency code | Issuer | Class |
| --- | --- | --- | --- |
| BITx | 4249547800000000000000000000000000000000 | rBitcoiNXev8VoVxV7pwoQx1sSfonVP9i3 | LEDGER-VERIFIED candidate |
| DipKing | 4469704B696E6700000000000000000000000000 | rNMgRjuWoU42XX5jWbBRgqhncgDn2citVD | LEDGER-VERIFIED candidate |
| Spread | 5370726561640000000000000000000000000000 | rUvQ4qZbaAj15NB7X6DXSkNKYiqrBmzovN | SOURCE-REPLAYED |
| welth | 77656C7468000000000000000000000000000000 | rDSEfDcJ5UzQyK3UNmUDGvZT1Z7cmoiFv7 | SOURCE-REPLAYED |
| RLUSD | 524C555344000000000000000000000000000000 | rMxCKbEDwqr76QuheSUMdEGf4B9xJ8m5De | SOURCE-REPLAYED |
| USDC | 5553444300000000000000000000000000000000 | rGm7WCVp9gb4jZHWTEtGUr4dd74z2XuWhE | SOURCE-REPLAYED |
| XRP | native | no issuer | PROTOCOL-DOCUMENTED |

Important historical venues include BITx/XRP AMM rnv4kx1H76k43HYKZa3wrKhVnWNvA4kQpm, BITx/DipKing AMM rUJZUExFjp3nqvMXphjbuQ9cefapFix5mF, BITx/Spread AMM rHLirhoBvfYqGQakZAFrjsT9x3XgFCE9Fm, BITx/welth AMM rLACFisZ5kpx8UccRwHoKjg3Ni1d5NRXuC, and Spread/welth AMM r9baqtVtFcK2NqXnKHhnZS3HDy1FAZManP. AMM pseudoaccounts are ledger objects, not presumptive private wallet actors.

## November 10, 2026 incident

Public anchors:

- Network: XRP Ledger Mainnet.
- Validated ledger: 108241726.
- Ledger hash: E97DF07D4FF36C599075AAF70DA9F7DF3206E10549B9C593D21A5F884F5E594C.
- AMM creation: 521CACA85904265BFFE0E98D6C1A0E48321C9D7FD0510686743AA97A84C5B734.
- First conversion child: 44D3868F6091289ACAD56B58405C566D04B7A3BDB80202268490E49DE46B3896.
- Second conversion child: 86A49FC6F3F0383F535C69AF544E6AD27AABAE3E645BD37288B682B8D65283BB.

Mechanics:

1. A new BITx/DipKing AMM was created with approximately 98,999.980 units of each issued asset and a zero trading fee at creation.
2. Two acquisition legs obtained DipKing through a standing offer: approximately 63.854624 DipKing for 67.756364 XRP and approximately 80.179979 DipKing for 85.079255 XRP.
3. Two conversion legs used cross-currency self-directed Payments with partial-payment and no-ripple-direct flags inside Batch transactions. Requested Amount or DeliverMax values are not the delivered quantities; delivered metadata and before/after balances govern.
4. The route converted DipKing through the new pool into BITx and then into XRP through a mixture of the existing BITx/XRP AMM and DEX offers.
5. The aggregate balance-conservation table is:

| Quantity | First child | Second child | Combined |
| --- | ---: | ---: | ---: |
| DipKing debited | 39.014098626 | 80.179979260 | 119.194077886 |
| BITx released by source AMM | 38.998729932 | 80.052013141 | 119.050743073 |
| BITx entering BITx/XRP AMM | 21.667168047 | 55.141551657 | 76.808719704 |
| BITx credited to executed DEX makers | 17.331561886 | 24.910461484 | 42.242023369 |
| XRP leaving BITx/XRP AMM | 305.050766 | 77.397158 | 382.447924 |
| XRP leaving executed DEX-maker accounts | 330.365045 | 30.944847 | 361.309892 |
| XRP delivered to executor | 635.415811 | 108.342005 | 743.757816 |
| Reconciled Offer portions | 37 | 5 | 42 |
| Deleted Offers not qualified as executed | 6 | 1 | 7 |

These values form a validated balance-conservation graph for the identified scope. They do not prove a unique sequence for every internal path step.

Reserve state:

| State | BITx reserve | XRP reserve | XRP/BITx |
| --- | ---: | ---: | ---: |
| Before, ledger 108241725 | 8.504843577 | 424.801234 | 49.948154 |
| After first conversion, index 105 | 30.172011624 | 119.750468 | 3.968926 |
| After second conversion, ledger 108241726 | 85.313563281 | 42.353310 | 0.496443 |
| Later checkpoint, ledger 108242200 | 60.050885233 | 64.739803 | 1.078082 |

## Earlier September threat-evaluation corpus

The recovered Phase 3–8 work established the following public-safe conclusions:

- A bounded Phase 5 sample at ledger 106694469 contained 523 selected primary BITx AMM pools, approximately 92.106784 BITx in selected reserves, and approximately 95.79% coverage of 96.155046 non-meme BITx under that corpus's source definition.
- Pool-control classification in that sample was 469 active-only, 38 fully permanent, and 16 partially permanent. These are historical sample categories, not current state.
- Many connected venues held very small absolute BITx reserves. Route reachability is not executable depth and is not a price floor.
- Phase 6 recorded a historical BITx issuer signing-authority transition at ledger 82856716 on 28 September 2023. Issuer authority, circulating supply, LP control, market activity, and beneficial ownership remain distinct questions.
- Phase 7 examined BITx/Spread/welth LP intersections, pre-deposit provenance, self-payment paths, and controller-materiality hypotheses. Funding and venue relationships remain typed evidence edges, not identity equivalences.
- Phase 8 recorded 8,681 unique account addresses, 4,374 identified AMMs, and 89 historical pool creators at ledger 106749908. These are bounded census results, not complete chain or current-state counts.
- The earlier incident-role comparison contained 48 incident-related accounts, with 11 overlapping a historical queue and 37 outside it. This is a census overlap, not proof of collaboration or chronology.

## Same-code rippling and reported bot behavior

A separate public report described a labeled sequence of XRPL accounts and alleged counterfeit same-currency-code issuances exploiting rippling-enabled trust lines. The recovered research verified the protocol concern that same currency codes under different issuers are not interchangeable identities and that rippling can be materially relevant. It did not independently prove every allegation in that report.

Public-safe conclusions:

- Same-code and same-ticker confusion is a real identity and risk-model failure mode.
- A funding edge, vanity label, shared AMM, common venue, timing coincidence, or later transaction does not prove common control.
- The rippling mechanism and the November AMM/DEX liquidity dislocation require separate transaction-level reproductions.
- No public wallet blacklist, suspect roster, identity claim, or fraud verdict is made here.

## Threat-watch recovery

The earlier watch work covered:

- exact assets and issuer state;
- historical and near-tip ledger anchors;
- complete account transaction pagination;
- AMM reserves, fees, LP supply, and venue connectivity;
- DEX Offer creation, crossing, cancellation, expiration, and unfunded removal;
- Batch parent/child results, sponsors, fees, and signer separation;
- same-code cross-issuer and rippling indicators;
- source freshness, provider disagreement, and evidence gaps.

That observer was not a 24/7 XRPL crawler, signer, trading service, wallet, or protected runtime. The durable public protocol is in BITX_THREAT_WATCH_SPEC_R001.md.

## Not established

- A unique internal order for every deleted Offer and AMM/DEX fill.
- Full cost basis, beneficiary, cash-out, or net profit of any participant.
- Unified control across issuers, funders, pool creators, sponsors, executors, makers, or historical labels.
- Validator/orderer MEV, front-running, sandwiching, privileged ordering, or software exploitation.
- Global market valuation or loss from one thin AMM reserve ratio.
- That a later venue interaction proves participation in the initiating event.
- Current state of historical accounts, pools, issuers, or prior watch automation.
- Production monitoring, alert delivery, or automatic intervention.

## Reproduction and next public work

Reviewers should independently fetch the validated ledger and transaction hashes from at least two public XRPL sources; reconstruct exact identities and Batch context; compare AccountRoot, RippleState, AMM, and Offer changes; classify every deleted Offer; recompute conservation at the transaction index; and run benign controls for ordinary arbitrage, shallow-pool repricing, stale sources, incomplete pagination, wrong issuers, and mixed AMM/DEX routes.

The next public engineering step is an offline synthetic fixture and validator for this evidence contract. It should refuse ticker-only assets, incomplete source coverage, ambiguous Offer deletion, and unsupported attribution.

## R002 batch and threat-vector assimilation

The deeper batch, signer, conservation, funding-lane, and threat-vector recovery is maintained in [BITX_INVESTIGATION_ASSIMILATION_R002.md](BITX_INVESTIGATION_ASSIMILATION_R002.md), with machine-readable anchors in [BITX_INVESTIGATION_ASSIMILATION_R002.json](BITX_INVESTIGATION_ASSIMILATION_R002.json).

## Publication statement

This file is an independently authored public synthesis classified PUBLIC_ORIGINAL and PUBLIC_PROTOCOL. It integrates the public research conclusions recovered from the earlier investigation without presenting private custody material, credentials, personal information, or unverified real-world identity claims as public facts.
