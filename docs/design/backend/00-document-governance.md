# Mimir — Backend Software Design Document
## Section 0. Document governance

| Attribute | Value |
|---|---|
| Document | Mimir Backend Software Design Document (SDD) |
| Section | 0 — Document Governance |
| Intended location | `docs/design/backend/00-document-governance.md` |
| Date | 2026-12-16 |
| Governance baseline | Phase 0, owner-approved direction |
| Audience | System-design, implementation, orchestration, architectural-review and PR-review agents; human design owner |
| Status | Governance decisions approved; substantive design sections not yet approved |

### 0.1 Purpose and applicability

This section establishes the document structure, specification conventions, decision boundaries and design-development process for Mimir's backend redesign.

The SDD is the authoritative engineering design for the Mimir backend. It is written primarily for agents that design, implement and verify software, while remaining understandable and reviewable by the human owner. It describes the **target design**, independently of the implementation presently in the Mimir repository.

The system architecture specification also targets an agentic audience. It defines the system-level boundaries and constraints that govern the backend SDD and future client designs. The system architecture and backend SDD are complementary, not competing descriptions of the same implementation.

These governance conventions apply to both specifications. They do not themselves specify or approve individual product behaviors, architectural patterns, component implementations, API operations, database schemas or technology choices. These decisions belong in subsequent design phases.

The SDD has five objectives:

1. Establish authoritative software design and architectural constraints.
2. Provide sufficiently precise design input for implementation agents.
3. Provide independently verifiable criteria for architectural conformance review.
4. Enable derivation of implementation tasks, dependencies and verification specifications.
5. Establish the implementation-independent baseline for a design-to-implementation gap analysis.

### 0.2 Approved governance decisions

The following decisions were approved by the design owner during the Phase 0 review. D00-13 records the owner's additional direction to rewrite the architecture documentation for an agentic audience.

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

Approval of this register establishes governance direction only. The architectural hypothesis, technology baseline, candidate features and exclusions discussed during Phase 0 remain subject to explicit reconciliation and approval in later phases.

### 0.3 Authority and artifact ownership

#### 0.3.1 Authority by subject matter

Each authoritative design fact has an assigned specification owner. Agents MUST use the artifact responsible for the subject being interpreted. Derived documents MUST NOT introduce competing design requirements.

| Artifact | Authoritative responsibility |
|---|---|
| Approved product and system requirements | Product objectives, supported capabilities and exclusions. |
| Approved system architecture | System boundaries, external integrations, high-level technology and deployment constraints, trust boundaries and system-wide quality attributes. |
| Approved backend SDD | Backend logical and physical architecture, responsibilities, contracts, behavior, dependencies, invariants and engineering constraints. |
| Approved machine-readable contracts | Exact schema, wire format, protocol structure, validation and compatibility representation for their respective interfaces. |
| Approved architecture decision records (ADRs) | Authorization, rationale and history of architecturally significant decisions and changes. |
| Verification specifications | How to demonstrate compliance with approved design requirements. |
| Implementation roadmap and task briefs | Authorized task scope, assignment, prerequisites, deliverables and acceptance evidence. |
| Source code, SQL, configuration and tests | Implementation and evidence of implementation behavior; not independent design authority. |
| Historical documentation and prior implementation decisions | Inputs for reconciliation; not independent authority for the new target design. |

Machine-readable contracts and normative design text are complementary. For example, an approved OpenAPI specification owns exact HTTP schemas; the SDD owns the backend operation's behavioral semantics. Neither licenses violations of the other.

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

The SDD specifies the backend service, including its externally observable backend contracts and the internal components and integrations necessary to implement the approved product capabilities.

It includes backend responsibility for persistence, provider integration, authentication and authorization, request processing, background execution, configuration, reliability, observability and operations to the extent established in the approved system architecture and scope.

The system architecture MAY refer to CLI/TUI and web clients to establish context and shared interface boundaries. Backend contracts MUST be independently specifiable, implementable and verifiable without implementation of either client.

CLI/TUI implementation, web interface implementation, client presentation and navigation, and client-local state and credential storage are outside this SDD. Separate client SDDs will be developed later against the approved system architecture and backend contracts.

Product v1 capabilities, exclusions, non-functional requirements, technology selections and deployment constraints require reconciliation in Phase 1. This section does not settle the exact backend feature set or promote any preliminary architecture diagram to a normative design.

#### 0.4.2 Separation from agent orchestration

The SDD describes what constitutes an architecturally valid Mimir implementation. The orchestration framework describes how development, independent review, escalation, approvals and execution proceed.

