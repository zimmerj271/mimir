# Mimir — Backend architecture and outcome-design governance
## Section 0. Document governance

| Attribute | Value |
|---|---|
| Document | Mimir backend architecture and outcome-design governance |
| Section | 0 — Document Governance |
| Intended location | `docs/design/backend/00-document-governance.md` |
| Date | 2026-12-31 |
| Governance baseline | Phase 0, owner-approved direction |
| Audience | System-design, implementation, orchestration, architectural-review and PR-review agents; human design owner |
| Status | Phase 0 decisions as amended by D00-14; Phase 1 architecture baseline approval pending |

### 0.1 Purpose and applicability

This document establishes specification conventions, decision authority and readiness for Mimir's backend redesign. The implementation-independent system architecture defines required system outcomes, responsibilities, constraints, trust/ownership boundaries, invariants and verification outcomes. Agents use these and cohesive outcome specifications to produce consequential software design and contract artifacts incrementally.

The owner-approved D00-14 amendment replaces the prerequisite of a comprehensive, owner-approved backend SDD. It does not eliminate software design, weaken architectural enforcement, authorize implementation, or change any product requirement, contract, or technology selection. Design artifacts and canonical contracts remain authoritative for their allocated subjects once accepted under the applicable governance.

These conventions govern the system architecture and downstream design. ASEF governs general engineering and agent execution practices within Mimir-specific constraints. The objectives remain an implementation-independent target, precise scoped design, independent conformance, traceable outcomes and verification, and an evidence-based assessment of the existing implementation.

### 0.2 Approved governance decisions

The original decisions below are retained verbatim as approval history. D00-14 records the later owner-approved amendment. For affected provisions the amended scope governs; historical wording is not a second active gate.

| Decision | Approved direction |
|---|---|
| D00-01 | The SDD primarily serves implementation and architectural review agents. |
| D00-02 | The SDD covers the backend only. CLI/TUI and web implementation designs are separate future deliverables. |
| D00-03 | Maintain one logical SDD composed of linked Markdown files. |
| D00-04 | Adopt the nineteen-section SDD structure in §0.5. |
| D00-05 | Adopt the fourteen-section standard component specification in §0.6. |
| D00-06 | Adopt the normative vocabulary in §0.7. |
| D00-07 | Establish bounded implementation autonomy: constrain architecturally significant decisions and delegate internal implementation choices. |
| D00-08 | Canonical requirements originate in the governing design specifications; acceptance and traceability records are derived from them. |
| D00-09 | Use UML-compatible design notation, Mermaid where adequate, interface definitions and textual behavioral specifications. |
| D00-10 | Conduct independent architectural review and implement executable architectural fitness tests where practicable. |
| D00-11 | Establish the target design before evaluating the existing implementation. |
| D00-12 | Complete and approve the design before gap analysis and new implementation planning. |
| D00-13 | Rewrite system architecture in Phase 1 and software architecture in Phase 2 for agentic consumption, using the common specification conventions in this document. |
| D00-14 | Owner-approved 2026-12-31: replace the prerequisite of a comprehensive upfront approved backend SDD with incremental agent-driven design within authorized outcomes and independent architectural conformance verification. Preserve the approved target architecture before gap analysis, established requirements, constraints, contracts, traceability, risk-based evidence, bounded autonomy and protected change control. |

D00-14 supersedes the mandatory SDD deliverable and structure in D00-03–05, amends the autonomy/readiness interpretation of D00-07, and replaces the complete software-design gate and separate required Phase 2 rewrite in D00-11–13. D00-01–02, D00-06, D00-08–10 and other substantive protections remain. See [scoped amendment and lifecycle](../../architecture/composition/governance-amendment.md). Approval of this register establishes governance direction only. The architectural hypothesis, technology baseline, candidate features and exclusions discussed during Phase 0 remain subject to explicit reconciliation and approval in later phases.

### 0.3 Authority and artifact ownership

#### 0.3.1 Authority by subject matter

Each authoritative design fact has an assigned specification owner. Agents MUST use the artifact responsible for the subject being interpreted. Derived documents MUST NOT introduce competing design requirements.

