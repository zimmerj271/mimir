# T11 — Conversation/project REST resources

**Milestone:** M2  
**Branch:** `feature/t11-conversation-http` (from updated `main`)  
**Dependencies:** T09, T10  
**Status:** Design brief only; not implemented or tested.

## Objective / authorized scope
Thin FastAPI handlers, pagination and explicit OpenAPI schemas.

## Out of scope
Do not implement successor tasks, change shared contracts or introduce major dependencies without approval. No public per-memory CRUD, application-owned canonical memory tables, hidden direct client database/provider access, or future-web implementation.

## Additional normative Mimir integration requirement
Expose idempotent conversation creation, project membership PATCH and latest-active metadata; reuse common error envelope and versions.

## Required test scenarios and acceptance

Owner-approved T11 extension: add forward-only V009 project-create support to the
existing operation ledger, preserving RLS, operation integrity, retention and
existing migrations. Atomically accept creations; test concurrent duplicate
requests, rollback, replay, conflicting fingerprints and foreign-owner isolation.
Resolve omitted conversation titles to `New conversation` in the domain service;
reject explicit null. Omitted/null branch titles inherit the locked immediate
parent title once, after version/ownership checks; accepted replay bypasses fresh
inheritance. Explicit create/update/branch titles require 1–200 characters. Test
nested inheritance, explicit titles, boundary validation and independent renames.
Update authorized decisions, migration docs and shared title schemas/fixtures/
manifest. Public project-operation recovery is unresolved and must be decided
before T23; do not implement the lookup endpoint here. Production deletion/grants
remain T35/T36 as specified by V003 and the visibility foundation.

The owner additionally approved the existing 410 `operation_expired` response
for project/conversation/branch create POST replays after retained identity expiry,
with matching shared OpenAPI responses, preserved evidence and no replacement.
Contract checks, owner-scoped CRUD/history, stable pagination and 404 isolation. Add pertinent failure, auth, boundary and concurrency tests. Prefer deterministic unit tests where possible and real-service integration tests when persistence/provider guarantees are involved.

T11-R1 review correction: reject U+0000 in project create/patch name/description
and conversation create/patch/branch title as canonical 422 before persistence.
Record the scoped permitted-text contract and test every text path against a real
healthy PostgreSQL instance, with no domain/ledger changes on rejection and exact
Unicode/control-text acceptance afterward. Preserve genuine 503 storage errors.

T11-R2 owner decision, 2026-12-05: retain contract 1.0.0 and /api/v1 with no legacy
layer for the approved branch-title bounds, creation-replay 410 responses and
U+0000/422 correction. This is an explicit initial-development-baseline exception,
not a claim of backward compatibility or merge approval. Record the prior
approved commit/manifest, compatibility diff, producer/consumer/fixture/downstream
reconciliation and released-consumer audit in
[the decision record](../../docs/decisions/T11_CONTRACT_COMPATIBILITY.md).
Keep all review, validation, security and acceptance gates. Strict semantic
versioning/API migration requirements follow first approved public release.

## Required engineering review
- Read `AGENTS.md`, `CODING_STANDARDS.md`, `ARCHITECTURE.md` and relevant domain documents before coding.
- Favor cohesive OOP services/models/adapters, composition and dependency injection. Do not introduce speculative frameworks or standalone business-logic functions.
- Formatting, linting, type checks, targeted tests and relevant integration checks must have **actual logged results**.
- Reviewer independently checks changed files, contracts, security, quality, tests and scope.
- No direct push to `main`; submit one PR from `feature/t11-conversation-http`, obtain user approval, then merge.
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

## Owner-approved S01-DISCOVERY obligation

Consume T10's V008 established-fence visibility and snapshot boundary; do not
implement an independent eligibility predicate. Map AuthenticationRejected to the
existing auth failure, ArchiveNotFound to concealed 404 and ArchiveStorageError
to typed dependency failure, never successful empty/null fallbacks. Wrap mutations
and idempotency ledger acceptance in the same caller-owned T10 transaction. T11
owns opaque integrity-protected cursors over the typed T10 keysets. Production
DELETE acceptance/fence writing remains T36, not implied by the fence foundation.
See the [approved boundary](../../docs/decisions/T10_CONVERSATION_VISIBILITY.md).

Expose GET conversation as strict ConversationDetail, with required nullable UUID active_run_id from the T10 snapshot/lookup boundary. Keep list/create/patch/branch Conversation summaries unchanged. Inaccessible/nonexistent/fenced/foreign conversations return typed 404 without run disclosure; null is not an authorization/dependency fallback. Test real HTTP plus PostgreSQL/RLS/fence/snapshot behavior and completion races. T07 is already merged into canonical main and V005 is available to T10/T11. T07 is not an ancestor of T11 in the current canonical task dependency graph; availability does not establish a graph dependency. This correction does not modify the graph or add a migration.

See the single canonical [S01-DISCOVERY decision](../../contracts/HTTP_SEMANTICS.md). This adds downstream acceptance obligations only; no runtime implementation or test success is claimed by S01.