The use of agents to build Mimir does not, by itself, establish a requirement for autonomous agent execution in the Mimir product.

### 0.5 Documentation structure

The following is the intended documentation organization. It is a target layout, not an authorization to reorganize the current repository.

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

The backend SDD README will be the canonical navigation entry point. Documents form one logical SDD despite being physically separated. Component design documents reside under Section 5 and use a common template; exact filenames follow the eventual approved component inventory. Machine-readable contract locations will be established by the architecture and contract design rather than assumed from the illustrative tree.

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

Sections 0–4 form the design foundation; Sections 5–14 specify engineering behavior and integration; Sections 15–18 govern physical realization and verification.

Cross-cutting sections own general policies. Component sections MUST reference these policies and define any component-specific obligations without duplicating or contradicting the canonical policy.

### 0.6 Standard component design specification

Each significant component MUST use the following fourteen sections, in order. A section that is not applicable MUST state that fact rather than silently disappear.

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

A component document references the canonical component inventory, relevant system architecture, cross-cutting design policies and machine-readable contracts. The design MUST specify significant internal structure without unnecessarily prescribing private helper code.

A component's readiness is evaluated against its design and referenced requirements, not simply the existence of a component document.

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

Implementation agents MUST NOT introduce dependencies, components, interface changes, altered ownership, changed transaction boundaries or architecturally significant patterns that are not permitted by the approved design.

When the choice affects an approved architectural constraint or observable contract, seek design approval. When it is within expressly delegated discretion and preserves all requirements, the agent MAY decide without requesting a separate architecture decision.

### 0.9 Architecture documents for agent consumption

Phase 1 rewrites the **system architecture**; Phase 2 rewrites the **software architecture** and establishes the SDD's logical foundations. Both target design, implementation and review agents, and both use the authority, normative vocabulary, requirement traceability and diagram conventions defined here.

| System architecture (Phase 1) | Software architecture (Phase 2) |
|---|---|
| Establish product/system scope, context and external actors. | Establish the backend's architectural style and necessary internal decomposition. |
| Establish system boundaries, external interfaces and responsibility allocation among deployables. | Establish logical components, component ownership, permitted dependency directions and composition. |
| Establish technology decisions, deployment topology and external provider responsibilities. | Establish architecturally significant patterns, abstraction boundaries and integration approach. |
| Establish system-level quality attributes, trust boundaries and operational constraints. | Translate system constraints into software-level enforceable obligations and component design boundaries. |
| Define constraints and extension boundaries relevant to future client designs. | Establish the canonical vocabulary and relationships for detailed backend component design. |

The system architecture SHOULD specify why significant decisions were made, what is required or prohibited, which concerns are delegated to the SDD, and how high-level constraints will be assessed. Exact measurable thresholds or other obligations arise from approved architecture decisions, not from this governance document.

The software architecture MUST conform to the approved system architecture. It MUST make required structural rules explicit enough for independent architectural verification. Its detailed relationships and responsibilities are refined in the component inventory; physical module/import rules are finalized in Section 15.

The architecture documents are engineering specifications, not descriptions of the existing implementation, and not substitutes for implementation plans, agent prompts or task lists.

### 0.10 Architecture enforcement and verification

#### 0.10.1 Independent reviews

The existing independent PR review process is retained and complemented by an independent architectural review role.

| PR review emphasis | Architectural review emphasis |
|---|---|
| Functional correctness and acceptance criteria | Architectural boundary and dependency conformance |
| Defects, security vulnerabilities and code quality | Ownership, design-pattern and contract discipline |
| Test adequacy and regression risk | Cross-component and system-wide invariants |
| Task-level implementation quality | Architectural coupling and cumulative structural consequences |

Architectural review MUST assess relevant changes against the approved architecture, SDD and permitted design decisions, including their effects on the broader codebase. It is not a duplicate general-purpose PR review.

A finding SHOULD identify the governing requirement or section, concrete implementation evidence, the nature of the violation, and a correction or escalation path. An unresolved mandatory violation cannot be considered architecturally conformant. Design defects require design resolution, not an unauthorized implementation workaround.

The orchestration framework remains responsible for detailed review procedure, independence, finding dispositions, required checks and human merge approval. Section 18 will establish specific architectural conformance criteria and required evidence.

#### 0.10.2 Executable architectural fitness functions

Where practical, express independently verifiable architectural constraints as executable fitness tests. These tests are first-class engineering verification alongside unit, integration and contract tests.

Possible techniques include import and package-boundary checks, dependency cycle detection, contract/schema validation, state-machine verification and integration tests of architectural invariants. These are illustrative techniques, not an approval of specific packages, dependency rules, technologies or state models.