| Artifact | Authoritative responsibility |
|---|---|
| Approved product and system requirements | Product objectives, supported capabilities and exclusions. |
| Approved system architecture | System boundaries, external integrations, high-level technology and deployment constraints, trust boundaries and system-wide quality attributes. |
| Accepted consequential downstream design artifacts | Relevant backend realization: responsibilities, significant interfaces, dependencies, schemas, behavior, invariants and engineering constraints, within approved architecture and authorized outcome scope. |
| Approved machine-readable contracts | Exact schema, wire format, protocol structure, validation and compatibility representation for their respective interfaces. |
| Approved architecture decision records (ADRs) | Authorization, rationale and history of architecturally significant decisions and changes. |
| Verification specifications | How to demonstrate compliance with approved design requirements. |
| Outcome specifications, roadmap and authorized work briefs | Observable outcome, exact governing references, boundaries, prerequisites, authorized scope and acceptance evidence; no authority to redefine governing obligations. |
| Source code, SQL, configuration and tests | Implementation and evidence of implementation behavior; not independent design authority. |
| Historical documentation and prior implementation decisions | Inputs for reconciliation; not independent authority for the new target design. |

Machine-readable contracts and normative design text are complementary. For example, an approved OpenAPI specification owns exact HTTP schemas; the governing architecture, approved operation semantics and consequential design artifacts own the applicable behavioral semantics. Neither licenses violations of the other.

ADRs provide a record of authorized decisions, not a permanent alternate specification. Approved changes MUST be reflected in the relevant canonical design documents and contracts.

A task brief MUST conform to its governing design. It MUST NOT silently redefine architecture, security policy, behavior or interface semantics.

#### 0.3.2 Inconsistency and ambiguity

When an agent detects contradictory normative statements, a conflict between a contract and design, or an unresolved question that materially affects its authorized work, it MUST:

1. Identify the conflicting or missing design statements using document paths, sections and applicable requirement identifiers.
2. Explain the behavior or architectural property that cannot be determined and the work affected.
3. Distinguish a specification defect from an implementation defect.
4. Escalate the issue through the applicable governance process and stop the affected work until resolved.

An agent MUST NOT select an interpretation merely because it is easiest to implement or consistent with existing code. Unaffected work may continue within its authorized scope and execution rules.

#### 0.3.3 Changes and deviations

Only the design owner, or explicitly delegated design authority, may approve architecturally significant design changes. Changes to approved design are distinct design decisions and MUST NOT be concealed within feature implementation.

A proposed deviation SHOULD identify the applicable requirement, motivation, alternatives, compatibility and security implications, affected sections and interfaces, and verification impact. An approved change MUST update the governing specification and affected derived artifacts. An exception, if explicitly authorized, MUST state its scope and disposition; it does not silently amend the baseline.

Independent reviewers identify deviations; they do not grant themselves authority to waive them. The orchestration framework governs the workflow for obtaining approval, independent review and merge.

### 0.4 Scope and audience boundaries

#### 0.4.1 Backend-only engineering scope

The current redesign covers the backend service, its externally observable contracts and the internal components and integrations necessary to implement approved capabilities.

It includes backend responsibility for persistence, provider integration, authentication and authorization, request processing, background execution, configuration, reliability, observability and operations to the extent established in the approved system architecture and scope.

The system architecture MAY refer to CLI/TUI and web clients to establish context and shared interface boundaries. Backend contracts MUST be independently specifiable, implementable and verifiable without implementation of either client.

CLI/TUI implementation, web interface implementation, client presentation and navigation, and client-local state and credential storage are outside this backend scope. Separate client designs and outcomes will be developed later against the approved architecture and backend contracts.

Product v1 capabilities, exclusions, non-functional requirements, technology selections and deployment constraints require reconciliation in Phase 1. This section does not settle the exact backend feature set or promote any preliminary architecture diagram to a normative design.

#### 0.4.2 Separation from agent orchestration

Mimir architecture and outcome design describe what constitutes valid Mimir behavior and conformance. ASEF and applicable repository orchestration govern how agents design, implement, verify, independently review, escalate and obtain approvals. Existing repository protections remain in force until explicitly reconciled; this amendment does not activate successor implementation tasks.

The use of agents to build Mimir does not, by itself, establish a requirement for autonomous agent execution in the Mimir product.

### 0.5 Documentation structure

