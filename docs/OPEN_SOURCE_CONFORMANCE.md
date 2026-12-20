# Open-Source Conformance Declaration

Status: working repository declaration; not a certification.

This repository adopts the [Open Source Conformance Standard](https://github.com/Footloose9/agent-conformance-lab/blob/main/docs/OPEN_SOURCE_CONFORMANCE_STANDARD.md) as a project-level evidence and interoperability boundary.

## Repository identity and scope

Hyperfabric Evolution is an independent, community-oriented public research lab. Its public scope includes blockchain evidence inspection, AI-agent interoperability, reproducible automation experiments, cybersecurity and privacy research, cryptographic and communication-protocol research, and verifiable software experiments.

The repository does not claim to be:

- a production multichain indexer;
- a wallet, signer, trading engine, or autonomous financial system;
- a secure messenger or deployed agent fleet;
- an independent consensus oracle;
- a completed security, privacy, legal, or cryptographic product.

Private research, credentials, signing material, wallet material, and non-public operational state are outside this repository's public evidence boundary.

## Claim and evidence classes

Public materials must distinguish:

- **Observed:** present in a pinned source, public ledger response, artifact, or command result;
- **Reproduced:** independently rerun under declared conditions;
- **Derived:** calculated from declared public inputs and method;
- **Synthetic:** produced by a controlled fixture rather than a live system;
- **Proposed:** design intent or future work;
- **Unknown:** not established by the available evidence;
- **Contradicted:** inconsistent with an identified source or reproduction.

A synthetic graph, a manual read-only ledger observation, a source-bound test, and a production capability are different evidence classes. None is silently promoted into another.

## Source and revision discipline

Material claims should identify:

- source repository, URL, ledger identifier, or document;
- exact commit, release, ledger index, or observation date;
- platform, dependency, and resource conditions;
- transformation or evaluation method;
- license and attribution requirements;
- limitations and counter-evidence.

A current page or unpinned dependency is a discovery lead, not durable proof.

## Agnostic core and declared adapters

The project may investigate specific protocols, chains, runtimes, agent frameworks, and model interfaces. Those are research lanes or replaceable adapters, not assumptions of a shared core.

Each adapter or integration should declare:

- adapter identity and revision;
- protocol or transport family;
- capabilities and read/write mode;
- resource and network requirements;
- credential requirements;
- side effects and safety gates;
- expected failure, refusal, timeout, and unavailable states.

Provider- or protocol-specific behavior must not redefine neutral evidence fields. A read-only XRPL viewer, synthetic cross-chain fixture, ACP/MCP compatibility test, and local model experiment remain separately attributable.

## Reproducibility and safety

Reproduction records should include the exact command, source revision, environment, expected output, observed output, and test status. Failed or blocked runs remain visible as failures.

The public repository excludes:

- private keys, credentials, wallet seeds, and signing authority;
- private prompts or personal data not required for the research claim;
- unrestricted live endpoints;
- claims of live mutation where only read-only observation occurred.

No public document authorizes signing, trading, deletion, merging, or autonomous financial action.

## Public integrity ledger

For material research claims, maintain an evidence ledger containing:

```text
claim_id
claim
classification
source
source_revision_or_observation_date
observed_fact
method
counter_evidence
confidence
limitations
review_status
```

Relations must be typed and time-bounded. Shared tooling, common geography, repeated public meetings, or co-occurrence do not establish control, misconduct, authorship, endorsement, or causation.

This repository does not publish a universal integrity, security, intelligence, or quality score. A result is valid only within its declared cohort and evidence conditions.

## Contribution and correction path

Contributors should identify the exact source revision, command, fixture, or public record supporting a correction or proposed claim. Issues and pull requests should state whether the contribution is:

- a source correction;
- a reproducible test;
- a new synthetic fixture;
- an adapter;
- a documentation change;
- a proposal awaiting qualification.

Security-sensitive disclosures should follow [SECURITY.md](../SECURITY.md). Contributions remain subject to the repository license and [CONTRIBUTING.md](../CONTRIBUTING.md).

## Current limitations

This declaration does not establish:

- production readiness;
- independent correctness of every research lane;
- qualification of every adapter or agent integration;
- cryptographic custody, authenticated autonomy, or secure messaging;
- correctness of external claims merely because they are linked.

The exact reviewed commit controls. Subsequent changes require renewed review.
