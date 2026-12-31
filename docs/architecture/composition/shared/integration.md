# 6 — Integration and communication

**Status:** Consolidation of established Section 6 direction. Governing: SYS-FR-030–047, 082–121; SYS-QA-042–050, 084–085, 092–097, 108–116, 129–130; SYS-CON-008, 014–017, 020–021; D01-68–78.

## 6.1–6.3 Interface and protocol inventory

| Boundary | Contract owner / authority | Interaction and trust |
|---|---|---|
| Client to backend | Client interaction owns canonical public contract; relevant domain owns semantics | Loopback authenticated REST and SSE; clients untrusted, public interface/version independent of app version |
| Internal domain operations | Resource owner; coordinating workflow controls transaction/outcome | Explicit typed contracts, authorization at resource boundary; no shared mutable authority |
| Backend to PostgreSQL | Owning domain persistence ports / deployment administration for schema and roles | Short owner-scoped transactions; authoritative state; private dependency access |
| Inference to local runtime or external model service | Inference provider adapter | Provider-specific protocol behind port; authorized workload and capability; remote connection conditional |
| Managed memory to Mem0 and its dependencies | Memory provider integration | Encapsulated provider-specific operations; no direct vector access from other domains |
| Operational maintenance | Administration initiates; lifecycle and owners enforce | Restricted local interface, distinct user roles; diagnostics scope limited |

Exact REST paths, status codes, fields, SSE schema/events and provider protocol bindings belong to canonical downstream contracts. Historical OpenAPI/SSE contracts are reconciliation inputs, not blindly reusable where the revised scope differs. Public compatibility discovery and versioned, pinned machine-readable contracts remain required. No compatibility break may be concealed by an implementation-only change.

## 6.4–6.6 Synchronous, asynchronous and streaming

Short synchronous mutations establish durable canonical outcomes or explicit rejection. External generation and managed-memory provider calls must not occur inside database transactions. Accepted runs execute independently of transport. Background ingestion and maintenance requiring durability use PostgreSQL job coordination, not a new broker; in-process typed events are appropriate for notifications/transient observation. Recovery of durable obligations does not depend on event delivery.

Streaming delivers a coherent authoritative snapshot followed by ordered updates without silent gap or duplicate. Buffers and subscriber capacity remain bounded; an overloaded or disconnected observer may detach and recover through the documented snapshot/inspection contract; it must not silently corrupt the run or cancel accepted work. Canonical terminal state is authoritative over provisional data; no persistent per-event replay promise is introduced.

## 6.7–6.9 Failure boundaries

| Condition | Required outcome |
|---|---|
| Transient known-safe failure | One retry owner and bounded retry/deadline budget; adapter classifies outcome; account for SDK/internal attempts. |
| Ambiguous provider side effect | Do not blindly retry; persist evidence and reconcile under owner and authorization rules. |
| Transport disconnection | Observer can reattach; accepted execution remains backend-owned. |
| Dependency timeout | Distinguish network/connection, activity/inactivity and execution deadlines by workload; no indefinitely unbounded wait. |
| Queue/buffer saturation | Explicit admission rejection or bounded recovery, no silent loss of accepted durable work; foreground priority with background progress. |
| Isolation/integrity uncertainty | Fail closed at source/owner boundary; do not disguise this as optional-memory degradation. |

The relevant downstream design/contract artifacts establish exact wire formats, event bridges, thresholds, timeouts, state transition mechanisms, and provider model bindings consistent with these constraints and existing approvals. Verification must exercise disconnect/reattachment, slow observers, ordering, duplicate acceptance, budget accounting, known/ambiguous side effects and incompatible contracts.
