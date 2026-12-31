# Mimir governance amendment — incremental outcome-driven design

**Owner decision:** 2026-12-31, approved in conversation following the recommendation to replace the prerequisite of a comprehensive, owner-approved backend SDD with incremental agent-driven design and independent architectural conformance verification.

**Status:** Owner-approved policy direction; this document records its scoped reconciliation, adopted in the governing source as D00-14 on the architecture feature branch. The pinned historical input documents are identified below. No architecture baseline has been approved by this amendment, and no implementation or gap-analysis activity is authorized merely by this record.

## 1. Approved change

The Mimir architecture, requirements, architectural invariants, scope, interfaces, significant technology constraints and verification outcomes remain the authoritative implementation-independent target. Mimir does not require a comprehensive detailed software design document to be manually authored or approved before reviewing the existing implementation or planning outcome delivery.

Within an authorized outcome and applicable ASEF guardrails, agents are responsible for developing the necessary design incrementally. Agents MUST capture consequential design choices and required contracts, including applicable ownership, dependency constraints, schemas, state transitions, concurrency, authorization, failure/recovery and compatibility behavior. These artifacts must be sufficient to implement, verify, maintain and independently review the outcome. Routine private implementation details need not become separate design records. Common contracts and cross-outcome decisions are defined once in their authoritative location.

Agents MAY choose a conforming realization without repeated owner approval. They MUST NOT change an approved requirement, architecture constraint, scope, trust or ownership boundary, public contract or compatibility promise without the applicable authorization and change-control process. A genuine conflict or material evidence-dependent design trade-off outside delegated authority must be escalated; unaffected work may continue under its own authorization. Independent architectural conformance and risk-appropriate verification remain mandatory where established by Mimir's approved governance. ASEF governs generic engineering and execution practices; it neither waives Mimir-specific obligations nor authorizes unapproved changes.

No product behavior, technology selection, API, security policy, engineering guarantee or client implementation is approved or altered by this amendment alone.

## 2. Exact historical provisions affected

Sources checked against the repository branch `feature/agent-oriented-design` on 2026-12-31:

- `docs/design/backend/00-document-governance.md`, blob `f86be4167479b3fd5be8e54d0adadf7d8272f5ef`.
- `docs/architecture/system-architecture.md`, blob `90d770626f4b6c18f76625ad69f83d52da13f686`.

Preserve historical IDs and their original wording as decision history; D00-14 now records the canonical amendment and explicit supersession scope. Do not renumber any existing requirement.

| Prior provision | Disposition and intended replacement |
|---|---|
| D00-01–02 | Retain agent audience and backend-first scope. Future client designs remain separate and deferred; the amendment does not authorize them. |
| D00-03–05; §§0.5–0.6 | Supersede the mandatory single logical SDD, fixed nineteen-section structure and fourteen-section component-document template as pre-implementation deliverables. Retain relevant subject matter as a design-coverage checklist only; author focused artifacts when required by the outcome, risks or shared contract. |
| D00-06, D00-08–10; §§0.7, 0.10.1–0.10.2 | Retain normative language, canonical identifiers, traceability, appropriate formal notation, independent architecture review, and executable fitness verification where practical. |
| D00-07; §§0.3.2–0.3.3, 0.8 | Preserve bounded autonomy, explicit delegation and protected change-control. Clarify that agents own conforming downstream design choices, not only coding details, and may establish necessary design records within authorization. Never infer authority to change existing protected contracts or constraints. |
| D00-11–12; §§0.10.3, 0.11, 0.12 | Supersede the complete target-software-design approval gate. Preserve an independent approved target architecture before gap analysis; assess the code against that architecture, requirements, invariants, contracts and already approved outcomes. Do not use existing code as architectural authority. For implementation, establish relevant outcome-level design readiness and authorization rather than requiring a comprehensive SDD. |
| D00-13; §§0.1, 0.3.1, 0.4, 0.9, 0.13 | Retain agent-oriented architecture and engineering artifacts. Supersede the separate mandatory Phase 2 architecture/SDD rewrite preceding all outcomes. Allocate authority by subject to the SAD, canonical contract, approved decisions and outcome-specific design artifacts. Generic agent execution/engineering standards belong to ASEF. |
| SAD D01-01, D01-03, D01-06; §§0.1–0.5 | Preserve one shared system architecture, subject-matter authority and many-to-many traceability. Update references from a mandatory downstream SDD to the necessary downstream design and contract artifacts. |
| SAD D01-02 | Preserve one logical SAD and the approved section responsibilities. The later approved composable-architecture direction permits linked module organization; physical layout in this package is a proposed implementation of that direction. |
| SAD D01-08 and §0.6.2 | Preserve coherent Phase 1 owner approval. Replace the mandatory later SDD gate with the revised sequence; do not confuse architecture-baseline approval with authorization to modify code, run a provider or begin a new implementation. |
| SAD §§5–13 | Consolidate the existing approved system boundaries, interactions, constraints and evidence obligations in the domain/shared modules. Update downstream references and the conformance process without altering the underlying requirements. |

