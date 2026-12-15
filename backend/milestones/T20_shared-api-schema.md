> **Approved final task boundary:** Conformance only; S01 owns contract drafting/freeze before public HTTP tasks. No new API semantics. See `../../docs/decisions/FINAL_V1.md`. Any incompatible legacy task wording is not authorized work.

# T20 — Shared API schema and consumer contract

**Milestone:** M4 (backend client integration)  
**Branch:** `feature/t20-shared-api-schema`  
**Dependencies:** T09, T11, T18, T19  
**Status:** Design brief only; no code or tests claimed complete.

## Objective and in-scope work
Own the backend OpenAPI 3.1 and normative SSE schema, typed error codes, idempotency fingerprints, versioning, standalone/run/project/session resource contract; export actual generated schema during implementation.

## Boundaries and exclusions
This is a **Python Mimir Server** task. No Go/Cobra/Bubble Tea code, CLI credentials, local CLI sticky state, UI rendering or frontend packaging. Backend owns canonical schema, authorization, runtime lifecycle and REST/SSE. Do not add app-owned managed-memory tables, per-memory public APIs, new inference engines, hosted-model fallback or a distributed event bus. Changes outside this one task require review.

## Prerequisites and contractual outputs
Read `../ARCHITECTURE.md`, `../API_CONTRACT.md`, `../DATABASE_DESIGN.md`, `../ACCEPTANCE_TESTS.md`, `../AGENTS.md` and cross-client contracts. Use approved canonical `/contracts`; protected schema/SQL changes require separate explicit human authorization. Preserve owner-scoped invariants. Work against approved PostgreSQL 18 Flyway migrations V001–V005; never edit an applied migration. New migration requests require separate human authorization.

## Tests and acceptance
Contract fixture tests validate all routes and SSE events; generated Go clients can consume fixtures without backend internals. Avoid CLI Go code. Include positive and negative tests, concurrency and failure injection where pertinent. Run formatting, typing, targeted unit suites and applicable real PostgreSQL/HTTP tests; record literal results.

## Delivery gate
One reviewable branch and one PR. Independent review validates diff, contracts, tests, security and scope; user approval required to merge. Stop after this task; do not begin another automatically.

## Agent hardening gate
Apply repository `AGENTS.md` and language `CODING_STANDARDS.md`. Before writing observable behavior, check `SPECIFICATION_GAPS.md` and the frozen `contracts/` artifacts. Stop for missing, contradictory, or unapproved interface/state semantics; do not infer them. Map relevant acceptance IDs and tests in `TRACEABILITY.md`, execute applicable `QUALITY_GATES.md` commands, and report literal results. This gate does not expand the authorized scope of this task.

### Blocking branch acceptance checkpoint
At completion, **STOP**. Open one task-scoped PR using the root `PR_REVIEW_TEMPLATE.md`. Require successful documented checks, independent coding-agent review, explicit human review and affirmative merge approval. Do not merge autonomously or begin the next task before merge confirmation and a fresh human assignment. See `AGENTS.md` and `QUALITY_GATES.md`.

**V1 normative references:** `CONTRACT_DECISIONS_V1.md`, `STATE_MACHINES.md`, `PROMPT_AND_MEMORY_CONTRACT.md`, `contracts/openapi.yaml`, `contracts/sse.schema.json`, and `contracts/errors.json` at unified-package root. These are consumed from the one shared `/contracts` directory in the monorepo; without separate copies.

## Owner-approved producer coverage boundary

T20 verifies the 19 registered operations through generated OpenAPI and runtime
evidence, and verifies the canonical declarations and fixtures for all 28
operations. The [T20 verification report](../../docs/verification/T20.md) lists
the nine deferred operations, assigns each to its approved producer task and
records the outstanding live verification. T28 verifies the complete M4
producer surface and carries T36 and T38 cases forward to T40. T20 provides
backend evidence for `CONTRACT-01`. Final acceptance requires complete
relevant producers and independent consumer verification.

## Owner-approved S01-DISCOVERY obligation

Verify actual generated ConversationDetail schema, required nullable active_run_id, strict unknown-property rejection, unchanged Conversation summaries and getConversation response wiring against canonical /contracts. Verify discovery/run GET/SSE client agreement; never infer production conformance from S01 synthetic scenarios.

See the single canonical [S01-DISCOVERY decision](../../contracts/HTTP_SEMANTICS.md). This adds downstream acceptance obligations only; no runtime implementation or test success is claimed by S01.
