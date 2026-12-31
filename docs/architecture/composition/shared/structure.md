# 5 — System structure and composition

**Status:** Proposed consolidated SAD Section 5; approved requirements and recovered December 30 decisions apply. No new stable IDs.
**Governing source:** SYS-QA-091–106; SYS-CON-008–009, 014–016, 020–023; D01-23–24, 28–29, 33, 39–44, 60–67.

## 5.1–5.3 Strategy and responsibility inventory

A modular monolith on a single local host is the approved working strategy: use explicit responsibility boundaries, a centralized composition root and replaceable ports/adapters. Logical subsystems are not automatically Python packages, processes, services or separate databases. The backend owns workflows and canonical business behavior, external providers own only delegated model inference or managed-memory intelligence. Use the nine domain modules in the index as the responsibility inventory. Avoid a generic provider superclass or infrastructure abstractions without a required behavior. Maintain the approved single-responsibility and controlled dependency outcomes; ASEF governs routine Python organization.

## 5.4 Information and mutation authority

| Owner | Authority | Explicit non-responsibility |
|---|---|---|
| Identity and access | Mimir user, account/access status, authentication, sessions, user-owned credential lifecycle | Administration's deployment provider restrictions; inference execution |
| Conversations and projects | Projects, archive, exact revisions, branch relationships, conversation version and workflow finalization | Provider-managed memory mutation; worker mechanics |
| Model inference | Provider capability, adapter protocol, validated model selection, normalized output and standalone workflow | Canonical archive or execution lifecycle |
| Context | Authorized deterministic selection and assembly | Changing canonical history or memory |
| Memory | Managed-memory application policy and provider boundary, ingestion eligibility and retrieval/browsing | Canonical archive or alternate semantic memory engine |
| Execution | Admission, durable run lifecycle, recovery and claims, shared accepted-operation ledger and background job coordination | Owning all domain-specific business rules |
| Client interaction | Public API/stream contract and translation | Domain authorization or canonical business policy |
| Data lifecycle | Cross-owner retention/restore and integrity coordination | Directly bypassing resource owners |
| Administration | Deployment options, readiness, authorized maintenance initiation | Implicit access to user contents or credentials |

Resource owners authorize and mutate their own state. A caller may coordinate another owner's operation through an explicit contract. Shared PostgreSQL and atomic multi-owner transaction coordination are permitted; they do not imply unrestricted direct writes. Cross-cutting shared operational data can be represented once with explicit field/writer authority. Agents resolve exact transactional interfaces, field-level ownership and component dependency graph in the affected outcome design artifacts, preserving established authority and constraints.

## 5.5–5.6 Dependency and interaction policy

- Code dependencies must be acyclic and directionally controlled; bidirectional runtime collaboration through explicit contracts or events is permitted. Keep infrastructure adaptation outside business policy and use a composition root to assemble concrete dependencies.
- Explicit orchestration is appropriate for correctness-critical workflows. Event delivery is appropriate for streaming, notifications and durable asynchronous obligations. In-memory communication is preferred where no durability guarantee applies; accepted durable work must not rely solely on volatile events.
- Repository and unit-of-work boundaries coordinate PostgreSQL persistence; do not mandate generic base classes or a state-machine framework. Owners enforce explicit lifecycle transitions; one authoritative terminal outcome cannot be overwritten.
- Shared or cross-cutting policy is defined once and enforced at the appropriate resource boundary; a centralized policy does not turn every subsystem into an unrestricted writer.

## 5.7 Cross-owner workflow outcomes

| Workflow | Coordinator | Participating owners and outcome |
|---|---|---|
| Conversational submission and completion | Conversations/projects for business workflow; execution for run mechanics | Identity/authorization, context, inference, memory and execution collaborate; atomic acceptance and finalization; eligible memory obligation durable at successful commit. |
| Standalone | Inference workflow with shared execution | Authorized context may include memory; no canonical conversation and no memory ingestion. |
| Memory ingestion | Memory with durable job coordination in execution | Exact committed source; independent of interactive completion, owner serial ordering, safe reconciliation. |
| Account disablement | Administration initiates, identity owns status, data lifecycle coordinates affected state | Execution prevents further affected dispatch and reconciles work, without user-data destruction. |
| Backup and restoration | Administration initiates, data lifecycle coordinates | Owners provide consistent recovery evidence; no unsafe external replay or invalid restored authorization. |

These allocations derive from the approval audit and canonical requirements. No arbitrary implementation call graph is prescribed. Verification: independent dependency/authority review, transaction fault tests, cross-owner authorization, provider substitution, and execution recovery; exact evidence is linked by the manifest and Section 13.
