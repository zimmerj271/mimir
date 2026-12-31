# Mimir — Outcome-driven architecture composition

**Phase 1 owner-approved architecture baseline for assessment | 2026-12-31 | Backend-first, not implementation authorization**

This repository directory contains the composed architecture view for SAD Sections 5–13, adopted into the navigation and authority model of the candidate SAD. It carries forward the exact approved Sections 1–4 and the amended Section 0, with the scoped December 31 governance amendment, not a rewritten substitute for them. The owner approved this composed architecture as the baseline for the separate architecture-to-implementation assessment, subject to the open feasibility and release-evidence gates recorded in [the baseline review](baseline-review.md#owner-disposition--2026-12-31). It remains neither a public API change, task plan, release approval, nor code authorization. Historical candidate wording and source pins are preserved.

## Source of truth

- Repository: `zimmerj271/mimir`, branch `feature/agent-oriented-design`.
- Canonical SAD: `docs/architecture/system-architecture.md`, Git blob `cde5edfac885f40bae0b240b8755aa26f7e3d5c8`. Sections 1–4.6 remain verbatim approved text; Section 0 reflects D00-14; Sections 5–13 link to the composed modules for baseline review.
- Backend governance: `docs/design/backend/00-document-governance.md`, blob `ecee0fc97c25ca3aa2d93cc07db5fb74a96e9409`, includes D00-14.
- December 30 approval audit and continuation checkpoint plus the owner’s reaffirmation and ASEF direction. Historical October reconciled ledger is an input only: later approved requirements prevail, and explicitly reserved technology/mechanism selections remain pending.
- [December 31 governance amendment](governance-amendment.md): owner approved replacing the comprehensive upfront SDD approval gate with incremental agent-driven design and independent conformance. D00-14 is recorded in the governing source; original decision rows remain historical and the amendment explains the affected provisions.
- D00-14 is assigned to the December 31 owner-approved governance change; existing requirement and historical decision IDs are preserved. In these modules MUST statements summarize established outcomes or confirmed December 30 decisions; the proposed allocation and elaboration are subject to coherent SAD baseline review. If a summary differs from approved source wording, the approved source governs and the discrepancy must be reconciled. Do not use this artifact alone to authorize implementation.

## Selective consumption

Start with this index, identify the responsibility or workflow, read its domain module and directly relevant shared sections. Use `manifest.json` (machine-readable; do not inject wholesale into agent context) to select exact requirement blocks, associated approved subsection policies, and decisions from the pinned SAD. Domain references are not a recursively mandatory reading graph. When changing an interface, a trust crossing or a cross-owner workflow, also read the participating modules and impacted shared requirements. Use the complete governing requirement text and applicable approved policies before making a binding decision. Scope of context is task-sensitive; omission from the illustrative selection is not an exemption.

The optional standard-library `read_context.py` utility prints selected module and canonical source slices from a local checkout with matching SAD/governance blobs. It refuses stale source; it is a review convenience, not a proposed ASEF standard or runtime dependency. Example from this composition directory:

```bash
python read_context.py --repo /path/to/mimir --module memory --ids SYS-FR-067 SYS-FR-068 SYS-FR-069 SYS-FR-070 SYS-FR-074 SYS-CON-016 SYS-CON-017 --policies 2.5
```

Use `--policies 2.5` to read the subsection’s introduction and reviewed policy text with separately indexed requirement blocks omitted; select applicable IDs explicitly. Use `--section 2.5` to include the complete canonical subsection. Individual IDs give exact requirement blocks; do not substitute them for additional applicable policy text. Use `--list-modules`, `--all-primary`, `--decision D01-25`, or `--section 3.5` as appropriate. Selecting a module does not load all 352 requirements. Sections 5–13 are linked navigation sections; the reader adds the applicable full composition module when selecting one of these sections. Run the reader from this directory, passing the repository root as --repo.

## System scope and approved structural direction

Mimir is an extensible personal AI assistant, with durable user-scoped memory at its core. V1 targets a locally hosted, single-host Python backend and independent local and authorized remote model operation. Accounts, data and external entitlements are owner-scoped. Clients use the canonical backend contract; separate CLI/TUI and web design and implementation remain deferred. No public ingress, distributed orchestration, general tool/skill runtime, hybrid or separate archive vector retrieval, custom memory engine, or permanent account/conversation/individual memory deletion is introduced. Authority and exclusions: D01-09–25, SYS-CON-001–008, SYS-CON-011, SYS-CON-013, SYS-CON-020.

## Domain modules (Section 5 responsibility view)

| Module | Canonical functional domain | Key source IDs |
|---|---|---|
| [Identity and access](domains/identity.md) | §2.1 | SYS-FR-001–013 |
| [Conversations and projects](domains/conversations.md) | §2.2 | SYS-FR-014–029 |
| [Model inference](domains/inference.md) | §2.3 | SYS-FR-030–047 |
| [Working context](domains/context.md) | §2.4 | SYS-FR-048–062 |
| [Managed memory](domains/memory.md) | §2.5 | SYS-FR-063–081 |
| [Execution management](domains/execution.md) | §2.6 | SYS-FR-082–103 |
| [Client interaction](domains/client.md) | §2.7 | SYS-FR-104–121 |
| [Data lifecycle](domains/lifecycle.md) | §2.8 | SYS-FR-122–137 |
| [Administration](domains/admin.md) | §2.9 | SYS-FR-138–155 |

## Shared architecture modules

| Module | SAD section | Purpose |
|---|---|---|
| [Structure and composition](shared/structure.md) | 5 | Runtime responsibilities and cross-owner collaboration |
| [Integration and communication](shared/integration.md) | 6 | Contracts, protocols and bounded failure |
| [Data and information](shared/data.md) | 7 | Sources of truth and transaction boundaries |
| [Trust and security](shared/security.md) | 8 | Explicit authorization, tenant isolation and trust boundaries |
| [Technology architecture](shared/technology.md) | 9 | Baseline selections, candidates and verification |
| [Deployment architecture](shared/deployment.md) | 10 | Single-host environment, resource and topology boundaries |
| [Operational resilience](shared/resilience.md) | 11 | Health, degradation, recovery and operational outcomes |
| [Evolution and conformance](shared/conformance.md) | 12–13 | Extension contracts, traceability and evidence obligations |

[Decision/evidence reconciliation](decisions.md) records substantive remaining work without reapproval of established decisions. [Source catalog](manifest.json) resolves all 155 FRs, 174 QAs, 23 constraints, 89 Phase 1 decisions and 14 Phase 0 decisions (including D00-14) to the exact pinned source locations. The five deferred FRs remain visible but excluded from active V1 obligations. [Validation report](validation.md) describes checks and their limitations. [Baseline review](baseline-review.md) records the targeted coherence review, derived clarifications, and explicit remaining feasibility and acceptance gates.

## Outcome-driven layering and authority

Mimir governs product outcomes, required behavior, canonical interface semantics, architectural boundaries, significant technology constraints, shared invariants, failure outcomes, and what evidence must demonstrate. Downstream software design provides the necessary realization, including exact schema, wire contract and enforcement where required. ASEF governs project-independent engineering practices, bounded autonomy, agent execution, coding/testing/review guardrails and proportionate evidence practices. Approved Mimir-specific requirements remain binding until explicitly changed, including SRP, independent conformance, protected-file/change-control and risk-based verification. Neither ASEF nor an agent can silently override a mandatory architectural constraint.

Internal packages, classes and methods, routine patterns, compatible dependency choices and design/implementation sequencing are delegated within approved constraints; the architecture does not require gratuitous abstractions, speculative interfaces, or one microservice per responsibility. Downstream design is backend-only for this phase and is produced incrementally for authorized, cohesive outcomes, potentially spanning several domain modules. The approved system architecture must precede gap analysis; an upfront comprehensive SDD is no longer required. See [governance amendment](governance-amendment.md) for the exact scoped change and proposed adoption sequence.
