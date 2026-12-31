# Conversations and projects

**Primary:** SYS-FR-014–029 (§2.2; 028 deferred). **Shared:** structure, data, integration; SYS-QA-055–062, 068–071, 076–077; SYS-CON-006, 009–011, 014–016. Collaborates with context, execution, memory, client.
**Authority:** Project and instruction state, canonical archive/revisions and branch relationships, versioning and conversational workflow. Owns source identity and finalization orchestration; execution owns runs/job coordination; memory owns delegated semantic lifecycle.
## Required outcomes
- Owner-scoped create, inspect/list, modify and reassociate projects/conversations. Persistent conversation can be created without inference. Reject deleting nonempty project; empty-project deletion does not cascade to conversations/memory. Archive and restore preserve exact history and relationships.
- Durable immutable committed revision history; explicit branch inherits exactly visible prefix, independent subsequent evolution. Editing past user message or regenerating assistant response creates independent branch, never changes original. Canonical metadata and deterministic bounded history/discovery; complete retrieval supported.
- Conversation acceptance binds operation identity, applicable canonical user revision and run atomically before inference, with concurrency and conversation version guard. Resubmissions of accepted create/branch/run operations not duplicative. One active inference run per conversation; cross-conversation bounded concurrency.
- Successful conversational finalization atomically commits assistant revision, terminal run and eligible memory obligation via owner-mediated interfaces. No fabricated committed assistant text on failures; standalone no conversation/archive. Archiving/reassignment does not alter existing managed memories or create ingestion.
## Boundary and failure behavior
No destructive subtree/conversation deletion V1. Preserve current owner and authorized resource state; reject stale/concurrent changes and materially different operation payload under same identity. Reconcile ambiguous acceptance using durable ledger. Do not implement inference protocol or provider memory intelligence here.
## Acceptance
Verify nested branch exact inherited history, editing/regeneration preserves originals, archive/restore, reassignment and empty-project rule, idempotent create, race and atomic accept/finalize under faults, failed generation and memory exclusions, cross-owner access. Use canonical source verification details.
