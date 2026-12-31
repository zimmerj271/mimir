# Phase 1 architecture baseline review — 2026-12-31

**Review scope:** Author-side architecture reconciliation of the 17 linked modules against the approved SAD Sections 1–4, decision history and D00-14; source candidate commit `715777be6de854cb62d7c6184ebfa8103beea417`. This is not independent PR/architecture review, full runtime feasibility evidence, a gap analysis of existing code, or owner approval.

## Reviewed coherence

| Boundary | Finding and source |
|---|---|
| Architecture and governance | Backend-first modular monolith, nine logical responsibility owners, explicit controlled dependencies and independent provider boundaries. D00-14 retains the system architecture gate and delegates incremental software design; no mandatory full SDD. D01-20, 22–24; SYS-CON-008–009, 020–023. |
| Canonical authority and persistence | Mimir owns archive, identity, authorization and authoritative execution; the managed-memory provider owns semantic memory lifecycle. PostgreSQL/RLS and Flyway remain historical relational baseline to validate in the designated technology outcome; exact schemas/roles not invented. SYS-CON-006, 009, 014, 016; SYS-QA-077; D01-17, 23. |
| Conversational and background execution | Atomic acceptance and eligible-turn finalization, one terminal outcome, bounded admission, backend-owned execution, durable per-owner ordered memory, no unsafe provider replay. SYS-FR-067–070, 083–103, SYS-CON-014–018. |
| Data and lifecycle | Immutable committed history and branch identity, non-destructive account/conversation/memory lifecycle, explicitly retained empty-project deletion and bounded operational expiry. Coordinated manual backup/restore and preserved original clocks, no destructive purge or deletion-fence replay. D01-25, SYS-FR-122–137, SYS-CON-019. |
| Security | Default deny, explicit per-user and deployment-wide local-only enforcement, separate provider authorization, independent workload selection, restricted operator, no implicit cross-owner access or fallback. SYS-FR-032, 037, 041–043, 101–102; SYS-QA-076–085; SEC-01–04. |
| Interfaces and deployment | Canonical versioned API owner, independent future clients, local-only ingress with authorized egress, one host and controlled private dependencies, no external broker or speculative distributed deployment. D01-22–24, SYS-CON-003–004, 019–020. |
| Acceptance | Preserve all approved requirements, actual provider and persistence evidence, independent review, targeted verification and Stage B owner-approved measured thresholds before release. No fabricated passing evidence. §3.1, SYS-QA-122–140, D00-10, D00-14. |

This is a targeted semantic coherence review of condensed cross-module summaries and governing source policies, not proof that each requirement is implemented or that every possible cross-contract interaction has been independently examined. Exact approved source takes precedence.

## Clarifications made without new decisions

1. Per-owner local-only controls must not be confused with a deployment-wide prohibition on other users' explicitly authorized remote workloads. Fully local deployment remains operable offline after provisioning (SYS-FR-032, SYS-CON-004). Clarified inference, security, conformance evidence language.
2. SYS-FR-042 and reviewed §2.3 require an independently selected remote memory-generation route **subject to** Mem0 feasibility. Inability to support that outcome requires escalation; the prior condensed wording could imply that the feature was simply optional. Clarified technology, memory, inference and feasibility register. Subscription-backed inference has its own separate conditional gate (SYS-FR-034); the separately billed conversational route remains required (SYS-FR-035).
3. Accepted-operation matching replay precedes new version/model validation, and account disablement has distinct pending/running inference and memory behavior. Sharpened execution-module language from reviewed §2.6 to prevent unintended retry or loss of durable work (SYS-FR-083–085, 101–102).

No new requirements or changes to the canonical SAD requirement blocks, decisions, manifest sources, APIs, technology selections or implementation are made by these clarifications.

## Baseline recommendation and remaining gates

Recommend owner approval at the level of system scope, observable obligations, architecture, responsibility/trust boundaries, invariants and approved policy. Treat named historical technology selections/candidates requiring validation as such; do not mistake a coherent architecture baseline for final technology compatibility, qualified provider support or release acceptance. The architecture baseline can guide a separately authorized existing-code assessment and outcome planning; feasibility gates must be closed before dependent realization is treated as approved or a capability is claimed.

| Gate | Required outcome and disposition |
|---|---|
| E-01 — external inference | Verify officially supported eligible subscription-backed route, connection ownership, capability/renewal/cancellation as applicable and separate usage-based route. Escalate infeasible subscription integration; no unofficial or unauthorized fallback. SYS-FR-033–035, 037, 040–046. |
| E-02 — Mem0 compatibility | Validate required local path, per-owner isolation and browse/provenance, recoverable ordered ingestion and ambiguity handling, independently authorized remote memory generation, coordinated provider-state recovery. If any required capability is infeasible, escalate before changing scope or provider/authority. SYS-FR-063–081, 042; SYS-QA-112–114. |
| E-03 — technology and host | Validate compatible reference stack including relational isolation, migration and runtime, proposed vector/embedding configuration including compatibility beyond dimensions, supported Linux/macOS profiles, hardware/resource and deployment placement. Do not silently switch an approved selection or claim a historical candidate is proven. |
| E-04 — Stage B | Pin supported reference host/workloads and measure approved Stage A scenarios. Obtain explicit numerical release threshold approval; do not invent or waive performance acceptance. §3.1. |
| E-07 — ASEF and repository compatibility | Before new implementation authorization, reconcile the finalized ASEF engineering rules with protected contract/CI/task/merge controls. No bypass or automatic waiver under D00-14. |

This proposed disposition does not approve specific unverified provider integrations/versions, weaken approved V1 outcomes, or authorize a chargeable/provider test. If an evidence-dependent architecture choice cannot preserve an approved requirement, stop affected work and seek a material-delta decision. No repeated approval of the exact 347 active requirements or five deferred ones is requested.

## Owner disposition — 2026-12-31

**Approved by the owner:** The reviewed coherent architecture baseline at commit `056256788247561cccc1c882089882a49d0c7c0a` (including the preserved approved requirements/decisions, responsibility and trust boundaries, and the clarifications above) is accepted as the reference for the separate architecture-to-implementation assessment. E-01, E-02, E-03, E-04 and E-07 remain open with their stated consequences. The owner separately authorized the existing-code assessment and confirmed resumption after the repository lookup interruption.

This approval is scoped to the architecture baseline and read-only assessment. It neither closes feasibility/release-evidence gates nor approves any implementation, public contract change, gap finding, refactor/rebuild disposition, successor development task, PR merge, or release. The earlier candidate wording in pinned source and historical records describes their review-time status; this disposition records the subsequent decision without altering approved requirement blocks or their pinned source blobs. Independent review remains distinct from owner approval.
