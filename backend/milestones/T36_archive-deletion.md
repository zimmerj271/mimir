# T36 — Conversation/archive deletion semantics

**Milestone:** M6  
**Branch:** `feature/t36-archive-deletion` (from updated `main`)  
**Dependencies:** T10, T33  
**Status:** Design brief only; not implemented or tested.

## Objective / authorized scope
Delete conversation subtree/attachments/artifacts while retaining managed memories; cancel eligible ingest.

## Out of scope
Do not implement successor tasks, change shared contracts or introduce major dependencies without approval. No public per-memory CRUD, application-owned canonical memory tables, hidden direct client database/provider access, or future-web implementation.

## Owner-approved T10/T36 boundary

T10 establishes V008 owner/root fence storage, immutable hierarchy lookup, forced
RLS, runtime SELECT-only privileges and the shared visibility boundary. Its tests
establish fences using privileged disposable fixtures. This is infrastructure;
production fence establishment is not implemented or authorized by T10.

T36 owns restricted production fence establishment, atomic deletion acceptance,
coordination with branch creation and all archive/runtime writers, active-run and
ingestion coordination, physical archive cleanup and deletion-journal integration.
Coordinate restrictive root FK/fence removal only when safely removing the subtree;
no implicit fence expiry. T35 owns account deletion orchestration/revocation and
T37 owns restoration/journal replay. Preserve established-fence enforcement and
public 202 semantics. See [retention and concurrency requirements](../../docs/decisions/T10_CONVERSATION_VISIBILITY.md).

## Owner-approved project deletion assignment

T36 owns the canonical `deleteProject` producer alongside
`deleteConversation`. Before implementing project deletion, obtain explicit
owner approval for the treatment of associated conversations, active runs,
memory provenance and applicable conflict responses. The assignment supplies
no cascade or automatic reassignment policy. Preserve owner isolation and
the established conversation-deletion semantics. Record live producer
verification for both operations and pass the evidence to T40.

## Required test scenarios and acceptance

Nested branch subtree purge and no future ingest from deleted message revisions. Add pertinent failure, auth, boundary and concurrency tests. Prefer deterministic unit tests where possible and real-service integration tests when persistence/provider guarantees are involved.

## Required engineering review
- Read `AGENTS.md`, `CODING_STANDARDS.md`, `ARCHITECTURE.md` and relevant domain documents before coding.
- Favor cohesive OOP services/models/adapters, composition and dependency injection. Do not introduce speculative frameworks or standalone business-logic functions.
- Formatting, linting, type checks, targeted tests and relevant integration checks must have **actual logged results**.
- Reviewer independently checks changed files, contracts, security, quality, tests and scope.
- No direct push to `main`; submit one PR from `feature/t36-archive-deletion`, obtain user approval, then merge.
- Stop at this brief's boundary; do not start a dependent task automatically.

## PR evidence / completion template
- Branch and base commit; changed paths; concise design rationale.
- Acceptance cases → test files → exact commands → results or blockers.
- New or modified public interfaces, migrations, dependencies.
- Unresolved risks and architectural deviations (explicitly none if absent).
- Reviewer outcome and user approval (pending until granted).

## Agent hardening gate
Apply repository `AGENTS.md` and language `CODING_STANDARDS.md`. Before writing observable behavior, check `SPECIFICATION_GAPS.md` and the frozen `contracts/` artifacts. Stop for missing, contradictory, or unapproved interface/state semantics; do not infer them. Map relevant acceptance IDs and tests in `TRACEABILITY.md`, execute applicable `QUALITY_GATES.md` commands, and report literal results. This gate does not expand the authorized scope of this task.

### Blocking branch acceptance checkpoint
At completion, **STOP**. Open one task-scoped PR using the root `PR_REVIEW_TEMPLATE.md`. Require successful documented checks, independent coding-agent review, explicit human review and affirmative merge approval. Do not merge autonomously or begin the next task before merge confirmation and a fresh human assignment. See `AGENTS.md` and `QUALITY_GATES.md`.

**V1 normative references:** `CONTRACT_DECISIONS_V1.md`, `STATE_MACHINES.md`, `PROMPT_AND_MEMORY_CONTRACT.md`, `contracts/openapi.yaml`, `contracts/sse.schema.json`, and `contracts/errors.json` at unified-package root. These are consumed from the one shared `/contracts` directory in the monorepo; without separate copies.
