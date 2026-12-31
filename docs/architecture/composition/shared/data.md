# 7 — Data and information architecture

**Status:** Consolidation. Governing: SYS-FR-002, 020–029, 048–062, 063–081, 082–103, 122–137; SYS-QA-055–071, 077–081; SYS-CON-006–007, 009–017, 019; D01-25, 53–54, 60–66, 69–71, 74–76.

## 7.1–7.4 Information domains and authority

| Information | Authority | Persistence / boundary |
|---|---|---|
| Account identity and authorization | Identity/access | Protected canonical application state; external identity independent |
| Project metadata, instructions, archive, messages and exact branches | Conversations/projects | PostgreSQL canonical records, immutable committed revisions, stable identities |
| Run state, operation evidence and durable job obligations | Execution | PostgreSQL canonical runtime state; provisional output protected but not archived as committed assistant history |
| Managed memories, extraction/consolidation and required provider-owned state | Memory/provider | Mem0-governed semantic lifecycle; Qdrant historical baseline subject to verified compatibility; no second canonical memory store |
| Assembled working context | Context | Request-scoped transient representation; provenance/diagnostics as authorized, not canonical memory or a raw prompt log |
| Provider capability and model routing | Inference (deployment restrictions by administration; credentials by identity) | Accepted execution preserves applicable configuration identity; secret material protected |
| Deployment configuration/readiness and diagnostics | Administration / owner of originating authoritative event | Config and operational projections cannot replace canonical status; privacy and bounded lifecycle apply |

Cross-owner mutations use owner contracts; a shared relational transaction may atomically commit related owned changes. No inference or memory external request inside the transaction. Derived representations must not displace authoritative ownership, and no direct Qdrant bypass or application-maintained alternate semantic index is introduced.

## 7.5–7.7 Integrity flows

1. Acceptance binds operation identity, resources, applicable user revision and run before dispatch; idempotent recovery and version/concurrency guard prevent duplicate or redirected work.
2. Context uses the approved coherent history/project input and selected authorized memory; memory may have eventual freshness. Context construction is non-mutating.
3. Finalization of successful eligible conversation turn commits assistant revision, terminal state and durable ingestion obligation atomically. Non-success cannot fabricate completed history or ingest memory.
4. A later worker invokes memory provider under owner scope, serial conflicting mutations, and at-least-once *attempts*. Ambiguous result remains unresolved until safe reconciliation. Embedding identity is compatible across stored/query vectors; migration/rebuild/cutover is controlled.
5. Canonical provenance, stable identity, immutable revision semantics, exact branch prefix, owner authorization and fenced execution apply across these flows. Preserve available reliable memory provenance; do not require every managed memory to retain an existing source revision link.

## 7.8–7.9 Lifecycle and portability

Data lifecycle module owns cross-store policy. Canonical and provider-managed user data are durable and non-destructive; empty-project removal, account disablement/reactivation, archive/restore, authorized operational expiry and provider-owned consolidation are retained. No permanent account/conversation/individual memory deletion or purge fences in V1. Operation expiry clocks and temporary standalone artifacts are not deletion fences.

Coordinated recovery must include all required provider state and durable unresolved work, not merely vector points. Export complete canonical conversation history and controlled enumeration of current provider-visible memories according to approved authorization; do not claim universal independent memory migration or arbitrary provider-internal export. Schema design, index layout, exact key and transaction representation, lock strategies and restore mechanisms are established in the relevant outcome design and contract artifacts within approved constraints. Validate integrity through real persistence, controlled mutations/faults, cross-owner tests, migration compatibility and restoration evidence.