The exact approved requirements remain in the SAD unchanged. Historical decision rows may show old wording; D00-14 governs the specifically superseded provisions. The scope above controls interpretation of the December 31 decision in this working package; material ambiguities must be resolved rather than inferred.

## 3. Proposed replacement lifecycle

The following sequence operationalizes the approved change. It is an authoring/review proposal, not a mandated generic ASEF execution workflow.

1. **Architecture consolidation and baseline approval:** Reconcile existing Sections 0–4 and the composed Sections 5–13; preserve exact IDs, approved constraints, known unresolved feasibility and traceability. Obtain coherent architecture approval; resolve any material issue that prevents a reliable baseline.
2. **Architecture-to-implementation assessment:** On authorization, inspect the current backend against those requirements, invariants, boundaries and approved contracts. Collect source and actual verification evidence; distinguish compliant, partial, noncompliant, unimplemented and unresolved items. Quantify remediation/rebuild implications without imposing speculative class/package designs.
3. **Disposition and outcome planning:** Decide salvage/refactor versus rebuild based on evidence; derive scoped outcomes, dependencies, acceptance obligations and risk/feasibility gates. No work is authorized merely by its inclusion in an outcome backlog.
4. **Incremental realization:** At each authorized outcome, agents select the relevant architecture and canonical source closure; design required interfaces, schemas, workflows or other consequential artifacts; implement within delegated constraints; provide traceable verification evidence and update owned artifacts. Cross-outcome contracts or shared decisions must be coordinated before incompatible changes proceed.
5. **Independent conformance and acceptance:** Review changes and evidence against Mimir's exact governing obligations, resolve mandatory findings and follow applicable ASEF and repository approval rules. Release acceptance retains all approved evidence gates, including the measured Stage B threshold approval.

The final system remains subject to all 347 active approved system requirements/constraints represented in the indexed source (150 active functional requirements, 174 quality attributes and 23 constraints). Five deferred functional requirements remain deferred. No static universal design checklist replaces risk-appropriate outcome-specific readiness.

## 4. Outcome-level design readiness

An outcome record must identify its observable result, exact source IDs/policies, participating architecture owners and interfaces, applicable invariants and exclusions, evidence needed, dependencies, and prohibited or unresolved changes. Before a dependent implementation action, the responsible agent must establish consequential design details where necessary to preserve correctness, contracts and authorization. Evidence requirements can be established up front; test organization and internal realization are delegated.

Example: an eligible committed conversation turn atomically creates a durable memory-ingestion obligation without waiting for the memory provider. The applicable architecture owners are conversations, execution and memory; supporting context, inference, data and authorization policies remain applicable. The agent realizes the exact transaction, persisted obligation, recovery and ownership enforcement, subject to the approved constraints, and demonstrates atomicity, isolation, eligibility exclusions and recovery. This example is not a new requirement, an authorized task or a complete source selection.

## 5. Canonical adoption and readiness checklist

- Completed in the candidate: update both governing source documents in the repository, including their decision registries, authority tables, readiness/roadmap sections and stale SDD references. Preserve original decisions as historical evidence.
- Completed structurally in the candidate: adopt the Sections 5–13 module view with a canonical navigation entry, resolve contradictions against exact source text, and explicitly disposition unresolved feasibility. Do not promote candidate technology choices or working summary text to approvals by silence.
- Completed in the candidate: regenerate source blob pins and line locators after editing the source; validate exact requirement ID, policy and decision coverage and resolve all links. Preserve all 352 indexed requirements and all historical decision IDs.
- Review the coherent architecture baseline and any actual material decisions as a delta-only package. Proceed to assessment only after appropriate authorization. The architecture composition and this approval record are not implementation or provider-test evidence.