The original layout below is historical reference and a subject-matter coverage checklist, not a required deliverable, prescribed directory tree or execution sequence. D00-14 supersedes the mandatory SDD structure. The [architecture composition index](../../architecture/composition/README.md) is the present architecture discovery entry point. Maintain canonical contracts under their established ownership and consequential design records where needed; do not duplicate authority.

```text
docs/
├── architecture/
│   └── system-architecture.md
├── design/
│   └── backend/
│       ├── README.md
│       ├── 00-document-governance.md
│       ├── 01-purpose-and-scope.md
│       ├── 02-design-principles.md
│       ├── 03-software-architecture.md
│       ├── 04-component-inventory.md
│       ├── 05-component-design/
│       ├── 06-cross-component-workflows.md
│       ├── 07-data-persistence-design.md
│       ├── 08-api-and-contract-design.md
│       ├── 09-security-design.md
│       ├── 10-runtime-and-concurrency.md
│       ├── 11-configuration-design.md
│       ├── 12-error-and-recovery-design.md
│       ├── 13-observability-design.md
│       ├── 14-deployment-and-operations.md
│       ├── 15-physical-package-design.md
│       ├── 16-testing-strategy.md
│       ├── 17-engineering-standards.md
│       └── 18-architectural-conformance.md
├── decisions/
├── verification/
├── implementation/
│   ├── roadmap.md
│   └── tasks/
└── assessments/
    └── implementation-gap-analysis.md
```

Use the following coverage topics selectively where the authorized outcome and risk warrant them; no agent is required to create these nineteen files. Machine-readable contracts retain their authoritative locations and compatibility rules.

| Section | Title | Specification responsibility |
|---|---|---|
| 0 | Document Governance | Normative conventions, authority, interpretation, structure and change control. |
| 1 | Purpose and Scope | Backend objectives, capabilities, system boundary and exclusions. |
| 2 | Design Principles | Engineering philosophy and mandatory architectural principles. |
| 3 | Software Architecture | Architectural style, decomposition, layers, dependency direction, composition and required structural patterns. |
| 4 | Component Inventory | Canonical component names, responsibilities, ownership and relationships. |
| 5 | Component Design | Detailed individual specifications following §0.6. |
| 6 | Cross-Component Workflows | End-to-end orchestration, sequence, state transitions and transaction boundaries. |
| 7 | Data and Persistence Design | Data models, schema ownership, persistence interfaces, integrity and migrations. |
| 8 | API and Contract Design | Public interfaces, transport behavior, serialization, schemas and version compatibility. |
| 9 | Security Design | Authentication, authorization, isolation, trust boundaries and security policies. |
| 10 | Runtime and Concurrency | Execution, asynchronous processing, resource limits, lifecycle and synchronization. |
| 11 | Configuration Design | Configuration ownership, typed values, validation, defaults and secrets. |
| 12 | Error and Recovery Design | Error classification, propagation, recovery, retries and idempotency. |
| 13 | Observability Design | Logging, metrics, correlation, tracing and sensitive-data boundaries. |
| 14 | Deployment and Operations | Runtime topology, initialization, shutdown, backups, restore and maintenance. |
| 15 | Physical Package Design | Package/module layout, public interfaces and permitted imports. |
| 16 | Testing Strategy | Behavioral, integration, contract, concurrency, security and end-to-end verification. |
| 17 | Engineering Standards | Programming conventions, typing, dependency management and quality standards. |
| 18 | Architectural Conformance | Review criteria, fitness functions, deviation policy and conformance evidence. |

The historical grouping illustrates design concerns. It is not a prerequisite sequence.

Canonical architecture and cross-cutting artifacts own general policies. Outcome designs MUST reference applicable policies and define only necessary outcome-specific realization without duplicating or contradicting the canonical policy.

### 0.6 Standard component design specification

The fourteen topics below are a historical component-design coverage checklist, not a mandatory template. Agents address applicable consequential concerns in the authorized outcome and associated design records; no filler sections or fixed order are required.

