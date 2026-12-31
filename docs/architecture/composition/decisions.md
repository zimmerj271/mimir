# Decision, reconciliation and evidence register

**Status:** Working Phase 1 review register. D00-14 records the December 31 governance amendment; no implementation authorization. Read pinned source exact decisions via manifest.

## Approval continuity

| Source | Disposition |
|---|---|
| D00-01–13 | All exact historical governance decisions found in repository; D00-13 previously missing now resolved. Apply the approved December 31 amendment to affected provisions D00-03–05, D00-07, D00-11–13; other protections retained. |
| D01-01–25 | Approved structure, scope, provider composability, simple infrastructure and revised non-destructive lifecycle. Preserve explicit owner constraints. |
| SYS-FR-001–155 | All nine sections approved in exact SAD; 150 active, five deferred by D01-25 (012, 028, 077–079). |
| SYS-QA-001–174 | All approved; exact Section 3.10 SYS-QA-141–157 found in repository. No repeat review. |
| SYS-CON-001–023; D01-26–38 | Approved constraints and priorities, including evidence-based Stage B approval. |
| D01-39–89 | Approved system context and responsibility/dependency/environmental policies through §4.6. |
| December 30 Sections 5–6 | Confirmed in owner discussion/approval audit. Consolidated in structure/integration/data; formal identifiers and adoption into canonical SAD remain pending; do not invent identifiers. |
| December 30 SEC-01–04 | Owner reaffirmed session caps, restricted local operator authorization, separated encryption key custody, independent external workload authorization. Consolidated in shared/security.md; labels temporary, not canonical decision IDs. |
| December 30 outcome-driven direction | Owner requested composable architecture and ASEF guardrails. This draft reflects that direction and maintains approved requirement and authority boundaries; proposed physical spec decomposition is not a mandatory implementation pattern. |
| December 31 SDD gate change | Owner explicitly approved replacing a comprehensive upfront backend SDD with incremental agent-driven design and independent architectural conformance. See [governance amendment](governance-amendment.md). D00-14 recorded in current governing source; existing source IDs retained. Coherent baseline approval pending. |

## Reconcile before adopting draft into canonical SAD

- Preserve the exact source requirements, all dispositions and approved policies; do not regenerate or renumber. The old October purge/deletion fences and deletion acceptance cases are superseded by D01-25. Operational expiry evidence and empty-project deletion remain active.
- Historical old context policy dropped memory before older optional history; canonical SYS-FR-057 reviewed policy now explicitly evicts older optional history first. Carry the newer policy.
- Preserve canonical standalone durability and temporary result retention, not standalone canonical conversation or ingestion. Operation ledger retained after independent result expiry, unresolved evidence preserved.
- Older full connected backend+CLI installation is subordinate to backend-first scope. Future clients need separate designs and do not alter current backend contract authority.
- Historical technology decisions are substantial inputs; where December exact mechanisms/technology validation were expressly reserved, confirm feasibility and compatibility before formalizing. Do not call prior approvals missing because a later section has placeholder text.
- SEC-04 separates authorization if a workload is external; it does not extend approved local embedding direction into mandatory external embedding functionality.
- Generic process/coding details belong to ASEF by the owner's direction, while specific approved Phase 0, maintainability, traceability, independent assurance and Stage A/B requirements remain binding. Any actual conflict between finalized ASEF rules and approved Mimir governance is a material reconciliation issue, not an automatic waiver.

## Open obligations (not new owner approvals today)

| Register key (temporary) | Type | Outcome / next action |
|---|---|---|
| E-01 | Provider feasibility | Establish supported subscription-backed connection capability/authorization and independently owned billable route. Escalate an evidence-backed trade-off only if preferred route unsupported or product/contract changes required. No unsupported integration or unauthorized charges. |
| E-02 | Memory provider feasibility | Demonstrate selected Mem0 integration satisfies fully local operation, owner isolation and browse, identity/provenance, extraction/consolidation, ordered reliable reconciliation, complete coordinated recovery and controlled enumeration. Validate at least one independently authorized remote memory-generation route subject to Mem0 feasibility, owner-specific concurrent execution, and local embeddings. If the required route is infeasible, bring back a material choice rather than silently defer it. |
| E-03 | Embedding/host compatibility | Validate historical Qdrant/Qwen3 embedding configuration, local runtime profiles, pinned dependency combinations, supported Linux/macOS platform matrix and actual acceleration claims. Report replacement/migration implications rather than silently change. |
| E-04 | Stage B baseline | Pin reference host, workloads and configuration; measure approved Stage A scenarios and characterize resource/capacity/recovery and semantic outcomes; owner approves justified numerical release thresholds before release acceptance. No invented hardware-independent targets. |
| E-05 | Detailed design and contract realization | Within authorized outcomes, agents establish precise authoritative schema, state transitions, claims/leases, deadlines/retry parameters, public contract/wire details, crypto/config and provider bindings where required. Exact policy outcomes already approved carry forward. |
| E-06 | Canonical baseline consolidation | Sections 5–13 are linked into the candidate SAD and source locators regenerated. Review material discrepancies and unresolved feasibility before coherent baseline approval. Preserve Phase 1 final owner architecture baseline approval before authorized architecture-to-implementation assessment; no intervening comprehensive SDD gate. |
| E-07 | ASEF compatibility | When ASEF's governing rules are finalized, reconcile any conflict with approved Mimir-specific governance and legacy repository task/contract controls before authorizing new implementation. Apart from the explicit December 31 governance amendment, no additional mechanism or policy change is implied by this draft. |

Provider/platform feasibility and runtime/verification results have not been demonstrated in this composition. Stage B is a genuine future owner decision requiring measured inputs, not an outstanding question to ask now. The December 31 governance change is approved; no additional owner decision is surfaced for this reconciliation pass; unresolved feasibility is tracked rather than hidden.
