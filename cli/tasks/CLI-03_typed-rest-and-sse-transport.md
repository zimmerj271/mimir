# CLI-03 — Typed REST and SSE transport

**Status:** Ready for implementation planning; design-dependent API details remain contractual prerequisites  
**Repository:** `mimir-cli` (Go)  
**Dependencies:** CLI-01  
**Backend prerequisites:** Published `/api/v1` OpenAPI 3.1 and normative SSE schema, structured errors

## Objective

Deliver the bounded client capability described below, using the approved CLI architecture and the shared REST/SSE contract. Implement as an independent, reviewable feature branch/PR; do not extend the backend or duplicate its canonical responsibilities.

## In scope / deliverables

- Generated or contract-verified typed Go client.
- explicit auth injection interface.
- context-aware deadlines.
- SSE snapshot and terminal event parsing.
- stable error taxonomy.
- bounded subscriber buffers.
- retry classification without blind mutating retries.

## Explicit exclusions

- Cobra command behavior.
- UI rendering.
- ownership bypass.
- direct DB/provider access.

## Implementation and interface rules

- Read `../ARCHITECTURE.md`, `../IMPLEMENTATION_PLAN.md`, and the versioned API/SSE schemas before coding. Stop and raise an interface issue if a needed endpoint, enum, or behavior is undefined.
- Keep transport, domain client, local state, and UI layers separate. Use deterministic fakes for repeatable tests; never depend on the real model for routine CI.
- Preserve user isolation and private prompt handling; never write credentials or full prompt bodies to standard logs or the recovery journal.
- Use explicit cancellation and context propagation for background operations. CLI does not silently regenerate, mutate canonical archives, or cancel server inference on disconnect.
- Include README/interface notes for any exported Go package or user-visible command added by this task.

## Required tests and failure cases

- Schema fixture conformance.
- malformed data/sequence.
- disconnect mid-event.
- 4xx/5xx typed errors.
- unauthorized response.
- snapshot/live boundary.
- buffer overflow.

## Acceptance criteria

Transport never invents `Last-Event-ID` replay; callers can distinguish transport uncertainty from confirmed server rejection.

## PR evidence checklist

- [ ] Changes limited to this task's scope; any dependencies or contract changes documented.
- [ ] Unit/contract/PTY tests for applicable behaviors included and results reported accurately.
- [ ] Go formatting, lints, tests and race checks executed where applicable; commands and outcomes recorded.
- [ ] Sensitive-data and authorization boundaries reviewed; no test fixture secrets leak to output.
- [ ] CLI help and relevant architecture/contract references updated.
- [ ] Reviewer can reproduce the demonstration against deterministic fixtures or contract mock.

## Notes for implementer

Exact API paths, response types, error codes, session policy, and standalone run lifecycle must be taken from the normative shared contract when published. This brief is not permission to invent server semantics.

## Agent hardening gate
Apply repository `AGENTS.md` and language `CODING_STANDARDS.md`. Before writing observable behavior, check `SPECIFICATION_GAPS.md` and the frozen `contracts/` artifacts. Stop for missing, contradictory, or unapproved interface/state semantics; do not infer them. Map relevant acceptance IDs and tests in `TRACEABILITY.md`, execute applicable `QUALITY_GATES.md` commands, and report literal results. This gate does not expand the authorized scope of this task.

### Blocking branch acceptance checkpoint
At completion, **STOP**. Open one task-scoped PR using the root `PR_REVIEW_TEMPLATE.md`. Require successful documented checks, independent coding-agent review, explicit human review and affirmative merge approval. Do not merge autonomously or begin the next task before merge confirmation and a fresh human assignment. See `AGENTS.md` and `QUALITY_GATES.md`.

**V1 normative references:** `CONTRACT_DECISIONS_V1.md`, `STATE_MACHINES.md`, `PROMPT_AND_MEMORY_CONTRACT.md`, `contracts/openapi.yaml`, `contracts/sse.schema.json`, and `contracts/errors.json` at unified-package root. These are consumed from the one shared `/contracts` directory in the monorepo; without separate copies.

## Owner-approved S01-DISCOVERY obligation

Consume the distinct typed ConversationDetail response and required nullable active_run_id; reject malformed/omitted fields according to the canonical contract. Construct existing run GET/SSE requests only from the discovered UUID; validate null and typed errors without inventing IDs or retrying submissions. Actual client conformance belongs here, not to S01 fixtures.

See the single canonical [S01-DISCOVERY decision](../../contracts/HTTP_SEMANTICS.md). This adds downstream acceptance obligations only; no runtime implementation or test success is claimed by S01.

## T18 subscription response agreement

Use the shared [T18 HTTP semantics](../../contracts/HTTP_SEMANTICS.md) when
generating or verifying the run-events client. Handle expired standalone
results as concealed 404 and malformed authenticated path UUIDs as typed 422.
Continue to handle operation expiry through the separate operation and replay
responses. The shared SSE event schema is unchanged.
