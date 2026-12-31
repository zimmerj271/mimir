# 12–13 — Evolution and architectural conformance

**Status:** Consolidation; final SAD baseline approval still pending.
**Governing:** D00-03–14, D01-01–08, 09–10, 19–20, 23–24, 26–38, 77–89; SYS-QA-091–140, 158–174; SYS-CON-001–002, 008, 020–023.

## 12 — Extensibility

Preserve independent inference, managed-memory provider and embedding configuration boundaries; validate material model capabilities, authorization, persisted state and controlled migration before substitution. Backend contract is independently versioned and discoverable; future CLI/TUI and web client designs use that contract without bypassing the backend, but are not implemented under current backend scope. Potential later agent harness/tools/skills, distributed or external network serving, and alternative storage/provider arrangements are future capability discussions, not V1 dependencies. No speculative abstractions, automatic switching or universal migration guarantee. New extension that changes scope, contract, ownership, exposure or material risk requires explicit architectural decision/change control.

## 13.1–13.3 Traceability and allocation

Manifest maps every exact canonical system requirement ID to source text and a proposed primary architecture module, and crosscutting obligations to shared modules. This is a document/responsibility allocation view, not a replacement for each requirement's canonical Allocation field. Traceability is many-to-many: outcome specifications, consequential downstream design records and verification link exact IDs, applicable cross-owner participants, contracts and evidence. No redefinition or duplicate canonical IDs; five deferred FRs remain excluded. Additional exact sources are selected per scope rather than loading entire corpus. Review affected shared invariants, source subsection policies and owner obligations. Do not treat a manifest entry as implemented evidence.

## 13.4–13.5 Acceptance outcomes and assurance

| Property | Representative evidence required (derived, not a test prescription) |
|---|---|
| Isolation and authorization | Actual database and provider owner/role tests with adversarial identities; per-owner and deployment-wide local-only workload enforcement, offline all-local capability, credential/entitlement separation, denied invalid operations; restore authorization preserved. |
| Integrity and execution | Atomic durable acceptance and finalization, exact branching, one terminal outcome, competing cancellation, stale owner fencing, duplicate/expiry recovery, restart and ambiguity injection. |
| Memory outcomes | Current owner retrieval/browse, extraction/correction with controlled semantic evaluation, eligibility exclusions, durable ingestion, ordered mutation and coherent restore/migration, compatible vectors. |
| Context | Identical controlled candidate inputs yield equivalent selection/diagnostics, mandatory input preserved, correct history/optional allocation, no unauthorized sources, explicit degradation. |
| Client contract | Canonical contract/schema compatibility, lifecycle recovery and version discovery, bounded pages and streams, no business-policy duplication in client. |
| Operational compatibility | Supported host/resource/dependency profiles, explicit health, isolation and repeatable data-preserving install, upgrade and verified restore. |
| Architecture and engineering assurance | Controlled acyclic dependencies and explicit owners, independent provider replacement, layered composition, SRP and evidence integrity. |

The source Stage A policy and selected controlled scenario classes A–D are approved (§3.1); Stage B requires pinned supported reference host/configuration/workloads, measured baseline, justified numerical acceptance criteria and explicit owner approval. Resource/capacity and semantic quality thresholds require evidence, not guessing. Retain all approved verification outcomes, real persistence and actual provider compatibility gates, controlled and real release benchmarking, targeted impact/risk selection, independent assurance and evidence reuse. Use privacy-safe test data. Chargeable or real subscription invocation requires explicit authorization, not routine CI. No scheduled synthetic production benchmark.

ASEF determines generic engineering guardrails and how autonomous agents perform work, subject to the above architectural contract and existing approval requirements. It cannot waive Mimir-specific acceptance evidence or protected changes. Do not impose additional fixed agent counts, PR steps, Python class designs or test frameworks here. Exact test realization belongs downstream. Preserve existing Mimir constraints and governance except for the explicit [December 31 amendment](../governance-amendment.md); reconcile any further actual conflict with approved ASEF rules.

## 13.6–13.8 Decision and baseline readiness

See [decision/evidence register](../decisions.md). Owner approval of this working view's composition does not itself finalize SAD or authorize implementation. Sections 5–13 are linked into the governing architecture candidate. Before formal baseline: disposition evidence-dependent technology choices and material conflicts, allocate verifiable outcomes to cohesive outcome specifications referencing the applicable architecture modules, confirm source coverage and cross-contract consistency, and obtain coherent architecture baseline approval. Stage B numerical acceptance remains a release-acceptance obligation to be tracked even if later evidence is generated during implementation. After coherent Phase 1 approval and appropriate authorization, assess the existing backend against the approved architecture, requirements, invariants and canonical contracts. Decide salvage/refactor versus rebuild and derive outcome specifications. Agents produce focused design and contract artifacts incrementally in authorized outcomes, subject to independent conformance verification and bounded change control. The December 31 approved governance amendment supersedes the upfront comprehensive SDD gate in historical D00-11–13. No claim of passing an implementation, provider or release test.