Automated checks complement independent architectural review; they do not excuse untested or unreviewed requirements.

#### 0.10.3 Design completeness and implementation readiness

Before a component is eligible for authorized implementation, the relevant approved design MUST establish:

- Component responsibilities, non-responsibilities and dependency boundaries.
- Significant interface contracts, preconditions and postconditions.
- State ownership, mutation authority and persistence boundaries where applicable.
- Behavior, invariants, failures and recovery.
- Security and concurrency constraints where applicable.
- Verification criteria and traceable architectural obligations.
- Resolution of open design decisions that block the assigned work.

Open matters genuinely outside the design or task scope are not automatically blockers. Design readiness does not by itself authorize implementation: the full design-baseline approval, gap analysis and implementation planning process in §0.12 still applies to this redesign.

### 0.11 Historical design reconciliation

The prior Mimir design archives, approved v1 decision history and subsequent implementation-era decisions are valuable design inputs. They MUST NOT be copied into the new design without reconciliation.

Classify each relevant historical item as:

- **Retain:** established product requirement or sound approved architectural decision, carried forward into the new baseline.
- **Clarify:** ambiguous, underspecified or contradictory requirement requiring explicit resolution.
- **Revise:** prior decision to be deliberately changed with rationale and owner approval.
- **Defer:** capability outside the approved release scope, with any required extension boundary.
- **Discard:** obsolete artifact, implementation-specific workaround or superseded task specification.

Existing owner-approved requirements SHOULD be preserved unless explicitly revised. Historical task briefs and existing code do not determine the target design. Review the old decision ledger and newer owner decisions as each affected topic is designed; record the disposition of relevant material so prior decisions are not accidentally lost.

The present repository MUST NOT become the implicit architectural baseline. Following approval of the complete target design, assess it against that baseline and then determine whether salvage or replacement is appropriate.

### 0.12 Design development roadmap

The redesign will proceed in the following phases. The owner reviews and approves each phase's relevant deliverables and decisions. Iteration between phases is permitted where discoveries require design refinement; changes to approved upstream constraints follow §0.3.3.

| Phase | Focus | Expected deliverable and completion boundary |
|---|---|---|
| 0 | Design governance | Approved scope boundary, document structure, normative conventions, authority, component template and roadmap. |
| 1 | Agent-oriented system architecture | Rewrite the system architecture; reconcile product scope, system requirements, boundaries, technology baseline, quality attributes, deployment and trust constraints. Obtain owner approval of the architecture. |
| 2 | Agent-oriented software architecture | Rewrite backend software architecture; complete SDD Sections 1–4 (purpose/scope, principles, software architecture and component inventory). Establish enforceable logical dependency and component boundaries. Approve the foundations before detailed component design. |
| 3 | Detailed component design | Develop and review Section 5 specifications in logical dependency order. Establish interfaces and component behavior; track cross-cutting questions requiring Phase 4 resolution. |
| 4 | System integration design | Develop Sections 6–14 and associated contract artifacts; reconcile cross-component behavior, schemas, policy, security, runtime and operations, updating component specifications where affected. |
| 5 | Physical software design | Develop Section 15; establish the package hierarchy, module boundaries, public interface placement, composition and enforceable import rules. |
| 6 | Engineering and verification design | Develop Sections 16–18; specify engineering standards, test strategy, fitness functions and architecture-review conformance criteria. |
| 7 | Comprehensive design review | Verify completeness, feasibility, security, cross-document consistency and traceability; resolve blocking design questions and obtain formal target-design baseline approval. |
| 8 | Design-to-implementation gap analysis | Evaluate the existing implementation against the approved baseline, with evidence of conformity, gaps and remediation/rebuild implications. |
| 9 | Implementation planning | Decide whether to salvage/refactor or rebuild; derive new milestones, tasks, dependencies and acceptance criteria from the approved design and gap analysis. |

No new backend implementation roadmap or implementation tasks are authorized as part of Phase 0. No conclusion about the suitability of the existing repository is reached here.

### 0.13 Design status and next action

The Phase 0 governance decisions in §0.2 are approved. The backend's actual architecture and detailed software design remain to be established through the subsequent phases.

The next deliverable is the rewritten agent-oriented system architecture in Phase 1. Begin by reconciling product requirements, v1 scope, system topology, system-level constraints and historical approved decisions. Do not start detailed component specifications or authorize a repository rebuild until the corresponding design and review phases have been completed.

The operational interpretations in this document elaborate the approved governance direction; they are presented for the owner's inspection. New product features, architectural decisions, exact contract semantics or implementation authorizations require their own design approval.