| Section | Title | Required content |
|---|---|---|
| 1 | Purpose | Why the component exists and the boundary it serves. |
| 2 | Responsibilities | Functions, policies and behavior owned by the component. |
| 3 | Non-responsibilities | Functions, decisions and behavior owned elsewhere or prohibited. |
| 4 | Architectural Placement | Layer, logical boundary, package boundary where established and relationships. |
| 5 | Dependencies | Required, permitted and prohibited dependencies, including interface ownership. |
| 6 | Design Patterns | Required and recommended patterns and the scope of their application. |
| 7 | Internal Structure | Architecturally significant classes, protocols, services and relationships. |
| 8 | Interface Contracts | Interfaces, input/output contracts, preconditions, postconditions and relevant side effects. |
| 9 | Data Ownership | Owned state, authority to mutate, persistence boundaries and consistency obligations. |
| 10 | Behavioral Design | Algorithms, workflows, lifecycle and state transitions where significant. |
| 11 | Invariants | Conditions that must remain true, including their applicability. |
| 12 | Failure Semantics | Failure classification, propagation, partial completion, recovery, retry and concurrency behavior. |
| 13 | Observability | Required diagnostic behavior and sensitive-data restrictions. |
| 14 | Verification Criteria | Behavioral acceptance, architectural checks and evidence of conformance. |

An outcome design references the applicable system architecture, ownership/dependency boundaries, shared policies and canonical contracts. Design records MUST make consequential choices sufficiently explicit to independently verify them without unnecessarily prescribing private helper code.

Readiness is evaluated against the applicable approved requirements, outcome, dependencies, consequential design and verification evidence, not the existence of a component document.

### 0.7 Normative conventions

#### 0.7.1 Normative vocabulary

Use the following controlled vocabulary for normative statements.

| Keyword | Meaning |
|---|---|
| MUST | Mandatory obligation. Noncompliance is a design violation. |
| MUST NOT | Explicit prohibition. |
| SHOULD | Expected approach; a deviation requires documented justification and any applicable approval. |
| SHOULD NOT | Discouraged approach; a deviation requires documented justification and any applicable approval. |
| MAY | Explicit permission or delegated implementation choice. |

Reserve uppercase normative keywords for requirements, prohibitions, recommendations and permissions. Use direct, precise statements that identify the subject, action or constraint, and applicability. Do not use alternative keywords to create additional unrecognized levels of obligation.

Explanatory prose supplies context and rationale. It MUST NOT be used to silently override a normative statement. A SHOULD deviation is not authorization to violate a MUST or MUST NOT requirement.

#### 0.7.2 Content classification

Distinguish the following content types using headings, explicit labels or unambiguous context.

| Type | Interpretation |
|---|---|
| Normative requirement | Prescribed behavior, prohibition, permission or expectation. |
| Invariant | A condition that the system or component must preserve within the stated applicability. |
| Design rationale | The reason a design choice or constraint exists; not a separate implementation mandate. |
| Implementation discretion | A bounded decision expressly delegated to an implementation agent. |
| Non-normative example | An explanation, reference illustration or pseudocode that does not define additional requirements. |
| Open design decision | An unresolved design matter; not authorization to select an option. |

Examples, candidate designs and unapproved decisions MUST NOT be interpreted as approved implementation requirements. An invariant MUST be expressed precisely enough to establish the condition, relevant state or execution boundary, and how a violation can be recognized.

#### 0.7.3 Requirement identifiers and traceability

Independently verifiable architectural requirements and significant behavioral invariants MUST have stable, unique identifiers in their canonical design section. For example:

```text
ARCH-DEP-001
SEC-RLS-001
CTX-INV-001
RUN-TXN-001
MEM-ING-001
```

These identifiers illustrate the convention only; no concrete requirement is assigned by these examples. Prefixes identify the relevant concern, and the final number distinguishes a requirement. The actual identifier catalog will be established as design requirements are authored.

Requirement identifiers MUST NOT be independently invented by implementation task briefs or test-evidence registries. Preserve identity across editorial revisions; do not reuse removed requirement identities for unrelated obligations. Use relative Markdown links for ordinary cross-references rather than assigning an identifier to every explanatory paragraph.

The design specification is the source of truth for traceable requirements. Acceptance registries, task mappings and evidence indexes MUST derive from that source, preferably through automated extraction or validation. Requirement changes must be reconciled with affected tasks and verification evidence.

#### 0.7.4 Diagrams, interfaces and behavioral notation

Use Markdown and, where appropriate, Mermaid or other textual UML-compatible representations. Select diagram types for the information they convey:

