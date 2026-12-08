<picture>
  <source media="(max-width: 520px) and (prefers-color-scheme: dark)" srcset="assets/career-dark-mobile.svg">
  <source media="(max-width: 520px)" srcset="assets/career-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/career-dark.svg">
  <img src="assets/career-light.svg" alt="Harshit Uppala: Applied AI, Cloud, and Software Engineering." width="1200">
</picture>

# Hi, I'm Harshit.

I'm graduating in December 2026 from Memorial University of Newfoundland with a B.Sc. in Computer Science and a Minor in Business Administration (Grade: 3.5 / 4.0). I build backend systems, AI safety proxies, double entry financial ledgers, hybrid retrieval pipelines, and AWS cloud infrastructure.

[Portfolio](https://d3u8ln2fi2f426.cloudfront.net) · [LinkedIn](https://www.linkedin.com/in/harshit-uppala/) · [Email](mailto:harshit.uppala.2@gmail.com)

## Featured Work

### [mcp-proxy](https://github.com/harshituppala/mcp-proxy)

A security proxy sitting between AI assistants and internal company tools speaking the Model Context Protocol (MCP). Every JSON-RPC 2.0 call to `POST /mcp` verifies short lived Ed25519 delegation tokens with PostgreSQL `jti` replay protection, evaluates YAML policy rules and rolling burst checks, pauses high value refunds over 500 CAD for optimistic locked human review, scrubs Luhn valid Canadian SINs and credit cards, and appends to a SHA256 hash chained audit log with OSFI Guideline E23 exports.

Verified across 44 automated tests (including 28 redteam security cases), 35 parallel PostgreSQL writers with 0 chain forks, 15 concurrent approval race calls yielding 1 payout and 14 HTTP 409 conflicts, strict `mypy` and `ruff` checks, and 4 validated AWS Terraform modules.

[Architecture & OSFI E23](https://github.com/harshituppala/mcp-proxy/blob/main/docs/architecture.md) · [Threat Model](https://github.com/harshituppala/mcp-proxy/blob/main/docs/threat_model.md)

### [ZeroSheet](https://github.com/harshituppala/zerosheet)

A double entry PostgreSQL 16 payment ledger, Redis 7 Streams fraud monitor, and escrow dispute console built around the balance sheet invariant (`debits == credits`, `$0.00` drift). Stores amounts strictly as 64 bit integer cents, locks account rows in ascending UUID order to eliminate circular wait deadlocks, enforces canonical SHA256 `Idempotency-Key` safety, and relays `outbox_events` with `SKIP LOCKED` into an idempotent sliding window fraud scorer.

Measured locally on PostgreSQL 16 and Redis 7 at 862.9 tx/s across 300 concurrent bidirectional transfers (`A <-> B`, 0 deadlocks, `$0.00` drift), 50 concurrent shared key replays yielding 1 charge and 49 safe replays, and 22 unit, integration, and concurrency stress tests.

[Invariants & Benchmarks](https://github.com/harshituppala/zerosheet/blob/main/docs/invariants_and_benchmarks.md) · [Architecture](https://github.com/harshituppala/zerosheet/blob/main/docs/architecture.md)

### [ATLAS and CHAOSLAB](https://github.com/harshituppala/atlas-chaoslab)

An RFP asks for recovery within four hours. The capability register promises eight. **ATLAS** puts the requirement, retrieved source passage, and human review decision side by side using leased PostgreSQL jobs, transactional publication, version checked concurrent edits, and hybrid BM25 plus `pgvector` retrieval with reciprocal rank fusion.

**CHAOSLAB** independently scores extraction labels, evidence relations, citation spans, and missing predictions across saved runs using offline JSONL replay. On a frozen 123 contract ContractNLI test split (2,091 claims), Claude Haiku 4.5 scored 77.5% label accuracy, 49.4% joint label and exact evidence correctness, and 33.5% exact complete evidence across 1,188 evidence bearing claims.

[Open Live Lab](https://atlas-review-lab.onrender.com) · [Architecture](https://github.com/harshituppala/atlas-chaoslab/blob/main/docs/architecture.md) · [Design Decisions](https://github.com/harshituppala/atlas-chaoslab/blob/main/docs/design-decisions.md) · [ContractNLI Evaluation](https://github.com/harshituppala/atlas-chaoslab/blob/main/docs/contractnli-evaluation.md)

### [IncidentDesk](https://github.com/harshituppala/incidentdesk)

A bounded incident investigation and recovery lab for a failing checkout and payment service, pairing correlated HTTP evidence with explicit human approval, fresh traffic verification probes, and conditional rollback. Passed 41 cross platform tests and documented a head to head comparison where deterministic rules passed 18/18 synthetic lab incidents while a local Qwen2.5 model passed 13/18.

[Open Prototype](https://incidentdesk-g6pp.onrender.com) · [Source](https://github.com/harshituppala/incidentdesk)

### [LangGraph Integration for Tailscale Aperture (PR #15)](https://github.com/tailscale/aperture-recipes/pull/15)

Contributed a community tool integration recipe and runnable two node `StateGraph` verification script to `tailscale/aperture-recipes`, showing how to route Python `ChatOpenAI` and `ChatAnthropic` LangGraph workflows through Tailscale Aperture with zero local API keys.

## Experience

* **Software Development Intern, Zump (Rapido Ride)** (Jan 2025 to Sep 2025, St. John's, NL): Contributed to dynamic surge pricing algorithm development, fare adjustment logic, and iOS mobile application development for a local ride sharing and cab platform.

## Certifications

* **AWS Certified Solutions Architect, Associate** (Amazon Web Services, Earned December 2026)
* **AWS Certified Cloud Practitioner** (Amazon Web Services, Earned September 2026, [Verify](https://www.credly.com/badges/051df663-9196-4aba-905b-3a3ed78246d7/linked_in_profile))
* **Building Effective Human Agent Teams (beta)** (Claude Academy / Anthropic, November 2026, [Verify](https://academy.claude.com/verify/e603a25ac97ee4d0fd1b0f1503fee136))
* **Building AI Agents with MongoDB** (MongoDB, November 2026, [Verify](https://www.credly.com/badges/feb55f34-9f4a-4a50-9c68-bed52ae9161f/linked_in_profile))

## Core Stack

Python, TypeScript, JavaScript, SQL, C/C++, FastAPI, React, PostgreSQL, `pgvector`, Redis Streams, SQLAlchemy, Alembic, Docker, Terraform, Linux, AWS, LangGraph, LangChain, PyTorch, Amazon Bedrock, pytest, mypy, ruff, and GitHub Actions CI.
