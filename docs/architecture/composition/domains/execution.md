# Execution management

**Primary:** SYS-FR-082–103 (§2.6). **Shared:** structure, integration, data, security, resilience; SYS-QA-003–010, 018–020, 026–037, 045–054, 061–063, 130, 145, 148; SYS-CON-013–018. Collaborates conversations, inference, context, memory, identity and client.
**Authority:** Shared durable inference run and operation ledger, acceptance/recovery, lifecycle transitions, capacity, scheduling/claims and job execution. Conversational and standalone business workflows coordinate with execution; no duplication of executor.
## Required outcomes
- Durable atomic accepted operation, idempotency with identity and request validation, lookup of accepted status without replay, one authoritative terminal outcome. Conversational acceptance includes user revision; one active run/conversation, version guards; standalone protected bounded operational state.
- Admission/provider capacity bounded with explicit nonacceptance; cross-owner/conversation independent progress. Accepted model/provider config preserved. Revalidate authority before external dispatch. Client loss not cancellation.
- Durable provisional checkpoint/inspection and ordered recoverable stream snapshot-to-live. Explicit idempotent cancellation is a request, not terminal guarantee; choose authoritative outcome once. Successful conversation finalization commits assistant revision, terminal run and eligible ingestion obligation atomically through owners.
- PostgreSQL durable jobs with execution claims/lease fencing, stale claim cannot commit terminal result; per-user memory mutation ordering delegated to memory workflow using shared coordination. Safe restart recovery, no automatic regeneration of potentially executed run, reconcile ambiguous side effects. Account/connection disable blocks new unauthorized dispatch, reconcile in-flight work without data destruction.
## Boundary and failure behavior
One retry owner/bounded budget, independently configured timeouts and activity deadlines, no nested unaccounted retries or indefinite backlog. Accepted work not lost on saturation or shutdown. No provider call in DB transaction. Exact schema, states, leases, checkpoint and timeout values delegated subject to approved canonical requirements/contract.
## Acceptance
Exercise accept/replay mismatch and expiry, stale version and one active run, queue saturation, slow observer/reattach, concurrent cancellation and completion, crash/lease fencing, external ambiguous status, authorized lifecycle disable, standalone exclusions and atomicity fault injection.