- System context and deployment diagrams for systems, interfaces, topology and trust boundaries.
- Component and package diagrams for ownership, dependency direction and permitted relationships.
- Class and interface diagrams for architecturally significant structure.
- Sequence diagrams for cross-component interactions, ordering and lifecycle.
- State machine diagrams and transition tables for stateful behavior.
- Entity relationship diagrams for persistent data.

A diagram MUST NOT be the sole expression of an architecturally significant constraint. Associated normative text specifies the meaning of required dependencies, state transitions, ownership and prohibitions. If a diagram contradicts its governing textual specification, report a specification defect; do not infer a new design.

Pseudocode and interface examples are non-normative unless explicitly designated as part of an approved contract. Exact schemas and executable contract artifacts carry authority for their assigned subject matter under §0.3.

### 0.8 Bounded implementation autonomy

The design MUST prescribe those choices necessary to preserve architectural integrity, correctness, security, interoperability and maintainability. It MUST NOT unnecessarily dictate implementation details that are immaterial to those properties.

| Explicitly design-controlled | Normally delegated within an authorized component |
|---|---|
| Component ownership and boundaries | Private helper functions and local variable names |
| Public and significant internal interfaces | Private data structures consistent with contracts |
| Permitted dependency directions and patterns | Equivalent internal algorithms within behavioral and performance limits |
| Transaction and concurrency boundaries | Local refactors preserving interfaces and invariants |
| State transitions and invariants | Test implementation details satisfying verification obligations |
| Persistent data and mutation authority | Other explicitly permitted internal choices |
| Public contract, security and error semantics | |

Within an authorized outcome, agents MAY design conforming internal dependencies, components, interfaces and transaction/concurrency mechanisms. They MUST NOT change an approved ownership, trust boundary, architectural constraint, public contract, or other protected decision without applicable authorization. Consequential choices MUST be captured in the relevant design or contract artifact and independently verified.

When the choice affects an approved architectural constraint or observable contract, seek design approval. When it is within expressly delegated discretion and preserves all requirements, the agent MAY decide without requesting a separate architecture decision.

### 0.9 Architecture documents for agent consumption

Phase 1 establishes one logical system architecture for agentic consumption. Downstream software design is developed incrementally under D00-14 rather than as a separate mandatory Phase 2 SDD.

The [architecture index](../../architecture/composition/README.md) provides responsibility-based modules and selective source locators. Select cohesive outcome boundaries (potentially cross-subsystem), the governing requirements, and relevant shared policies and participating owners. The outcome record must establish observable results and acceptance obligations without prescribing immaterial internal implementation choices. Consequential interfaces, persistence, concurrency, authorization and failure semantics are established in the appropriate design/contract artifacts when needed.

The software realization MUST conform to the system architecture, preserve established structural and ownership constraints and be explicit enough for independent architectural verification. Generic engineering standards and execution mechanisms belong to ASEF subject to Mimir-specific obligations and applicable repository protections.

Architecture and design artifacts specify the target and implementation choices, not assumptions about existing code; they are not substitutes for authorization, scope, implementation plans or evidence.

### 0.10 Architecture enforcement and verification

#### 0.10.1 Independent reviews

The existing independent PR review process is retained and complemented by an independent architectural review role.

| PR review emphasis | Architectural review emphasis |
|---|---|
| Functional correctness and acceptance criteria | Architectural boundary and dependency conformance |
| Defects, security vulnerabilities and code quality | Ownership, design-pattern and contract discipline |
| Test adequacy and regression risk | Cross-component and system-wide invariants |
| Task-level implementation quality | Architectural coupling and cumulative structural consequences |

Architectural review MUST assess relevant changes against the approved architecture, governing outcome, canonical contracts and permitted design decisions, including their effects on the broader codebase. It is not a duplicate general-purpose PR review.

A finding SHOULD identify the governing requirement or section, concrete implementation evidence, the nature of the violation, and a correction or escalation path. An unresolved mandatory violation cannot be considered architecturally conformant. Design defects require design resolution, not an unauthorized implementation workaround.

The orchestration framework remains responsible for detailed review procedure, independence, finding dispositions, required checks and human merge approval. The system architecture and outcome specifications identify specific conformance obligations and required evidence; downstream designs refine realization where necessary.

#### 0.10.2 Executable architectural fitness functions

