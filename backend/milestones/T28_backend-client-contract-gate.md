> **Approved final task boundary:** Backend API compatibility evidence only; Go integration belongs CLI-16A. See `../../docs/decisions/FINAL_V1.md`. Any incompatible legacy task wording is not authorized work.

# T28 — Backend-side Mimir CLI contract acceptance

**Milestone:** M4 (backend client integration)  
**Branch:** `feature/t28-backend-client-contract-gate`  
**Dependencies:** T20, T20A, T22, T23, T24, T25, T26, T27

**Status:** Design brief only; no code or tests claimed complete.

## Objective and in-scope work
Backend-only automated contract integration harness and fake provider exercising real FastAPI routes, auth, project/conversation resources, run recovery, memory policy. Reference independent `../cli` architecture without importing or building Go TUI.

## Boundaries and exclusions
This is a **Python Mimir Server** task. No Go/Cobra/Bubble Tea code, CLI credentials, local CLI sticky state, UI rendering or frontend packaging. Backend owns canonical schema, authorization, runtime lifecycle and REST/SSE. Do not add app-owned managed-memory tables, per-memory public APIs, new inference engines, hosted-model fallback or a distributed event bus. Changes outside this one task require review.

## Prerequisites and contractual outputs
Read `../ARCHITECTURE.md`, `../API_CONTRACT.md`, `../DATABASE_DESIGN.md`, `../ACCEPTANCE_TESTS.md`, `../AGENTS.md` and cross-client contracts. Use approved canonical `/contracts`; protected schema/SQL changes require separate explicit human authorization. Preserve owner-scoped invariants. Work against approved PostgreSQL 18 Flyway migrations V001–V005; never edit an applied migration. New migration requests require separate human authorization.

## Tests and acceptance
OpenAPI/SSE contract validation, owner isolation, idempotency, reconnect, standalone no-ingestion, project move, session renewal pass; record actual test outputs in task PR. Include positive and negative tests, concurrency and failure injection where pertinent. Run formatting, typing, targeted unit suites and applicable real PostgreSQL/HTTP tests; record literal results.

### Cumulative live producer evidence

Run real FastAPI producer checks for the M4 surface, including `listModels`
and `getApiMetadata` (T20A), `submitStandalone` (T22), and `lookupOperation`
(T23). Verify their positive and typed failure paths against canonical schemas.
T28 remains a verification task.

Carry `deleteProject` and `deleteConversation` (T36), plus `healthLive`,
`healthReady` and `healthDependencies` (T38), as deferred producer cases.
Offline fixture and schema checks provide declaration evidence. Mark live cases
without runtime results as deferred, with the owner and remaining verification.
T40 verifies closure after the producing tasks. Final `CONTRACT-01` requires
complete relevant producer evidence and independent consumer compatibility.

## Delivery gate
One reviewable branch and one PR. Independent review validates diff, contracts, tests, security and scope; user approval required to merge. Stop after this task; do not begin another automatically.

## Agent hardening gate
Apply repository `AGENTS.md` and language `CODING_STANDARDS.md`. Before writing observable behavior, check `SPECIFICATION_GAPS.md` and the frozen `contracts/` artifacts. Stop for missing, contradictory, or unapproved interface/state semantics; do not infer them. Map relevant acceptance IDs and tests in `TRACEABILITY.md`, execute applicable `QUALITY_GATES.md` commands, and report literal results. This gate does not expand the authorized scope of this task.

### Blocking branch acceptance checkpoint
At completion, **STOP**. Open one task-scoped PR using the root `PR_REVIEW_TEMPLATE.md`. Require successful documented checks, independent coding-agent review, explicit human review and affirmative merge approval. Do not merge autonomously or begin the next task before merge confirmation and a fresh human assignment. See `AGENTS.md` and `QUALITY_GATES.md`.

**V1 normative references:** `CONTRACT_DECISIONS_V1.md`, `STATE_MACHINES.md`, `PROMPT_AND_MEMORY_CONTRACT.md`, `contracts/openapi.yaml`, `contracts/sse.schema.json`, and `contracts/errors.json` at unified-package root. These are consumed from the one shared `/contracts` directory in the monorepo; without separate copies.

## Owner-approved S01-DISCOVERY obligation

Verify actual owner-scoped detail → Run GET → snapshot-first SSE → canonical-history conformance, including null, 404 isolation/fences, dependency failures, requested cancellation, standalone/terminal exclusion and completion between reads. No automatic resubmission or fabricated cancellation. Coordinate real client conformance with CLI-03/10/11/14/15 without implementing Go here.

See the single canonical [S01-DISCOVERY decision](../../contracts/HTTP_SEMANTICS.md). This adds downstream acceptance obligations only; no runtime implementation or test success is claimed by S01.