Where practical, express independently verifiable architectural constraints as executable fitness tests. These tests are first-class engineering verification alongside unit, integration and contract tests.

Possible techniques include import and package-boundary checks, dependency cycle detection, contract/schema validation, state-machine verification and integration tests of architectural invariants. These are illustrative techniques, not an approval of specific packages, dependency rules, technologies or state models.

Automated checks complement independent architectural review; they do not excuse untested or unreviewed requirements.

#### 0.10.3 Design completeness and implementation readiness

For each authorized outcome, establish its observable result, participating owners, exact requirements and applicable architecture constraints, exclusions, interfaces, dependency/prerequisite scope and verification obligations. Before dependent implementation actions, agents MUST establish needed consequential responsibilities/interfaces, state and mutation authority, persistence and transaction boundaries, behavior and invariants, failure and recovery, security/concurrency, compatibility, and resolution of blocking design questions. Capture consequential design choices in appropriate canonical artifacts, with traceable verification.

The level of design detail follows outcome risk and impact, not a universal template. Open matters outside the authorized outcome do not automatically block it. Outcome readiness alone is not authorization to implement, change protected artifacts or bypass independent review. D00-14 removes the comprehensive backend SDD gate; the approved architecture baseline, authorized assessment, disposition and planning sequence in §0.12 and applicable repository protections remain.

### 0.11 Historical design reconciliation

The prior Mimir design archives, approved v1 decision history and subsequent implementation-era decisions are valuable design inputs. They MUST NOT be copied into the new design without reconciliation.

Classify each relevant historical item as:

- **Retain:** established product requirement or sound approved architectural decision, carried forward into the new baseline.
- **Clarify:** ambiguous, underspecified or contradictory requirement requiring explicit resolution.
- **Revise:** prior decision to be deliberately changed with rationale and owner approval.
- **Defer:** capability outside the approved release scope, with any required extension boundary.
- **Discard:** obsolete artifact, implementation-specific workaround or superseded task specification.

Existing owner-approved requirements SHOULD be preserved unless explicitly revised. Historical task briefs and existing code do not determine the target design. Review the old decision ledger and newer owner decisions as each affected topic is designed; record the disposition of relevant material so prior decisions are not accidentally lost.

The present repository MUST NOT become the implicit architectural baseline. Following approval of the coherent system architecture and authorization for assessment, assess it against approved requirements, invariants, boundaries and contracts and then determine whether salvage or replacement is appropriate.

### 0.12 Design development roadmap

The amended redesign sequence preserves the owner-approved architecture prerequisite and separates approval of a baseline from authorization of work. Iteration is permitted; changes to approved upstream constraints follow §0.3.3.

| Stage | Completion boundary |
|---|---|
| Architecture consolidation and approval | Reconcile Sections 0–13, exact requirements, decisions, constraints, scope, boundaries, technology evidence and known gaps. Obtain coherent system architecture owner approval. |
| Architecture-to-implementation assessment | When authorized, assess existing code against approved architecture, requirements, invariants and contracts; identify gaps, evidence, and remediation/rebuild implications. |
| Disposition and outcome planning | Owner chooses salvage/refactor or rebuild; derive cohesive scoped outcomes, dependencies, acceptance obligations and risk/feasibility gates. |
| Incremental outcome realization | Only authorized outcomes proceed. Agents develop consequential design and contracts, implement and provide traceable evidence within bounded authority and applicable ASEF/repository rules. |
| Independent conformance and acceptance | Verify the actual realization and evidence, resolve mandatory findings, retain explicit approval/merge gates and system release evidence including Stage B measured thresholds. |

Do not infer permission for a provider test, charge, implementation, refactor, new branch task or merge solely from a design record. Existing protected artifacts and legacy task execution controls are not automatically superseded; reconcile them prior to new implementation authorization.

### 0.13 Design status and next action

D00-14 records the approved governance direction of December 31. The canonical architecture candidate includes the composed Sections 5–13, with final coherent baseline approval pending. See the [composition index](../../architecture/composition/README.md) and [decision and evidence register](../../architecture/composition/decisions.md).

Resolve material architecture conflicts, disposition feasibility obligations, and complete baseline review before authorized architecture-to-implementation assessment. No comprehensive SDD review intervenes. No implementation, gap analysis, public contract change or technology choice is authorized by the governance amendment alone.
